import json, xml.etree.ElementTree as ET
from pathlib import Path
from pxr import Usd, UsdGeom, UsdPhysics
base = Path("/workspace/SimFoundry/Data/desk_yardstick_retry")
info = json.load(open(base/"s11_sim/scene_objects_info.json"))
out = {}
for idx, o in info.items():
    cat, model = o["category"], o["model"]
    urdf_p = base/f"s11_sim/objects/{cat}/{model}/urdf/{model}.urdf"
    usd_p = base/f"s13_usd/objects/{cat}/{model}/usd/{model}.usd"
    root = ET.parse(urdf_p).getroot()
    masses = [float(e.get("value")) for e in root.iter("mass")]
    inertias = [e.attrib for e in root.iter("inertia")]
    links = [e.get("name") for e in root.iter("link")]
    stage = Usd.Stage.Open(str(usd_p))
    mpu = UsdGeom.GetStageMetersPerUnit(stage)
    up = str(UsdGeom.GetStageUpAxis(stage))
    cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_, UsdGeom.Tokens.render, UsdGeom.Tokens.proxy])
    bb = cache.ComputeWorldBound(stage.GetPseudoRoot()).ComputeAlignedBox()
    mn, mx = bb.GetMin(), bb.GetMax()
    dims = [round((mx[i]-mn[i])*mpu*1000,1) for i in range(3)]
    prims = [(str(p.GetPath()), p.GetTypeName()) for p in stage.Traverse()]
    phys = []
    for p in stage.Traverse():
        if p.HasAPI(UsdPhysics.MassAPI):
            m = UsdPhysics.MassAPI(p)
            phys.append({"prim":str(p.GetPath()),"mass":m.GetMassAttr().Get(),
                         "density":m.GetDensityAttr().Get(),
                         "com":str(m.GetCenterOfMassAttr().Get()),
                         "inertia":str(m.GetDiagonalInertiaAttr().Get())})
        if p.HasAPI(UsdPhysics.RigidBodyAPI):
            phys.append({"prim":str(p.GetPath()),"rigid_body":True})
    xforms = []
    for p in stage.Traverse():
        if p.IsA(UsdGeom.Xformable):
            t = UsdGeom.Xformable(p).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
            xforms.append({"prim":str(p.GetPath()),"translate":[round(v,4) for v in t.ExtractTranslation()]})
    out[cat] = {"model":model,"urdf_links":links,"urdf_mass_kg":masses,"urdf_inertia":inertias,
                "usd_exists":usd_p.exists(),"meters_per_unit":mpu,"up_axis":up,
                "usd_bbox_dims_mm_xyz":dims,"usd_bbox_min":[round(v,4) for v in mn],
                "usd_prim_count":len(prims),"usd_prim_types":sorted(set(t for _,t in prims)),
                "usd_physics":phys,"usd_xform_translates":xforms[:8]}
print(json.dumps(out,indent=2))
