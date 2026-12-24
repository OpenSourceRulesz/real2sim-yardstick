"""Author desk scene in RoboSimStudio (agent-assisted, not automatic conversion).
Condition A: blind estimates.json. Condition B: GT manifest values.
Writes canonical scene JSON + settle result per condition."""
import json, pathlib, sys
import robosimstudio as rss

ROOT = pathlib.Path(__file__).resolve().parent.parent
IDS = {"keyboard": "desk_002_akai_mpk_mini", "bottle": "desk_003_water_bottle",
       "hat": "desk_004_hat", "box": "desk_005_translucent_box"}

def spec_a():
    e = json.load(open(ROOT/"results/robosimstudio/condition_a/estimates.json"))
    d = e["desk"]; W = d["width_m"]
    items = []
    for it in e["items"]:
        dm = it["dimensions_m"]
        along = dm.get("length_along_desk") or dm.get("length_brim_to_crown")
        across = dm.get("width_across_desk") or dm.get("width")
        items.append(dict(name=it["name"], dims=[across, along, dm["height"]],
                          mass=it["mass_kg"],
                          x_across=W - it["centre_position_m"]["y_from_front_edge"],
                          y_along=it["centre_position_m"]["x_from_end_A"]))
    return [d["width_m"], d["length_m"], d["height_m"]], items

def spec_b():
    m = json.load(open(ROOT/"ground_truth/desk_20261223_manifest.json"))
    pos = m["scene"]["positions_on_desk_m"]["value"]
    desk, items = None, []
    for o in m["objects"]:
        if o["object_id"] == "desk_001":
            desk = o["dimensions_m"]["value"]; continue
        p = pos[o["object_id"]]
        items.append(dict(name=o["object_id"], dims=o["dimensions_m"]["value"],
                          mass=o["mass_kg"]["value"], x_across=p[0], y_along=p[1]))
    return desk, items

def build(cond, desk, items):
    W, L, H = desk
    scene = rss.Scene(cell="void", physics=rss.MUJOCO_500HZ)
    scene.add(rss.slab(name="desk_top", half=(L/2, W/2, 0.01), at=(0, 0, -0.01)))
    refs = {}
    for it in items:
        dx, dy, dz = it["dims"]
        at = (it["y_along"] - L/2, it["x_across"] - W/2, dz/2 + 0.001)
        if "bottle" in it["name"]:
            spec = rss.cylinder(name=it["name"], radius=dx/2, half_height=dz/2,
                                at=at, mass=it["mass"], friction=0.5)
        else:
            spec = rss.box(name=it["name"], half=(dy/2, dx/2, dz/2),
                           at=at, mass=it["mass"], friction=0.5)
        refs[it["name"]] = scene.add(spec)
    sim = scene.build(device="cpu")
    sim.run(150).sync()
    out = {"condition": cond, "desk_dims_m": desk, "items": []}
    for it in items:
        p = refs[it["name"]].position
        out["items"].append({**it, "settled_rss_position": list(p),
                             "settled_y_along": p[0] + L/2,
                             "settled_x_across": p[1] + W/2,
                             "settled_z_centre": p[2]})
    # canonical scene for compare_to_ground_truth (x=width,y=along,z=height)
    canon = {"objects": [{"object_id": "desk_001", "dimensions_m": desk, "mass_kg": None}]}
    key = {"Akai MPK mini keyboard": "keyboard", "water bottle": "bottle",
           "hat/cap": "hat", "translucent box": "box"}
    for it in items:
        oid = IDS.get(key.get(it["name"], ""), it["name"])
        canon["objects"].append({"object_id": oid, "dimensions_m": it["dims"],
                                 "mass_kg": it["mass"]})
    d = ROOT/f"results/robosimstudio/condition_{cond}"
    d.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(d/"scene_result.json", "w"), indent=1)
    json.dump(canon, open(d/"canonical_scene.json", "w"), indent=1)
    print(cond, json.dumps(out, indent=1))

if __name__ == "__main__":
    build("a", *spec_a())
    build("b", *spec_b())
