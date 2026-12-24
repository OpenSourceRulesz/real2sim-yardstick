# SimFoundry on RunPod — cost & requirements assessment (2026-12-23)

No pod created, no spend, no credentials used. Assessment only.

## SimFoundry current state (checked 2026-12-23)

- Repo: https://github.com/NVlabs/SimFoundry, commit
  `9e34ebefcd020583fbb755a8b57268dce78eca26`, Apache-2.0 (own code;
  third-party components separate terms).
- Claim: short video → physics-ready scene "in under an hour", ~5 min/object
  amortized (paper/README). Install time is **not** included in that claim.
- VRAM (INSTALL.md, current):
  - **16 GiB minimum** standard pipeline (stage 5 peaks ~14 GiB, budget 90%).
  - Below ~29 GiB pass `s7_mesh.low_vram=true` (stage 7 default ~29 GiB,
    low-VRAM ~6 GiB via CPU offload). **24 GiB is the supported low-VRAM
    profile** for the standard video pipeline.
  - Optional articulation stage 9: **minimum 18 GiB**, CUDA 12.8.
  - Dallas's RTX 5060 Ti 16 GB meets the stated minimum on paper, but with
    zero headroom and low_vram required; not a comfortable local path, and
    disk/credentials blockers below apply regardless.
- Disk: **~250 GB free** full install (conda envs ≈100 GB, deps ≈82 GB incl.
  VOID 41 GB, HF cache ≈12 GB, plus checkpoints). Core-only subset
  (`--only "simfoundry hunyuan any6d da3"`) avoids auto-background envs but
  no reduced disk figure is documented — plan 300 GB volume.
- Gated Hugging Face access required (approval can take time):
  `facebook/sam3`, `facebook/dinov3-vitl16-pretrain-lvd1689m` (pixal3d
  backend), `briaai/RMBG-2.0`; optional `black-forest-labs/FLUX.1-Kontext-dev`.
  HF account + token login required.
- VLM stages run on **Google Vertex AI (Gemini)**: GCP project with Vertex
  AI + billing enabled, `gcloud auth application-default login`, or Gemini
  API key from AI Studio as alternative. This is an external-service-
  dependent run either way; Vertex/Gemini usage is billed separately from
  RunPod and is **not** estimated here (per-call VLM count for one desk
  scene is not documented).
- Installer accepts NVIDIA Omniverse EULA, BEHAVIOR-1K/OmniGibson dataset
  ToS, and conda ToS on the user's behalf — Dallas should review before
  any install run.

## RunPod pricing (public, checked 2026-12-23; confirm in console at launch)

Secure Cloud Pods, per GPU-hour: RTX 4090 24 GB **$0.89**, L40S 48 GB
**$1.09**, A100 PCIe 80 GB $2.09. Community Cloud 4090 $0.34 (availability/
reliability weaker; not recommended for a 250 GB install you may need to
resume). Storage: container/volume disk $0.10/GB/month running
($0.20 stopped volume), network volume $0.09/GB/month. 300 GB volume disk
running ≈ $30/month prorated ≈ **$0.041/hour** — small vs GPU, but a
stopped pod left undeleted bills ~$60/month; terminate, don't stop.

## Cost estimate, one desk-scene attempt

Assumptions stated, not vendor guarantees: install envs + checkpoint
download 2–4 h (undocumented; "takes a while"), pipeline ≤1 h per claim,
debugging/failure buffer included in billed-hours rows.

| Option | Rate incl. 300 GB disk | 6 h (base) | 10 h (buffered) |
|---|---|---|---|
| RTX 4090 24 GB Secure, low_vram=true | ~$0.93/h | ~$5.60 | ~$9.30 |
| **L40S 48 GB Secure (recommended)** | ~$1.13/h | ~$6.80 | ~$11.30 |
| A100 80 GB Secure | ~$2.13/h | ~$12.80 | ~$21.30 |

