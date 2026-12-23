#!/usr/bin/env python3
"""Stage 5 same-engine control matrix (SuperDex cells) — chair + bag.

Chair cells (drop 0.30 m, 5 s, dt 1/60, gravity 9.81, friction 0.5 explicit):
 2 superdex_rigid_original      whole tri-mesh, one rigid actor, authored mass
 3 superdex_rigid_hybrid_collider one rigid actor, collider = frame+cushion surface merged
 4 frame_plus_rigid_cushion     two rigid actors (frame, cushion surface), contact-held
 5 frame_plus_deformable_cushion rigid frame + tet cushion, E sweep 5e3/5e4/5e5
 6 whole_deformable             whole-chair tets, density=mass/vol, E sweep 1e4/1e5/1e6
Plus 40 kg in-chair load for cells 4 and 5 (E sweep) — compression discriminator.
Bag cells (drop 0.15 m, 5 s): exact same composite geometry rigid vs deformable:
 bag_deformable  shell actor E sweep 1e5/1e6/1e7 + rigid contents (as canvas_bag.py)
 bag_rigid_same_geometry  same bag mesh as rigid tri-mesh actor (cloth mass) + same contents
Run: ~/workspace/superdex-test/venv/bin/python scripts/stage5_superdex.py
Writes results/stage5_controls/stage5_superdex.json
"""
import json, os, time
import numpy as np
import superdex.physics as sdp

DT = 1 / 60
GRAV = 9.81
FRICTION = 0.5
CHAIR_MASS = 36.90861129760742
FOAM_DENSITY = 40.0
Y = os.path.expanduser('~/workspace/yardstick/')
R = os.path.expanduser('~/workspace/real2sim-yardstick/results/stage5_controls/')
os.makedirs(R, exist_ok=True)
CONTACT = lambda: sdp.ContactParams(coulomb_friction_coefficient=FRICTION)


def box_shape(sx, sy, sz):
    h = np.array([sx, sy, sz]) / 2
    v = np.array([[-h[0], -h[1], -h[2]], [h[0], -h[1], -h[2]], [h[0], h[1], -h[2]], [-h[0], h[1], -h[2]],
                  [-h[0], -h[1], h[2]], [h[0], -h[1], h[2]], [h[0], h[1], h[2]], [-h[0], h[1], h[2]]], dtype=np.float32)
    f = np.array([0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4,
                  2, 3, 7, 2, 7, 6, 0, 4, 7, 0, 7, 3, 1, 2, 6, 1, 6, 5], dtype=np.int32)
    return sdp.create_tri_mesh_shape(coordinates=v.ravel(), connectivity=f)


def aabb(a):
    x = a.get_aabb_world()
    return np.array(x.min, float), np.array(x.max, float)


def new_scene(name):
    s = sdp.create_scene(name)
    s.set_gravity([0, -GRAV, 0])
    s.create_rigid_actor(name='ground', shape=sdp.create_plane_shape(normal=[0, 1, 0], distance=0),
                         is_static=True, contact=CONTACT())
    return s


def rigid_mesh(scene, name, verts, faces, mass, y):
    shape = sdp.create_tri_mesh_shape(coordinates=np.asarray(verts, np.float32).ravel(),
                                      connectivity=np.asarray(faces, np.int32).ravel())
    return scene.create_rigid_actor(name=name, shape=shape, mass=float(mass),
                                    world_from_local=sdp.TransformRT(translation=[0, y, 0]),
                                    contact=CONTACT())


def load_npz(path):
    return np.load(path)


def cushion_mass():
    cu = load_npz(Y + 'hybrid_cushion.npz')
    return FOAM_DENSITY * float(cu['tet_vol_sum'])


def soft_cushion(scene, E, y):
    cu = load_npz(Y + 'hybrid_cushion.npz')
    P, T = cu['points'].astype(np.float64), cu['tets'].astype(np.int32)
    mat = sdp.SoftMaterialParams(stiffness_damping_coefficient=0.002)
    mat.neo_hookean.youngs_modulus = E
    mat.density = FOAM_DENSITY
    actor = scene.create_soft_actor(name='cushion', shape=sdp.create_tet_mesh_shape(P.ravel(), T.ravel()),
                                    world_from_local=sdp.TransformRT(translation=[0, y, 0]), material=mat)
    return actor, P


