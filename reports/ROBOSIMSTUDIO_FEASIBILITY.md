# RoboSimStudio CPU Smoke Test — Feasibility (2026-12-23)

## Headline

**BLOCKED BEFORE EXECUTION — not scored.** The clone completed, then the cloned
content **failed an execution-risk check**. Per the task instruction ("if flagged
stop and report") and the security notice, nothing from the clone was installed,
imported, run, or operated on with git/package-manager commands. Conditions A and B
therefore produced **no scene, no raw output, and no dimension/mass/position errors**.
Any numbers invented by the agent without running the system would not be
RoboSimStudio output and are not claimed. Dallas approval is required before
processing/running this cloned code.

## What was done (text inspection only)

- Clone: `https://github.com/robosimstudio/robosimstudio` →
  `~/workspace/robosimstudio-test/repo` (outside the yardstick, as specified).
- Commit: `c418751a39d524c67cb117af9ba20bb1f27c5efb`
  (2026-12-07 20:08:24 -0800, "record: no contacts at the reset step (#34)").
- License: Apache-2.0 (`LICENSE`, README); third-party robot assets keep
  MIT / BSD-2-Clause / BSD-3-Clause per `NOTICE` and `pyproject.toml`
  (`license = "Apache-2.0 AND MIT AND BSD-2-Clause AND BSD-3-Clause"`).
- Input video (from `ground_truth/desk_20261223_manifest.json`
  `scene.capture_video`): 101.905 s, 1280×720, 30 fps, HEVC,
  sha256 `2bd97eeae69c213b0f2d824aa67fd4ace680f0fb1f2e7e748e440141685def3f`.
- Docs read as plain text only: `README.md`, `LICENSE`, `NOTICE`,
  `pyproject.toml`, `examples/install.md`, `examples/README.md`,
  `examples/live/README.md`, `examples/00_getting_started/README.md`.
  Install scripts/setup code were **not** executed or assessed for safety by the
  agent; the execution-risk flag superseded the planned manual scan.

## Documented CPU path (from docs, not verified by running)

- Python ≥3.12, Linux x86-64; GPU optional. CPU install is the `cpu` extra
  (adds SuperDex for cloth/bags/rope/soft bodies); from a checkout the docs say
  to exclude the 1.8 GB `rtx` dependency group (OVRTX path tracer from NVIDIA's
  index) on CPU-only machines.
- On CPU: MuJoCo's C library steps arm + rigid bodies, SuperDex steps
  cloth/bags/rope/soft, Newton's tiled tracer renders; one world per process,
  no SDF/hydroelastic contact. Paper/tape/brush/granular/liquid/dough/water
  kinds are refused on CPU.
- Base dependencies include `newton[sim]>=1.7,<1.8`, numpy, scipy,
  imageio[ffmpeg], viser, coacd (pinned), fast_simplification, and PyRoKi
  pinned to a git commit (why it is not on PyPI). This is a heavy install;
  size/time on this sandbox is **unmeasured** because install was blocked.
- Desk scene fit (docs only): desk/keyboard/bottle/box are rigid boxes/cylinders
  (CPU-supported in principle); the hat/cap would be cloth/soft (SuperDex CPU
  path in principle). No claim this builds until actually run.

## Automatic / agent / manual — honest classification

RoboSimStudio is **not an automatic video→sim converter**. By its own README it
is an "interactive simulation toolkit for rebuilding real robot manipulation
tasks in simulation, **by hand or with a coding agent**": a coding agent (or
human) watches the video, writes `scene.py` selecting/configuring solvers and
geometry in code, and iterates against a live browser page, with a human in the
loop recommended. Geometry origin in normal use is therefore
**agent/human-authored primitives (or imported meshes)**, not generated or
retrieved reconstruction; dimensions/masses/friction are whatever the
agent/human supplies in code. A yardstick run measures
*agent-assisted authoring accuracy*, not converter accuracy, and must be
labelled that way in any table.

## Conditions A and B

| | Condition A (video-only) | Condition B (GT-assisted) |
|---|---|---|
| Allowed inputs | Video + category names only: desk, Akai MPK mini keyboard, water bottle, hat/cap, translucent box | Manifest dims/masses/desk |
| Manifest values read? | **No.** Only `scene.capture_video` and `object_id` category strings were extracted; dims/masses never read. Brief contained no measured numbers. Contact sheet viewed. | **No** — blocked before B started; deliberately not read now, to avoid contaminating a future A rerun by this agent |
| Manual/agent-supplied values | None supplied | None supplied |
| Geometry origin | None (nothing generated/retrieved/authored) | None |
| Raw output frozen | `results/robosimstudio/condition_a/STATUS.json` + `SHA256SUMS.txt` (status record only, no scene) | `results/robosimstudio/condition_b/STATUS.json` + `SHA256SUMS.txt` (status record only, no scene) |
| Yardstick evaluator | Not run — no canonical scene exists | Not run |
| `compare_to_ground_truth.py` | Not applicable — nothing to compare | Not applicable |
| Repair before scoring | None (no output) | None |

