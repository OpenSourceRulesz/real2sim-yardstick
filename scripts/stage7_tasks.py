#!/usr/bin/env python3
"""Stage 7 — reproducible task analysis + small CEM release-controller study.

Scope, honestly:
  * Analytic/lightweight task models (drop/push/stack/place/articulated)
    where a planner/controller uses a *model* parameter and is executed in a
    *reference* analytic world with seeded process noise. This measures task
    consequence of metadata error under stated assumptions. It is NOT
    accuracy vs a real object and NOT engine contact behaviour.
  * Re-analysis of existing SuperDex planner/policy episode JSONs
    (~/workspace/yardstick/{planner_ab,policy_ab}.json and the
    policy-randomization follow-up), with Wilson + bootstrap intervals the
    original reports lacked.
  * A cheap *surrogate* CEM rerun: drift/sink/tilt per stiffness world are
    extracted from the measured scripted-policy episodes, then CEM is rerun
    on that surrogate comparing mean / worst-case / CVaR / gate objectives.
    This is a small CEM release controller on a surrogate — not RL, not a
    VLA, not sim2real, and not an engine rerun (engine episodes cost
    ~12 s each; 4 objectives x 8 seeds x CEM would be hours). The gap is
    stated in the report.

Stdlib only. Fixed seeds everywhere; paired initial conditions/noise across
model variants and policies (common random numbers).
Outputs: results/stage7_tasks/*.json, reports/STAGE7_TASKS.md
"""
from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "stage7_tasks"
YARD = Path.home() / "workspace" / "yardstick"
POLRAND = Path.home() / "workspace" / "proactivity" / "policy-randomization-20261222"
G = 9.81
SEED = 20261222


# ---------------------------------------------------------------- statistics
def wilson(k: int, n: int, z: float = 1.959964) -> list[float]:
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def bootstrap_mean_ci(values, seed: int, reps: int = 2000) -> list[float]:
    """Percentile bootstrap CI for the mean. Degenerate (all-equal) input
    returns a point interval — callers must flag that, it is not certainty."""
    vals = list(values)
    if not vals:
        return [float("nan"), float("nan")]
    if len(set(vals)) == 1:
        return [vals[0], vals[0]]
    rng = random.Random(seed)
    n = len(vals)
    means = sorted(statistics.fmean(rng.choices(vals, k=n)) for _ in range(reps))
    return [means[int(0.025 * reps)], means[min(reps - 1, int(0.975 * reps))]]


def summarize(errors, successes, seed: int) -> dict:
    errors = list(errors)
    k, n = sum(1 for s in successes if s), len(successes)
    return {
        "n": n, "success_k": k, "success_rate": k / n if n else None,
        "success_wilson95": wilson(k, n),
        "error_mean": statistics.fmean(errors) if errors else None,
        "error_mean_bootstrap95": bootstrap_mean_ci(errors, seed),
        "error_median": statistics.median(errors) if errors else None,
        "error_max": max(errors) if errors else None,
        "error_degenerate": len(set(errors)) == 1,
    }


def _clip(x, lo, hi):
    return max(lo, min(hi, x))


# ------------------------------------------------------------- analytic tasks
# Each task: paired trials generated once; every model variant is executed on
# the identical trials. "exact" is the control (model == reference nominal).
def task_drop(n=240, seed=SEED + 1):
    """Choose drop height to hit a target bounce: h = target / e_model^2
    (capped 600 mm), executed bounce = e_trial^2 * h, e_ref nominal 0.40."""
    rng = random.Random(seed)
    trials = [{"target_mm": rng.uniform(10, 50),
               "e_trial": _clip(rng.gauss(0.40, 0.02), 0.30, 0.50)}
              for _ in range(n)]
    cells = {}
    for name, e_model in [("exact_e0.40", 0.40), ("low_e0.30", 0.30),
                          ("high_e0.50", 0.50)]:
        errs, succ, signed = [], [], []
        for t in trials:
            h = min(t["target_mm"] / e_model**2, 600.0)
            bounce = t["e_trial"]**2 * h
            errs.append(abs(bounce - t["target_mm"]))
            signed.append(bounce - t["target_mm"])
            succ.append(errs[-1] <= 10.0)
        cells[name] = {**summarize(errs, succ, seed),
                       "signed_error_mean_mm": statistics.fmean(signed)}
    return {"task": "drop", "unit": "mm bounce error", "success": "|bounce-target|<=10mm",
            "reference": "e=0.40 nominal, per-trial e~N(0.40,0.02) clipped",
            "initial_conditions": "target bounce U[10,50]mm, paired across models",
            "seed": seed, "cells": cells}


def task_push(n=240, seed=SEED + 2):
    """Choose push speed to slide to a target: v=sqrt(2*mu_model*g*target),
    executed slide = target * mu_model/mu_trial, mu_ref nominal 0.50.
    Friction here is an assumed reference value for sensitivity analysis —
    per EVALUATOR_SPEC it is never inferred from video."""
    rng = random.Random(seed)
    trials = [{"target_mm": rng.uniform(150, 500),
               "mu_trial": _clip(rng.gauss(0.50, 0.03), 0.35, 0.65)}
              for _ in range(n)]
    cells = {}
    for name, mu_model in [("exact_mu0.50", 0.50), ("low_mu0.35", 0.35),
                           ("high_mu0.65", 0.65)]:
        errs, succ, signed = [], [], []
        for t in trials:
            slide = t["target_mm"] * mu_model / t["mu_trial"]
            errs.append(abs(slide - t["target_mm"]))
            signed.append(slide - t["target_mm"])
            succ.append(errs[-1] <= 25.0)
        cells[name] = {**summarize(errs, succ, seed),
                       "signed_error_mean_mm": statistics.fmean(signed)}
    return {"task": "push", "unit": "mm slide error", "success": "|slide-target|<=25mm",
            "reference": "mu=0.50 nominal, per-trial mu~N(0.50,0.03) clipped (assumed, sensitivity only)",
            "initial_conditions": "target slide U[150,500]mm, paired across models",
            "seed": seed, "cells": cells}


