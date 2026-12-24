#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离心机粉形态核定（REQUIREMENTS 第 4 节 / 第 8 节）。

挖矿机可能直接产出含杂粉或洁净粉。对材料表中所有路线，用 RecEx 配方导出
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
ROUTE_TOTALS = os.path.join(REPO, "docs/evidence/route-totals.json")
OUT = os.path.join(REPO, "tools", "centrifuge-expected.json")

# datasource 中文名与 RecEx 实际形态名不一致的材料（RecEx 为准；差异本身
# 作为数据问题记入 anomalies 供上报，不改 datasource）。
OVERRIDES = {
    # 2.9.2 Oracle 的矿辞与物品 ID 对照，详见复审记录。
    "Arsenopyrite": "砷黄铁",
    "BArTiMaEuSNeK": "BArTiMaEuSNeK",
    "RadioactiveMineralMix": "奇异",
    "Silicon": "生硅",
    "NaquadahOxideMixture": "氧化硅岩混合物",
}

with open(os.path.join(REPO, "GTNH-MineralDict/Assets/datasource.json"), encoding="utf-8") as f:
    ds = json.load(f)

with open(SRC, encoding="utf-8") as f:
    data = json.load(f)
machines = {m["n"]: m for m in data["sources"][0]["machines"]}

def items(r, k):
    # 2.9.2 中文导出用私用区字形 U+E90A 表示 𫓧，材料表用标准 Unicode。
    return [((it.get("lN") or "").replace("\ue90a", "𫓧"), it.get("uN") or "", it.get("a", 1))
            for it in r.get(k, [])]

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

with open(ROUTE_TOTALS, encoding="utf-8") as f:
    rt = json.load(f)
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
    # 「钇」和「钇矿」的核心相同，优先采用完整名称。
    if zh in exact:
        return zh, "namezh-exact"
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
misc_impure, misc_pure = {}, {}
for n, u in cen_dust_inputs.items():
    m = re.fullmatch(r"miscutils:dust(Impure|Pure)([A-Za-z0-9\-]+):0", u)
    if m:
        (misc_impure if m.group(1) == "Impure" else misc_pure)[m.group(2)] = n

def dust_core(dust_ln):
    s = re.sub(r"^(含杂|洁净|纯净)", "", dust_ln)
    # 先还原材料名，再和矿石基名做同样的归一化，如「含杂钛铁矿粉」→「钛铁矿」。
    return core(s.removesuffix("粉"))

results = {}
for entry in ds:
    name = entry["Name"]
    base, how = find_base(entry)
    rec = {"mode": entry["Mode"], "namezh": entry["NameZh"], "base": base, "base_how": how,
           "impure_dusts": [], "pure_dusts": [], "dustImpure": False, "dustPure": False,
           "centrifuge_impure_recipes": 0, "centrifuge_pure_recipes": 0}
    credited = {"impure": set(), "pure": set()}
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
                            if dc == bc:
                                found.add(n)
                            else:
                                anomalies.append(f"{name}: 研磨机产出 '{n}' 前缀符合但核心与 base '{base}' 无关，已排除")
            return found
        credited["impure"].update(discover(cn, ("含杂",)))
        credited["pure"].update(discover(pn, ("洁净", "纯净")))
        # 直接构造候选（base 核心与 NameZh 核心，带/不带 粉 后缀）
        zhc = OVERRIDES.get(name, entry["NameZh"])
        for suf in ("矿石", "矿", "粉"):
            if zhc.endswith(suf):
                zhc = zhc[: -len(suf)]
                break
        base_raw = re.sub(r"(矿石|矿|粉)$", "", base)
        cores = {base, base_raw, zhc}
        if base_raw in BASES and base_raw != base:
            cores = {base}
        # 蕴魔石的粉在游戏内称为魔晶粉。
        if base.endswith("蕴魔石"):
            cores.add(base.removesuffix("蕴魔石") + "魔晶")
        # 2.9.2 的 dust{Impure,Pure}AnyIron 同时注册了铁和生铁；反向不成立。
        if name == "AnyIron":
            cores.add("生铁")
        for kind, prefixes in (
            ("impure", ("含杂",)),
            ("pure", ("洁净", "纯净")),
        ):
            for c in sorted(cores):
                for p in prefixes:
                    for cand_ln in (f"{p}{c}粉", f"{p}{c}"):
                        if cand_ln in cen_dust_inputs and cand_ln not in credited[kind]:
                            anomalies.append(f"{name}: 离心机输入 '{cand_ln}' 未被研磨机链发现，已采信直接证据计入 dust"
                                             f"{'Impure' if kind == 'impure' else 'Pure'}")
                            credited[kind].add(cand_ln)
    # GT++ 物品 ID 可以区分钇和钇矿，也能识别中文误写成 Rd 的 BariteRa 含杂粉。
    for kind, names in (("impure", misc_impure), ("pure", misc_pure)):
        if name in names:
            credited[kind] = {names[name]}
    # 汇总：被计入的粉名逐一查离心机配方数
    for kind, key, reckey in (("impure", "dustImpure", "centrifuge_impure_recipes"),
                              ("pure", "dustPure", "centrifuge_pure_recipes")):
        cnt = 0
        dusts = []
        for d in sorted(credited[kind]):
            c = len(recs("离心机", d))
            if c > 0:
                cnt += c
                dusts.append(d)
        rec[reckey] = cnt
        rec[key] = cnt > 0
        rec["impure_dusts" if kind == "impure" else "pure_dusts"] = dusts
        # 经研磨机发现但离心机无配方者不计入，并留痕
        lost = sorted(credited[kind].difference(dusts))
        if lost:
            rec.setdefault("dusts_no_centrifuge_recipe", []).extend(lost)
    if base is not None and not credited["impure"] and not credited["pure"] \
            and name not in misc_impure and name not in misc_pure:
        anomalies.append(f"{name}: 未发现任何含杂/洁净粉证据（base='{base}'），离心机核定为两者皆无")
    results[name] = rec

missing = [n for n, r in results.items() if not (r["dustImpure"] and r["dustPure"])]
if missing:
    raise SystemExit(f"与 2.9.2 已核实的两种粉配方不符，保留原核定表，需复核: {missing}")
out = {"materials": results, "anomalies": anomalies}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

n_imp = sum(1 for r in results.values() if r["dustImpure"])
n_pure = sum(1 for r in results.values() if r["dustPure"])
n_none = sum(1 for r in results.values() if not r["dustImpure"] and not r["dustPure"])
print(f"核定材料数: {len(results)}（覆盖全部路线）")
print(f"dustImpure 可离心: {n_imp}；dustPure 可离心: {n_pure}；两者皆无: {n_none}")
print("两者皆无:", [n for n, r in results.items() if not r["dustImpure"] and not r["dustPure"]])
print(f"anomalies: {len(anomalies)}")
for a in anomalies:
    print("  !", a)
print("已写出", OUT)
