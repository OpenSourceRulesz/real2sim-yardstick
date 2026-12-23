# Stage 5 — Same-engine control matrix (chair + bag)
2026-12-22. Dallas approved Stage 5. No publish/push/spend/credentials.
Scripts: `scripts/stage5_prep.py`, `scripts/stage5_superdex.py`,
`scripts/stage5_genesis.py`. Raw: `results/stage5_controls/stage5_superdex.json`,
`stage5_genesis.json`, logs alongside. Assets reused from `~/workspace/yardstick/`
(HiFi scene_132 chair `node_000446_chair`, hybrid frame/cushion NPZ, whole-chair
tets, authored canvas-bag geometry from `canvas_bag.py`).

## Controls held constant
| variable | value |
|---|---|
| timestep | dt = 1/60 s (both engines; prior Genesis gate used 1/240) |
| gravity | 9.81 m/s² (prior SuperDex runs used 9.8) |
| duration | 5 s settle |
| drop height | chair 0.30 m, bag 0.15 m, zero initial velocity, identity rotation |
| friction | 0.5 explicit both engines (SuperDex `ContactParams.coulomb_friction_coefficient`, Genesis material friction). Assumed, unmeasured — provenance: templated |
| total mass | chair 36.909 kg (HiFi authored formula mass); frame 34.703 + cushion 2.205 kg (foam density 40 kg/m³ × tet volume) in split cells. Bag 3.278 kg both forms (cloth 0.278 + contents 3.0) |
| geometry/pose | same source meshes, Y-up, min-y = 0 at spawn offset, xz centered identically |
| initial penetration | none vs floor (spawned above plane); cushion/frame and bag/contents start in authored contact configuration |
| bag solver params | `non_linear_solver.max_iter=2` + implicit normal-force dissipation applied to BOTH bag forms (matched to prior shell runs) |

## Uncontrolled / unknown variables (documented, not hidden)
- **Restitution:** no restitution parameter exists in either setup as used
  (SuperDex penalty contact; Genesis material as configured). Unknown, not zero.
- **Solver iterations / contact model:** SuperDex defaults except bag cells
  above; Genesis internal. Contact margin differs: SuperDex penalty threshold
  1 mm (default), Genesis AABB shows ~9.8 mm/side margin expansion. Penalty
  coefficient SuperDex default 1e9.
- **CoM / inertia:** derived by each engine from each representation
  (tri-mesh vs tets vs convex hull vs shell). Not held constant — cannot be,
  without overriding the representation being tested. Recorded as a confound.
- **Collider resolution:** cushion tets 4,514; whole-chair tets from prior
  `make_tets` recipe; Genesis convexify+decimate (decimation changes hull).
- **Cushion attachment:** contact-held, not welded, in split cells.
- **Material parameters:** cushion E (5e3/5e4/5e5 Pa), whole-chair E
  (1e4/1e5/1e6), cloth E (1e5/1e6/1e7) are guessed sweeps = sensitivity, not
  validation. No ground truth for chair or bag.
- **Solver warnings:** 867 linear-solver non-convergence warnings in soft/shell
  runs (log retained); results finite and jitter ~0, but numerical error is
  nonzero and unquantified.

## Chair matrix — settle/drop (height Δ vs undeformed, final min-y)
| # | cell | height Δ | final min-y | xy drift | jitter |
|---|---|---|---|---|---|
| 1 | Genesis rigid original (convex hull) | z-error **+9.52 mm** float (AABB height Δ −0.005 mm like-for-like) | −0.38 mm (AABB incl. margin) | 0.007 mm | ~0 |
| 2 | SuperDex rigid original (whole tri-mesh) | **+0.36 mm** | −2.56 mm | 0.045 mm | 0 |
| 3 | SuperDex rigid, hybrid collider (frame+cushion surface, 1 body) | **+0.36 mm — identical to cell 2** | −2.56 mm | 0.045 mm | 0 |
| 4 | Frame + rigid cushion (2 rigid actors) | +0.71 mm | −2.72 mm | 0.008 mm | 0 |
| 5 | Frame + deformable cushion E=5e3/5e4/5e5 | +0.70 mm at every E | −2.72 mm | 0.02–1.07 mm | 0 |
| 6 | Whole-object deformable E=1e4/1e5/1e6 | **−87.3 / −21.6 / +29.2 mm** | −14.7 / −25.9 / −34.5 mm | 5–15 mm | ≤0.006 mm |

Findings:
- **Cell 3 is an identity check, not an independent cell:** frame + cushion
  surface merged reconstructs the original mesh exactly (2,594 verts / 5,152
  faces, same as cell 2), so identical output is expected and confirms the
  split/merge round-trip is lossless. The informative contrast is 2 vs 4 vs 5.
- **Settle height is determined by contact representation + frame, not cushion
  softness:** cells 4 (rigid cushion) and 5 (deformable, 100× E range) agree
  within 0.01 mm. Splitting into two actors costs +0.35 mm vs single body
  (extra contact interface). Genesis hull float +9.52 mm persists at matched
  dt/friction/gravity — convex-hull artifact class, confirmed under controls.