L40S recommended: 48 GiB clears the ~29 GiB stage-7 default (no low_vram
CPU-offload slowdown), covers articulation's 18 GiB floor, only ~$0.20/h
over 4090. Excludes Vertex/Gemini API charges (separate, unknown) and any
repeat runs after failure.

## Exact amount required before launch

**Recommended authorization cap: $15 RunPod** for this project (separate
from prior $6–8 caps on other projects, which do not transfer), covering
the buffered L40S estimate with headroom; stop and report before exceeding.
Plus a separate decision on Vertex/Gemini billing exposure, amount unknown
until a run's VLM call count is known.

## Blockers Dallas must supply/decide first

1. Hugging Face gated-model approvals (SAM3 at minimum) under his account —
   approval latency unknown; do this before any pod clock starts.
2. Gemini API key **or** GCP project with Vertex AI + billing — supplied via
   secure flow, never pasted in chat; decide acceptable API spend.
3. Accept NVIDIA Omniverse / BEHAVIOR-1K / conda terms the installer
   accepts on his behalf.
4. $15 RunPod cap go/no-go (exact amount above).
5. Confirm desk setup need not stay intact — SimFoundry uses the existing
   video; no rescan required.

## Verdict

Feasible and cheap in GPU dollars (~$7–11 expected), but credential/gated-
access latency, not money, is the critical path. Do not launch a pod until
blockers 1–2 are resolved, or the install clock burns waiting on approvals.

## Addendum 2026-12-23 — Gemini/HF checks, $10 cap

### Gemini key suitability
- Connected `custom.gemini` key verified read-only: model list returned
  (incl. gemini-3.5-flash, gemini-2.5-pro listed). Minimal
  gemini-3.5-flash call exited 0 (empty text at 16-token cap; retry hit
  transient 503 high demand). gemini-2.5-pro call failed NOT_FOUND:
  "no longer available to new users" — SimFoundry examples configure
  `s11_sim.vlm_model=gemini-2.5-pro`, so a model override (flash/latest)
  would be required and is untested in-pipeline.
- SimFoundry accepts `GEMINI_API_KEY` (AI Studio) instead of Vertex.
  However the connected key lives in Muse's secure vault and cannot be
  extracted into a RunPod env var. Dallas must supply a Gemini key via
  secure flow for pod use, or set up Vertex. Free-tier quota/rate limits
  for VLM image calls are unknown; billing may be needed.

### HF gated models — Dallas must approve each (no forms submitted)
- SAM3: https://huggingface.co/facebook/sam3 — form: name, DOB, country,
  affiliation; accept SAM License. Separate approval per repo.
- DINOv3 ViT-L/16: https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m
  — same Meta form, DINOv3 License, separate approval.
- RMBG-2.0: https://huggingface.co/briaai/RMBG-2.0 — form: name, email,
  company/org, website, Discord; agree BRIA privacy/terms, non-commercial
  use only (CC BY-NC 4.0); commercial use needs BRIA agreement.
- After approval: create Read token at https://huggingface.co/settings/tokens
  (fine-grained needs gated-repo read enabled), supply via secure flow.
- Local check: no HF token file in sandbox; HF account on record
  xxdallasxxxx; browser saved-login state not verified here.

### RunPod balance and cap
- API v2 exposes account/billing/pods but no balance field (verified:
  account 200, billing 200 total $19.44 last 30d, pods empty).
  Dallas reports balance $10.56 and approves **$10 cap** for SimFoundry.
- Fit plan: L40S ~$1.13/h incl. disk => hard timebox 8 h (~$9.04),
  terminate (not stop) at $9.50 spend or 8 h, whichever first; base
  estimate $6.80 fits, buffered $11.30 does not. Cheaper fallback:
  RTX 4090 low_vram ~$0.93/h, 10 h ~$9.30 fits cap with slower stage 7.
  Pre-download/approvals before pod clock; checkpoint outputs early.
- Still no launch until HF approvals + Gemini key for pod + terms clear.
