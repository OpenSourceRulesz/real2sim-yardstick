# One-capture audit — SimFoundry on Dallas's measured desk (2026-12-24)

## Scope, exactly

This is the first measured-desk comparison **in this project** of an
automatically generated converter output. It is not a field-wide first,
not a converter-accuracy finding, and not evidence of general
reliability. One desk, one orbit-video capture (2026-12-23), one run.

System: SimFoundry commit `9e34ebe`, video-only input, **modified Gemini
configuration** (VLM/detection overridden to `gemini-3.5-flash` with a
whitelist patch; shipped image model `gemini-3-pro-image` on a paid
Tier-1 key after free-tier image quota proved to be limit 0). Label it
that way wherever the numbers are cited. Ground truth was not given to
construction; raw output was frozen and hashed before scoring.

Ground truth (`ground_truth/desk_20261223_manifest.json`): dimensions
and masses measured by Dallas; long-axis positions measured with stated
tape uncertainty; sideways positions provisional (estimated from photo)
and **not scored**; bottle scored in its video pose (upright, full),
not the lying pose in the top-down still — a state mismatch, not noise.
Friction, centre of mass, inertia, restitution, and material have no
ground truth and were not scored.

## Findings

**Separation.** All 4 scored items found (keyboard, cap, box, bottle),
plus the robot arm separated as excluded clutter. Desk itself was not
an object. No merges or splits among scored items.

**Dimensions** — sorted bounding-box comparisons, so they show size
mismatch, not which object axis or physical feature caused it. Every
dimension was overestimated:

| object | dim errors (mm, sorted) |
|---|---|
| keyboard | +45.9 / +18.3 / +24.6 |
| cap (rigid) | +71.1 / +23.8 / +114.7 |
| clear box | +30.1 / +30.8 / +2.3 |
| bottle | +18.4 / +6.4 / +5.8 |

Cap height 172 mm vs 57 mm as-sits: a deformable hat reconstructed as
a rigid solid, the labelled hard case.

**Mass** (predicted vs measured): keyboard 0.75 vs 0.8845 kg (−15%),
cap 0.10 vs 0.0567 kg (+76%), box 0.22 vs 0.1673 kg (+32%), bottle
0.54 vs 0.5625 kg (−4%).

**Long-axis placement.** Order correct (bottle → keyboard → cap → box);
spacings stretched: bottle→keyboard +41 mm, keyboard→cap +56 mm,
cap→box +28 mm; bottle→box span 754 vs 629 mm, **about 20% too large**,
beyond the tape pair uncertainties (15–24 mm RSS; these are
reporting-resolution uncertainties — repeats and instrument accuracy
were not measured). The cause of the
long-axis stretch is **undetermined** — scale, detection boxes, and
bbox padding are hypotheses, not established mechanism. Sideways
coordinates remain provisional in every graph and table.

There is no ~13 mm dimension error in this score; ±12.7 mm is a
ground-truth uncertainty applying to the keyboard's long-axis centre
and to the bottle's height measurement. The bottle height error
(+5.8 mm) sits inside it. The hat's uncertainties are separate, per
the manifest: footprint dimensions ±12.7 mm each, height ±3.2 mm,
long-axis centre ±19 mm.

## What stages 13/14 and the render do and do not establish

- **Stage 13** (USD import) initially segfaulted headless (Isaac RTX
  renderer plugin). It completed only under a labelled modified
  headless configuration (RTX extensions excluded, renderer disabled;
  exact Kit arguments in `STAGE13_USD_ADDENDUM.md`). It established
  per-object USD conversion consistency: identities 5/5, mass/inertia
  preserved exactly from the scored URDFs, metres/Z-up, same
  overestimated dimensions. It did not validate scene placement,
  collision geometry, or friction.
- **Stage 14** assembled the frozen objects at frozen poses and settled
  them 100 steps, with rendering and vision sensors disabled. It
  established assembly/settling and confirmed the same +20% span. The
  Franka robot was added by the assembly stage and the desk/table
  surface was absent, so this is **not a ready-to-run desk
  manipulation environment**. Collision geometry and friction were not
  independently validated.
- **Isaac Sim 6.2 RTX render** (after Isaac 5.1's renderer crashed on
  the RunPod host driver 595; 6.2 is tested on 595) is a
  **visualization of frozen geometry/poses** with render-only colours
  in a different simulator version — not a native SimFoundry preview
  and not physics validation. The pyrender textured render is labelled
  the same way.

## Robot use: open, not tested

No robot moved and no grasp was attempted. Grasping was not a missing
conversion step; it is a separate, optional experiment that would
connect these errors to the yardstick's error-to-task question. If run,
the honest design is simulation-only: same robot, controller, task,
and physics in two frozen scenes — a ground-truth layout from the
manifest and the frozen reconstructed layout — with the same documented
desk surface added to both as evaluation setup (not part of the frozen
converter output). Record reachability, fixed grasp-and-place success,
collisions, and final placement error across a small set of starting
poses. Do not "fix" the reconstructed scene first; that hides the
effect being measured. A changed outcome would show the layout
difference changed the task result **in that simulator setup**; it
would not establish real-robot behaviour or failure.

Proxima and a second capture wait. A second capture is more useful
after knowing which failure to check across scenes.

## Frozen artifacts (hash-verified locally, 2026-12-24)

- Raw converter output (stages 3–12, excl. video frames):
  `results/simfoundry_retry/raw_output/desk_simfoundry_raw.tgz`,
  sha256 `c75b0a1c57f1ed158c03061759ebf8b466ad53480a035e66c8132d0f849d9d55`
- Stage 13 USD bundle: `results/simfoundry_retry/stage13_usd/desk_s13_usd.tgz`,
  sha256 `7a4861ddf255d506d2032dfe28daf3b0d985ae02d20ac49dde0c4a9f04592708`
- Stage 14 OG scene: `results/simfoundry_retry/stage14_og/desk_s14_og.tgz`,
  sha256 `fa6b639f87390bebf0dfd69fb88388b69b3073682d5ea167d9e5a71a336b2627`

Raw bundles, orbit videos, and personal capture media are excluded from
git by `.gitignore` (hashes and derived visuals committed); they remain
on local disk. Logs: `results/simfoundry_retry/logs/` (121 files).
Visuals: `results/simfoundry_retry/visual_record/` incl. `textured/`
and `rtx62/` stills.

## Cost

Estimated cumulative RunPod spend ≈ **$7.39** (under the $8.50 cap
flag), plus Gemini paid image calls from Dallas's $10 billing credit.
Estimates from pod rates × runtime; RunPod API exposes no balance.

## Cleanup

Done 2026-12-24: local outputs hash-verified (above), 121 log files,
53 visual PNGs + 3 orbit mp4s intact, tests 32/32. Then deleted all 5
exited pods (`1yaljknn627rnw`, `2nlzilb78juo38`, `z1l86g0kqxo89w`,
`ti2fycmv4v7axj`, `q7gg62uvglkmb5`) and network volume `83dob8euon`
(280 GB, ~$1.31/day). Verified after deletion via RunPod API: **0 pods,
0 network volumes — billing stopped.** No near-term approved step
needed the installed environment; a later grasp test would use a fresh
setup.
