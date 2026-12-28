# -*- coding: utf-8 -*-
"""校验 content.py 并生成 site_data.json。"""
import json, re, sys, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content as CT

src = json.load(open(os.path.join(HERE, "source_data.json"), encoding="utf-8"))
organs = src["organs.json"]
by_name = {}
by_id = {}
for o in organs:
    by_name.setdefault(o["name"], o)
    by_id[o["id"]] = o
atlas = src["atlas.json"]
bonds_raw = src["bonds.json"]
scores_meta = src["scores.json"]

def clean(s):
    return re.sub(r"§.", "", s).strip()

def bond_short(tag):
    return tag.split(":")[-1]

BOND_COLORS = {
    "infected": "#d9726a", "nether": "#e07a4f", "giant": "#c9a227", "machine": "#67dbc1",
    "plant": "#7dd87d", "nature": "#9bc27a", "revolution": "#ff9d5c", "food": "#e0b169",
    "magic": "#b69bea", "factory": "#d4a05a", "relics": "#e7b45f", "ender": "#9a7bff", "rose": "#ff7eb6",
}
BOND_COST = {  # 哪些阈值是「代价」
    ("infected", 2): True, ("giant", 3): True, ("giant", 6): True, ("giant", 9): True,
    ("relics", 4): True, ("relics", 5): True,
}

bonds = []
bond_organs = {b["tag"]: set(b["organs"]) for b in bonds_raw}
for b in bonds_raw:
    sid = bond_short(b["tag"])
    thr = []
    for t in b["thresholds"]:
        txt = re.sub(r"^（\d+）", "", t["text"]).strip()
        thr.append([t["count"], txt, bool(BOND_COST.get((sid, t["count"]), False))])
    bonds.append({"id": sid, "name": b["name"], "color": BOND_COLORS[sid], "thr": thr, "size": len(b["organs"])})

organ_bonds = defaultdict(list)
for b in bonds_raw:
    sid = bond_short(b["tag"])
    for oid in b["organs"]:
        organ_bonds[oid].append(sid)

# ---------------- 收集使用到的器官 ----------------
used_names = []
def use(n):
    if n not in used_names:
        used_names.append(n)

for c in CT.TRIAGE["opts"]:
    use(c["k"])
use(CT.TRIAGE["secret"]["k"])
for cid, cor in CT.CORRIDORS.items():
    use(cor["icon"])
    for sc in cor["scenes"]:
        for op in sc["o"]:
            use(op["k"])
    for n in cor["suture"]["pool"]:
        use(n)
use("海晶王冠")

missing = [n for n in used_names if n not in by_name]
if missing:
    print("!! 缺失器官:", missing); sys.exit(1)

org_out = {}
for n in used_names:
    o = by_name[n]
    oid = o["id"]
    pos = atlas["map"].get(oid, [0, 0])
    eff = [clean(e) for e in (o.get("effectsResolved") or o.get("effects") or [])]
    eff = [e for e in eff if e][:3]
    flavor = "；".join(o.get("flavor") or [])
    org_out[oid] = {
        "n": o["name"], "g": o["group"], "r": o["rank"] if o["rank"] is not None else -1,
        "f": flavor, "e": eff,
        "s": {k.split(":")[-1]: v for k, v in (o.get("scores") or {}).items()},
        "x": pos[0], "y": pos[1],
    }

# ---------------- 转换 & 校验 ----------------
def conv_opt(op):
    out = {"k": by_name[op["k"]]["id"]}
    if op.get("to"):
        out["to"] = op["to"]
    if op.get("say"):
        out["say"] = op["say"]
    return out

corridors_out = {}
edges = set()
for cid, cor in CT.CORRIDORS.items():
    if cor["ending"] not in {e["id"] for e in CT.ENDINGS}:
        print("!! 未知结局", cid, cor["ending"]); sys.exit(1)
    scenes = []
    for sc in cor["scenes"]:
        opts = []
        for op in sc["o"]:
            co = conv_opt(op)
            if co.get("to") and co["to"] != cid:
                assert co["to"] in CT.CORRIDORS, (cid, co)
                edges.add((cid, co["to"]))
            opts.append(co)
        scenes.append({"t": sc["t"], "o": opts})
    corridors_out[cid] = {
        "name": cor["name"], "sub": cor["sub"], "color": cor["color"], "ending": cor["ending"],
        "icon": by_name[cor["icon"]]["id"], "motto": cor["motto"],
        "scenes": scenes,
        "suture": {"t": cor["suture"]["t"], "pool": [by_name[x]["id"] for x in cor["suture"]["pool"]]},
    }
    # 自检：不要有未转换的选项对
    for sc in scenes:
        assert len(sc["o"]) == 3, (cid, sc)

triage_out = {
    "title": CT.TRIAGE["title"], "text": CT.TRIAGE["text"],
    "opts": [conv_opt(c) for c in CT.TRIAGE["opts"]],
    "refuse": CT.TRIAGE["refuse"],
    "secret": conv_opt(CT.TRIAGE["secret"]),
}
# secret → king 走廊（虚拟）
corridors_out["king"] = {
    "name": "王座", "sub": "王不见王", "color": "#5fd0e6", "ending": "king",
    "icon": by_name["海晶王冠"]["id"], "motto": "海晶王冠只认一个主人。王不见王。",
    "scenes": [{"t": CT.KING["scenes"][0]["t"], "o": []}],
    "suture": {"t": "", "pool": []},
    "hidden": True,
}
edges.add(("nature", "giant")); edges.add(("rot", "giant"))