- **Whole-object deformable (cell 6) remains guess-dominated:** 116 mm swing
  across E, deep floor penetration. Classification: invalid physics metadata
  (homogeneous material assignment), not solver failure.
- Final min-y ≈ −2.6…−2.7 mm in SuperDex rigid/hybrid cells = contact
  penetration under penalty contact. Classification: contact artifact,
  consistent across cells, so comparisons stand; absolute resting height
  carries ~2.7 mm systematic offset.

## Chair load discriminator — 40 kg box on cushion (cells 4 vs 5)
| cell | compression | load bottom | load drift |
|---|---|---|---|
| 4 frame + rigid cushion | 3.4% (contact penetration only) | 0.380 m | 0.6 mm |
| 5 deformable E=5e3 | 16.5% | 0.323 m | 13.1 mm |
| 5 deformable E=5e4 | 7.6% | 0.370 m | 0.4 mm |
| 5 deformable E=5e5 | 4.2% | 0.378 m | 0.9 mm |

Softness matters only under load, as before — now with the rigid-cushion
control showing the penetration floor (3.4%) that must be subtracted before
calling the rest material compression. At E=5e5, deformable ≈ rigid within
0.8 pp: stiff-guess hybrid is nearly indistinguishable from rigid cushion.

## Bag — exact same composite geometry, rigid vs deformable (not a brick)
Same 876-vert/1,604-face open-top tote mesh + same 4 rigid contents, same
poses, same total mass 3.278 kg, drop 0.15 m.
| form | final h×w×d (mm) | footprint | min-y | contents xz shift |
|---|---|---|---|---|
| Deformable E=1e5 | 324×416×327 | 0.136 m² | −2.8 mm | 2.5–39.3 mm |
| Deformable E=1e6 | 394×383×272 | 0.104 m² | −1.1 mm | 0.1–36.4 mm |
| Deformable E=1e7 | 401×390×253 | 0.099 m² | −0.8 mm | 3.2–39.7 mm |
| **Rigid same geometry** | **189×475×626** | **0.298 m²** | **+36.2 mm** | **46.8–247.5 mm (expelled)** |
| Rigid, no contents (diagnostic) | 570×380×150 (exact authored dims) | 0.057 m² | +0.3 mm | — |
| Deformable E=1e6, no contents | 381×391×216 | 0.084 m² | −5.6 mm | — |

Findings:
- Rigid same-geometry bag **fails with contents**: bag tips/ends on its side,
  contents expelled (shifts up to 248 mm), final min-y +36 mm (resting on
  expelled contents). Without contents it settles perfectly at exact dims.
  Engine warned: collider mesh not topologically closed, SDF sign may be
  incorrect near open boundaries. Classification: **collision/contact
  artifact + initial-penetration-vs-SDF** (contents inside an open shell are
  inside the rigid body's SDF), not evidence about canvas stiffness. A rigid
  open-container representation cannot hold contents in this engine setup.
- Deformable shell contains contents at every E; footprint ~2× the rigid
  no-contents footprint; height guess-dependence 324→401 mm across E sweep
  remains parameter error, unchanged from prior brick comparison.
- Prior brick comparison conflated geometry and softness; this matrix
  separates them: geometry-identical rigid form fails for a *representation*
  reason (open shell + SDF), deformable form's remaining error is *parameter*
  (E). Neither number is accuracy vs a real tote — no ground truth.

## Verdict
Under matched controls: (1) Genesis hull float is a collider artifact, not
dt/friction/gravity; (2) hybrid settle advantage over rigid was contact
representation — rigid cushion control matches deformable cushion on settle;
(3) cushion softness is load-only and must be measured net of 3.4% penetration
floor; (4) whole-object soft assignment remains invalid-metadata failure;
(5) rigid open-shell bag failure is SDF/contact artifact, distinct from the
deformable bag's E-parameter sensitivity. No accuracy claims: no ground truth
for chair/bag, friction/E assumed.

## Reproduce
```
~/workspace/venvs/ikea/bin/python scripts/stage5_prep.py
~/workspace/superdex-test/venv/bin/python scripts/stage5_superdex.py
# Genesis needs EGL libs (lost on VM restart); extract cached debs, no system install:
mkdir -p /tmp/egl-extract && for d in ~/workspace/tmp/debs/*.deb; do dpkg-deb -x "$d" /tmp/egl-extract; done
LD_LIBRARY_PATH=/tmp/egl-extract/usr/lib/x86_64-linux-gnu \
__EGL_VENDOR_LIBRARY_DIRS=/tmp/egl-extract/usr/share/glvnd/egl_vendor.d \
~/workspace/venvs/ikea/bin/python scripts/stage5_genesis.py
```
Tests: `python3 -m unittest discover -s tests` — 14/14 pass (unchanged).
