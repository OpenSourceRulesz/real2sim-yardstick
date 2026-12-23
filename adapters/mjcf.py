"""MJCF adapter (Stage 3 R2S2R pilot).

Parses a raw MJCF object package (model.xml + OBJ meshes) into the
canonical scene dict WITHOUT repairing it:
- dimensions = union AABB of visual geoms (group != collider group /
  contype=0), collision dimensions = union AABB of colliding geoms;
- pose position = AABB centre in world coordinates (body pos + geom
  bounds centre) — a coordinate normalisation the canonical checks
  require, documented here, not a repair of the asset;
- centre of mass = body pos + inertial pos; inertia = diaginertia;
- MuJoCo geom friction[0] is sliding friction -> friction_dynamic.
  MJCF carries no static friction and no restitution here, so those
  are pv(None, 'unknown'), never defaults;
- provenance labels are supplied by the caller via `provenance`
  (dict of field -> (label, source)) because MJCF itself does not
  state provenance; unstated fields default to 'unknown'/'authored'
  only where the file itself authors the value (scale).
No floor, gravity, timestep or solver settings are invented: their
absence in the raw file is recorded in scene['raw_observations'].
Stdlib only.
"""
from __future__ import annotations
import pathlib
import xml.etree.ElementTree as ET

from .base import Adapter, file_hash


def _floats(s):
    return [float(x) for x in (s or "").split()]


def _mesh_bounds(mesh_el, base_dir):
    """AABB (lo, hi) of a mesh asset from inline vertices or OBJ file."""
    pts = []
    if mesh_el.get("vertex"):
        v = _floats(mesh_el.get("vertex"))
        pts = [v[i:i + 3] for i in range(0, len(v) - 2, 3)]
    elif mesh_el.get("file"):
        path = base_dir / mesh_el.get("file")
        for line in path.read_text(errors="ignore").splitlines():
            if line.startswith("v "):
                parts = line.split()
                if len(parts) >= 4:
                    pts.append([float(parts[1]), float(parts[2]), float(parts[3])])
    if not pts:
        return None
    scale = _floats(mesh_el.get("scale")) or [1.0, 1.0, 1.0]
    if len(scale) == 1:
        scale = scale * 3
    pts = [[p[i] * scale[i] for i in range(3)] for p in pts]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return lo, hi


def _union(bounds_list):
    bounds_list = [b for b in bounds_list if b]
    if not bounds_list:
        return None
    lo = [min(b[0][i] for b in bounds_list) for i in range(3)]
    hi = [max(b[1][i] for b in bounds_list) for i in range(3)]
    return lo, hi


def _pv(value, provenance="unknown", source=None):
    return {"value": value, "provenance": provenance,
            "uncertainty": None, "source": source}


