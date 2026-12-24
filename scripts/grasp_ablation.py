"""Grasp cause-isolation ablation (2026-12-24).

Crosses object geometry source (measured GT vs reconstructed) with pose
source (measured GT centres vs frozen Stage 14 settled centres), holding
robot, controller, physics, desk surface, plan, and starting poses fixed
exactly as in scripts/grasp_test.py. Geometry = primitive dims + mass
(GT: manifest; reconstructed: mesh-bound dims + Stage 11 masses).
Poses = object centres in desk frame (reconstructed: frozen Stage 14
settled poses, bottle anchored to GT bottle, scene-y mirrored).

Success rule (identical to grasp_test.py): final box centre within
25 mm (XY) of place target (180, 400 mm) AND final box centre height
z > 20 mm (resting on desk, not fallen through / off).

Supplementary diagnostic (not part of the 2x2): reconstructed geometry +
poses with the cap removed, to test whether the cap collision causes
the failure or merely accompanies the missed grasp.
"""
import mujoco, numpy as np, json, os
OUT = os.path.expanduser('~/workspace/real2sim-yardstick/results/grasp_ablation')
os.makedirs(OUT, exist_ok=True)

# desk frame: X long axis, Y across, Z up, desk top z=0 (same documented surface all conditions)
GT = {'bottle': ((.2254, .11), (.0699, .0699, .2032), .5625, 'cyl'),
      'keyboard': ((.4572, .41), (.3175, .1746, .0483), .8845, 'box'),
      'cap': ((.6096, .11), (.254, .1778, .0572), .0567, 'box'),
      'box': ((.8541, .16), (.1715, .1016, .0826), .1673, 'box')}
REC = {'bottle': ((.2254, .11), (.076, .076, .2216), .54, 'cyl'),
       'keyboard': ((.4985, .4776), (.3634, .1929, .0729), .75, 'box'),
       'cap': ((.7071, .1445), (.3251, .2016, .1719), .10, 'box'),
       'box': ((.9796, .1314), (.2016, .1324, .0849), .22, 'box')}
COL = {'bottle': '0.3 0.6 1 1', 'keyboard': '0.15 0.15 0.15 1',
       'cap': '0.85 0.65 0.25 1', 'box': '0.4 0.9 0.75 1'}
STARTS = [(0.2, 0.25), (0.5, 0.1), (0.5, 0.4), (0.8, 0.25),
          (0.35, 0.15), (0.65, 0.35), (0.25, 0.4), (0.75, 0.1)]


def world(geom_src, pose_src, drop=()):
    w = {}
    for n in GT:
        if n in drop:
            continue
        w[n] = (pose_src[n][0], geom_src[n][1], geom_src[n][2], geom_src[n][3])
    return w


CONDITIONS = [
    ('gt_geom_gt_pose', 'GT geometry + GT poses', world(GT, GT)),
    ('rec_geom_rec_pose', 'Reconstructed geometry + reconstructed poses', world(REC, REC)),
    ('gt_geom_rec_pose', 'GT geometry + reconstructed poses', world(GT, REC)),
    ('rec_geom_gt_pose', 'Reconstructed geometry + GT poses', world(REC, GT)),
    ('rec_geom_rec_pose_no_cap', 'DIAGNOSTIC: reconstructed geometry + poses, cap removed',
     world(REC, REC, drop=('cap',))),
]