Contamination note: because A never reached authoring, there are no frozen A
estimates. If Dallas approves running the clone, A should be authored first,
frozen and hashed, and only then should B (or any manifest values) be opened —
ideally by a fresh agent that has not seen B values, since this agent has seen
the category names and contact sheet (allowed for A) but no measurements.

## Updated systems table (desk video, CPU sandbox, no spend/credentials)

| System | Class | Runnable here? | Exact status/blocker |
|---|---|---|---|
| RoboSimStudio @ c418751 | Agent/human-authored scene toolkit (not automatic converter) | **Not run** | Clone failed execution-risk check; install/run blocked pending Dallas approval. Docs claim CPU path (`cpu` extra, MuJoCo+SuperDex, no RTX group) — unverified |
| COLMAP (pycolmap 4.2.1) | Automatic SfM, geometry only | Yes (prior pilot) | 36/51 frames, 1,880 sparse points, no scale/objects/physics |
| R2S2R phone pipeline | Manual/agent asset authoring | No | Vendor URDF/intrinsics/calibration + human review; dims are input (circular) |
| SimFoundry | Automatic (GPU) | No | CUDA/VRAM, gated models, API credentials |
| RISC-3D / Real2Sim-Anything / Real2Worlds2Real | Automatic/agent (GPU) | No | Code/GPU/Isaac/weights/credentials as in DESK_CONVERTER_PILOT.md |
| SceneAgent | Hosted service | No | Commercial/credentials, excluded |

## Next step requiring Dallas

Approve (or decline) running the cloned RoboSimStudio code in the sandbox.
If approved: install CPU extra excluding `rtx` group in an isolated venv,
author Condition A from video+categories only, freeze+hash raw `scene.py` and
outputs before opening manifest values, then Condition B, then yardstick
evaluator + `compare_to_ground_truth.py` with no repair before scoring.
No spend, credentials, publish, or push were used in this step.

## Update 2026-12-23 — approved run executed (agent-assisted authoring)

Dallas approved running the cloned code. Installed CPU extra in isolated venv
`~/workspace/venvs/robosimstudio` (pip editable, no rtx group; machine check:
cpu, tiled renderer). Script: `scripts/robosimstudio_desk.py`. Both scenes built
on CPU (MuJoCo 500 Hz physics), 150 steps, all items settled on desk slab with
<2 mm drift from authored centres. Hat authored as rigid box (not cloth) and
friction 0.5 agent-supplied in both conditions — recorded, not measured.
Geometry origin: agent-authored primitives in both conditions. This measures
agent-assisted authoring accuracy, NOT automatic conversion.

Condition A blindness: estimates produced by a fresh agent given only video +
contact sheet + categories (`condition_a/estimates.json`, sha256
45cdf4ab…efd9, frozen before manifest values were opened for scoring).
Keyboard prior used as scale reference (stated in estimates).

### Condition A errors vs ground truth (compare.json)
Desk dims err 24.7/16.7/9.3 mm (W/L/H). Keyboard dims 6.4/0.5/4.3 mm, mass
−0.135 kg (−15%). Bottle Ø −3.9 mm, height −0.2 mm, mass −0.112 kg (−20%,
assumed 80–90% full; actually full). Hat dims +22/+26/+33 mm, mass +0.023 kg
(+41%). Box dims +38/+29/+2.5 mm, mass +0.013 kg (+8%).
Long-axis centre errors: keyboard −17 mm, bottle −5 mm, hat −10 mm, box +26 mm.
Sideways errors vs provisional photo x: keyboard −20, bottle +10, hat +20,
box −40 mm (provisional reference, labelled as such).

### Condition B (GT-assisted)
Dims/mass/positions supplied from manifest; compare errors 0 by construction.
Value is compilation check: scene builds and settles stably on CPU with exact
values. Not evidence of reconstruction accuracy.

### Evaluator
Bare canonical scenes scored 25 fail / 25 unknown / 10 n/a in both conditions:
adapter emits only dims/mass, missing schema/provenance/pose/collision fields.
That is an adapter-completeness defect in our export, recorded honestly;
compare_to_ground_truth is the scored comparison. Tests 32/32 pass.
Hashes: `results/robosimstudio/SHA256SUMS.txt`. No spend/publish/push/credentials.