def task_stack(n=240, seed=SEED + 3):
    """Centre a stacked box's CoM over a 120x120mm support: controller shifts
    by -CoM_model; reference CoM offset is (+30,-10)mm. Placement noise
    N(0,12mm) per axis. Success = stable (CoM projection inside support)
    AND centred (|CoM projection| <= 25mm)."""
    rng = random.Random(seed)
    com_ref = (30.0, -10.0)
    trials = [{"noise": (rng.gauss(0, 12), rng.gauss(0, 12))} for _ in range(n)]
    cells = {}
    for name, com_model in [("exact_com", com_ref), ("zero_com_assumed", (0.0, 0.0)),
                            ("double_com_assumed", (60.0, -20.0))]:
        errs, succ, stable, margins = [], [], [], []
        for t in trials:
            px = t["noise"][0] + com_ref[0] - com_model[0]
            py = t["noise"][1] + com_ref[1] - com_model[1]
            err = math.hypot(px, py)
            is_stable = abs(px) <= 60 and abs(py) <= 60
            errs.append(err); stable.append(is_stable)
            margins.append(min(60 - abs(px), 60 - abs(py)))
            succ.append(is_stable and err <= 25.0)
        cells[name] = {**summarize(errs, succ, seed),
                       "stable_rate": statistics.fmean(stable),
                       "stability_margin_mean_mm": statistics.fmean(margins)}
    return {"task": "stack", "unit": "mm CoM-projection offset",
            "success": "stable and |CoM projection|<=25mm",
            "reference": "CoM offset (+30,-10)mm, support half-width 60mm",
            "initial_conditions": "placement noise N(0,12mm)/axis, paired",
            "seed": seed, "cells": cells}


def task_articulated(n=240, seed=SEED + 4):
    """Open a hinge to a target angle. Reference limit 100deg; controller
    commands min(target, model_limit). Over-estimating the limit drives the
    joint into its hard stop (failure even if final angle is close).
    Stiction noise N(0,2deg). Targets above 100deg are infeasible in the
    reference world; feasible-only rates are reported alongside."""
    rng = random.Random(seed)
    trials = [{"target_deg": rng.uniform(20, 130),
               "initial_deg": rng.uniform(0, 20),
               "noise_deg": rng.gauss(0, 2)} for _ in range(n)]
    cells = {}
    for name, model_limit in [("exact_limit100", 100.0), ("under_limit80", 80.0),
                              ("over_limit130", 130.0)]:
        errs, succ, hard = [], [], []
        feas_errs, feas_succ = [], []
        for t in trials:
            cmd = min(t["target_deg"], model_limit)
            hit = cmd > 100.0
            final = min(cmd, 100.0) + t["noise_deg"]
            err = abs(final - t["target_deg"])
            ok = err <= 5.0 and not hit
            errs.append(err); succ.append(ok); hard.append(hit)
            if t["target_deg"] <= 100.0:
                feas_errs.append(err); feas_succ.append(ok)
        cells[name] = {**summarize(errs, succ, seed),
                       "hard_stop_rate": statistics.fmean(hard),
                       "feasible_only": summarize(feas_errs, feas_succ, seed + 9)}
    return {"task": "articulated", "unit": "deg final-angle error",
            "success": "|final-target|<=5deg and no hard-stop hit",
            "reference": "hinge limit 100deg, stiction N(0,2deg)",
            "initial_conditions": "target U[20,130]deg, initial U[0,20]deg, paired",
            "seed": seed, "cells": cells}


# ------------------------------------------- existing engine data re-analysis
def load_existing():
    planner = json.loads((YARD / "planner_ab.json").read_text())
    policy = json.loads((YARD / "policy_ab.json").read_text())
    base = json.loads((POLRAND / "base_eval.json").read_text())
    dr = json.loads((POLRAND / "eval_dr.json").read_text())
    diag = json.loads((POLRAND / "diag_quarter.json").read_text())
    train_dr = json.loads((POLRAND / "train_dr.json").read_text())
    return planner, policy, base, dr, diag, train_dr


WORLD_LABEL = {None: "rigid", 5000.0: "hybrid_E5e3", 50000.0: "hybrid_E5e4",
               500000.0: "hybrid_E5e5"}


def reanalyse_planner(planner):
    """Open-loop planner trials grouped by world (pooled masses) and by
    world x mass. NOTE: planner xy_error_mm is vs target and therefore
    includes the deliberate release offset; drift-from-release is the
    execution error. Both are reported, labelled."""
    out = {}
    rows = [r for r in planner if not r["closed_loop"]]
    groups = {}
    for r in rows:
        groups.setdefault(WORLD_LABEL[r["E"]], []).append(r)
        groups.setdefault(f"{WORLD_LABEL[r['E']]}_m{int(r['mass_kg'])}kg", []).append(r)
    for name, rs in sorted(groups.items()):
        drift = [math.hypot((r["final_center_m"][0] - r["release_center_m"][0]) * 1000,
                            (r["final_center_m"][2] - r["release_center_m"][2]) * 1000)
                 for r in rs]
        out[name] = {
            "xy_vs_target": summarize([r["xy_error_mm"] for r in rs],
                                      [r["task_success"] for r in rs], SEED + 11),
            "drift_from_release_mm": summarize(drift, [d <= 10 for d in drift], SEED + 12),
            "z_error_mean_mm": statistics.fmean(r["z_error_mm"] for r in rs),
            "pose3d_mean_mm": statistics.fmean(r["pose_error_3d_mm"] for r in rs),
            "strict_success_k": sum(1 for r in rs if r["strict_success"]),
            "loose_success_k": sum(1 for r in rs if r["task_success"]),
        }
    return out


def policy_cells(policy, base, dr, diag):
    """policy name -> world label -> episode rows, from all three sources."""
    cells = {}

    def add(pol, world, rows):
        world = (world.replace("E5e+03", "E5e3").replace("E5e+04", "E5e4")
                      .replace("E5e+05", "E5e5"))
        cells.setdefault(pol, {})[world] = rows

    add("trained_rigid", "rigid", policy["eval_rigid_in_rigid"])
    add("trained_rigid", "hybrid_E5e3", policy["eval_rigid_in_hybrid"])
    add("trained_hybrid_E5e3", "rigid", policy["eval_hybrid_in_rigid"])
    add("trained_hybrid_E5e3", "hybrid_E5e3", policy["eval_hybrid_in_hybrid"])
    add("scripted", "rigid", policy["eval_scripted_in_rigid"])
    add("scripted", "hybrid_E5e3", policy["eval_scripted_in_hybrid"])
    add("identity", "rigid", policy["eval_identity_in_rigid"])
    add("identity", "hybrid_E5e3", policy["eval_identity_in_hybrid"])
    name_map = {"trained_rigid": "trained_rigid", "trained_hybrid": "trained_hybrid_E5e3",
                "scripted": "scripted", "identity": "identity"}
    for key, rows in base["evals"].items():
        pol, _, world = key.partition("_in_")
        add(name_map[pol], world.replace("hybrid_E", "hybrid_E"), rows)
    for key, rows in dr["evals"].items():
        if key.startswith("randomized_elite_mean"):
            add("randomized_elite_mean", key.split("_in_")[1], rows)
    for key, rows in diag["evals"].items():
        add("diag_quarter_bias", key.split("_in_")[1], rows)
    return cells