def xml(w, start):
    o = ''
    for n, ((x, y), (dx, dy, dz), m, t) in w.items():
        g = (f'<geom name="{n}_geom" type="cylinder" size="{dx/2} {dz/2}" rgba="{COL[n]}" friction="0.8 0.005 0.0001"/>'
             if t == 'cyl' else
             f'<geom name="{n}_geom" type="box" size="{dx/2} {dy/2} {dz/2}" rgba="{COL[n]}" friction="0.8 0.005 0.0001"/>')
        o += (f'<body name="{n}" pos="{x} {y} {dz/2}"><freejoint/>{g}'
              f'<inertial pos="0 0 0" mass="{m}" diaginertia="{m*(dy**2+dz**2)/12} {m*(dx**2+dz**2)/12} {m*(dx**2+dy**2)/12}"/></body>')
    sx, sy = start
    return f'''<mujoco><option timestep="0.002" gravity="0 0 -9.81"/><visual><global offwidth="960" offheight="720"/></visual>
<asset><material name="desk" rgba="0.55 0.38 0.22 1"/></asset><worldbody>
<geom name="desk" type="box" pos="0.5 0.25 -0.025" size="0.65 0.30 0.025" material="desk" friction="0.8 0.005 0.0001"/>
<light pos="0.5 0.25 1.2"/><camera name="cam" pos="0.5 -0.85 0.75" xyaxes="1 0 0 0 0.62 0.78"/>
{o}
<body name="gantry_x" pos="{sx} {sy} 0.45"><inertial pos="0 0 0" mass="3" diaginertia="0.01 0.01 0.01"/><joint name="jx" type="slide" axis="1 0 0" range="-0.7 0.7"/><geom type="box" size="0.03 0.03 0.02" rgba="0.9 0.3 0.3 1" contype="0" conaffinity="0"/>
<body name="gantry_y"><inertial pos="0 0 0" mass="2" diaginertia="0.01 0.01 0.01"/><joint name="jy" type="slide" axis="0 1 0" range="-0.5 0.5"/>
<body name="gantry_z"><inertial pos="0 0 0" mass="2" diaginertia="0.01 0.01 0.01"/><joint name="jz" type="slide" axis="0 0 1" range="-0.45 0.1"/>
<geom name="palm" type="box" size="0.05 0.10 0.015" rgba="0.9 0.3 0.3 1" friction="0.9 0.005 0.0001"/>
<body name="finger_l" pos="0 0.085 -0.06"><inertial pos="0 0 0" mass="0.2" diaginertia="0.001 0.001 0.001"/><joint name="jfl" type="slide" axis="0 1 0" range="-0.045 0.02"/><geom name="fl" type="box" size="0.04 0.008 0.06" rgba="0.2 0.2 0.2 1" friction="1.2 0.01 0.0001"/></body>
<body name="finger_r" pos="0 -0.085 -0.06"><inertial pos="0 0 0" mass="0.2" diaginertia="0.001 0.001 0.001"/><joint name="jfr" type="slide" axis="0 1 0" range="-0.02 0.045"/><geom name="fr" type="box" size="0.04 0.008 0.06" rgba="0.2 0.2 0.2 1" friction="1.2 0.01 0.0001"/></body>
</body></body></body></worldbody>
<actuator><position name="ax" joint="jx" kp="800" kv="80" forcerange="-200 200"/><position name="ay" joint="jy" kp="800" kv="80" forcerange="-200 200"/>
<position name="az" joint="jz" kp="1200" kv="120" forcerange="-300 300"/><position name="afl" joint="jfl" kp="600" kv="20" forcerange="-80 80"/>
<position name="afr" joint="jfr" kp="600" kv="20" forcerange="-80 80"/></actuator></mujoco>'''


def run(w, start, record=False):
    m = mujoco.MjModel.from_xml_string(xml(w, start)); d = mujoco.MjData(m)
    gx, gy = GT['box'][0]; tx, ty = 0.18, 0.40
    sx, sy = start
    phases = [((gx-sx, gy-sy, 0.05, 0.02, -0.02), 2.0), ((gx-sx, gy-sy, -0.31, 0.02, -0.02), 2.0),
              ((gx-sx, gy-sy, -0.31, -0.038, 0.038), 1.2), ((gx-sx, gy-sy, 0.05, -0.038, 0.038), 2.0),
              ((tx-sx, ty-sy, 0.05, -0.038, 0.038), 2.5), ((tx-sx, ty-sy, -0.31, -0.038, 0.038), 2.0),
              ((tx-sx, ty-sy, -0.31, 0.02, -0.02), 1.0), ((tx-sx, ty-sy, 0.05, 0.02, -0.02), 1.5)]
    bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'box')
    contacts = set(); frames = []
    bodies = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)
              for n in list(w) + ['gantry_z', 'finger_l', 'finger_r']}
    for ctrl, dur in phases:
        d.ctrl[:] = ctrl
        for i in range(int(dur / 0.002)):
            mujoco.mj_step(m, d)
            for c in range(d.ncon):
                g1 = m.geom(d.contact[c].geom1).name; g2 = m.geom(d.contact[c].geom2).name
                if g1 in ('fl', 'fr', 'palm') or g2 in ('fl', 'fr', 'palm'):
                    contacts.add(tuple(sorted((g1, g2))))
            if record and i % 100 == 0:
                frames.append({n: d.xpos[b].copy().tolist() for n, b in bodies.items()})
    pos = d.xpos[bid].copy()
    err = float(np.hypot(pos[0]-tx, pos[1]-ty) * 1000)
    return dict(start=list(start), final_box_mm=[round(float(v*1000), 1) for v in pos],
                placement_err_mm=round(err, 1),
                success=bool(err < 25 and pos[2] > 0.02),
                gripper_contacts=sorted([list(c) for c in contacts]),
                cap_collision=any('cap_geom' in c for c in contacts)), frames


