"""HiFiScenes adapter (Stage 6 pilot).

Converts a released HiFiScenes scene's ``objects.json`` to the canonical
schema WITHOUT repairing it, optionally enriched with USD physics
metadata from a sibling ``scene.usdc`` when ``pxr`` (usd-core) happens
to be importable. usd-core is NOT a dependency of this adapter: without
it the USD fields stay ``unknown`` and ``raw_observations`` says why.

Mapping decisions (documented, not repairs):
- One canonical object per ``objects`` record (446 in scene_132).
  These are part-level records, not whole furniture; structures
  (walls/doors/...) are excluded unless ``include_structures=True``
  and their count is recorded either way.
- ``dimensions_m`` = ``bbox_size`` and ``pose.position_m`` = the
  midpoint of ``bbox_min``/``bbox_max`` (the stated ``bbox_center``
  is rounded to 4 dp; it is preserved under ``raw``): the world
  axis-aligned bounding box, exactly as stated. The record's
  ``rotation_quat_wxyz`` is preserved as the pose quaternion, but the
  dimensions are already world-AABB extents and must not be rotated
  again. ``translation`` (prim origin, often far from the bbox centre)
  is preserved under ``raw``, not used as the pose.
- ``objects.json`` states no mass/CoM/inertia/friction/restitution, so
  those are ``unknown`` at record level. USD rigid-body mass belongs
  to the parent group prim; it is recorded under
  ``raw.rigid_group`` and is NOT allocated to child parts (that would
  invent per-part masses). Use :meth:`HiFiObjectsAdapter.load_rigid_groups`
  for the group-level canonical scene.
- Friction/restitution are only filled for records whose prim is
  bound to a USD physics material (``material:binding:physics``);
  unbound records stay ``unknown``. Provenance labels for mass and
  friction are supplied by the caller (the files do not state them);
  defaults are ``authored`` = "value authored in the file, underlying
  measurement unstated".
- ``support_id`` is never inferred from geometry: the source does not
  state supports, so settling/support checks measure the gap to the
  stated floor only. ``expected_object_ids`` and ``ground_truth`` are
  ``None``: there is no independent reference list, and copying the
  record list in would manufacture a separation pass.
- ``floor_z_m`` is the level's stated ``floor_elevation_m`` even where
  resting bboxes sit below it; the discrepancy is reported, not fixed.
  Gravity comes from the USD PhysicsScene when parsed, else the
  evaluator assumption 9.81 is used and flagged in
  ``raw_observations``.
Stdlib only (pxr optional).
"""
from __future__ import annotations

import collections
import json
import math
import pathlib

from .base import Adapter, file_hash


def _pv(value, provenance="unknown", source=None):
    return {"value": value, "provenance": provenance,
            "uncertainty": None, "source": source}


