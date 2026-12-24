# SimFoundry desk score — 2026-12-24 (one capture, modified config)

Config: SimFoundry commit 9e34ebe, video-only desk orbit, **modified Gemini
config** (VLM/detection gemini-3.5-flash + whitelist patch), shipped image
model gemini-3-pro-image on paid Tier-1 key. Raw output frozen before scoring:
`results/simfoundry_retry/raw_output/desk_simfoundry_raw.tgz` sha256
`c75b0a1c57f1ed158c03061759ebf8b466ad53480a035e66c8132d0f849d9d55`
(170 MB, stages 3–12, excl. s1_video frames).

Pipeline: stages 1b–4 earlier; resume stage 5 (4m57s) → 6/7/8 per object →
11 URDF → 12 physics all completed for 5 objects. **Stage 13 USD import
failed twice**: `og_asset_import` SIGSEGV on clear_water_bottle, persists
after libXt/libGLU apt fix. No USD scene; URDF/metadata scoreable.

## Separation
5 objects found: keyboard, cap, box, bottle (all 4 scored items) + white
robotic arm (excluded clutter, correctly separated). Desk itself not an
object. No merges/splits among scored items.

## Dimensions (sorted bbox, mm) and mass vs measured manifest
| object | dim errors (mm) | mass pred vs GT | mass err |
|---|---|---|---|
| keyboard | +45.9 / +18.3 / +24.6 | 0.75 vs 0.8845 kg | −15.2% |
| cap (rigid) | +71.1 / +23.8 / +114.7 | 0.10 vs 0.0567 kg | +76.4% |
| clear box | +30.1 / +30.8 / +2.3 | 0.22 vs 0.1673 kg | +31.5% |
| bottle | +18.4 / +6.4 / +5.8 | 0.54 vs 0.5625 kg | −4.0% |

All dimensions overestimated; cap height 172 mm vs 57 mm as-sits (rigid
hard case, as predicted).

## Positions (long-axis relative spacing, s12 poses)
Order correct: bottle → keyboard → cap → box. Spacings overestimated:
bottle→keyboard 272 vs 232 mm, keyboard→cap 208 vs 152 mm, cap→box
273 vs 245 mm; bottle→box span 753 vs 629 mm (+20% scale stretch).
Sideways positions provisional reference only, not scored. Friction
(0.4–0.5 authored), CoM/inertia/restitution not scoreable (no GT).

## Cost / state
Est. cumulative RunPod ≈ $6.15 (cap flag $8.50, not imminent) + Gemini
paid image calls from Dallas's $10. Pod o98guzs40mce98 + volume 83dob8euon
**not terminated** per Dallas instruction; pod still billing $0.59/h.
One-capture case only; no general converter-accuracy claim.