results = []; allframes = {}
for cname, label, w in CONDITIONS:
    for i, s in enumerate(STARTS):
        r, fr = run(w, s, record=(i == 0))
        r.update(condition=cname, label=label, trial=i)
        results.append(r)
        if i == 0:
            allframes[cname] = (w, label, fr)
        print(cname, i, 'success', r['success'], 'err_mm', r['placement_err_mm'],
              'final', r['final_box_mm'], 'cap_collision', r['cap_collision'],
              'contacts', r['gripper_contacts'])
json.dump(results, open(f'{OUT}/results.json', 'w'), indent=1)

# matplotlib render from recorded poses (trial 0 per condition)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import imageio.v2 as imageio


def box_faces(c, dx, dy, dz):
    x, y, z = c
    v = np.array([[x-dx/2, y-dy/2, z-dz/2], [x+dx/2, y-dy/2, z-dz/2], [x+dx/2, y+dy/2, z-dz/2], [x-dx/2, y+dy/2, z-dz/2],
                  [x-dx/2, y-dy/2, z+dz/2], [x+dx/2, y-dy/2, z+dz/2], [x+dx/2, y+dy/2, z+dz/2], [x-dx/2, y+dy/2, z+dz/2]])
    return v[[[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]]


FACE_COL = {'bottle': '#4da6ff', 'keyboard': '#333333', 'cap': '#d9a441', 'box': '#4de3c2'}


def draw(ax, w, fr, title):
    faces = [box_faces((0.5, 0.25, -0.025), 1.3, 0.6, 0.05)]; cols = ['#8b5a2b'] * 6
    for n, ((x, y), (dx, dy, dz), m, t) in w.items():
        faces.append(box_faces(fr[n], dx, dy, dz)); cols += [FACE_COL[n]] * 6
    faces.append(box_faces(fr['gantry_z'], 0.1, 0.2, 0.03)); cols += ['#e33'] * 6
    for fn in ('finger_l', 'finger_r'):
        faces.append(box_faces(fr[fn], 0.08, 0.016, 0.12)); cols += ['#222'] * 6
    ax.add_collection3d(Poly3DCollection(np.concatenate(faces), facecolors=cols, alpha=.9, linewidths=.2))
    ax.scatter([0.18], [0.40], [0.01], c='lime', s=120, marker='x')
    ax.set_xlim(-0.1, 1.15); ax.set_ylim(-0.05, 0.6); ax.set_zlim(0, 0.55)
    ax.set_box_aspect((1.25, .65, .55)); ax.view_init(elev=30, azim=-55)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel('long axis m'); ax.set_ylabel('across m')


for cname, (w, label, frames) in allframes.items():
    imgs = []
    for fr in frames:
        fig = plt.figure(figsize=(9, 6)); ax = fig.add_subplot(111, projection='3d')
        draw(ax, w, fr, f'{label} (green x=place target) sim-only')
        fig.canvas.draw(); imgs.append(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()); plt.close(fig)
    imageio.mimsave(f'{OUT}/ablation_{cname}.gif', imgs, fps=8)
    imageio.imwrite(f'{OUT}/ablation_{cname}_final.png', imgs[-1])
    imageio.imwrite(f'{OUT}/ablation_{cname}_mid.png', imgs[len(imgs)//2])
    print('video', cname, len(imgs))

# 2x2 contact sheet, mid-grasp frame, main four conditions
fig = plt.figure(figsize=(16, 11))
for k, (cname, label, w) in enumerate(CONDITIONS[:4]):
    ax = fig.add_subplot(2, 2, k + 1, projection='3d')
    frames = allframes[cname][2]
    draw(ax, w, frames[len(frames)//2], label)
fig.suptitle('Grasp ablation, mid-task frame (trial 0) — sim-only, deterministic open-loop plan', fontsize=13)
fig.tight_layout()
fig.savefig(f'{OUT}/ablation_contact_sheet_mid.png', dpi=110)
print('contact sheet done')
