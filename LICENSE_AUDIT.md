# License audit — Real2Sim physics yardstick (Stage 8)

**Date:** 2026-12-22. **Status:** internal audit note, not legal advice.
Nothing published, pushed, purchased, or credentialed for this audit.
Local clones were read where they exist; otherwise vendor/project pages
as cited. Commercial systems in §3 are **reported, not used**: no account
was created, no trial started, no API called for this audit.

**How to read this:** "Use in yardstick" = running/evaluating locally and
publishing measurements about the system. Redistribution of the system's
own code/assets is a separate question and is flagged where it differs.

## 1. Open components actually used or planned

| Component | License (as verified) | Verified from | Use in yardstick | Caveats |
|---|---|---|---|---|
| R2S2R code (InSpatio) | Apache-2.0; one Blender inspection script dual-licensed Apache-2.0 OR GPL-3.0-or-later | Local clone `~/workspace/r2s2r-test/repo` (HEAD 4a076bb): `LICENSE`, `NOTICE`, README license line | Run converter, publish measurements: permitted under Apache-2.0 with notice retention | Third-party components keep their own terms (`THIRD_PARTY.md` in repo). Notable: Isaac Sim / Omniverse Kit under NVIDIA terms (user-installed, never bundled); Blender GPL-2.0-or-later (external tool); pyAgxArm + python-can LGPL-3.0-only (PiPER station, not used here); FFmpeg builds in imageio-ffmpeg wheels GPL (check before redistributing any wheel/image); StarVLA MIT with additional attribution language in NOTICE |
| R2S2R object packages (1,218) | CC BY 4.0 | Repo README, pointing to Hugging Face dataset license file | Evaluate objects, publish measurements/derived tables with attribution | Attribution required. CC BY covers the packages as released; it does not clear trademarks in depicted products |
| HiFiScenes dataset | Apache-2.0 (plain, per local `LICENSE` file in the first-look download) | `~/workspace/goals/world-model-contribution/hidden_files/hifiscenes-first-look/LICENSE` (full Apache-2.0 text); HF dataset page is gated ("request access… agree to the dataset license and terms of use") | Evaluate released scenes locally, publish measurements | Access is gated and per-account; the HF gate text suggests terms beyond the bare Apache file may apply at download time — **flagged: re-read the gate terms before downloading more scenes or redistributing any scene data.** Dataset version not pinned locally (repo still moving Dec 2026); pin revision + hash before citing. Apache-2.0 on the dataset does not clear trademarks/likenesses in scanned interiors |
| SuperDex (Project SuperDex, Meta) first-party code | Apache-2.0 | Local clone `~/workspace/project_superdex`: root `LICENSE`, README license section | Run engine, publish measurements: permitted | See §2 — assets, mesh CLI, and third-party components differ |
| SuperDex assets + documentation | CC BY 4.0 except where otherwise noted | Repo README license section | Use with attribution where CC BY applies | "Except where otherwise noted" is load-bearing — see §2 for non-commercial hand assets |
| Genesis (genesis-world) | Apache-2.0 (source code) | GitHub repo `Genesis-Embodied-AI/genesis-world` license field + README "License and Acknowledgments" (checked via web 2026-12-22); local version genesis-world 1.5.0 | Run engine, publish measurements | Bundled/acknowledged upstream projects retain their own licenses; check the acknowledgments list before redistributing Genesis itself or assets shipped with it. **Flagged: per-asset licenses for any example scenes/meshes used in figures were not audited** |
| MuJoCo | Apache-2.0 | GitHub repo `google-deepmind/mujoco` license field + README (checked via web 2026-12-22); local version 4.1.0 | Run engine, publish measurements | MuJoCo Menagerie robot models are a separate repo with per-model licenses — not used here; audit separately if a Menagerie model enters a figure or release |
| YCB Object and Model Set | CC BY 4.0 (data; updated from CC BY-NC in 2023 per AWS Open Data listing) | AWS Registry of Open Data `ycb-benchmarks` license field (checked via web 2026-12-22) | Use published mass/dimensions as ground truth, cite Calli et al. 2015 | Attribution + citation required. Derived datasets differ (e.g. DexYCB data CC BY-NC 4.0, toolkit GPL-3.0 — not used here). YCB publishes no friction values. Pin which table edition is used (RAM 2015 vs early arXiv values differ — see `GROUND_TRUTH.md`) |

