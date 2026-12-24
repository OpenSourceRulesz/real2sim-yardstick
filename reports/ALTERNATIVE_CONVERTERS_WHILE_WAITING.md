# Alternative converters while SAM3/DINOv3 pending (2026-12-23)

Research only. No cloned code run, no spend, no credentials, no publish.
Constraints: measured desk video, CPU sandbox (4 cores/~8 GB, no GPU) or
Dallas RTX 5060 Ti 16 GB, no gated models, no spend.

## Ranked verdict

| Rank | Option | Runnable today? | Automatic? | Physics output |
|---|---|---|---|---|
| 1 | DIY: MapAnything-Apache (metric geometry) + SAM 2.1 (segmentation) on 5060 Ti | Yes, on desktop; CPU sandbox impractical (4.6 GB weights) | Semi: prompts/agent picks objects, fit boxes | None native; agent assigns mass/friction priors, MuJoCo scene authored |
| 2 | RoboSimReady protocol + coding agent (MuJoCo CPU) | Yes CPU | No, agent authoring (already done via RoboSimStudio A/B) | MJCF agent-written |
| 3 | SceneAgent hosted MCP | Technically, OAuth/token + upload video to vendor | Yes hosted | USD/MJCF claimed |
| 4 | Real2Sim-Anything | Demos CPU `--device cpu`; own footage needs vision-model API + calibration/dimensions input | Agent/API-guided | OpenUSD, Newton-tuned |
| 5 | COLMAP + SAM2 DIY CPU sandbox | COLMAP already ran; SAM2 tiny CPU possible slow | Semi | None; scale-free geometry |
| — | RISC-3D | No: code still "will be released", input metric 3DGS, GPT-5.5+SAM3 | — | MJCF/USD in paper |
| — | PhysGaussian | GPU 3DGS+MPM, whole-scene continuum | No | No separated objects/mass; material params authored |
| — | VGGT/DUSt3R/MASt3R | 5060 Ti yes (~20-70 frames VGGT) | Geometry only | None; scale-free/NC licenses |

## Key findings

- **SAM 2.1 ungated**: Apache-2.0 code+checkpoints, anonymous download
  (tiny 156 MB … large 898 MB), facebookresearch/sam2. Substitute for SAM3
  segmentation, prompt-based not text-concept. DINOv2 likewise Apache-2.0
  ungated substitute for DINOv3 features. Neither is drop-in for SimFoundry
  stages without patching = different system, label as such.
- **MapAnything-Apache**: metric multi-view reconstruction, Apache-2.0
  code+weights, measured on RTX 5060 Ti 16 GB (8 views ~3.4 GiB portable
  fp16; original bf16 10.4 GiB). Gives metric pointmaps/poses — solves
  COLMAP scale-free problem without using GT desk length as anchor
  (non-circular scale test possible). No objects/physics.
- DIY pipeline shape: frames → MapAnything metric cloud → SAM2 masks
  (agent prompts per category, blind to GT) → per-object point subset →
  oriented bbox dims/centre → compare vs manifest dims/positions.
  Mass/friction still agent priors. This scores geometry+separation
  accuracy of a DIY stack, not a named converter.
- **SceneAgent**: repo is only MCP connector config (MIT); pipeline hosted
  at app.sceneagent.dev, OAuth/bearer token, upload capture to vendor.
  Excluded until Dallas approves external upload + account; pricing/terms
  unverified.
- **Real2Sim-Anything** (ucwxb, Apache-2.0): two DROID demos no API key,
  CPU device option; own footage needs vision-model provider (OpenAI/
  Anthropic-style; Gemini compatibility unverified), camera calibration,
  dimensions, recorded controls — dimensions-as-input circular for desk
  accuracy, robot-episode oriented.
- **RoboSimReady**: benchmark+evaluator released (code repo, HF datasets),
  six agents best 43/100. Running its MuJoCo scene track protocol on desk
  video = another agent-authoring datapoint, comparable to RoboSimStudio
  Condition A already scored. Value: external protocol comparability.
- **RISC-3D** unchanged: arXiv says code/prompts/captures/scenes "will be
  released"; no repo found 2026-12-23.
- **PhysGaussian**: CVPR 2024, CUDA gaussian-splatting submodule + Warp MPM;
  Dallas already saw whole-room wobble. No object separation/mass output;
  not a converter for yardstick scoring.

## Recommendation while waiting

1. Best use of wait: DIY MapAnything+SAM2 geometry test on 5060 Ti
   (needs Dallas desktop session + cloned-code approval for both repos).
   First non-circular metric-scale geometry score available.
2. Or zero-effort: wait for SAM3/DINOv3, SimFoundry remains only true
   automatic converter path.
3. SceneAgent only if Dallas explicitly approves vendor upload/account.

No smoke test run: every candidate requires cloned code execution, which
needs Dallas approval per repo (prior pattern), or desktop GPU access.
