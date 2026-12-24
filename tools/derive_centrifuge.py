#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离心机粉形态核定（REQUIREMENTS 第 4 节 / 第 8 节）。

对 datasource 中 Mode 1、2 的每个材料，用 RecEx 配方导出
(~/workspace/gtnh-recipe-web/recipes-gt.json) 逐材料核定：
离心机是否存在以该材料 dustImpure / dustPure 为输入的配方。

方法（沿用 check_minerals.py 的已验证口径，并修正其 base 映射的已知问题）：
  1. en Name -> 中文 base 映射：以 datasource NameZh 的核心名在 RecEx 全部
     base 中做精确核心匹配（归一化括号/后缀）；route-totals.json 的映射
     仅在核心精确一致时采信（其 base 字段对若干 BW 矿物记录的是母材料，
     如 Agardite*->铁、Arsenopyrite->砷，不可直接用）；包含关系命中的
     一律记 anomaly。个别材料走 OVERRIDES 显式映射（理由见表内注释）。
  2. 由 base 找到粉碎/洗净形态中文名，再从研磨机配方输出中“发现”该材料
     的含杂粉 / 洁净粉中文名（粉基名可能与矿基名不同，不靠拼凑；
     软矿/矿砂的粉名无“粉”后缀，如 含杂滑石，故不要求后缀）。
  3. 查离心机配方输入是否包含发现到的粉名。
  4. 独立交叉校验（不经过中文桥）：
     - GT++ 物品 uN 形如 miscutils:dustImpure{Name} / dustPure{Name}，
       若它是离心机输入，则该材料对应形态直接判真；
     - 直接构造候选粉名（NameZh 核心与 base 核心，带/不带“粉”后缀）
       若命中离心机输入但未被研磨机链发现，记 anomaly 并采信直接证据。

输出：tools/centrifuge-expected.json
  { "materials": { Name: {mode, namezh, base, base_how,
                          impure_dusts, pure_dusts,
                          dustImpure: bool, dustPure: bool,
                          centrifuge_impure_recipes: int,
                          centrifuge_pure_recipes: int} },
    "anomalies": [ ... ] }
