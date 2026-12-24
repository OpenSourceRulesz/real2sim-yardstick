# Desk Converter Pilot — open/local feasibility (2026-12-23)

Input: Dallas orbit video (101.9 s, 1280×720, sha256 in manifest), ground truth
`ground_truth/desk_20261223_manifest.json` (desk/keyboard/bottle/hat/box dims+mass measured;
long-axis positions measured with uncertainty, sideways positions and some
object poses provisional; bottle scored in its upright full video pose, not
the lying-still pose). Constraints: CPU only (4 cores, ~8 GB RAM, no GPU), no credentials,
no spend, no commercial systems, no publish/push.

## Verdict

**No open automatic video→sim-scene converter was runnable under these constraints.**
The closest runnable alternative, COLMAP SfM, ran and produced sparse geometry only —
no object separation, no metric scale, no mass/friction/physics. Therefore no
dims/mass/position accuracy score against ground truth is claimed; scoring sparse
points by carving regions around known ground-truth positions would be circular.

## Systems checked

| System | Runnable here? | Exact blocker |
|---|---|---|
| R2S2R phone pipeline (local clone 4a076bb) | No | Not an automatic converter: phone-fit needs vendor URDF + factory intrinsics + tagged calibration captures + manually annotated landmarks; product reconstruction needs external image model + Blender modeler + human review, dimensions supplied as input (circular for accuracy), engineering station needs Isaac Sim |
| SimFoundry (NVlabs, Apache-2.0, code released 2026-08-14) | No | Requires NVIDIA GPU/CUDA (mesh stage ~29 GiB VRAM default, 24 GiB low-VRAM), ~250 GB disk, gated HF models (SAM3/DINOv3/RMBG-2.0 access approval), Gemini/Vertex API credentials |
| RISC-3D | No | Code not released ("will be released"); input is metric multi-room 3DGS, uses GPT-5.5 + SAM 3 |
| RoboSimReady | No | Benchmark of coding agents, not a converter to run |
| Real2Sim-Anything | No | GPU/RTX + Isaac Sim image, vision-model API for asset generation/refinement |
| Real2Worlds2Real | No | GPU workstation + Blender 4.5 + Isaac Sim 5.1 + external weights (SAM 3, SAM 3D, MoGe-2, DA3, LaMa) |
| SceneAgent | No | Hosted MCP service = commercial/credentials, excluded |
| WorldFM / QuerySplat (local) | No | GPU models; renderer/splat output, no separated physics objects |
| COLMAP (pycolmap 4.2.1) | **Yes, geometry only** | Scale-free sparse SfM; no semantics/objects/physics |

## COLMAP run (closest runnable alternative)

- Frames: 51 extracted at 0.5 fps, 960×540 (`results/desk_converter_20261223/frames/`)
- SIFT extraction + sequential matching (overlap 10) + incremental mapping, CPU, ~1.5 min total
- Result: **36/51 frames registered, 1,880 sparse points**; remaining frames failed to
  register (wall-side occlusion / viewpoint gaps consistent with capture limits)
- Raw output frozen with sha256 in `results/desk_converter_20261223/SHA256SUMS.txt`
- Point cloud includes room walls/floor; dominant-plane RANSAC inliers 224/1,880;
  extents are in arbitrary SfM units — metric scale is unrecoverable from video alone
  without a known-length anchor, and using the measured desk length as that anchor
  would make desk-dimension scoring circular

## What this means for the yardstick

- Accuracy scoring vs the desk manifest requires a converter that outputs separated
  objects with dims/mass/positions. None open runs on this hardware without credentials.
- Options that would unlock it, in order: (1) Dallas's RTX 5060 Ti desktop (16 GB —
  still below SimFoundry's 24 GiB low-VRAM floor, so likely insufficient alone);
  (2) RunPod GPU + gated-model access + Gemini key (spend + credentials, Dallas go);
  (3) commercial converter trial (Proxima; terms/card decision, Dallas go);
  (4) R2S2R manual product reconstruction per object (dimensions as input — tests
  asset authoring, not reconstruction accuracy).
- Ground truth remains valid and ready; capture PASS stands. No accuracy claim made.
