# Textured pyrender fallback: frozen s13 visual meshes at frozen s14 settled poses.
# NOT Isaac RTX (RTX GPU DEVICE_LOST x2, see logs). No physics/move/repair.
import os, json, math, glob
os.environ.setdefault("PYOPENGL_PLATFORM","egl")
import numpy as np, trimesh, pyrender
from PIL import Image, ImageDraw
BASE="/workspace/SimFoundry/Data/desk_yardstick_retry"
OUT="/workspace/rtx_render_frames"; os.makedirs(OUT,exist_ok=True)
poses=json.load(open(f"{BASE}/s14_og/settled_poses.json"))
scene=json.load(open(f"{BASE}/s14_og/reconstructed_og_scene.json"))
info=scene["objects_info"]["init_info"]
def quat_mat(pos,ori):
    x,y,z,w=ori; n=math.sqrt(x*x+y*y+z*z+w*w); x,y,z,w=[v/n for v in (x,y,z,w)]
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    T=np.eye(4); T[:3,:3]=R; T[:3,3]=pos; return T
sc=pyrender.Scene(bg_color=[0.92,0.93,0.95,1.0], ambient_light=[0.55,0.55,0.55])
labels=[]
for name,meta in info.items():
    if name=="robot0": continue
    cat=meta["args"]["category"]; model=meta["args"]["model"]
    obj=glob.glob(f"{BASE}/s13_usd/objects/{cat}/{model}/urdf/shape/visual/*.obj")[0]
    mesh=trimesh.load(obj, force="mesh")
    print(name,cat,"verts",len(mesh.vertices),"visual",type(mesh.visual).__name__,flush=True)
    sc.add(pyrender.Mesh.from_trimesh(mesh,smooth=False), pose=quat_mat(*poses[name]))
    labels.append((cat,poses[name][0]))
floor=trimesh.creation.box(extents=[4,4,0.02]); floor.apply_translation([0,0,-0.01])
floor.visual.face_colors=[170,172,176,255]
sc.add(pyrender.Mesh.from_trimesh(floor,smooth=False))
sun=pyrender.DirectionalLight(color=[1,1,1],intensity=3.0)
sc.add(sun,pose=quat_mat([0,0,3],[0.3,0,0,0.954]))
cam=pyrender.PerspectiveCamera(yfov=np.pi/3.2, aspectRatio=16/9)
C=np.array([-0.05,0.05,0.03])
def cam_pose(pos):
    f=C-np.array(pos); f=f/np.linalg.norm(f); up=np.array([0,0,1.0])
    if abs(f@up)>0.99: up=np.array([0,1.0,0])
    r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    T=np.eye(4); T[:3,0]=r; T[:3,1]=u; T[:3,2]=-f; T[:3,3]=pos; return T
r=pyrender.OffscreenRenderer(1280,720)
def shot(name,pos,label=False):
    node=sc.add(cam,pose=cam_pose(pos))
    color,depth=r.render(sc)
    sc.remove_node(node)
    im=Image.fromarray(color)
    if label:
        d=ImageDraw.Draw(im); d.rectangle([0,0,760,34],fill=(0,0,0))
        d.text((10,10),"SimFoundry frozen Stage14 scene - textured meshes, settled poses (pyrender, RTX crashed)",fill=(255,255,255))
    im.save(f"{OUT}/{name}.png"); print(name,im.size,flush=True)
for i in range(48):
    a=2*math.pi*i/48
    shot(f"orbit_{i:03d}",[C[0]+1.55*math.cos(a),C[1]+1.55*math.sin(a),0.95],label=(i==0))
shot("still_front",[C[0],C[1]-1.7,0.8],True)
shot("still_side",[C[0]+1.7,C[1],0.8],True)
shot("still_top",[C[0],C[1]-0.15,2.2],True)
shot("still_auto_cam",[-0.017,-0.941,1.5506],True)
print("TEXTURED_RENDER_DONE",sorted(os.listdir(OUT)),flush=True)