"""
import json, re, collections, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser("~/workspace/gtnh-recipe-web/recipes-gt.json")
ROUTE_TOTALS = os.path.expanduser("~/workspace/mineral-dict-check/route-totals.json")
OUT = os.path.join(REPO, "tools", "centrifuge-expected.json")

# datasource 中文名与 RecEx 实际形态名不一致的材料（RecEx 为准；差异本身
# 作为数据问题记入 anomalies 供上报，不改 datasource）。
OVERRIDES = {
    # datasource NameZh 作 菱铁矿(X)，RecEx 中无此名；实际形态为 钇砷铜矿(X)
    "AgarditeCd": "钇砷铜矿（Cd）",
    "AgarditeLa": "钇砷铜矿（La）",
    "AgarditeNd": "钇砷铜矿（Nd）",
    "AgarditeY": "钇砷铜矿（Y）",
    # datasource NameZh 作 溶火之石，RecEx 实际为 熔火之石
    "Tartarite": "熔火之石",
    # datasource NameZh 作 生磁，RecEx 实际为 生镃
    "TengamRaw": "生镃",
}

ds = json.load(open(os.path.join(REPO, "GTNH-MineralDict/Assets/datasource.json")))
targets = [d for d in ds if d["Mode"] in (1, 2)]

with open(SRC) as f:
    data = json.load(f)
machines = {m["n"]: m for m in data["sources"][0]["machines"]}

def items(r, k):
    return [(it.get("lN") or "", it.get("uN") or "", it.get("a", 1)) for it in r.get(k, [])]

IDX = collections.defaultdict(list)   # (machine, input lN) -> recipes
ALL_NAMES = set()
for mname, m in machines.items():
    for r in m["recs"]:
        for n, u, a in items(r, "iI") + items(r, "iO"):
            ALL_NAMES.add(n)
        for n, u, a in items(r, "iI"):
            IDX[(mname, n)].append(r)

def recs(machine, name):
    return IDX.get((machine, name), [])

# ---------- base -> 各形态中文名（与 check_minerals.py 相同口径）
CRUSH_RE = [re.compile(r"^粉碎的(.+?)矿石$"), re.compile(r"^粉碎(.+?)矿石$"),
            re.compile(r"^研磨(.+?)矿石$"), re.compile(r"^粉碎的(.+)$")]
PUR_RE = [re.compile(r"^洗净的(.+?)矿石$"), re.compile(r"^洗净的(.+)$")]
CENT_RE = [re.compile(r"^离心(.+?)矿石$")]

def extract(patterns, name):
    for p in patterns:
        m = p.match(name)
        if m:
            return m.group(1)
    return None

crushed_name, purified_name, centrifuged_name = {}, {}, {}
for n in ALL_NAMES:
    b = extract(CRUSH_RE, n)
    if b and ("洗净" not in n):
        if b not in crushed_name or n.startswith("粉碎的"):
            crushed_name[b] = n
    b = extract(PUR_RE, n)
    if b:
        purified_name[b] = n
    b = extract(CENT_RE, n)
    if b:
        centrifuged_name[b] = n
BASES = sorted(set(crushed_name) | set(purified_name) | set(centrifuged_name))

def core(s):
    """核心名归一化：统一括号、去括号与空白、去尾缀 矿石/矿/粉。"""
    s = s.replace("（", "(").replace("）", ")")
    s = re.sub(r"[()（）\s]", "", s)
    for suf in ("矿石", "矿", "粉"):
        if s.endswith(suf):
            s = s[: -len(suf)]
            break
    return s

CORE2BASE = {}
for b in BASES:
    CORE2BASE.setdefault(core(b), []).append(b)

rt = json.load(open(ROUTE_TOTALS))
rt_base = {}
for mode_list in rt["modes"].values():
    for e in mode_list:
        rt_base.setdefault(e["name"], e["base"])

anomalies = []

def find_base(entry):
    name, zh = entry["Name"], entry["NameZh"]
    if name in OVERRIDES:
        anomalies.append(f"{name}: datasource NameZh '{zh}' 与 RecEx 实际形态名不一致，"
                         f"核定改用 RecEx 名 '{OVERRIDES[name]}'（数据差异，仅报告）")
        return OVERRIDES[name], "override"
    zc = core(zh)
    exact = CORE2BASE.get(zc, [])
    if len(exact) == 1:
        return exact[0], "namezh-exact"
    if len(exact) > 1:
        anomalies.append(f"{name}: 核心一致的 base 有多个 {exact}，取第一个")
        return exact[0], "namezh-exact-multi"
    # route-totals 仅在核心精确一致时采信
    rb = rt_base.get(name)
    if rb is not None and core(rb) == zc and rb in BASES:
        return rb, "route-totals-exact"
    contains = [b for b in BASES if core(b) and (core(b) in zc or zc in core(b))]
    if contains:
        anomalies.append(f"{name}: 无核心精确匹配的 base；包含关系候选 {contains}，不采信，核定缺失")
    else:
        anomalies.append(f"{name}: 在 RecEx 中找不到与 NameZh '{zh}' 对应的 base，核定缺失")
    return None, "unresolved"

# ---------- 离心机全部粉输入（交叉校验用）
cen_dust_inputs = {}   # lN -> uN
for r in machines["离心机"]["recs"]:
    for n, u, a in items(r, "iI"):
        if (n.startswith("含杂") or n.startswith("洁净") or n.startswith("纯净")):
            cen_dust_inputs[n] = u
misc_impure, misc_pure = set(), set()
for n, u in cen_dust_inputs.items():
    m = re.fullmatch(r"miscutils:dust(Impure|Pure)([A-Za-z0-9\-]+):0", u)
    if m:
        (misc_impure if m.group(1) == "Impure" else misc_pure).add(m.group(2))

def dust_core(dust_ln):
    s = re.sub(r"^(含杂|洁净|纯净)", "", dust_ln)
    return core(s)

results = {}
for entry in targets:
    name = entry["Name"]
    base, how = find_base(entry)
    rec = {"mode": entry["Mode"], "namezh": entry["NameZh"], "base": base, "base_how": how,
           "impure_dusts": [], "pure_dusts": [], "dustImpure": False, "dustPure": False,
           "centrifuge_impure_recipes": 0, "centrifuge_pure_recipes": 0}
    credited = {"impure": {}, "pure": {}}   # dust lN -> 来源
    if base is not None:
        bc = core(base)
        cn, pn = crushed_name.get(base), purified_name.get(base)
        if cn is None and pn is None:
            anomalies.append(f"{name}: base '{base}' 无粉碎/洗净形态名")
        def discover(input_ln, prefixes):
            found = set()
            if input_ln:
                for r in recs("研磨机", input_ln):
                    for n, u, a in items(r, "iO"):
                        if n.startswith(prefixes):
                            dc = dust_core(n)
                            if dc == bc or dc in bc or bc in dc:
                                found.add(n)
                            else:
                                anomalies.append(f"{name}: 研磨机产出 '{n}' 前缀符合但核心与 base '{base}' 无关，已排除")
            return found
        for d in discover(cn, ("含杂",)):
            credited["impure"][d] = "macerator-crushed"
        for d in discover(pn, ("洁净", "纯净")):
            credited["pure"][d] = "macerator-purified"
        # 直接构造候选（base 核心与 NameZh 核心，带/不带 粉 后缀）
        zhc = entry["NameZh"]
        for suf in ("矿石", "矿", "粉"):
            if zhc.endswith(suf):
                zhc = zhc[: -len(suf)]
                break
        base_raw = re.sub(r"(矿石|矿|粉)$", "", base)
        for kind, prefixes, cores in (
            ("impure", ("含杂",), {base_raw, zhc}),
            ("pure", ("洁净", "纯净"), {base_raw, zhc}),
        ):
            for c in cores:
                for p in prefixes:
                    for cand_ln in (f"{p}{c}粉", f"{p}{c}"):
                        if cand_ln in cen_dust_inputs and cand_ln not in credited[kind]:
                            anomalies.append(f"{name}: 离心机输入 '{cand_ln}' 未被研磨机链发现，已采信直接证据计入 dust"
                                             f"{'Impure' if kind == 'impure' else 'Pure'}")
                            credited[kind][cand_ln] = "direct-construct"
    # miscutils uN 直证（仅当中文桥未计入任何粉名时才加伪条目，避免重复计数）
    if name in misc_impure and not credited["impure"]:
        credited["impure"][f"miscutils:dustImpure{name}"] = "miscutils-uN"
    if name in misc_pure and not credited["pure"]:
        credited["pure"][f"miscutils:dustPure{name}"] = "miscutils-uN"
    # 汇总：被计入的粉名逐一查离心机配方数（miscutils 条目按 uN 另计）
    for kind, key, reckey in (("impure", "dustImpure", "centrifuge_impure_recipes"),
                              ("pure", "dustPure", "centrifuge_pure_recipes")):
        cnt = 0
        dusts = []
        for d, src in sorted(credited[kind].items()):
            if d.startswith("miscutils:"):
                cnt += 1   # 它本身就是一条离心机输入配方中的物品
                dusts.append(d)
            else:
                c = len(recs("离心机", d))
                if c > 0:
                    cnt += c
                    dusts.append(d)
        rec[reckey] = cnt
        rec[key] = cnt > 0
        rec["impure_dusts" if kind == "impure" else "pure_dusts"] = dusts
        # 经研磨机发现但离心机无配方者不计入，并留痕
        lost = [d for d in credited[kind] if d not in dusts]
        if lost:
            rec.setdefault("dusts_no_centrifuge_recipe", []).extend(lost)
    if base is not None and not credited["impure"] and not credited["pure"] \
            and name not in misc_impure and name not in misc_pure:
        anomalies.append(f"{name}: 未发现任何含杂/洁净粉证据（base='{base}'），离心机核定为两者皆无")
    results[name] = rec

out = {"materials": results, "anomalies": anomalies}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

n_imp = sum(1 for r in results.values() if r["dustImpure"])
n_pure = sum(1 for r in results.values() if r["dustPure"])
n_none = sum(1 for r in results.values() if not r["dustImpure"] and not r["dustPure"])
print(f"核定材料数: {len(results)}（Mode1/2 合计 {len(targets)}）")
print(f"dustImpure 可离心: {n_imp}；dustPure 可离心: {n_pure}；两者皆无: {n_none}")
print("两者皆无:", [n for n, r in results.items() if not r["dustImpure"] and not r["dustPure"]])
print(f"anomalies: {len(anomalies)}")
for a in anomalies:
    print("  !", a)
print("已写出", OUT)
