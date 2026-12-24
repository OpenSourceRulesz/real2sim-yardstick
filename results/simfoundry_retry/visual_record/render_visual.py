import json, os
import numpy as np, trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from mpl_toolkits.mplot3d import proj3d
from scipy.spatial import ConvexHull

BASE=os.path.dirname(os.path.abspath(__file__)); WORK=os.path.join(BASE,'work')
objs=[('iter_0','keyboard','black_midi_keyboard','gzczwj','#333333'),
('iter_4','bottle','clear_water_bottle','sfveqb','#4da6ff'),
('iter_1','cap (hat)','beige_baseball_cap','ajejns','#d9a441'),
('iter_2','box','clear_plastic_box','kjusrl','#7fd4c1'),
('iter_3','robot arm (clutter)','white_robotic_arm','glhrek','#bbbbbb')]
poses=json.load(open(f'{WORK}/s14_og/settled_poses.json'))
meshes={}
for it,name,cat,model,col in objs:
    p=f'{WORK}/s13_usd/objects/{cat}/{model}/urdf/shape/visual/{cat}_{model}_link_textured_mesh.obj'
    m=trimesh.load(p,force='mesh')
    pos,quat=poses[it]
    T=trimesh.transformations.quaternion_matrix([quat[3],quat[0],quat[1],quat[2]])
    T[:3,3]=pos; m.apply_transform(T); meshes[name]=(m,col,pos)
    print(name,'verts',len(m.vertices),'bounds',np.round(m.bounds,3).tolist(),'pos',np.round(pos,3))

# GT: x across width, y along length (centres m), dims [x,y,z]
gt={'keyboard':((0.41,0.4572),(0.1746,0.3175)),'bottle':((0.11,0.2254),(0.0699,0.0699)),
'cap (hat)':((0.11,0.6096),(0.1778,0.2540)),'box':((0.16,0.8541),(0.1016,0.1715))}
order=['bottle','keyboard','cap (hat)','box']
gt_c={k:gt[k][0][1]*1000 for k in order}
# recon long axis = scene x; centres from settled pos
rec_c={k:meshes[k][2][0]*1000 for k in order}
print('gt centres mm',gt_c); print('rec x mm',rec_c)

fig,axes=plt.subplots(2,1,figsize=(13,9))
# Panel A measured: horizontal=long axis y, vertical=width x
ax=axes[0]; ax.add_patch(Rectangle((0,0),1003.3,495.3,fill=False,lw=2,color='#8b5a2b'))
for k in order:
    (x,y),(dx,dy)=gt[k]; col=meshes[k][1]
    ax.add_patch(Rectangle(((y-dy/2)*1000,(x-dx/2)*1000),dy*1000,dx*1000,facecolor=col,alpha=.65,edgecolor='k'))
    ax.plot(y*1000,x*1000,'k+'); ax.annotate(f'{k}\n{y*1000:.0f} mm',(y*1000,x*1000),ha='center',va='bottom',fontsize=9)
for a,b in zip(order,order[1:]):
    ax.annotate('',xy=(gt_c[b],470),xytext=(gt_c[a],470),arrowprops=dict(arrowstyle='<->'))
    ax.text((gt_c[a]+gt_c[b])/2,478,f'{gt_c[b]-gt_c[a]:.1f}',ha='center',fontsize=9)
ax.set_xlim(-40,1050); ax.set_ylim(-30,540); ax.set_aspect('equal')
ax.set_title('A. Measured desk layout (GT manifest: dims + tape long-axis centres; sideways x PROVISIONAL photo estimate)',fontsize=11)
ax.set_xlabel('long axis from tape-zero end (mm)'); ax.set_ylabel('across desk (mm, provisional)')
# Panel B recon: horizontal=scene x shifted so bottle at its GT centre for visual comparison only (labelled)
ax=axes[1]; shift=gt_c['bottle']-rec_c['bottle']
for name,(m,col,pos) in meshes.items():
    v=m.vertices[:,:2]*1000; v=v+[shift,250]  # centre sideways for display; scene y shown relative
    # use actual scene y offset from mean
    try:
        h=ConvexHull(v[::max(1,len(v)//3000)]); pts=v[::max(1,len(v)//3000)][h.vertices]
        ax.fill(pts[:,0],pts[:,1],color=col,alpha=.6,edgecolor='k')
    except Exception: ax.scatter(v[::50,0],v[::50,1],s=1,color=col)
    cx=pos[0]*1000+shift; cy=pos[1]*1000+250
    ax.plot(cx,cy,'k+'); ax.annotate(name,(cx,cy),ha='center',va='bottom',fontsize=9)
for a,b in zip(order,order[1:]):
    xa,xb=rec_c[a]+shift,rec_c[b]+shift
    ax.annotate('',xy=(xb,470),xytext=(xa,470),arrowprops=dict(arrowstyle='<->'))
    ax.text((xa+xb)/2,478,f'{rec_c[b]-rec_c[a]:.1f}',ha='center',fontsize=9)
ax.set_xlim(-40,1050); ax.set_ylim(-30,540); ax.set_aspect('equal')
ax.set_title('B. Stage 14 reconstructed layout (frozen settled poses + mesh footprints; bottle aligned to GT centre for display only, spacings are scene values)',fontsize=11)
ax.set_xlabel('long axis (mm, display-aligned at bottle)'); ax.set_ylabel('sideways (mm, scene y + offset)')
fig.suptitle('Frozen Stage 14 visual record — visualization only, does not prove physical accuracy\nSpan bottle→box: measured 628.7 mm vs reconstructed 754.2 mm (+20%)',fontsize=13)
fig.tight_layout(rect=[0,0,1,.94]); fig.savefig(f'{BASE}/topdown_measured_vs_stage14.png',dpi=150); plt.close(fig)

# Orbit video: decimated faces, one collection
frames=[]
for az in range(0,360,10):
    fig=plt.figure(figsize=(10,6)); ax=fig.add_subplot(111,projection='3d')
    allf=[]; allc=[]
    for name,(m,col,pos) in meshes.items():
        step=max(1,len(m.faces)//12000); f=m.faces[::step]
        allf.append(m.vertices[f]); allc += [col]*len(f)
    pc=Poly3DCollection(np.concatenate(allf),facecolors=allc,alpha=.85,linewidths=0)
    ax.add_collection3d(pc)
    ax.set_xlim(-.7,.55); ax.set_ylim(-.35,.45); ax.set_zlim(0,.35)
    ax.set_box_aspect((1.25,.8,.35)); ax.view_init(elev=28,azim=az)
    ax.set_xlabel('scene x (long axis, m)'); ax.set_ylabel('scene y (m)'); ax.set_zlabel('z (m)')
    fig.canvas.draw()
    for name,(m,col,pos) in meshes.items():
        x2,y2,_=proj3d.proj_transform(pos[0],pos[1],m.bounds[1][2]+.02,ax.get_proj())
        ax.text2D(x2,y2,name,transform=ax.transData,ha='center',fontsize=9,
                  bbox=dict(facecolor='white',alpha=.7,pad=1,edgecolor='none'))
    ax.set_title('Stage 14 frozen settled scene (mesh render, labels) — visualization only')
    p=f'{BASE}/orbit_{az:03d}.png'; fig.savefig(p,dpi=110); plt.close(fig); frames.append(p)
print('frames',len(frames))