def reanalyse_policy(cells, z_baseline_mm):
    out = {}
    for pol, worlds in sorted(cells.items()):
        out[pol] = {}
        for world, rows in sorted(worlds.items()):
            xy = [r["xy_error_mm"] for r in rows]
            z = [r["z_error_mm"] for r in rows]
            tilt = [r["final_tilt_deg"] for r in rows]
            d3_raw = [math.hypot(a, b) for a, b in zip(xy, z)]
            d3_cal = [math.hypot(a, b - z_baseline_mm) for a, b in zip(xy, z)]
            out[pol][world] = {
                "xy": summarize(xy, [a <= 10 and t <= 10 for a, t in zip(xy, tilt)], SEED + 13),
                "xy25_tilt10_k": sum(1 for a, t in zip(xy, tilt) if a <= 25 and t <= 10),
                "z_mean_mm": statistics.fmean(z),
                "tilt_mean_deg": statistics.fmean(tilt),
                "d3_raw_mean_mm": statistics.fmean(d3_raw),
                "d3_raw_le25_k": sum(1 for d in d3_raw if d <= 25),
                "d3_cal_mean_mm": statistics.fmean(d3_cal),
                "d3_cal_le25_k": sum(1 for d in d3_cal if d <= 25),
            }
    return out


def world_params_from_scripted(cells, planner):
    """Drift vector (horizontal x,z in the Y-up engine frame), sink and tilt
    per world, from scripted-policy episodes (release at target, so
    final-target is pure execution drift)."""
    target = planner[0]["target_center_m"]
    params = {}
    for world, rows in cells["scripted"].items():
        drift_x = statistics.fmean((r["final_center_m"][0] - target[0]) * 1000 for r in rows)
        drift_z = statistics.fmean((r["final_center_m"][2] - target[2]) * 1000 for r in rows)
        params[world] = {
            "drift_mm": [drift_x, drift_z],
            "sink_mm": statistics.fmean(r["z_error_mm"] for r in rows),
            "tilt_deg": statistics.fmean(r["final_tilt_deg"] for r in rows),
            "n_episodes": len(rows),
            "xy_spread_mm": max(r["xy_error_mm"] for r in rows)
                            - min(r["xy_error_mm"] for r in rows),
        }
    return params


def task_place(world_params, n=240, seed=SEED + 5):
    """Place on the cushion: controller bias = -drift assumed from one world,
    executed in each world (drift/sink measured from scripted episodes),
    placement noise N(0,3mm)/axis, release offsets U[-60,60]mm fully
    corrected (k=1) so they cancel — stated, not hidden. Success reported
    for XY<=10, raw 3D<=25 (vs undeformed target) and calibrated 3D<=25
    (sink relative to rigid resting baseline)."""
    rng = random.Random(seed)
    trials = [{"offset": (rng.uniform(-60, 60), rng.uniform(-60, 60)),
               "noise": (rng.gauss(0, 3), rng.gauss(0, 3))} for _ in range(n)]
    z_base = world_params["rigid"]["sink_mm"]
    cells = {}
    for assumed in ["rigid", "hybrid_E5e3", "hybrid_E5e4", "hybrid_E5e5"]:
        bias = [-d for d in world_params[assumed]["drift_mm"]]
        for world, wp in world_params.items():
            errs, succ, succ_raw, succ_cal = [], [], [], []
            for t in trials:
                ex = bias[0] + wp["drift_mm"][0] + t["noise"][0]
                ez = bias[1] + wp["drift_mm"][1] + t["noise"][1]
                xy = math.hypot(ex, ez)
                errs.append(xy)
                succ.append(xy <= 10)
                succ_raw.append(math.hypot(xy, wp["sink_mm"]) <= 25)
                succ_cal.append(math.hypot(xy, wp["sink_mm"] - z_base) <= 25)
            s = summarize(errs, succ, seed)
            s["d3_raw_le25"] = {"k": sum(succ_raw), "rate": statistics.fmean(succ_raw),
                                "wilson95": wilson(sum(succ_raw), n)}
            s["d3_cal_le25"] = {"k": sum(succ_cal), "rate": statistics.fmean(succ_cal),
                                "wilson95": wilson(sum(succ_cal), n)}
            s["sink_mm"] = wp["sink_mm"]
            cells[f"assume_{assumed}_in_{world}"] = s
    return {"task": "place", "unit": "mm XY error",
            "success": "XY<=10mm (3D raw/calibrated <=25mm also reported)",
            "reference": "drift/sink measured from scripted SuperDex episodes per world; "
                         "noise N(0,3mm)/axis assumed",
            "initial_conditions": "release offset U[-60,60]mm/axis, fully corrected (k=1), paired",
            "seed": seed, "cells": cells}


# ------------------------------------------------- surrogate CEM policy study
# Surrogate outcome for theta=[k,bx,bz] (h fixed 20mm: release-height effect
# is unidentified in the extracted data, so it is not invented):
#   final_xy_vec = (1-k)*offset - k*sensor_noise + bias + drift_world
#                  + action_noise
#   sink/tilt    = world values (+ tilt noise at eval)
TRAIN_WORLDS = ["rigid", "hybrid_E5e3", "hybrid_E5e4", "hybrid_E5e5"]
E_OF = {"hybrid_E5e3": 5e3, "hybrid_E5e4": 5e4, "hybrid_E5e5": 5e5}


