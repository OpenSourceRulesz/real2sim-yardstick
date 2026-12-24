# Assemble render-only USD referencing frozen s13 object USDs at frozen s14 settled poses.
# No physics, no object movement/repair. Poses copied verbatim from settled_poses.json.
import json, os
from pxr import Usd, UsdGeom, UsdLux, Gf, Sdf
BASE="/workspace/SimFoundry/Data/desk_yardstick_retry"
poses=json.load(open(f"{BASE}/s14_og/settled_poses.json"))
scene=json.load(open(f"{BASE}/s14_og/reconstructed_og_scene.json"))
info=scene["objects_info"]["init_info"]
out=f"{BASE}/rtx_render_scene.usda"
if os.path.exists(out): os.remove(out)
stage=Usd.Stage.CreateNew(out)
UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
UsdGeom.SetStageMetersPerUnit(stage, 1.0)
world=UsdGeom.Xform.Define(stage,"/World")
stage.SetDefaultPrim(world.GetPrim())
for name,meta in info.items():
    if name=="robot0": continue  # Franka added by s14 default, not reconstructed desk object; note in report
    cat=meta["args"]["category"]; model=meta["args"]["model"]
    prim=stage.DefinePrim(f"/World/{name}_{cat}","Xform")
    ref=f"s13_usd/objects/{cat}/{model}/usd/{model}.usd"
    assert os.path.exists(os.path.join(BASE,ref)), ref
    prim.GetReferences().AddReference(ref)
    pos,ori=poses[name]  # ori xyzw
    xf=UsdGeom.Xformable(prim)
    xf.AddTranslateOp().Set(Gf.Vec3d(*pos))
    xf.AddOrientOp().Set(Gf.Quatf(float(ori[3]),float(ori[0]),float(ori[1]),float(ori[2])))
    print(name,cat,model,pos,ori)
# floor plane z=0 (s14 use_floor_plane)
floor=UsdGeom.Mesh.Define(stage,"/World/Floor")
floor.CreatePointsAttr([(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)])
floor.CreateFaceVertexCountsAttr([4]); floor.CreateFaceVertexIndicesAttr([0,1,2,3])
floor.CreateNormalsAttr([(0,0,1)]*4); floor.SetNormalsInterpolation("vertex")
mat=UsdShade_Material=None
from pxr import UsdShade
m=UsdShade.Material.Define(stage,"/World/FloorMat")
sh=UsdShade.Shader.Define(stage,"/World/FloorMat/Shader")
sh.CreateIdAttr("UsdPreviewSurface")
sh.CreateInput("diffuseColor",Sdf.ValueTypeNames.Color3f).Set((0.55,0.55,0.57))
sh.CreateInput("roughness",Sdf.ValueTypeNames.Float).Set(0.9)
m.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(),"surface")
UsdShade.MaterialBindingAPI(floor).Bind(m)
dome=UsdLux.DomeLight.Define(stage,"/World/DomeLight"); dome.CreateIntensityAttr(800)
sun=UsdLux.DistantLight.Define(stage,"/World/Sun"); sun.CreateIntensityAttr(2500)
UsdGeom.Xformable(sun).AddRotateXYZOp().Set(Gf.Vec3f(-50,0,35))
stage.GetRootLayer().Save()
print("WROTE",out)