## 2. SuperDex third-party caveats (detail)

Verified in the local clone (`~/workspace/project_superdex`, stable branch,
HEAD 6ea0823 per Stage 0 audit):

- **`superdex_mesh_cli` is GPLv3** (its own `LICENSE`), because it uses
  OCCT and CGAL. It is optional and standalone. Yardstick implication:
  using it as a separate tool is fine; do not vendor/link its code into
  anything released under a permissive license, and do not redistribute
  it without GPL obligations. The Stage 5 controls used
  superdex-physics/robotics wheels, not the mesh CLI — keep it that way
  or record the dependency explicitly.
- **Non-commercial / academic-only third-party assets exist in-repo.**
  README states this plainly. Confirmed examples:
  - Allegro Hand assets (`assets/bots/hands/allegro_v5/`,
    `superdex_physics/assets/allegro/`): Wonik Robotics Asset License —
    non-commercial research/educational/evaluation/internal use only;
    commercial use needs Wonik's prior written permission.
  - Tesollo DG-5F hand assets (`assets/bots/hands/dg5f_long/`,
    `dg5f_short/`): Tesollo 3D Asset License — simulation/visualization
    and academic/non-commercial research permitted; physical
    manufacturing/3D printing and commercial-hardware reverse engineering
    prohibited; visible attribution required in public distribution,
    documentation, and demonstrations.
  - Yardstick implication: do not use these hand assets in yardstick
    scenes/figures. If a future stage needs a hand model, pick one whose
    license file has been read, and record it here.
- **Third-party license families in-repo** (README list): Apache-2.0,
  BSD-2/3-Clause, BSL-1.0, CC-BY-4.0, CC0-1.0, GPL-3.0-or-later,
  LGPL-2.1 with OCCT exception, LGPL-3.0-or-later, MIT, MPL-2.0,
  SIL OFL-1.1, HDF5, libpng, public-domain, zlib, Zstandard, and
  component-specific commercial/asset terms. Authoritative texts are the
  per-component `LICENSE`/`NOTICE` files (e.g.
  `superdex_mesh_cli/thirdparty_licenses/`,
  `superdex_studio/thirdparty_licenses/`,
  `superdex_physics_debugger/thirdparty_licenses/`).
  Yardstick implication: running the published wheels locally and
  publishing measurements is unaffected; redistributing SuperDex code,
  wheels, or assets as part of a yardstick release would require a
  per-component pass and is **not** cleared by this audit.

## 3. Commercial systems — reported terms status, not used

No system in this section has been run for the yardstick. Terms below are
as reported on vendor pages / secondary coverage checked 2026-12-22.
**Benchmarking/publication clauses in the full Terms of Service were not
read for any of these** — that read is a hard prerequisite before any of
them enters the yardstick, because comparative-benchmark restrictions,
output-ownership terms, and non-commercial plan limits all bear directly
on publishing measurements.