def interp_world(world_params, e_value):
    """Log-E linear interpolation/extrapolation of drift/sink/tilt between
    measured hybrid worlds. Extrapolation is flagged by the caller."""
    pts = sorted((E_OF[w], world_params[w]) for w in E_OF)
    if e_value <= pts[0][0]:
        (e0, p0), (e1, p1) = pts[0], pts[1]
    elif e_value >= pts[-1][0]:
        (e0, p0), (e1, p1) = pts[-2], pts[-1]
    else:
        for (e0, p0), (e1, p1) in zip(pts, pts[1:]):
            if e0 <= e_value <= e1:
                break
    f = (math.log10(e_value) - math.log10(e0)) / (math.log10(e1) - math.log10(e0))
    return {"drift_mm": [p0["drift_mm"][i] + f * (p1["drift_mm"][i] - p0["drift_mm"][i])
                         for i in range(2)],
            "sink_mm": p0["sink_mm"] + f * (p1["sink_mm"] - p0["sink_mm"]),
            "tilt_deg": p0["tilt_deg"] + f * (p1["tilt_deg"] - p0["tilt_deg"])}


def surrogate_xy(theta, offset, drift, sensor_noise=(0, 0), action_noise=(0, 0)):
    k, bx, bz = theta
    ex = (1 - k) * offset[0] - k * sensor_noise[0] + bx + drift[0] + action_noise[0]
    ez = (1 - k) * offset[1] - k * sensor_noise[1] + bz + drift[1] + action_noise[1]
    return math.hypot(ex, ez)


def objective_value(name, per_world_errors):
    """Lower is better. per_world_errors: list (per world) of error lists."""
    flat = [e for errs in per_world_errors for e in errs]
    if name == "mean":
        return statistics.fmean(flat)
    if name == "worst_case":
        return max(statistics.fmean(errs) for errs in per_world_errors)
    if name == "cvar80":
        s = sorted(flat, reverse=True)
        m = max(1, math.ceil(0.2 * len(s)))
        return statistics.fmean(s[:m])
    if name == "gate":
        return (statistics.fmean(max(0.0, e - 10.0) for e in flat)
                + 0.01 * statistics.fmean(flat))
    raise ValueError(name)


def cem_train(objective, world_params, train_offsets, seed,
              pop=32, gens=15, elite_n=8):
    """CEM on the surrogate. Scripted theta injected as candidate 0 of gen 0.
    Final policy = best-so-far candidate by training objective (retained
    across generations), NOT the last elite mean; elite mean is returned as
    a diagnostic because prior work used it and it discarded the best
    candidate ever seen."""
    rng = random.Random(seed)
    mean, std = [1.0, 0.0, 0.0], [0.08, 6.0, 6.0]
    clip = [(0.7, 1.3), (-25, 25), (-25, 25)]
    best_theta, best_val = None, float("inf")
    log = []
    for gen in range(gens):
        cands = []
        for i in range(pop):
            if gen == 0 and i == 0:
                theta = [1.0, 0.0, 0.0]
            else:
                theta = [_clip(rng.gauss(mean[j], std[j]), *clip[j]) for j in range(3)]
            per_world = [[surrogate_xy(theta, off, world_params[w]["drift_mm"])
                          for off in train_offsets] for w in TRAIN_WORLDS]
            val = objective_value(objective, per_world)
            cands.append((val, theta))
            if val < best_val:
                best_val, best_theta = val, list(theta)
        cands.sort(key=lambda c: c[0])
        elites = [c[1] for c in cands[:elite_n]]
        log.append({"gen": gen, "best_objective": cands[0][0],
                    "best_so_far_objective": best_val})
        mean = [statistics.fmean(e[j] for e in elites) for j in range(3)]
        std = [max(statistics.pstdev([e[j] for e in elites]), floor)
               for j, floor in enumerate([0.01, 0.5, 0.5])]
    return {"theta_best_so_far": best_theta, "train_objective_best_so_far": best_val,
            "theta_elite_mean_final": mean, "log": log}


def make_eval_episodes(world_params, seed=SEED + 21, n_offsets=40):
    """Held-out suite: new offsets U[-70,70]mm; worlds = measured 4 +
    interpolated E=1.5e4/1.5e5 + extrapolated E=2e3 (flagged). Paired
    sensor/action/tilt noise per episode, reused for every policy."""
    rng = random.Random(seed)
    offsets = [(rng.uniform(-70, 70), rng.uniform(-70, 70)) for _ in range(n_offsets)]
    worlds = {w: (world_params[w], "measured") for w in TRAIN_WORLDS}
    worlds["hybrid_E1.5e4_interp"] = (interp_world(world_params, 1.5e4), "interpolated")
    worlds["hybrid_E1.5e5_interp"] = (interp_world(world_params, 1.5e5), "interpolated")
    worlds["hybrid_E2e3_extrap"] = (interp_world(world_params, 2e3), "extrapolated")
    episodes = []
    for wname, (wp, kind) in worlds.items():
        for off in offsets:
            episodes.append({
                "world": wname, "kind": kind, "offset": off,
                "drift_mm": wp["drift_mm"], "sink_mm": wp["sink_mm"],
                "tilt_deg": wp["tilt_deg"],
                "sensor_noise": (rng.gauss(0, 5), rng.gauss(0, 5)),
                "action_noise": (rng.gauss(0, 3), rng.gauss(0, 3)),
                "tilt_noise": rng.gauss(0, 0.3),
            })
    return episodes


def eval_theta(theta, episodes, z_base, noise="both"):
    """noise: clean | sensor | action | both."""
    rows = []
    for ep in episodes:
        sn = ep["sensor_noise"] if noise in ("sensor", "both") else (0, 0)
        an = ep["action_noise"] if noise in ("action", "both") else (0, 0)
        xy = surrogate_xy(theta, ep["offset"], ep["drift_mm"], sn, an)
        tilt = ep["tilt_deg"] + (ep["tilt_noise"] if noise != "clean" else 0)
        rows.append({"world": ep["world"], "kind": ep["kind"], "xy_mm": xy,
                     "tilt_deg": tilt,
                     "succ_xy10_tilt10": xy <= 10 and tilt <= 10,
                     "succ_d3_raw25": math.hypot(xy, ep["sink_mm"]) <= 25 and tilt <= 10,
                     "succ_d3_cal25": math.hypot(xy, ep["sink_mm"] - z_base) <= 25
                                      and tilt <= 10})
    return rows