def _jsonable_number(x):
    """float(x) if finite, else its string form (e.g. '-inf' CoM sentinel)."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else str(v)


def parse_usd_metadata(usd_path):
    """Extract physics metadata from a USD stage via pxr if available.

    Returns a JSON-serialisable dict. Raises ImportError if pxr is not
    importable; callers decide whether that is fatal (it is not for the
    objects.json scene, it is for the rigid-group scene).
    """
    from pxr import Usd, UsdGeom, UsdPhysics  # optional dependency

    usd_path = pathlib.Path(usd_path)
    stage = Usd.Stage.Open(str(usd_path))
    if stage is None:
        raise ValueError(f"pxr could not open {usd_path}")

    prim_type_counts = collections.Counter()
    approx_counts = collections.Counter()
    collision_enabled_counts = collections.Counter()
    joint_prims = []
    physics_scene = None
    materials = []
    rigid_groups = []
    per_prim = {}

    # First pass: physics materials and their bindings.
    material_by_path = {}
    for prim in stage.TraverseAll():
        if prim.HasAPI(UsdPhysics.MaterialAPI):
            api = UsdPhysics.MaterialAPI(prim)
            entry = {
                "prim_path": str(prim.GetPath()),
                "static_friction": _jsonable_number(
                    api.GetStaticFrictionAttr().Get()),
                "dynamic_friction": _jsonable_number(
                    api.GetDynamicFrictionAttr().Get()),
                "restitution": _jsonable_number(
                    api.GetRestitutionAttr().Get()),
                "density": _jsonable_number(api.GetDensityAttr().Get()),
                "bound_prim_paths": [],
            }
            materials.append(entry)
            material_by_path[entry["prim_path"]] = entry
    bound_material = {}  # prim_path -> material prim_path
    for prim in stage.TraverseAll():
        for rel in prim.GetRelationships():
            if rel.GetName() != "material:binding:physics":
                continue
            for target in rel.GetTargets():
                if str(target) in material_by_path:
                    bound_material[str(prim.GetPath())] = str(target)
                    material_by_path[str(target)]["bound_prim_paths"].append(
                        str(prim.GetPath()))

    for prim in stage.TraverseAll():
        path = str(prim.GetPath())
        prim_type_counts[prim.GetTypeName() or "(none)"] += 1
        if "joint" in prim.GetTypeName().lower():
            joint_prims.append(path)
        if prim.GetTypeName() == "PhysicsScene":
            physics_scene = {
                "prim_path": path,
                "gravity_direction": [
                    _jsonable_number(v) for v in
                    prim.GetAttribute("physics:gravityDirection").Get()],
                "gravity_magnitude": _jsonable_number(
                    prim.GetAttribute("physics:gravityMagnitude").Get()),
            }
        approx = None
        if prim.HasAPI(UsdPhysics.MeshCollisionAPI):
            approx = str(UsdPhysics.MeshCollisionAPI(prim)
                         .GetApproximationAttr().Get())
            approx_counts[approx] += 1
        collision_enabled = None
        if prim.HasAPI(UsdPhysics.CollisionAPI):
            collision_enabled = bool(UsdPhysics.CollisionAPI(prim)
                                     .GetCollisionEnabledAttr().Get())
            collision_enabled_counts[str(collision_enabled)] += 1
        if approx is not None or collision_enabled is not None \
                or path in bound_material:
            per_prim[path] = {
                "collision_approximation": approx,
                "collision_enabled": collision_enabled,
                "physics_material_prim": bound_material.get(path),
            }
        if prim.HasAPI(UsdPhysics.RigidBodyAPI):
            mass_api = UsdPhysics.MassAPI(prim)
            com = mass_api.GetCenterOfMassAttr().Get()
            inertia = mass_api.GetDiagonalInertiaAttr().Get()
            axes = mass_api.GetPrincipalAxesAttr().Get()
            rigid_groups.append({
                "prim_path": path,
                "name": prim.GetName(),
                "rigid_body_enabled": bool(
                    UsdPhysics.RigidBodyAPI(prim)
                    .GetRigidBodyEnabledAttr().Get()),
                "mass_kg": _jsonable_number(mass_api.GetMassAttr().Get()),
                "density": _jsonable_number(mass_api.GetDensityAttr().Get()),
                "center_of_mass_raw": (
                    [_jsonable_number(v) for v in com]
                    if com is not None else None),
                "diagonal_inertia_raw": (
                    [_jsonable_number(v) for v in inertia]
                    if inertia is not None else None),
                "principal_axes_quat_raw": (
                    [_jsonable_number(axes.GetReal())]
                    + [_jsonable_number(v) for v in axes.GetImaginary()]
                    if axes is not None else None),
                "child_prim_paths": [str(c.GetPath())
                                     for c in prim.GetChildren()],
            })

    # Rigid-group ancestry per prim (child record -> group prim).
    group_of_child = {}
    for group in rigid_groups:
        for child in group["child_prim_paths"]:
            group_of_child[child] = group["prim_path"]

    return {
        "status": "parsed",
        "usd_path": str(usd_path),
        "meters_per_unit": _jsonable_number(
            UsdGeom.GetStageMetersPerUnit(stage)),
        "up_axis": str(UsdGeom.GetStageUpAxis(stage)),
        "physics_scene": physics_scene,
        "prim_type_counts": dict(sorted(prim_type_counts.items())),
        "joint_prim_count": len(joint_prims),
        "collision": {
            "mesh_collision_api_count": int(sum(approx_counts.values())),
            "approximation_counts": dict(sorted(approx_counts.items())),
            "collision_api_count": int(
                sum(collision_enabled_counts.values())),
            "collision_enabled_counts": dict(
                sorted(collision_enabled_counts.items())),
        },
        "physics_materials": materials,
        "rigid_groups": rigid_groups,
        "per_prim": per_prim,
        "group_of_child": group_of_child,
    }


class HiFiObjectsAdapter(Adapter):
    name = "hifi_objects"

    def _resolve(self, path, usd_path):
        path = pathlib.Path(path)
        if path.is_dir():
            objects_json = path / "objects.json"
            default_usd = path / "scene.usdc"
        else:
            objects_json = path
            default_usd = path.parent / "scene.usdc"
        if usd_path is None and default_usd.is_file():
            usd_path = default_usd
        return objects_json, (pathlib.Path(usd_path) if usd_path else None)

    def _load_raw(self, path, usd_path, use_usd):
        objects_json, usd_path = self._resolve(path, usd_path)
        data = json.loads(objects_json.read_text())
        usd_meta = None
        usd_status = "not_requested"
        if use_usd:
            if usd_path is None or not usd_path.is_file():
                usd_status = "missing_file"
            else:
                try:
                    usd_meta = parse_usd_metadata(usd_path)
                    usd_status = "parsed"
                except ImportError as exc:
                    usd_status = f"unavailable: pxr not importable ({exc})"
        return objects_json, usd_path, data, usd_meta, usd_status

    @staticmethod
    def _material_for(usd_meta, prim_path):
        if not usd_meta:
            return None
        info = usd_meta["per_prim"].get(prim_path) or {}
        mat_path = info.get("physics_material_prim")
        if not mat_path:
            return None
        for mat in usd_meta["physics_materials"]:
            if mat["prim_path"] == mat_path:
                return mat
        return None

    def load(self, path, usd_path=None, use_usd=True,
             include_structures=False, provenance=None,
             source_system="HiFiScenes (released asset)",
             system_version="unknown", input_hash=None):
        """Canonical scene with one object per objects.json record."""
        provenance = provenance or {}
        objects_json, usd_file, data, usd_meta, usd_status = self._load_raw(
            path, usd_path, use_usd)
        records = list(data.get("objects") or [])
        structures = list(data.get("structures") or [])
        if include_structures:
            records = records + structures
        levels = data.get("levels") or [{}]
        floor_z = levels[0].get("floor_elevation_m")
        meters_per_unit = data.get("meters_per_unit")

        gravity = 9.81
        gravity_source = "evaluator assumption; not stated in objects.json"
        if usd_meta and usd_meta.get("physics_scene"):
            mag = usd_meta["physics_scene"].get("gravity_magnitude")
            if isinstance(mag, (int, float)) and mag > 0:
                gravity = float(mag)
                gravity_source = "USD PhysicsScene gravityMagnitude"

        f_label, f_src = provenance.get(
            "friction", ("authored",
                         "USD physics material value; underlying "
                         "measurement not stated in the asset"))
        groups_by_prim = {}
        if usd_meta:
            groups_by_prim = {g["prim_path"]: g
                              for g in usd_meta["rigid_groups"]}

        objects = []
        for rec in records:
            prim_path = rec.get("prim_path")
            per_prim = (usd_meta or {}).get("per_prim", {}).get(
                prim_path) or {}
            approx = per_prim.get("collision_approximation")
            if approx == "none":
                collision_type = "triangle_mesh"
            elif approx == "convexHull":
                collision_type = "convex_hull"
            else:
                collision_type = "unknown"
            material = self._material_for(usd_meta, prim_path)
            group_prim = (usd_meta or {}).get("group_of_child", {}).get(
                prim_path)
            group = groups_by_prim.get(group_prim) if group_prim else None

            def friction_pv(key):
                if material is None or not isinstance(
                        material.get(key), (int, float)):
                    return _pv(None, "unknown",
                               "no USD physics material bound to this "
                               "prim" if usd_meta else
                               "not stated in objects.json; USD not parsed")
                return _pv(float(material[key]), f_label, f_src)

            objects.append({
                "object_id": rec.get("id"),
                "part_ids": [prim_path],
                "shape": "mesh_part",
                "dimensions_m": list(rec["bbox_size"]),
                "pose": {
                    "position_m": [(rec["bbox_min"][i] + rec["bbox_max"][i]) / 2
                               for i in range(3)],
                    "quaternion_wxyz": list(rec["rotation_quat_wxyz"]),
                },
                "scale": _pv(
                    float(meters_per_unit)
                    if isinstance(meters_per_unit, (int, float)) else None,
                    "authored",
                    "objects.json meters_per_unit; per-record scale "
                    "vector preserved under raw"),
                "mass_kg": _pv(
                    None, "unknown",
                    "not stated per record in objects.json; USD group "
                    "mass (if any) under raw.rigid_group, not allocated"),
                "center_of_mass_m": _pv(
                    None, "unknown", "not stated per record"),
                "inertia_kg_m2": _pv(
                    None, "unknown", "not stated per record"),
                "friction_static": friction_pv("static_friction"),
                "friction_dynamic": friction_pv("dynamic_friction"),
                "restitution": friction_pv("restitution"),
                "material": _pv(
                    material["prim_path"] if material else None,
                    "authored" if material else "unknown",
                    "USD material:binding:physics target"
                    if material else "no physics material bound"),
                "collision": {
                    "type": collision_type,
                    "dimensions_m": None,
                    "approximation_raw": approx,
                    "has_collision_flag": rec.get("has_collision"),
                    "collision_enabled": per_prim.get("collision_enabled"),
                },
                "articulation": {
                    "type": "rigid"
                    if rec.get("motion_type") == "non_articulated"
                    else "unknown",
                    "motion_type_raw": rec.get("motion_type"),
                },
                "support_id": None,
                "raw": {
                    "category": rec.get("category"),
                    "name": rec.get("name"),
                    "prim_path": prim_path,
                    "level_id": rec.get("level_id"),
                    "has_rigid_body_flag": rec.get("has_rigid_body"),
                    "has_collision_flag": rec.get("has_collision"),
                    "translation_m": rec.get("translation"),
                    "scale_vector": rec.get("scale"),
                    "bbox_center_m": rec.get("bbox_center"),
                    "bbox_min_m": rec.get("bbox_min"),
                    "bbox_max_m": rec.get("bbox_max"),
                    "rigid_group": (
                        {k: group[k] for k in (
                            "prim_path", "rigid_body_enabled", "mass_kg",
                            "density", "center_of_mass_raw",
                            "diagonal_inertia_raw")}
                        if group else None),
                },
            })

        return {
            "scene_id": data.get("scene_id"),
            "source_system": source_system,
            "system_version": system_version,
            "input_hash": input_hash,
            "output_hash": file_hash(objects_json),
            "units": "m" if meters_per_unit == 1.0 else "unknown",
            "gravity_m_s2": gravity,
            "floor_z_m": floor_z,
            "expected_object_ids": None,
            "objects": objects,
            "ground_truth": None,
            "raw_observations": {
                "objects_json": str(objects_json),
                "schema_version": data.get("schema_version"),
                "up_axis": data.get("up_axis"),
                "meters_per_unit": meters_per_unit,
                "pose_convention": data.get("pose_convention"),
                "levels": levels,
                "object_record_count": len(data.get("objects") or []),
                "structure_record_count": len(structures),
                "structures_included": bool(include_structures),
                "gravity_source": gravity_source,
                "floor_source": "levels[0].floor_elevation_m as stated; "
                                "not adjusted to resting bboxes",
                "usd_status": usd_status,
                "usd_path": str(usd_file) if usd_file else None,
                "usd": ({k: v for k, v in usd_meta.items()
                         if k not in ("per_prim", "group_of_child")}
                        if usd_meta else None),
                "note": "part-level records; support_id and expected "
                        "object list are not stated in the source and "
                        "were not inferred",
            },
        }

    def load_rigid_groups(self, path, usd_path=None, provenance=None,
                          source_system="HiFiScenes (released asset)",
                          system_version="unknown", input_hash=None):
        """Canonical scene with one object per USD rigid-body group.

        Dimensions/pose are the union world AABB of the group's child
        records from objects.json (identity quaternion: an AABB
        representation, group orientation is not represented). Mass,
        CoM and inertia are the USD-authored values verbatim: a
        non-finite CoM sentinel becomes unknown (raw string kept), a
        zero diagonal inertia is preserved so the evaluator fails it.
        Requires pxr; raises if USD metadata is unavailable.
        """
        provenance = provenance or {}
        objects_json, usd_file, data, usd_meta, usd_status = self._load_raw(
            path, usd_path, use_usd=True)
        if not usd_meta:
            raise ValueError(
                f"rigid-group scene needs USD metadata; status: {usd_status}")
        records = {r["prim_path"]: r for r in
                   (data.get("objects") or []) + (data.get("structures") or [])}
        levels = data.get("levels") or [{}]
        m_label, m_src = provenance.get(
            "mass_kg", ("authored",
                        "USD MassAPI mass; underlying measurement not "
                        "stated in the asset"))
        f_label, f_src = provenance.get(
            "friction", ("authored",
                         "USD physics material value; underlying "
                         "measurement not stated in the asset"))
        gravity = 9.81
        if usd_meta.get("physics_scene"):
            mag = usd_meta["physics_scene"].get("gravity_magnitude")
            if isinstance(mag, (int, float)) and mag > 0:
                gravity = float(mag)

        objects = []
        for group in usd_meta["rigid_groups"]:
            children = [records[p] for p in group["child_prim_paths"]
                        if p in records]
            missing_children = [p for p in group["child_prim_paths"]
                                if p not in records]
            if not children:
                raise ValueError(
                    f"rigid group {group['prim_path']}: no child records "
                    "in objects.json; refusing to invent bounds")
            lo = [min(c["bbox_min"][i] for c in children) for i in range(3)]
            hi = [max(c["bbox_max"][i] for c in children) for i in range(3)]
            dims = [hi[i] - lo[i] for i in range(3)]
            centre = [(lo[i] + hi[i]) / 2 for i in range(3)]
            categories = collections.Counter(c["category"] for c in children)
            # Friction only if every child prim is bound to the same
            # physics material; a partially bound group stays unknown.
            child_materials = {
                (usd_meta["per_prim"].get(c["prim_path"]) or {}).get(
                    "physics_material_prim") for c in children}
            material = None
            if len(child_materials) == 1 and None not in child_materials:
                material = self._material_for(
                    usd_meta, children[0]["prim_path"])
            approxes = collections.Counter(
                (usd_meta["per_prim"].get(c["prim_path"]) or {}).get(
                    "collision_approximation") for c in children)
            if set(approxes) == {"none"}:
                collision_type = "triangle_mesh"
            elif set(approxes) == {"convexHull"}:
                collision_type = "convex_hull"
            else:
                collision_type = "unknown"

            com_raw = group["center_of_mass_raw"]
            com_value = (com_raw if com_raw and all(
                isinstance(v, (int, float)) for v in com_raw) else None)
            inertia_raw = group["diagonal_inertia_raw"]
            inertia_value = (inertia_raw if inertia_raw and all(
                isinstance(v, (int, float)) for v in inertia_raw) else None)

            def friction_pv(key):
                if material is None or not isinstance(
                        material.get(key), (int, float)):
                    return _pv(None, "unknown",
                               "children not uniformly bound to one USD "
                               "physics material")
                return _pv(float(material[key]), f_label, f_src)

            objects.append({
                "object_id": group["name"],
                "part_ids": [c["id"] for c in children],
                "shape": "mesh_compound",
                "dimensions_m": dims,
                "pose": {"position_m": centre,
                         "quaternion_wxyz": [1.0, 0.0, 0.0, 0.0]},
                "scale": _pv(1.0, "authored",
                             "objects.json/USD meters_per_unit"),
                "mass_kg": _pv(
                    float(group["mass_kg"])
                    if isinstance(group["mass_kg"], (int, float)) else None,
                    m_label, m_src),
                "center_of_mass_m": _pv(
                    com_value,
                    "authored" if com_value is not None else "unknown",
                    "USD MassAPI centerOfMass verbatim"
                    if com_value is not None else
                    f"USD centerOfMass is the non-finite sentinel "
                    f"{com_raw}; not repaired to bbox centre"),
                "inertia_kg_m2": _pv(
                    inertia_value,
                    "authored" if inertia_value is not None else "unknown",
                    "USD MassAPI diagonalInertia verbatim"),
                "friction_static": friction_pv("static_friction"),
                "friction_dynamic": friction_pv("dynamic_friction"),
                "restitution": friction_pv("restitution"),
                "material": _pv(
                    material["prim_path"] if material else None,
                    "authored" if material else "unknown",
                    "uniform child material:binding:physics target"
                    if material else "no uniform physics material"),
                "collision": {
                    "type": collision_type,
                    "dimensions_m": None,
                    "child_approximation_counts": {
                        str(k): v for k, v in sorted(
                            approxes.items(), key=lambda kv: str(kv[0]))},
                },
                "articulation": {"type": "rigid"},
                "support_id": None,
                "raw": {
                    "prim_path": group["prim_path"],
                    "rigid_body_enabled": group["rigid_body_enabled"],
                    "category_counts": dict(categories.most_common()),
                    "child_record_ids": [c["id"] for c in children],
                    "child_prim_paths_not_in_objects_json": missing_children,
                    "bbox_min_m": lo,
                    "bbox_max_m": hi,
                    "density_raw": group["density"],
                    "center_of_mass_raw": com_raw,
                    "diagonal_inertia_raw": inertia_raw,
                    "principal_axes_quat_raw":
                        group["principal_axes_quat_raw"],
                    "bbox_volume_m3": math.prod(dims),
                    "bbox_density_kg_m3": (
                        float(group["mass_kg"]) / math.prod(dims)
                        if isinstance(group["mass_kg"], (int, float))
                        and math.prod(dims) > 0 else None),
                },
            })

        return {
            "scene_id": f"{data.get('scene_id')}:rigid_groups",
            "source_system": source_system,
            "system_version": system_version,
            "input_hash": input_hash,
            "output_hash": file_hash(objects_json),
            "units": "m" if data.get("meters_per_unit") == 1.0 else "unknown",
            "gravity_m_s2": gravity,
            "floor_z_m": levels[0].get("floor_elevation_m"),
            "expected_object_ids": None,
            "objects": objects,
            "ground_truth": None,
            "raw_observations": {
                "objects_json": str(objects_json),
                "usd_path": str(usd_file) if usd_file else None,
                "usd_status": usd_status,
                "rigid_group_count": len(objects),
                "note": "group AABB = union of child record bboxes; "
                        "identity quaternion is an AABB representation; "
                        "support_id not stated and not inferred; "
                        "rigid_body_enabled preserved per group",
            },
        }
