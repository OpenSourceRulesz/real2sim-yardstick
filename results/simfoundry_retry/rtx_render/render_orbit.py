# Isaac RTX render of assembled frozen scene. Headless, replicator rgb annotator.
import os, math, sys
OUT="/workspace/rtx_render_frames"; os.makedirs(OUT,exist_ok=True)
try:
    from isaacsim import SimulationApp
except ImportError:
    from omni.isaac.kit import SimulationApp
app=SimulationApp({"headless":True,"width":1280,"height":720})
import omni.usd, omni.replicator.core as rep
from pxr import UsdGeom, Gf
ctx=omni.usd.get_context()
scene="/workspace/SimFoundry/Data/desk_yardstick_retry/rtx_render_scene.usda"
ok=ctx.open_stage(scene); print("open_stage",ok,flush=True)
for _ in range(30): app.update()
stage=ctx.get_stage()
cam=UsdGeom.Camera.Define(stage,"/World/RenderCam")
cam.CreateFocalLengthAttr(24.0); cam.CreateHorizontalApertureAttr(36.0)
cam.CreateClippingRangeAttr(Gf.Vec2f(0.01,100.0))
rp=rep.create.render_product("/World/RenderCam",(1280,720))
rgb=rep.AnnotatorRegistry.get_annotator("rgb"); rgb.attach(rp)
from PIL import Image
import numpy as np
def look(pos,target):
    f=np.array(target)-np.array(pos); f=f/np.linalg.norm(f)
    up=np.array([0,0,1.0])
    if abs(np.dot(f,up))>0.99: up=np.array([0,1.0,0])
    r=np.cross(f,up); r=r/np.linalg.norm(r)
    u=np.cross(r,f)
    m=Gf.Matrix4d(r[0],r[1],r[2],0, u[0],u[1],u[2],0, -f[0],-f[1],-f[2],0, pos[0],pos[1],pos[2],1)
    xf=UsdGeom.Xformable(cam); xf.ClearXformOpOrder()
    xf.AddTransformOp().Set(m)
def shot(name,pos,target):
    look(pos,target)
    for _ in range(8): app.update()
    rep.orchestrator.step(rt_subframes=16)
    data=rgb.get_data()
    print(name, None if data is None else data.shape, flush=True)
    if data is not None and data.size:
        Image.fromarray(data[:,:,:3].astype("uint8")).save(f"{OUT}/{name}.png")
C=(-0.05,0.05,0.03)
for i in range(48):
    a=2*math.pi*i/48
    shot(f"orbit_{i:03d}",(C[0]+1.55*math.cos(a),C[1]+1.55*math.sin(a),0.95),C)
shot("still_front",(C[0],C[1]-1.7,0.8),C)
shot("still_side",(C[0]+1.7,C[1],0.8),C)
shot("still_top",(C[0],C[1]-0.15,2.2),C)
shot("still_auto_cam",(-0.017,-0.941,1.5506),C)
print("RENDER_DONE",os.listdir(OUT),flush=True)
app.close()
