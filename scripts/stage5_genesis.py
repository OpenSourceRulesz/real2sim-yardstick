#!/usr/bin/env python3
"""Stage 5 chair cell 1: Genesis rigid original (convexified), matched controls.
dt 1/60, gravity 9.81, drop 0.30 m, 5 s, friction 0.5, authored mass set.
Run: ~/workspace/venvs/ikea/bin/python scripts/stage5_genesis.py
Writes results/stage5_controls/stage5_genesis.json
Note: Genesis convexify+decimate (as gates_settle.py) — collider differs from
SuperDex tri-mesh by design; that difference is the cell's variable.
"""
import json, math, os, time
import numpy as np
import genesis as gs

Y = os.path.expanduser('~/workspace/yardstick/')
R = os.path.expanduser('~/workspace/real2sim-yardstick/results/stage5_controls/')
os.makedirs(R, exist_ok=True)
CHAIR_MASS = 36.90861129760742
meta = json.load(open(Y + 'gates_metadata.json'))
g = {x['name']: x for x in meta['mass']['groups']}['node_000446_chair']
mn, mx = np.array(g['bbox_min']), np.array(g['bbox_max'])
center = (mn + mx) / 2
h0 = float(mx[2] - mn[2])

gs.init(backend=gs.cpu, logging_level='warning')
scene = gs.Scene(sim_options=gs.options.SimOptions(dt=1 / 60, gravity=(0, 0, -9.81)),
                 rigid_options=gs.options.RigidOptions(max_collision_pairs=4000),
                 show_viewer=False)
scene.add_entity(gs.morphs.Plane(pos=(0, 0, float(mn[2]))))
ent = scene.add_entity(gs.morphs.Mesh(file=f"{Y}{g['obj']}",
                                      pos=(float(center[0]), float(center[1]), float(center[2] + 0.30)),
                                      euler=(0, 0, 0), convexify=True, decimate=True),
                       material=gs.materials.Rigid(rho=1000.0, friction=0.5))
scene.build()
rho_mass = float(ent.get_mass())
ent.set_mass(CHAIR_MASS)
_a0 = np.asarray(ent.get_AABB().cpu().numpy(), float).reshape(-1, 2, 3)[0]
initial_aabb_height = float(_a0[1][2] - _a0[0][2])
hist = []
t0 = time.time()
for i in range(60 * 5):
    scene.step()
    try:
        aabb = np.asarray(ent.get_AABB().cpu().numpy(), float).reshape(-1, 2, 3)[0]
        lo, hi = aabb[0], aabb[1]
        hist.append((hi[2] - lo[2], lo[2] - mn[2]))
    except Exception:
        hist.append((np.nan, np.nan))
H = np.array(hist)
p = ent.get_pos().cpu().numpy(); v = ent.get_vel().cpu().numpy()
q = ent.get_quat().cpu().numpy()
angle = math.degrees(2 * math.acos(min(1.0, abs(float(q[0])))))
# settle_height_change compares AABB to initial AABB (includes ~9.8 mm/side margin expansion)
r = dict(cell='genesis_rigid_original', engine='Genesis 1.5.0',
         collider='convex hull (convexify+decimate)', n_actors=1,
         mass_kg=CHAIR_MASS, genesis_rho1000_mass_kg=rho_mass,
         undeformed_height_m=h0, initial_aabb_height_m=initial_aabb_height,
         final_height_m=float(H[-1, 0]) if np.isfinite(H[-1, 0]) else None,
         settle_height_change_mm=float((H[-1, 0] - initial_aabb_height) * 1000) if np.isfinite(H[-1, 0]) else None,
         z_error_mm=float((p[2] - center[2]) * 1000),
         final_min_y_mm=float(H[-1, 1] * 1000) if np.isfinite(H[-1, 1]) else None,
         xy_drift_mm=float(np.linalg.norm(p[:2] - center[:2]) * 1000),
         final_v_mm_s=float(np.linalg.norm(v) * 1000), tip_angle_deg=angle,
         last1s_height_std_mm=float(np.nanstd(H[-60:, 0]) * 1000),
         finite=bool(np.all(np.isfinite(p))), wall_s=float(time.time() - t0))
print(json.dumps(r, indent=2))
json.dump(r, open(R + 'stage5_genesis.json', 'w'), indent=2)