def aggregate_eval(rows_list, seed):
    """Pool episode rows from several policies (seeds). Pooled Wilson is
    descriptive: rows share initial conditions across seeds, so they are not
    independent trials — per-seed rates are reported in the caller."""
    rows = [r for rows in rows_list for r in rows]
    out = {"xy": summarize([r["xy_mm"] for r in rows],
                           [r["succ_xy10_tilt10"] for r in rows], seed)}
    for key in ("succ_d3_raw25", "succ_d3_cal25"):
        k = sum(1 for r in rows if r[key])
        out[key] = {"k": k, "n": len(rows), "rate": k / len(rows),
                    "wilson95": wilson(k, len(rows))}
    per_world = {}
    for w in sorted({r["world"] for r in rows}):
        wr = [r for r in rows if r["world"] == w]
        per_world[w] = {"n": len(wr), "xy_mean_mm": statistics.fmean(r["xy_mm"] for r in wr),
                        "succ_xy10_rate": statistics.fmean(r["succ_xy10_tilt10"] for r in wr)}
    out["per_world"] = per_world
    out["worst_world_xy_mean_mm"] = max(v["xy_mean_mm"] for v in per_world.values())
    return out


def policy_study(world_params, cells, train_dr):
    z_base = world_params["rigid"]["sink_mm"]
    rng = random.Random(SEED + 20)
    train_offsets = [(rng.uniform(-60, 60), rng.uniform(-60, 60)) for _ in range(8)]
    episodes = make_eval_episodes(world_params)
    heldout = [e for e in episodes if e["kind"] in ("interpolated", "extrapolated")]
    measured_new = [e for e in episodes if e["kind"] == "measured"]

    objectives = {}
    for obj in ("mean", "worst_case", "cvar80", "gate"):
        runs = [cem_train(obj, world_params, train_offsets, SEED + 100 + s)
                for s in range(8)]
        thetas = [r["theta_best_so_far"] for r in runs]
        entry = {
            "seeds": list(range(8)), "pop": 32, "gens": 15,
            "thetas_best_so_far": thetas,
            "theta_mean": [statistics.fmean(t[j] for t in thetas) for j in range(3)],
            "train_objective_per_seed": [r["train_objective_best_so_far"] for r in runs],
            "elite_mean_thetas_diagnostic": [r["theta_elite_mean_final"] for r in runs],
        }
        for label, eps in (("heldout_stiffness", heldout),
                           ("measured_worlds_new_offsets", measured_new)):
            for noise in ("clean", "sensor", "action", "both"):
                rows = [eval_theta(t, eps, z_base, noise) for t in thetas]
                agg = aggregate_eval(rows, SEED + 30)
                agg["per_seed_succ_xy10_rate"] = [
                    statistics.fmean(r["succ_xy10_tilt10"] for r in rs) for rs in rows]
                entry[f"{label}_{noise}"] = agg
        # elite-mean diagnostic on the headline condition only
        rows = [eval_theta(r["theta_elite_mean_final"], heldout, z_base, "both")
                for r in runs]
        entry["heldout_stiffness_both_elite_mean_diagnostic"] = aggregate_eval(rows, SEED + 31)
        objectives[obj] = entry

    # Reference policies from prior work, same paired held-out episodes.
    refs = {
        "scripted": [1.0, 0.0, 0.0],
        "diag_quarter_bias": [1.0, 1.7712793304309766, 3.2034649886943707],
        "randomized_elite_mean_prior": [1.021899669896647, -2.1374235344101122,
                                        -1.352213151990471],
        "trained_hybrid_E5e3_prior": [1.035786467995435, 7.0851173217239065,
                                      12.813859954777483],
        "trained_rigid_prior": [0.9873842983125654, -0.8788317904594741,
                                -0.7359330865066113],
    }
    reference = {}
    for name, theta in refs.items():
        reference[name] = {"theta_k_bx_bz": theta}
        for label, eps in (("heldout_stiffness", heldout),
                           ("measured_worlds_new_offsets", measured_new)):
            for noise in ("clean", "both"):
                reference[name][f"{label}_{noise}"] = aggregate_eval(
                    [eval_theta(theta, eps, z_base, noise)], SEED + 32)

    return {
        "label": "small CEM release controller on a measured-drift surrogate; "
                 "not RL/VLA/sim2real and not an engine rerun",
        "surrogate": "final_xy = (1-k)*offset - k*sensor_noise + bias + drift_world "
                     "+ action_noise; sink/tilt per world; h fixed 20mm "
                     "(release-height effect unidentified in source data)",
        "world_params_measured": world_params,
        "train_worlds": TRAIN_WORLDS, "train_offsets_mm": train_offsets,
        "heldout_worlds": ["hybrid_E1.5e4_interp", "hybrid_E1.5e5_interp",
                           "hybrid_E2e3_extrap (extrapolated, lower trust)"],
        "eval_offsets": "40 new offsets U[-70,70]mm, seed fixed, paired across policies",
        "noise": "sensor N(0,5mm)/axis on observed offset; action N(0,3mm)/axis "
                 "on release; tilt N(0,0.3deg)",
        "success": "XY<=10mm & tilt<=10deg; raw 3D<=25mm vs undeformed target; "
                   "calibrated 3D<=25mm with sink relative to rigid baseline "
                   f"{z_base:.2f}mm",
        "best_so_far": "final policy is the best candidate ever evaluated under "
                       "the training objective (scripted injected gen 0), "
                       "retained across generations; elite-mean reported only "
                       "as diagnostic",
        "prior_dr_best_ever": train_dr.get("best_ever"),
        "objectives": objectives,
        "reference_policies": reference,
    }


# ------------------------------------------------------------------- report
def fmt_rate(s):
    lo, hi = s["success_wilson95"]
    return f"{s['success_k']}/{s['n']} ({s['success_rate']:.2f}, 95% CI {lo:.2f}–{hi:.2f})"


def fmt_err(s, unit="mm"):
    lo, hi = s["error_mean_bootstrap95"]
    deg = " [degenerate: all errors identical]" if s.get("error_degenerate") else ""
    return f"{s['error_mean']:.2f} {unit} (boot 95% CI {lo:.2f}–{hi:.2f}, max {s['error_max']:.2f}){deg}"