print("岔路（科室→科室）:")
for e in sorted(edges):
    print("  ", CT.CORRIDORS[e[0]]["name"], "→", CT.CORRIDORS[e[1]]["name"] if e[1] in CT.CORRIDORS else e[1])

# ---------------- 模拟器 ----------------
def bonds_of(chest):
    cnt = defaultdict(int)
    for oid in chest:
        for b in organ_bonds.get(oid, []):
            cnt[b] += 1
    return dict(cnt)

def evaluate(chest):
    cnt = bonds_of(chest)
    cnt["_len"] = len(chest)
    if any(o["n"] == "海晶王冠" for o in [org_out[x] for x in chest]):
        return "king", cnt
    eid = CT.bond_eval(cnt)
    return eid, cnt

STARTERS = [by_name[c["k"]]["id"] if False else None for c in []]
counts = defaultdict(int)
maxes = defaultdict(int)
examples = {}
total = 0

def finish(chest, path):
    global total
    total += 1
    eid, cnt = evaluate(chest)
    counts[eid] += 1
    if eid not in examples:
        examples[eid] = (list(chest), list(path), dict(cnt))

def dfs_suture(chest, route, path):
    cor = corridors_out[route]
    # 缝上
    finish(chest, path + ["缝合"])
    for oid in cor["suture"]["pool"]:
        if oid in chest:
            continue
        dfs_suture_done(chest + [oid], route, path + [org_out[oid]["n"]])

def dfs_suture_done(chest, route, path):
    finish(chest, path)

def dfs_scene(chest, route, ci, path):
    if len(chest) >= 7:
        dfs_suture(chest, route, path)
        return
    cor = corridors_out[route]
    if ci >= len(cor["scenes"]):
        dfs_suture(chest, route, path)
        return
    sc = cor["scenes"][ci]
    any_opt = False
    for op in sc["o"]:
        oid = op["k"]
        if oid in chest:
            continue
        any_opt = True
        nxt_route = op.get("to", route)
        nxt_ci = 0 if nxt_route != route else ci + 1
        dfs_scene(chest + [oid], nxt_route, nxt_ci, path + [org_out[oid]["n"]])
    if not any_opt:
        dfs_suture(chest, route, path)

def dfs_suture(chest, route, path):
    finish(chest, path + ["缝合"])
    for oid in corridors_out[route]["suture"]["pool"]:
        if oid in chest:
            continue
        finish(chest + [oid], path + [org_out[oid]["n"]])

# 分诊台入口
for op in triage_out["opts"]:
    oid = op["k"]
    dfs_scene([oid], op["to"], 0, [org_out[oid]["n"]])
# 拒绝 → 空胸腔
finish([], ["转身离开"])
# 隐藏：王座
king_id = by_name["海晶王冠"]["id"]
assert evaluate([king_id])[0] == "king", "海晶王冠没有结算到王不见王"
counts["king"] = 1
examples["king"] = ([king_id], ["（戳了机械眼三下）", "海晶王冠", "戴上它"], {"king": 1})

print("\n总路径数:", total)
names = {e["id"]: e["name"] for e in CT.ENDINGS}
for e in CT.ENDINGS:
    eid = e["id"]
    print(f"  {e['no']:02d} {e['name']:<8} {counts.get(eid,0):5d} 条路径  条件: {e['cond']}")
unreach = [e["name"] for e in CT.ENDINGS if counts.get(e["id"], 0) == 0 and e["id"] != "empty"]
if unreach:
    print("!! 不可达结局:", unreach)

print("\n各结局示例路径:")
for e in CT.ENDINGS:
    ex = examples.get(e["id"])
    if ex:
        print(f"  [{e['name']}] " + " → ".join(ex[1]))
        print("      羁绊:", {k: v for k, v in ex[2].items() if k != "_len"})

# 连通性：从 starter 可达的所有走廊
reach = set(o["to"] for o in triage_out["opts"])
changed = True
adj = defaultdict(set)
for a, b in edges:
    adj[a].add(b)
while changed:
    changed = False
    for c in list(reach):
        for d in adj[c]:
            if d not in reach:
                reach.add(d); changed = True
print("\n可达科室:", sorted(reach))
print("不可达科室:", sorted(set(CT.CORRIDORS) - reach))

# ---------------- 写出 ----------------
score_names = {k.split(":")[-1]: {"n": v.get("name", k), "d": clean(v.get("desc", ""))} for k, v in scores_meta.items()}
site = {
    "organs": org_out,
    "organBonds": {k: v for k, v in organ_bonds.items() if k in org_out},
    "bonds": bonds,
    "endings": CT.ENDINGS,
    "endingPriority": CT.ENDING_PRIORITY,
    "corridors": corridors_out,
    "triage": triage_out,
    "refuse": CT.REFUSE,
    "king_scene": CT.KING["scenes"][0],
    "sutureDefault": CT.SUTURE_TEXT_DEFAULT,
    "scoreNames": score_names,
    "atlas": {"cols": atlas["cols"], "rows": atlas["rows"], "cell": atlas["cell"]},
    "edges": sorted([list(e) for e in edges]),
}
out = os.path.join(HERE, "site_data.json")
json.dump(site, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("\n写出", out, os.path.getsize(out), "bytes;", "器官数", len(org_out))