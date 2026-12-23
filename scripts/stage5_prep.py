#!/usr/bin/env python3
"""Stage 5 prep: extract cushion surface + combined hybrid collider from HiFi chair.
Run: ~/workspace/venvs/ikea/bin/python scripts/stage5_prep.py
Reuses yardstick make_hybrid.py component logic (cushion = 2nd largest component).
Outputs results/stage5_controls/assets/{cushion_surface,hybrid_collider}.npz
Coordinates: Y-up, chair min-y=0, xz centered on whole-chair vertex mean (same as hybrid_*.npz).
"""
import os
import numpy as np
import trimesh

Y = os.path.expanduser('~/workspace/yardstick/')
OUT = os.path.expanduser('~/workspace/real2sim-yardstick/results/stage5_controls/assets/')
os.makedirs(OUT, exist_ok=True)

m = trimesh.load(Y + 'objects/node_000446_chair.obj', force='mesh')
comps = sorted(m.split(only_watertight=False), key=lambda c: -abs(c.volume))
cushion = comps[1]
frame = trimesh.util.concatenate([comps[i] for i in [0, 2, 3, 4, 5, 6, 7, 8]])


def yup(P):
    return np.stack([P[:, 0], P[:, 2], -P[:, 1]], axis=1).astype(float)


allp = yup(m.vertices)
cx, cz, ymin = allp[:, 0].mean(), allp[:, 2].mean(), allp[:, 1].min()


def xf(P):
    P = yup(P).copy()
    P[:, 0] -= cx; P[:, 2] -= cz; P[:, 1] -= ymin
    return P


cv, cf = xf(cushion.vertices), cushion.faces
np.savez(OUT + 'cushion_surface.npz', verts=cv, faces=cf)
fv, ff = xf(frame.vertices), frame.faces
hv = np.vstack([fv, cv])
hf = np.vstack([ff, cf + len(fv)])
np.savez(OUT + 'hybrid_collider.npz', verts=hv, faces=hf)
print('cushion verts', len(cv), 'faces', len(cf),
      'extents', np.round(cv.max(0) - cv.min(0), 3),
      'y range', np.round([cv[:, 1].min(), cv[:, 1].max()], 3))
print('hybrid collider verts', len(hv), 'faces', len(hf),
      'extents', np.round(hv.max(0) - hv.min(0), 3))