def write_report(tasks, planner_re, policy_re, study, world_params):
    L = []
    L.append("# Stage 7 — Task analysis + small CEM release-controller objectives")
    L.append("")
    L.append("> **SIMULATOR OPTIMIZATION RESULT — measured-drift surrogate.** "
             "The policy-objective numbers in this report come from optimizing a "
             "small CEM release controller on a surrogate built from measured "
             "SuperDex drift/sink. They are not real-world performance, not RL, "
             "not a VLA, and not sim-to-real evidence. Engine confirmation in "
             "SuperDex (336 episodes, ~/workspace/proactivity/"
             "engine-confirmation-20261222/REPORT.md) REVERSED the surrogate "
             "headline -- see correction at end of this report -- and is "
             "still simulator-only.")
    L.append("2026-12-22. Script `scripts/stage7_tasks.py` (stdlib only, fixed seeds, "
             "paired initial conditions). Raw: `results/stage7_tasks/*.json`. "
             "No publish/push/spend/credentials.")
    L.append("")
    L.append("**Honest scope.** Drop/push/stack/articulated are analytic reference "
             "models: a controller plans with a model parameter and is executed in a "
             "reference world with seeded process noise. They measure task consequence "
             "of metadata error under stated assumptions — not accuracy vs a real "
             "object, not engine contact. Place and the policy study reuse measured "
             "SuperDex drift/sink from prior episodes. The policy rerun is a **small "
             "CEM release controller on a measured-drift surrogate — not RL, not a "
             "VLA, not sim2real, and not an engine rerun** (engine episodes ~12 s "
             "each make 4 objectives × 8 seeds × CEM an hours-long run; that engine "
             "confirmation (now run, correction at end) was the stated gap). No ground truth for chair/bag; "
             "friction/restitution/E remain assumed or templated, never inferred.")
    L.append("")
    L.append("## Analytic tasks (n=240 paired trials per cell)")
    for t in tasks:
        if t["task"] == "place":
            continue
        L.append(f"\n### {t['task']} — success: {t['success']}")
        L.append(f"Reference: {t['reference']}. ICs: {t['initial_conditions']}.")
        L.append("\n| model | success (Wilson 95%) | mean error (bootstrap 95%) | extra |")
        L.append("|---|---|---|---|")
        for name, c in t["cells"].items():
            extra = ""
            if "signed_error_mean_mm" in c:
                extra = f"signed mean {c['signed_error_mean_mm']:+.2f} mm"
            if "stable_rate" in c:
                extra = (f"stable {c['stable_rate']:.2f}, margin mean "
                         f"{c['stability_margin_mean_mm']:.1f} mm")
            if "hard_stop_rate" in c:
                f = c["feasible_only"]
                extra = (f"hard-stop {c['hard_stop_rate']:.2f}; feasible-only "
                         f"{fmt_rate(f)}")
            unit = "deg" if t["task"] == "articulated" else "mm"
            L.append(f"| {name} | {fmt_rate(c)} | {fmt_err(c, unit)} | {extra} |")
    # place matrix
    place = next(t for t in tasks if t["task"] == "place")
    L.append(f"\n### place (cushion, measured drift/sink) — success: {place['success']}")
    L.append(f"Reference: {place['reference']}. ICs: {place['initial_conditions']}.")
    L.append("\n| assumed drift | executed world | XY success | mean XY err | "
             "3D raw ≤25 | 3D calibrated ≤25 | sink mm |")
    L.append("|---|---|---|---|---|---|---|")
    for key, c in place["cells"].items():
        assumed, world = key[len("assume_"):].split("_in_")
        L.append(f"| {assumed} | {world} | {fmt_rate(c)} | {fmt_err(c)} | "
                 f"{c['d3_raw_le25']['rate']:.2f} | {c['d3_cal_le25']['rate']:.2f} | "
                 f"{c['sink_mm']:.1f} |")
    L.append("\nRaw 3D success is dominated by sink vs the undeformed target "
             "(baseline defect from PLANNER_AB: even the rigid world rests "
             "≈15 mm low); calibrated 3D removes that resting offset and is the "
             "comparable criterion. A release-XY policy cannot fix sink.")
    # existing planner
    L.append("\n## Existing planner episodes re-analysed (SuperDex, open loop)")
    L.append("Planner `xy_error_mm` is vs target and includes the deliberate release "
             "offset; drift-from-release is the execution error. n=12/world pooled "
             "over masses (n=4 per mass in JSON) — intervals are correspondingly wide.")
    L.append("\n| world | loose success | strict k | drift-from-release mean (boot CI) | "
             "z mean mm | 3D mean mm |")
    L.append("|---|---|---|---|---|---|")
    for name, c in planner_re.items():
        if "_m" in name:
            continue
        L.append(f"| {name} | {fmt_rate(c['xy_vs_target'])} | {c['strict_success_k']}/12 | "
                 f"{fmt_err(c['drift_from_release_mm'])} | {c['z_error_mean_mm']:.1f} | "
                 f"{c['pose3d_mean_mm']:.1f} |")
    # existing policy
    L.append("\n## Existing policy episodes re-analysed (n=6 offsets/cell)")
    L.append("Wilson intervals at n=6 are wide by construction: 6/6 is "
             f"{wilson(6,6)[0]:.2f}–1.00 and 0/6 is 0.00–{wilson(0,6)[1]:.2f}; "
             "prior 0/6-vs-6/6 claims should be read with that uncertainty. "
             "Scripted/diag rows are deterministic across offsets, so their "
             "bootstrap CIs are degenerate point intervals, not certainty.")
    L.append("\n| policy | world | XY≤10 & tilt≤10 | mean XY err | z mean | "
             "3D raw ≤25 k/6 | 3D cal ≤25 k/6 |")
    L.append("|---|---|---|---|---|---|---|")
    for pol, worlds in policy_re.items():
        for world, c in worlds.items():
            L.append(f"| {pol} | {world} | {fmt_rate(c['xy'])} | {fmt_err(c['xy'])} | "
                     f"{c['z_mean_mm']:.1f} | {c['d3_raw_le25_k']} | {c['d3_cal_le25_k']} |")
    # surrogate study
    L.append("\n## Surrogate CEM objective comparison (the rerun)")
    L.append(f"Surrogate: {study['surrogate']}. Train worlds {study['train_worlds']} × "
             "8 fixed offsets, CEM pop 32 × 15 gens, 8 seeds/objective, scripted "
             "theta injected at gen 0, **best-so-far candidate retained** as the "
             "final policy (elite-mean only as diagnostic). Held-out: interpolated "
             "E=1.5e4/1.5e5 and extrapolated E=2e3 (lower trust) stiffness, 40 new "
             "offsets U[−70,70] mm, sensor noise N(0,5 mm) + action noise "
             "N(0,3 mm) unless stated. Pooled Wilson over 8 seeds × 120 episodes "
             "is descriptive — seeds share ICs, so per-seed rate range is given.")
    L.append("\nMeasured world parameters extracted from scripted episodes:")
    L.append("\n| world | drift mm (x,z) | sink mm | tilt deg | n |")
    L.append("|---|---|---|---|---|")
    for w, wp in world_params.items():
        L.append(f"| {w} | ({wp['drift_mm'][0]:+.2f}, {wp['drift_mm'][1]:+.2f}) | "
                 f"{wp['sink_mm']:.2f} | {wp['tilt_deg']:.2f} | {wp['n_episodes']} |")
    L.append("\n### Policy metric definitions and units (read before the numbers)")
    L.append("\n| Metric | Definition | Units | Better | Interval |")
    L.append("|---|---|---|---|---|")
    L.append("| XY≤10 success rate (e.g. held-out 0.46, CVaR80 0.62) | fraction of episodes with final XY error ≤10 mm and tilt ≤10 deg | dimensionless proportion in [0,1] (not mm, not %) | higher | Wilson 95% on pooled k/n; pooled seeds share ICs so descriptive, per-seed range also given |")
    L.append("| mean XY err | mean final horizontal distance from target centre | mm | lower | bootstrap 95% CI for the mean |")
    L.append("| worst-world mean XY | largest per-world mean XY error among held-out worlds | mm | lower | point value (per-world means in JSON) |")
    L.append("| 3D raw ≤25 rate | fraction with sqrt(XY^2+sink^2) ≤25 mm vs undeformed target | dimensionless proportion | higher | Wilson 95% in JSON |")
    L.append("| 3D cal ≤25 rate | as raw, sink measured relative to rigid resting baseline (-15.42 mm) | dimensionless proportion | higher | Wilson 95% in JSON |")
    L.append("| theta [k,bx,bz] | release controller gain k (dimensionless), bias bx/bz | k dimensionless; bx,bz in mm | n/a | mean over 8 CEM seeds |")
    L.append("| sink | final centre height minus undeformed-target centre height | mm (negative = below target) | closer to 0 | measured per world |")
    L.append("\n### Held-out stiffness, sensor+action noise (headline condition)")
    L.append("\n| objective | theta mean [k,bx,bz] | XY≤10 success pooled | per-seed rate "
             "range | mean XY err | worst-world mean XY | 3D raw ≤25 | 3D cal ≤25 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for obj, e in study["objectives"].items():
        a = e["heldout_stiffness_both"]
        rates = a["per_seed_succ_xy10_rate"]
        th = e["theta_mean"]
        L.append(f"| {obj} | [{th[0]:.3f}, {th[1]:+.2f}, {th[2]:+.2f}] | "
                 f"{fmt_rate(a['xy'])} | {min(rates):.2f}–{max(rates):.2f} | "
                 f"{fmt_err(a['xy'])} | {a['worst_world_xy_mean_mm']:.2f} mm | "
                 f"{a['succ_d3_raw25']['rate']:.2f} | {a['succ_d3_cal25']['rate']:.2f} |")
    L.append("\nReference policies on identical held-out episodes (single theta, n=120):")
    L.append("\n| policy | XY≤10 success | mean XY err | worst-world mean XY | "
             "3D raw ≤25 | 3D cal ≤25 |")
    L.append("|---|---|---|---|---|---|")
    for name, e in study["reference_policies"].items():
        a = e["heldout_stiffness_both"]
        L.append(f"| {name} | {fmt_rate(a['xy'])} | {fmt_err(a['xy'])} | "
                 f"{a['worst_world_xy_mean_mm']:.2f} mm | {a['succ_d3_raw25']['rate']:.2f} | "
                 f"{a['succ_d3_cal25']['rate']:.2f} |")
    L.append("\n### Noise ablation (held-out stiffness, pooled XY≤10 rate / mean XY mm)")
    L.append("\n| objective | clean | sensor only | action only | both | "
             "elite-mean diagnostic (both) |")
    L.append("|---|---|---|---|---|---|")
    for obj, e in study["objectives"].items():
        cells = []
        for noise in ("clean", "sensor", "action", "both"):
            a = e[f"heldout_stiffness_{noise}"]["xy"]
            cells.append(f"{a['success_rate']:.2f} / {a['error_mean']:.2f}")
        d = e["heldout_stiffness_both_elite_mean_diagnostic"]["xy"]
        cells.append(f"{d['success_rate']:.2f} / {d['error_mean']:.2f}")
        L.append(f"| {obj} | " + " | ".join(cells) + " |")
    L.append("\n### Measured worlds, new offsets, sensor+action noise")
    L.append("\n| objective | XY≤10 success pooled | mean XY err | worst-world mean XY |")
    L.append("|---|---|---|---|")
    for obj, e in study["objectives"].items():
        a = e["measured_worlds_new_offsets_both"]
        L.append(f"| {obj} | {fmt_rate(a['xy'])} | {fmt_err(a['xy'])} | "
                 f"{a['worst_world_xy_mean_mm']:.2f} mm |")
    ob = study["objectives"]
    def rate(obj, key):
        return ob[obj][key]["xy"]["success_rate"]
    L.append(f"""
## Verdict / gaps
- Analytic tasks: exact-model control succeeds at the noise-limited rate
  (drop 0.99, push 0.77, stack 0.88, articulated feasible-only 1.00);
  biased restitution/friction/CoM/joint-limit models degrade success in the
  direction and rough magnitude the closed-form error predicts (e.g. ±30%
  friction error: push 0.77 → 0.00; ignoring CoM offset: stack 0.88 → 0.26,
  while stability itself stays ≈1.00 — the failure is centring, not tipping;
  over-estimated joint limit has identical angle error to exact and is caught
  only by the hard-stop criterion). That validates task sensitivity to
  metadata error, nothing about any real converter.
- Place/policy: XY precision is drift-compensation; sink is not fixable by a
  release-XY controller, so 3D gates mostly re-measure sink: calibrated-3D
  success on held-out stiffness is ≈0.33 for every objective and reference
  policy because interpolated/extrapolated sink alone exceeds the 25 mm gate
  in 2 of 3 held-out worlds. Report XY, raw 3D, and calibrated 3D separately
  — never a combined score.
- Objectives (simulator optimization on measured-drift surrogate): mean reward replicates the prior engine DR failure
  — it learns ≈no bias and held-out XY≤10 success rate (dimensionless proportion, higher is better) is
  {rate('mean','heldout_stiffness_both'):.2f}, no better than scripted.
  Worst-case and CVaR80 learn the compromise bias (bz≈+5.6 mm) and raise
  held-out success to {rate('worst_case','heldout_stiffness_both'):.2f} /
  {rate('cvar80','heldout_stiffness_both'):.2f} with lower mean XY error,
  but cost measured-world success
  ({rate('mean','measured_worlds_new_offsets_both'):.2f} mean-objective vs
  {rate('worst_case','measured_worlds_new_offsets_both'):.2f} worst-case).
  The gate objective is the middle path: held-out
  {rate('gate','heldout_stiffness_both'):.2f}, measured-world
  {rate('gate','measured_worlds_new_offsets_both'):.2f}, lowest measured-world
  mean XY error. Sensor noise (5 mm) hurts more than action noise (3 mm) in
  every objective. Best-so-far retention removes the prior elite-mean defect
  (best candidate ever seen was the injected scripted theta, then discarded);
  here elite-mean diagnostic ≈ best-so-far, because CEM on the deterministic
  surrogate converges tightly — the retention rule matters when it doesn't.
- Gaps: no engine rerun of the new objectives (cost), no release-height
  effect (unidentified in source data), extrapolated E=2e3 world is
  log-linear extrapolation, drift assumed offset-independent (supported by
  deterministic scripted rows, not proven for all offsets), one chair/scene,
  authored masses, assumed friction/E, no ground truth, no real robot.
  This is a small CEM release controller study — not RL/VLA/sim2real.
- **ENGINE CONFIRMATION CORRECTION (2026-12-22, supersedes surrogate
  headline above):** 336 SuperDex episodes (scripted/mean/worst_case/gate
  theta_mean policies, 7 worlds incl. held-out E=1.5e4/1.5e5 and
  extrapolated E=2e3, 12 paired draws/world, same noise) reversed the
  surrogate ranking: held-out XY<=10 success rate (dimensionless
  proportion, higher better) worst_case 12/36 = 0.33 vs mean 19/36 = 0.53
  (surrogate claimed 0.62 vs 0.46); measured worlds worst_case 23/48 =
  0.48 vs mean 32/48 = 0.67; gate held-out 16/36 = 0.44. Mechanism:
  surrogate interpolated drift log-linearly in stiffness; real drift is
  not log-linear (E=1.5e4 engine drift z -3.4 mm vs surrogate -6.3 mm;
  E=2e3 -28.7 vs -16.8 mm), so the compromise bias was calibrated for a
  held-out world that does not exist. Worst-case still helps the soft
  E=5e3 world (8/12, 7.2 mm vs mean 6/12, 11.3 mm). CVaR80 not rerun
  (theta within 0.15 mm of worst_case). Corrected claim: objective
  choice is not settled; whether the soft-world trade is worth it
  depends on the real parameter value -- a measurement question.
  Full report/raw: ~/workspace/proactivity/engine-confirmation-20261222/
  (REPORT.md, summary.json, results_<policy>.json). Numbers verified
  against raw episode JSONs 2026-12-22.

## Reproduce
```
cd ~/workspace/real2sim-yardstick
python3 scripts/stage7_tasks.py
python3 -m unittest discover -s tests -v
```
""")
    (ROOT / "reports" / "STAGE7_TASKS.md").write_text("\n".join(L) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    planner, policy, base, dr, diag, train_dr = load_existing()
    cells = policy_cells(policy, base, dr, diag)
    world_params = world_params_from_scripted(cells, planner)
    z_base = world_params["rigid"]["sink_mm"]

    tasks = [task_drop(), task_push(), task_stack(), task_articulated(),
             task_place(world_params)]
    planner_re = reanalyse_planner(planner)
    policy_re = reanalyse_policy(cells, z_base)
    study = policy_study(world_params, cells, train_dr)

    def dump(name, obj):
        (OUT / name).write_text(json.dumps(obj, indent=2) + "\n")

    dump("analytic_tasks.json", {t["task"]: t for t in tasks})
    dump("planner_reanalysis.json", planner_re)
    dump("policy_reanalysis.json", policy_re)
    dump("policy_objectives_surrogate.json", study)
    dump("summary.json", {
        "stage": 7, "seed": SEED,
        "analytic_tasks": {t["task"]: {k: {"n": c["n"], "success_rate": c["success_rate"],
                                           "success_wilson95": c["success_wilson95"],
                                           "error_mean": c["error_mean"]}
                                       for k, c in t["cells"].items()}
                           for t in tasks},
        "policy_objectives_heldout_both": {
            obj: {"theta_mean": e["theta_mean"],
                  "xy_success_rate": e["heldout_stiffness_both"]["xy"]["success_rate"],
                  "xy_mean_mm": e["heldout_stiffness_both"]["xy"]["error_mean"],
                  "worst_world_xy_mean_mm":
                      e["heldout_stiffness_both"]["worst_world_xy_mean_mm"]}
            for obj, e in study["objectives"].items()},
        "label": study["label"],
    })
    write_report(tasks, planner_re, policy_re, study, world_params)
    print("wrote", OUT, "and reports/STAGE7_TASKS.md")
    for t in tasks:
        print(t["task"], {k: round(c["success_rate"], 3) for k, c in t["cells"].items()
                          if t["task"] != "place"})
    for obj, e in study["objectives"].items():
        a = e["heldout_stiffness_both"]
        print(obj, "theta_mean", [round(x, 3) for x in e["theta_mean"]],
              "heldout succ", round(a["xy"]["success_rate"], 3),
              "mean_xy", round(a["xy"]["error_mean"], 2),
              "worst_world", round(a["worst_world_xy_mean_mm"], 2))


if __name__ == "__main__":
    main()