class MJCFAdapter(Adapter):
    name = "mjcf"

    def load(self, path, provenance=None, source_system="unknown",
              system_version="unknown", input_hash=None):
        path = pathlib.Path(path)
        provenance = provenance or {}
        root = ET.parse(path).getroot()
        if root.tag != "mujoco":
            raise ValueError(f"not MJCF: root tag {root.tag!r}")

        def prov(field, default_label, default_source):
            label, source = provenance.get(field, (default_label, default_source))
            return label, source

        meshes = {}
        for m in root.findall("./asset/mesh"):
            meshes[m.get("name")] = _mesh_bounds(m, path.parent)

        worldbody = root.find("./worldbody")
        bodies = worldbody.findall("./body") if worldbody is not None else []
        floor_geoms = []
        if worldbody is not None:
            floor_geoms = [g.get("name") for g in worldbody.findall("./geom")]
        option = root.find("./option")

        objects = []
        for body in bodies:
            body_pos = (_floats(body.get("pos")) + [0, 0, 0])[:3]
            inertial = body.find("./inertial")
            visual_bounds, collider_bounds = [], []
            frictions = []
            part_ids = []
            for geom in body.findall("./geom"):
                part_ids.append(geom.get("name"))
                b = meshes.get(geom.get("mesh")) if geom.get("type") == "mesh" else None
                if b is None and geom.get("size"):
                    size = _floats(geom.get("size"))
                    pos = (_floats(geom.get("pos")) + [0, 0, 0])[:3]
                    half = (size + [0, 0, 0])[:3]
                    b = ([pos[i] - half[i] for i in range(3)],
                         [pos[i] + half[i] for i in range(3)])
                if b is not None:
                    gpos = (_floats(geom.get("pos")) + [0, 0, 0])[:3]
                    b = ([b[0][i] + gpos[i] for i in range(3)],
                         [b[1][i] + gpos[i] for i in range(3)])
                colliding = not (geom.get("contype") == "0"
                                 and geom.get("conaffinity") == "0")
                (collider_bounds if colliding else visual_bounds).append(b)
                if colliding and geom.get("friction"):
                    frictions.append(_floats(geom.get("friction")))

            visual = _union(visual_bounds)
            collider = _union(collider_bounds)
            ref = visual or collider
            if ref is None:
                raise ValueError(f"body {body.get('name')}: no geom bounds")
            dims = [ref[1][i] - ref[0][i] for i in range(3)]
            centre = [body_pos[i] + (ref[0][i] + ref[1][i]) / 2 for i in range(3)]
            col_dims = ([collider[1][i] - collider[0][i] for i in range(3)]
                        if collider else None)

            mass = float(inertial.get("mass")) if inertial is not None \
                and inertial.get("mass") else None
            com = None
            inertia = None
            if inertial is not None and inertial.get("pos"):
                ipos = (_floats(inertial.get("pos")) + [0, 0, 0])[:3]
                com = [body_pos[i] + ipos[i] for i in range(3)]
            if inertial is not None and inertial.get("diaginertia"):
                inertia = _floats(inertial.get("diaginertia"))[:3]

            dyn_friction = frictions[0][0] if frictions and frictions[0] else None
            m_label, m_src = prov("mass_kg", "unknown",
                                  "MJCF inertial mass; provenance not stated in file")
            c_label, c_src = prov("center_of_mass_m", "computed",
                                  "MJCF inertial pos (authored in asset)")
            i_label, i_src = prov("inertia_kg_m2", "computed",
                                  "MJCF diaginertia (authored in asset)")
            f_label, f_src = prov("friction_dynamic", "unknown",
                                  "MJCF geom friction[0] sliding; provenance not stated")
            oid = root.get("model") or body.get("name") or "object"
            objects.append({
                "object_id": oid,
                "part_ids": part_ids,
                "shape": "mesh_compound",
                "dimensions_m": dims,
                "pose": {"position_m": centre,
                         "quaternion_wxyz": [1.0, 0.0, 0.0, 0.0]},
                "scale": _pv(1.0, "authored",
                             "MJCF metres by convention; no explicit scale field"),
                "mass_kg": _pv(mass, m_label, m_src),
                "center_of_mass_m": _pv(com, c_label, c_src),
                "inertia_kg_m2": _pv(inertia, i_label, i_src),
                "friction_static": _pv(None, "unknown",
                                       "not present in MJCF export"),
                "friction_dynamic": _pv(dyn_friction, f_label, f_src),
                "restitution": _pv(None, "unknown",
                                   "not present in MJCF export"),
                "material": _pv(None, "unknown", "not stated in MJCF export"),
                "collision": {"type": "compound" if len(collider_bounds) > 1
                              else "convex_hull",
                              "dimensions_m": col_dims,
                              "collider_count": len(collider_bounds),
                              "visual_count": len(visual_bounds)},
                "articulation": {"type": "rigid"},
                "support_id": None,
                "raw": {
                    "body_name": body.get("name"),
                    "body_pos_m": body_pos,
                    "freejoint": body.find("./freejoint") is not None,
                    "visual_bounds_local_m": visual,
                    "collider_bounds_local_m": collider,
                    "geom_friction_triples": frictions,
                    "inertial_quat_wxyz": _floats(inertial.get("quat"))
                    if inertial is not None else None,
                },
            })

        return {
            "scene_id": f"mjcf:{root.get('model')}",
            "source_system": source_system,
            "system_version": system_version,
            "input_hash": input_hash,
            "output_hash": file_hash(path),
            "units": "m",
            "gravity_m_s2": 9.81,
            "floor_z_m": 0.0,
            "expected_object_ids": [o["object_id"] for o in objects],
            "objects": objects,
            "ground_truth": None,
            "raw_observations": {
                "floor_geoms_in_worldbody": floor_geoms,
                "option_element_present": option is not None,
                "option_attrib": dict(option.attrib) if option is not None else None,
                "compiler_attrib": dict(root.find("./compiler").attrib)
                if root.find("./compiler") is not None else None,
                "note": "floor_z_m=0 and gravity=9.81 are evaluator "
                        "assumptions; the raw MJCF states neither if "
                        "floor_geoms/option are absent",
            },
        }