| System | Access / pricing as reported | Output rights as reported | Status for yardstick |
|---|---|---|---|
| Proxima-1 (SpAItial) | Free plan (one-time starter credits, ~900–1,060 reported; sources differ), Standard $49.99/mo (7,500 credits), Pro $99.99/mo (15,000 credits); 1 credit = $0.01; Proxima-1 = 500 credits/scan-minute, 5,000-credit (10 min) minimum; API 5,000 + 1/frame; 30-day trial on eligible new Standard/Pro with payment card on file, auto-renewing. Sources: docs.spaitial.ai/billing/credits-and-plans, spaitial.ai/pricing | Free and Standard: **non-commercial use only**. Pro: commercial use rights. Trial nuances: Standard trial stays non-commercial; Pro trial commercial permission becomes permanent on paid conversion (ToS clauses 6.4 / 20.9 as referenced in docs). Exports (MuJoCo MJCF, Isaac USD, URDF, segmented GLB) at 0 credits | **Not used.** Blockers before use: (1) Dallas decision on trial/card — a card + auto-renewal is a spend commitment, outside current authorization; (2) read full ToS for benchmarking/comparative-publication and output-ownership terms; (3) ground truth ready first, so credits are not spent on an unscoreable capture. Note starter credits alone do not cover one Proxima-1 minimum (5,000) |
| Vega (Niantic Spatial) | Announced 2026-12-08. Available through custom integrations / waitlist; general availability planned Jan 2027; no public pricing, no released weights, no public API/demo found | Unknown — no public license terms found | **Not used; not currently accessible** to this project. Revisit only if GA terms publish. (Separate: Niantic real-to-sim sample USDZ environments on Hugging Face under CC BY 4.0 were mentioned in one secondary source — **flagged unverified**, and samples are not Vega output) |
| Martel (World Labs) | Published 2026-12-21 as a research exploration: browser demos + technical report; no API, no pricing, no weights/code, no release date | No terms to evaluate — nothing to license | **Not used; nothing to use.** Revisit if an API/product ships |
| Atlas (World Labs) | Full release 2026-11-12; developer API with prepaid credits (1,000 credits = $1 reported; splat reconstruction refined 5,000 credits/$5, draft 500 credits reported). Rate card can change; some task prices only in developer platform | As reported by a secondary guide summarizing the ToS: paid customers own outputs and may use them commercially; free/trial outputs personal, non-commercial. Credit expiry reports conflict (billing page: no expiry; ToS: API credits valid one year) | **Not used in this project** (an Atlas API key exists via secure slot from earlier work; no credential was used for this audit). Blockers before use: Dallas credential/spend approval per item; read current ToS directly (ownership, benchmarking, credit expiry) rather than relying on the secondary summary. Note Atlas output is splats/mesh — no separated physics bodies — so its yardstick role would be geometry/appearance only |

## 4. Rules this audit sets for the yardstick

1. Publish measurements, not other people's assets: yardstick releases
   contain evaluator code, canonical scenes authored here, and result
   tables. R2S2R packages (CC BY), HiFiScenes scenes (Apache-2.0 +
   gated-access terms), YCB data (CC BY), and SuperDex assets (mixed)
   are referenced by ID/hash with attribution, not vendored.
2. No SuperDex non-commercial hand assets (Wonik Allegro, Tesollo DG-5F)
   in any yardstick scene, figure, or video. No `superdex_mesh_cli`
   code in any permissively licensed release.
3. No commercial-system numbers until that system's full ToS has been
   read for benchmarking/publication/output terms **and** Dallas has
   approved the account/spend step for that system specifically.
4. Pin versions before citing: R2S2R HEAD, HiFiScenes dataset revision +
   scene hash, SuperDex version, Genesis/MuJoCo versions, YCB table
   edition. License terms attach to a version, not a project name.
5. Attribution block in any write-up: R2S2R (Apache-2.0 code, CC BY 4.0
   objects), HiFiScenes (Apache-2.0), SuperDex (Apache-2.0 code,
   CC BY 4.0 assets where applicable), Genesis (Apache-2.0), MuJoCo
   (Apache-2.0), YCB / Calli et al. 2015 (CC BY 4.0).

## 5. Unverified items

- HiFiScenes HF gate terms beyond the Apache-2.0 file (not re-read;
  access was granted earlier under Dallas's account).
- Genesis bundled example-asset licenses (not audited).
- Proxima-1 / Atlas full ToS benchmarking and publication clauses
  (not read; pricing/plan facts are from vendor docs pages, output-rights
  facts for Atlas from a secondary summary).
- Vega terms (none public found). Martel terms (no product).
- Niantic CC BY 4.0 sample environments (single secondary mention).
- Starter-credit count for SpAItial Free plan (900 vs 1,060 in different
  sources; immaterial — either is below one Proxima-1 minimum).