def combined(actors):
    los, his = zip(*[aabb(a) for a in actors])
    return np.min(los, axis=0), np.max(his, axis=0)


def settle(scene, actors, seconds=5.0):
    lo0, hi0 = combined(actors)
    h0 = hi0[1] - lo0[1]
    c0 = np.array([(lo0[0] + hi0[0]) / 2, (lo0[2] + hi0[2]) / 2])
    hist = []
    t0 = time.time()
    for i in range(int(seconds / DT)):
        scene.step(DT)
        lo, hi = combined(actors)
        hist.append((hi[1] - lo[1], lo[1], (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2,
                     (hi[0] - lo[0]) * (hi[2] - lo[2])))
    H = np.array(hist)
    lo, hi = combined(actors)
    return dict(undeformed_height_m=float(h0), final_height_m=float(H[-1, 0]),
                settle_height_change_mm=float((H[-1, 0] - h0) * 1000),
                final_min_y_mm=float(H[-1, 1] * 1000),
                xy_drift_mm=float(1000 * np.hypot(H[-1, 2] - c0[0], H[-1, 3] - c0[1])),
                final_footprint_m2=float(H[-1, 4]),
                last1s_height_std_mm=float(H[-60:, 0].std() * 1000),
                finite=bool(np.all(np.isfinite(H))), wall_s=float(time.time() - t0))


def chair_cell(cell, E=None):
    s = new_scene(f'stage5 chair {cell} {E}')
    cm = cushion_mass()
    extra = {}
    if cell == 'superdex_rigid_original':
        d = load_npz(Y + 'rigid_chair.npz')
        actors = [rigid_mesh(s, 'chair', d['verts'], d['faces'], CHAIR_MASS, 0.30)]
        extra = dict(n_actors=1, collider='whole tri-mesh', mass_kg=CHAIR_MASS,
                     n_verts=int(len(d['verts'])), n_faces=int(len(d['faces'])))
    elif cell == 'superdex_rigid_hybrid_collider':
        d = load_npz(R + 'assets/hybrid_collider.npz')
        actors = [rigid_mesh(s, 'chair', d['verts'], d['faces'], CHAIR_MASS, 0.30)]
        extra = dict(n_actors=1, collider='frame+cushion surface merged, single rigid body',
                     mass_kg=CHAIR_MASS, n_verts=int(len(d['verts'])), n_faces=int(len(d['faces'])))
    elif cell == 'frame_plus_rigid_cushion':
        fr = load_npz(Y + 'hybrid_frame.npz')
        cu = load_npz(R + 'assets/cushion_surface.npz')
        frame = rigid_mesh(s, 'frame', fr['verts'], fr['faces'], CHAIR_MASS - cm, 0.30)
        cush = rigid_mesh(s, 'cushion', cu['verts'], cu['faces'], cm, 0.30)
        actors = [frame, cush]
        extra = dict(n_actors=2, collider='frame tri-mesh + cushion surface tri-mesh, contact-held',
                     frame_mass_kg=CHAIR_MASS - cm, cushion_mass_kg=cm)
    elif cell == 'frame_plus_deformable_cushion':
        fr = load_npz(Y + 'hybrid_frame.npz')
        frame = rigid_mesh(s, 'frame', fr['verts'], fr['faces'], CHAIR_MASS - cm, 0.30)
        cush, P = soft_cushion(s, E, 0.30)
        actors = [frame, cush]
        extra = dict(n_actors=2, collider='frame tri-mesh + cushion tets', E=E,
                     frame_mass_kg=CHAIR_MASS - cm, cushion_mass_kg=cm,
                     cushion_tets=int(len(load_npz(Y + 'hybrid_cushion.npz')['tets'])))
    elif cell == 'whole_deformable':
        d = load_npz(Y + 'tets/node_000446_chair.npz')
        P, T = d['points'].astype(np.float64), d['tets'].astype(np.int32)
        used, inv = np.unique(T, return_inverse=True)
        P, T = P[used], inv.reshape(T.shape).astype(np.int32)
        vol = float(d['tet_vol_sum'])
        mat = sdp.SoftMaterialParams(stiffness_damping_coefficient=0.002)
        mat.neo_hookean.youngs_modulus = E
        mat.density = CHAIR_MASS / vol
        actor = s.create_soft_actor(name='chair', shape=sdp.create_tet_mesh_shape(P.ravel(), T.ravel()),
                                    world_from_local=sdp.TransformRT(translation=[0, 0.30, 0]), material=mat)
        actors = [actor]
        extra = dict(n_actors=1, collider='whole-chair tets', E=E, density_kg_m3=CHAIR_MASS / vol,
                     tet_vol_m3=vol, n_points=int(len(P)), n_tets=int(len(T)), mass_kg=CHAIR_MASS)
    else:
        raise ValueError(cell)
    r = settle(s, actors)
    r.update(cell=cell, engine='SuperDex', **extra)
    sdp.destroy_scene(s)
    return r


def chair_load(cell, E=None, load_kg=40.0):
    """40 kg box on cushion, cells 4 (rigid cushion) vs 5 (deformable)."""
    s = new_scene(f'stage5 load {cell} {E}')
    cm = cushion_mass()
    fr = load_npz(Y + 'hybrid_frame.npz')
    frame = rigid_mesh(s, 'frame', fr['verts'], fr['faces'], CHAIR_MASS - cm, 0.01)
    cu_tet = load_npz(Y + 'hybrid_cushion.npz')
    P = cu_tet['points'].astype(float)
    if cell == 'frame_plus_rigid_cushion':
        cu = load_npz(R + 'assets/cushion_surface.npz')
        cush = rigid_mesh(s, 'cushion', cu['verts'], cu['faces'], cm, 0.01)
    else:
        cush, _ = soft_cushion(s, E, 0.01)
    cx, cz = float((P[:, 0].min() + P[:, 0].max()) / 2), float((P[:, 2].min() + P[:, 2].max()) / 2)
    top = float(P[:, 1].max()); cush_h0 = float(P[:, 1].max() - P[:, 1].min())
    load = s.create_rigid_actor(name='load', shape=box_shape(0.30, 0.10, 0.30), mass=load_kg,
                                world_from_local=sdp.TransformRT(translation=[cx, 0.01 + top + 0.02 + 0.05, cz]),
                                contact=CONTACT())
    hist = []
    for i in range(int(5.0 / DT)):
        s.step(DT)
        clo, chi = aabb(cush); llo, lhi = aabb(load); flo, fhi = aabb(frame)
        hist.append((llo[1], clo[1], chi[1], fhi[1] - flo[1],
                     (llo[0] + lhi[0]) / 2, (llo[2] + lhi[2]) / 2))
    H = np.array(hist)
    loaded = float(H[-1, 0] - H[-1, 1])
    r = dict(cell=cell + '_load40', engine='SuperDex', E=E, load_kg=load_kg,
             cushion_h0_m=cush_h0, loaded_thickness_m=loaded,
             compression_pct=float(100 * (1 - loaded / cush_h0)),
             load_bottom_final_m=float(H[-1, 0]),
             load_center_drift_mm=float(1000 * np.hypot(H[-1, 4] - cx, H[-1, 5] - cz)),
             frame_final_h_m=float(H[-1, 3]),
             last1s_load_bottom_std_mm=float(H[-60:, 0].std() * 1000),
             finite=bool(np.all(np.isfinite(H))))
    sdp.destroy_scene(s)
    return r


# ---- Bag: exact same composite geometry, rigid vs deformable ----
W, Hh, D = 0.38, 0.40, 0.15
CONTENTS = [("book", [0.18, 0.30, 0.04], 1.2, [-0.09, 0.16, -0.04]),
            ("box", [0.14, 0.14, 0.09], 0.9, [0.10, 0.08, 0.02]),
            ("bottle", [0.07, 0.22, 0.07], 0.7, [0.13, 0.12, -0.035]),
            ("pouch", [0.12, 0.08, 0.08], 0.2, [0.02, 0.05, 0.03])]


def bag_mesh():
    # identical construction to yardstick/canvas_bag.py
    V, F = [], []

    def panel(origin, u_vec, v_vec, nu, nv):
        base = len(V)
        for j in range(nv + 1):
            for i in range(nu + 1):
                V.append(origin + u_vec * (i / nu) + v_vec * (j / nv))
        for j in range(nv):
            for i in range(nu):
                a, b, c, d = base + j * (nu + 1) + i, base + j * (nu + 1) + i + 1, \
                    base + (j + 1) * (nu + 1) + i, base + (j + 1) * (nu + 1) + i + 1
                F.append([a, b, d]); F.append([a, d, c])

    x, y, z = W / 2, Hh, D / 2
    panel(np.array([-x, 0, -z]), np.array([W, 0, 0]), np.array([0, 0, D]), 15, 6)
    panel(np.array([-x, 0, z]), np.array([W, 0, 0]), np.array([0, Hh, 0]), 15, 16)
    panel(np.array([x, 0, -z]), np.array([-W, 0, 0]), np.array([0, Hh, 0]), 15, 16)
    panel(np.array([-x, 0, -z]), np.array([0, 0, D]), np.array([0, Hh, 0]), 6, 16)
    panel(np.array([x, 0, z]), np.array([0, 0, -D]), np.array([0, Hh, 0]), 6, 16)
    for zz in (z, -z):
        panel(np.array([-0.115, Hh, zz - 0.015 * np.sign(zz)]), np.array([0.03, 0, 0]), np.array([0, 0.14, 0]), 1, 6)
        panel(np.array([-0.10, Hh + 0.14, zz - 0.015 * np.sign(zz)]), np.array([0.20, 0, 0]), np.array([0, 0.03, 0]), 8, 1)
        panel(np.array([0.085, Hh, zz - 0.015 * np.sign(zz)]), np.array([0.03, 0, 0]), np.array([0, 0.14, 0]), 1, 6)
    V = np.array(V); F = np.array(F)
    key, remap, uniq = {}, np.zeros(len(V), int), []
    for i, v in enumerate(V):
        k = tuple(np.round(v, 5))
        if k not in key:
            key[k] = len(uniq); uniq.append(v)
        remap[i] = key[k]
    return np.array(uniq), remap[F]


BAG_V, BAG_F = bag_mesh()


def root(a):
    tr = a.get_root_transform()
    return np.array(tr.translation, float), np.array(tr.rotation, float)


def quat_rot(q, v):
    u, w = q[:3], q[3]
    return v + 2 * np.cross(u, np.cross(u, v) + w * v)


def shell_world(a):
    coords = np.asarray(a.get_mesh().coordinates, float).reshape(-1, 3)
    disp = np.asarray(a.get_displacements(), float).reshape(-1, 3)
    t, q = root(a)
    return quat_rot(q, coords + disp) + t


def bag_cell(kind, E=1e6, seconds=5.0, drop=0.15, with_contents=True):
    s = new_scene(f'stage5 bag {kind} {E:g}')
    # solver params matched to canvas_bag.py shell runs, applied to BOTH kinds
    sp = s.get_solver_params(); sp.non_linear_solver.max_iter = 2
    try:
        sp.experimental_eval.implicit_normal_force_for_dissipation = True
    except Exception:
        pass
    s.set_solver_params(sp)
    y0 = drop
    if kind == 'bag_deformable':
        shape = sdp.create_tri_mesh_shape(coordinates=BAG_V.astype(np.float32).ravel(),
                                          connectivity=BAG_F.astype(np.int32).ravel())
        mat = sdp.experimental.shell_material_params_from3d_isotropic(E, 0.3, 545.0, 1e-3)
        mat.mass_damping_coefficient = 0.5
        params = sdp.ShellActorParams(name='bag', shape=shape, material=mat,
                                      world_from_local=sdp.TransformRT(translation=[0, y0, 0]))
        params.point_cloud_collider.radius = 0.008
        params.point_cloud_collider.self_contact = True
        bag = s.create_shell_actor(params)
    else:
        bag = rigid_mesh(s, 'bag', BAG_V, BAG_F, 0.278, y0)  # cloth mass from deformable run
    contents = []
    for name, size, mass, off in (CONTENTS if with_contents else []):
        contents.append(s.create_rigid_actor(
            name=name, shape=box_shape(*size), mass=mass,
            world_from_local=sdp.TransformRT(translation=[off[0], y0 + off[1], off[2]]),
            contact=CONTACT()))
    bag_mass = float(bag.get_mass())
    init = [root(c)[0].copy() for c in contents]

    def bag_lohi():
        if kind == 'bag_deformable':
            w = shell_world(bag)
            return w.min(0), w.max(0)
        t, q = root(bag)
        w = quat_rot(q, BAG_V) + t
        return w.min(0), w.max(0)

    hist = []
    t0 = time.time()
    for i in range(int(seconds / DT)):
        s.step(DT)
        lo, hi = bag_lohi()
        hist.append((hi[1] - lo[1], lo[1], hi[0] - lo[0], hi[2] - lo[2]))
    H = np.array(hist)
    lo, hi = bag_lohi()
    shifts = [float(np.linalg.norm(root(c)[0][[0, 2]] - p0[[0, 2]]) * 1000)
              for c, p0 in zip(contents, init)]
    r = dict(cell=kind, engine='SuperDex', E=E if kind == 'bag_deformable' else None,
             bag_mass_kg=bag_mass, contents_mass_kg=sum(c[2] for c in CONTENTS) if with_contents else 0.0,
             total_mass_kg=bag_mass + (sum(c[2] for c in CONTENTS) if with_contents else 0.0),
             bag_verts=int(len(BAG_V)), bag_faces=int(len(BAG_F)),
             final_height_m=float(hi[1] - lo[1]), final_width_m=float(hi[0] - lo[0]),
             final_depth_m=float(hi[2] - lo[2]),
             final_footprint_m2=float((hi[0] - lo[0]) * (hi[2] - lo[2])),
             final_min_y_mm=float(lo[1] * 1000),
             contents_xz_shift_mm=shifts,
             contents_final_y_m=[float(root(c)[0][1]) for c in contents],
             last1s_height_std_mm=float(H[-60:, 0].std() * 1000),
             finite=bool(np.all(np.isfinite(H))), wall_s=float(time.time() - t0))
    if kind == 'bag_deformable':
        w = shell_world(bag)
        r['body_top_p95_y_m'] = float(np.percentile(w[:, 1], 95))
    sdp.destroy_scene(s)
    return r


def main():
    sdp.initialize(num_worker_threads=0)
    out = {'controls': dict(dt=DT, gravity_m_s2=GRAV, friction=FRICTION,
                            chair_drop_m=0.30, bag_drop_m=0.15, duration_s=5.0,
                            chair_mass_kg=CHAIR_MASS, cushion_mass_kg=cushion_mass()),
           'chair': [], 'chair_load': [], 'bag': []}
    for cell in ['superdex_rigid_original', 'superdex_rigid_hybrid_collider',
                 'frame_plus_rigid_cushion']:
        r = chair_cell(cell); print(json.dumps(r), flush=True); out['chair'].append(r)
    for E in [5e3, 5e4, 5e5]:
        r = chair_cell('frame_plus_deformable_cushion', E); print(json.dumps(r), flush=True); out['chair'].append(r)
    for E in [1e4, 1e5, 1e6]:
        r = chair_cell('whole_deformable', E); print(json.dumps(r), flush=True); out['chair'].append(r)
    r = chair_load('frame_plus_rigid_cushion'); print(json.dumps(r), flush=True); out['chair_load'].append(r)
    for E in [5e3, 5e4, 5e5]:
        r = chair_load('frame_plus_deformable_cushion', E); print(json.dumps(r), flush=True); out['chair_load'].append(r)
    for E in [1e5, 1e6, 1e7]:
        r = bag_cell('bag_deformable', E); print(json.dumps(r), flush=True); out['bag'].append(r)
    r = bag_cell('bag_rigid_same_geometry'); print(json.dumps(r), flush=True); out['bag'].append(r)
    for kind in ['bag_rigid_same_geometry', 'bag_deformable']:
        r = bag_cell(kind, 1e6, with_contents=False); r['cell'] = kind + '_no_contents'
        print(json.dumps(r), flush=True); out['bag'].append(r)
    json.dump(out, open(R + 'stage5_superdex.json', 'w'), indent=2)
    sdp.shutdown()
    print('wrote', R + 'stage5_superdex.json')


if __name__ == '__main__':
    main()
