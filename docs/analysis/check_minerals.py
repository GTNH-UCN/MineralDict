#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GTNH 2.9.2 mineral-dict check (Task A, programmatic, local RecEx export).

Source: ~/workspace/gtnh-recipe-web/recipes-gt.json
Machines used (Chinese names in export):
  洗矿机      = Ore Washer (water / distilled water only in this export)
  化学浸洗机  = Chemical Bath (mercury 汞 / sodium persulfate 过硫酸钠 live here, NOT in 洗矿机)
  热力离心机  = Thermal Centrifuge
  筛选机      = Sifter
  研磨机      = Macerator (export has no machine literally named 粉碎机; 研磨机 holds the GT macerator recipes)
  离心机      = Centrifuge (impure/pure dust separation)
Item forms (lN patterns, with irregular variants):
  crushed     粉碎的{X}矿石 | 粉碎{X}矿石 (GT++ e.g. 碘钙石) | 研磨{X}矿石 (soft ores e.g. 沥青铀矿/矿砂) | 粉碎的{X} (蕴魔石, no 矿石 suffix)
  purified    洗净的{X}矿石 | 洗净的{X}
  centrifuged 离心{X}矿石
  impure dust 含杂{Y}粉 ; pure dust 洁净{Y}粉 | 纯净{Y}粉 (GT++ 碘钙石)
NOTE: export carries NO chance fields (keys are only a/uN/lN), so byproduct
comparisons are NOMINAL amounts only; chance-weighted yields cannot be
derived from this file.
"""
import json, re, collections, os

SRC = os.path.expanduser("~/workspace/gtnh-recipe-web/recipes-gt.json")
OUTDIR = os.path.expanduser("~/workspace/mineral-dict-check")

with open(SRC) as f:
    data = json.load(f)
machines = {m["n"]: m for m in data["sources"][0]["machines"]}

def items(r, k):
    return [(it.get("lN") or "", it.get("a", 1)) for it in r.get(k, [])]

def fluids(r):
    return [(fi.get("lN") or "", fi.get("a", 0)) for fi in r.get("fI", [])]

def fmt_out(r):
    return [f"{n}x{a}" for n, a in items(r, "iO")]

def fmt_fluid(r):
    return [f"{n}x{a}" for n, a in fluids(r)]

# ---------- build per-form recipe indexes: input lN -> list of (machine, recipe)
IDX = collections.defaultdict(list)   # (machine, input_name) -> recipes
ALL_NAMES = set()
for mname, m in machines.items():
    for r in m["recs"]:
        for n, a in items(r, "iI") + items(r, "iO"):
            ALL_NAMES.add(n)
        for n, a in items(r, "iI"):
            IDX[(mname, n)].append(r)

def recs(machine, name):
    return IDX.get((machine, name), [])

def dedup_fmt(machine, name):
    """unique (fluids -> outputs) strings for recipes of machine with input name"""
    seen = []
    for r in recs(machine, name):
        s = f"{fmt_fluid(r)} -> {fmt_out(r)}"
        if s not in seen:
            seen.append(s)
    return seen

# ---------- material universe from name patterns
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

crushed_name = {}   # base -> crushed lN
purified_name = {}
centrifuged_name = {}
for n in ALL_NAMES:
    b = extract(CRUSH_RE, n)
    if b and ("洗净" not in n):
        # prefer 粉碎的 form if multiple
        if b not in crushed_name or n.startswith("粉碎的"):
            crushed_name[b] = n
    b = extract(PUR_RE, n)
    if b:
        purified_name[b] = n
    b = extract(CENT_RE, n)
    if b:
        centrifuged_name[b] = n

BASES = sorted(set(crushed_name) | set(purified_name) | set(centrifuged_name))

def dust_names(base):
    """impure/pure dust lN candidates for a material base.
    Dust base may differ from ore base (e.g. 磷钇 ore -> 磷钇矿 dust). We discover
    them from the macerator outputs instead of guessing."""
    return None

def macerate_info(name):
    """macerator recipes for an ore-form input: returns list of output-name lists"""
    out = []
    for r in recs("研磨机", name):
        out.append([n for n, a in items(r, "iO")])
    return out

def analyse(base):
    """Collect full evidence for one material base."""
    ev = {"base": base}
    cn = crushed_name.get(base)
    pn = purified_name.get(base)
    tn = centrifuged_name.get(base)
    ev["crushed_name"] = cn
    ev["purified_name"] = pn
    ev["centrifuged_name"] = tn
    ev["crushed_exists"] = cn is not None and cn in ALL_NAMES
    ev["purified_exists"] = pn is not None
    ev["centrifuged_exists"] = tn is not None
    if cn:
        ev["washer_water"] = dedup_fmt("洗矿机", cn)
        chem = []
        for r in recs("化学浸洗机", cn):
            chem.append(f"{fmt_fluid(r)} -> {fmt_out(r)}")
        ev["chem_bath_crushed"] = sorted(set(chem))
        ev["chem_mercury"] = [c for c in ev["chem_bath_crushed"] if c.startswith("['汞")]
        ev["chem_persulfate"] = [c for c in ev["chem_bath_crushed"] if "过硫酸钠" in c]
        ev["thermal_from_crushed"] = dedup_fmt("热力离心机", cn)
        ev["macerate_crushed"] = dedup_fmt("研磨机", cn)
    else:
        ev["washer_water"] = ev["chem_bath_crushed"] = ev["chem_mercury"] = []
        ev["chem_persulfate"] = ev["thermal_from_crushed"] = ev["macerate_crushed"] = []
    if pn:
        ev["thermal_from_purified"] = dedup_fmt("热力离心机", pn)
        ev["sifter_from_purified"] = dedup_fmt("筛选机", pn)
        ev["macerate_purified"] = dedup_fmt("研磨机", pn)
    else:
        ev["thermal_from_purified"] = ev["sifter_from_purified"] = ev["macerate_purified"] = []
    if tn:
        ev["macerate_centrifuged"] = dedup_fmt("研磨机", tn)
    else:
        ev["macerate_centrifuged"] = []
    # dust centrifuge: discover impure/pure dust names from macerator outputs
    ev["centrifuge_impure"] = []
    ev["centrifuge_pure"] = []
    for outs in ([o for s in ev["macerate_crushed"] for o in [s]]):
        pass
    impure_dusts, pure_dusts = set(), set()
    if cn:
        for r in recs("研磨机", cn):
            for n, a in items(r, "iO"):
                if n.startswith("含杂") and n.endswith("粉"):
                    impure_dusts.add(n)
    if pn:
        for r in recs("研磨机", pn):
            for n, a in items(r, "iO"):
                if (n.startswith("洁净") or n.startswith("纯净")) and n.endswith("粉"):
                    pure_dusts.add(n)
    for d in sorted(impure_dusts):
        for s in dedup_fmt("离心机", d):
            ev["centrifuge_impure"].append(f"{d}: {s}")
    for d in sorted(pure_dusts):
        for s in dedup_fmt("离心机", d):
            ev["centrifuge_pure"].append(f"{d}: {s}")
    ev["impure_dusts"] = sorted(impure_dusts)
    ev["pure_dusts"] = sorted(pure_dusts)
    return ev

def totals(route_outputs_list):
    """nominal totals (Counter) from list of 'fluids -> [outputs]' strings is messy;
    instead recompute from recipes directly in compare_routes()."""
    return None

def route_totals(base, route):
    """Nominal per-1-crushed totals for a route, excluding 石头粉 and the
    intermediate ore forms. route in {'mode1','mode2','mode4'}"""
    cn, pn, tn = crushed_name.get(base), purified_name.get(base), centrifuged_name.get(base)
    tot = collections.Counter()
    def add_outputs(machine, name, skip):
        rs = recs(machine, name)
        if not rs:
            return False
        r = rs[0]
        for n, a in items(r, "iO"):
            if n not in skip:
                tot[n] += a
        return True
    forms = {cn, pn, tn}
    if route == "mode2":
        if not cn or not add_outputs("研磨机", cn, forms):
            return None
        # centrifuge the impure dust produced
        for d in list(tot):
            pass
        # find impure dust from macerate outputs
        rs = recs("研磨机", cn)
        imp = [n for n, a in items(rs[0], "iO") if n.startswith("含杂")]
        for d in imp:
            add_outputs("离心机", d, set())
            tot[d] -= 1  # consumed
            if tot[d] <= 0:
                del tot[d]
        return dict(tot)
    if route in ("mode1", "mode4"):
        if not cn or not pn:
            return None
        add_outputs("洗矿机", cn, forms)
        if route == "mode1":
            add_outputs("研磨机", pn, forms)
            rs = recs("研磨机", pn)
            pure = [n for n, a in items(rs[0], "iO") if n.startswith(("洁净", "纯净"))]
            for d in pure:
                add_outputs("离心机", d, set())
                tot[d] -= 1
                if tot[d] <= 0:
                    del tot[d]
        else:
            add_outputs("热力离心机", pn, forms)
            if tn:
                add_outputs("研磨机", tn, forms)
        return dict(tot)
    return None

# ---------- special entries from the parent task
SPECIAL = [
    # mode, en, zh_given, base candidates (first that resolves)
    (0, "Ilmenite", "钛铁矿", ["钛铁矿"]),
    (0, "Lead", "铅", ["铅"]),
    (0, "RareEarthI", "稀土I", ["稀土（I）"]),
    (0, "RareEarthII", "稀土II", ["稀土（II）"]),
    (0, "RareEarthIII", "稀土III", ["稀土（III）"]),
    (0, "FluoriteF", "氟石(F)", ["氟石（F）"]),
    (2, "Mytryl", "深空秘银", ["深空秘银"]),
    (2, "Rubracium", "褐铜", ["褐铜"]),
    (2, "Lepersonnite", "绿泥石(页面给)", ["莱普生石"]),
    (2, "Xenotime", "磷钇矿", ["磷钇"]),
    (2, "Cerite", "铈硅石", ["铈硅石"]),
    (2, "Lautarite", "碘钙石", ["碘钙石"]),
    (3, "Amber", "琥珀", ["琥珀"]),
    (3, "Apatite", "磷灰石", ["磷灰石"]),
    (3, "BArTiMaEuSNek", "BArTiMaEuSNeK", ["BArTiMaEuSNeK"]),
    (3, "Cassiterite", "锡石", ["锡石"]),
    (3, "Cinnabar", "朱砂", ["朱砂"]),
    (3, "Coal", "煤", ["煤"]),
    (3, "Diamond", "钻石", ["钻石"]),
    (3, "Dilithium", "双锂", ["双锂"]),
    (3, "Emerald", "绿宝石", ["绿宝石"]),
    (3, "GreenSapphire", "绿色蓝宝石", ["绿色蓝宝石"]),
    (3, "InfusedAir", "风之蕴魔石", ["风之蕴魔石"]),
    (3, "InfusedEarth", "地之蕴魔石", ["地之蕴魔石"]),
    (3, "InfusedEntropy", "混沌蕴魔石", ["混沌蕴魔石"]),
    (3, "InfusedFire", "火之蕴魔石", ["火之蕴魔石"]),
    (3, "InfusedWater", "水之蕴魔石", ["水之蕴魔石"]),
    (3, "InfusedOrder", "秩序蕴魔石", ["秩序蕴魔石"]),
    (3, "Lapis", "青金石", ["青金石"]),
    (3, "NetherQuartz", "下界石英", ["下界石英"]),
    (3, "NetherStar", "下界之星", ["下界之星"]),
    (3, "Olivine", "橄榄石", ["橄榄石"]),
    (3, "Orundum", "合成玉", ["合成玉"]),
    (3, "Prasiolite", "堇云石", ["堇云石"]),
    (3, "Quartzite", "石英岩", ["石英岩"]),
    (3, "RedZircon", "红锆石", ["红锆石"]),
    (3, "Ruby", "红宝石", ["红宝石"]),
    (3, "Sapphire", "蓝宝石", ["蓝宝石"]),
    (3, "Tanzanite", "坦桑石", ["坦桑石"]),
    (3, "Tiberium", "泰伯利亚", ["泰伯利亚"]),
    (3, "Tin", "锡", ["锡"]),
    (4, "Bauxite", "铝土矿", ["铝土矿"]),
    (4, "Pyrochlore", "烧绿石", ["烧绿石"]),
    (4, "Pyrolusite", "软锰矿", ["软锰矿"]),
    (4, "Pyrite", "黄铁矿", ["黄铁矿"]),
    (5, "Cooperite", "硫铂矿", ["硫铂矿"]),
    (5, "Iridium", "铱", ["铱"]),
    (5, "MeteoricIron", "陨铁", ["陨铁"]),
    (5, "Mithril", "秘银", ["秘银"]),
    (5, "Nickel", "镍", ["镍"]),
    (5, "Osmium", "锇", ["锇"]),
    (5, "Platinum", "铂", ["铂"]),
    (5, "PlatinumMetallicPowder", "铂金属粉", ["铂金属"]),
    (6, "CertusQuartz", "赛特斯石英", ["赛特斯石英"]),
]

results = []
for mode, en, zh, cands in SPECIAL:
    base = next((c for c in cands if c in crushed_name or c in purified_name or c in centrifuged_name), cands[0])
    ev = analyse(base)
    ev.update({"mode": mode, "en": en, "zh_given": zh})
    # verdict
    notes = []
    if not ev["crushed_exists"] and not ev["purified_exists"]:
        verdict = "NOT FOUND"
        notes.append("粉碎/洗净形态在全部配方中均未出现")
    elif mode == 0:
        verdict = "MATCH (mode0 = 保留粉碎矿的选择, 配方无法证伪)"
        if ev["sifter_from_purified"]:
            notes.append(f"注意: 洗净后存在筛选机配方 {ev['sifter_from_purified']}")
        if ev["chem_bath_crushed"]:
            notes.append(f"注意: 粉碎矿存在化学浸洗配方 {ev['chem_bath_crushed']}")
        if ev["washer_water"]:
            notes.append(f"水洗副产物: {ev['washer_water']}")
    elif mode == 2:
        chain = bool(ev["macerate_crushed"]) and bool(ev["centrifuge_impure"])
        if chain:
            verdict = "MATCH (mode2 链 研磨->离心 在 2.9.2 完整存在)"
        else:
            verdict = "MISMATCH"
            notes.append(f"macerate_crushed={bool(ev['macerate_crushed'])} centrifuge_impure={bool(ev['centrifuge_impure'])}")
        if ev["washer_water"]:
            notes.append("水洗路线同样存在(2.7.2 时亦然, mode2 为副产物取舍选择); 名义副产物对比见 route_totals")
        ev["route_mode2"] = route_totals(base, "mode2")
        ev["route_mode1"] = route_totals(base, "mode1")
    elif mode == 3:
        if ev["sifter_from_purified"]:
            verdict = "MATCH (洗净->筛选机配方存在)"
        else:
            verdict = "MISMATCH (洗净矿无筛选机配方)"
        if not ev["washer_water"]:
            notes.append("警告: 粉碎矿无水洗配方, 洗净形态来源存疑")
    elif mode == 4:
        if ev["thermal_from_purified"] and ev["macerate_centrifuged"]:
            verdict = "MATCH (洗净->热力离心->研磨离心矿 链完整)"
        else:
            verdict = "MISMATCH"
            notes.append(f"thermal_purified={bool(ev['thermal_from_purified'])} macerate_centrifuged={bool(ev['macerate_centrifuged'])}")
        ev["route_mode4"] = route_totals(base, "mode4")
        ev["route_mode1"] = route_totals(base, "mode1")
        if ev["chem_persulfate"]:
            notes.append(f"另有过硫酸钠浸洗: {ev['chem_persulfate']}")
    elif mode == 5:
        if ev["chem_mercury"] and ev["thermal_from_purified"]:
            verdict = "MATCH (汞浸洗 + 洗净热力离心 均存在)"
        else:
            verdict = "MISMATCH"
            notes.append(f"mercury={bool(ev['chem_mercury'])} thermal_purified={bool(ev['thermal_from_purified'])}")
        if ev["chem_persulfate"]:
            notes.append(f"另有过硫酸钠浸洗(副产物不同): {ev['chem_persulfate']}")
        if ev["washer_water"]:
            notes.append(f"水洗副产物对比: {ev['washer_water']}")
    elif mode == 6:
        if ev["chem_persulfate"] and ev["sifter_from_purified"]:
            verdict = "MATCH (过硫酸钠浸洗 + 洗净->筛选机 均存在)"
        else:
            verdict = "MISMATCH"
            notes.append(f"persulfate={bool(ev['chem_persulfate'])} sifter={bool(ev['sifter_from_purified'])}")
        if ev["washer_water"]:
            notes.append(f"水洗副产物对比: {ev['washer_water']}")
    else:
        verdict = "uncertain"
    ev["verdict"] = verdict
    ev["notes"] = notes
    results.append(ev)

# ---------- generalised scan over ALL materials (mode1-flag scan)
scan = []
for base in BASES:
    ev = analyse(base)
    flags = []
    if ev["sifter_from_purified"]:
        flags.append("SIFTER")
    if ev["chem_mercury"]:
        flags.append("MERCURY")
    if ev["chem_persulfate"]:
        flags.append("PERSULFATE")
    if ev["crushed_exists"] and not ev["washer_water"]:
        flags.append("NO_WATER_WASHER")
    if ev["thermal_from_purified"]:
        flags.append("THERMAL_PURIFIED")
    if ev["crushed_exists"] and not ev["centrifuge_impure"]:
        flags.append("NO_IMPURE_CENTRIFUGE")
    if ev["purified_exists"] and not ev["centrifuge_pure"] and not ev["sifter_from_purified"]:
        flags.append("NO_PURE_CENTRIFUGE")
    scan.append({"base": base, "crushed_name": ev["crushed_name"],
                 "flags": flags,
                 "washer": ev["washer_water"], "chem_mercury": ev["chem_mercury"],
                 "chem_persulfate": ev["chem_persulfate"],
                 "sifter": ev["sifter_from_purified"],
                 "thermal_purified": ev["thermal_from_purified"]})

special_bases = {r["base"] for r in results}
scan_non_special = [s for s in scan if s["base"] not in special_bases]

with open(os.path.join(OUTDIR, "results.json"), "w") as f:
    json.dump({"special": results, "scan_all": scan,
               "scan_non_special_flagged": [s for s in scan_non_special if s["flags"] and s["flags"] != ["THERMAL_PURIFIED"]]},
              f, ensure_ascii=False, indent=1)

# ---------- markdown report
lines = []
lines.append("# GTNH 2.9.2 矿辞核查 (Task A: 本地 RecEx 导出程序化核对)\n")
lines.append(f"数据源: recipes-gt.json (客户端 2.9.2 RecEx 导出, {len(machines)} 台机器条目). "
             f"材料宇宙: 由 粉碎/洗净/离心 命名模式提取共 {len(BASES)} 个材料基名 "
             f"(Notion 原表 299 个唯一 Name, 量级一致).\n")
lines.append("机器对应: 洗矿机=Ore Washer(只有水/蒸馏水), 化学浸洗机=Chemical Bath(汞/过硫酸钠在这里), "
             "热力离心机=Thermal Centrifuge, 筛选机=Sifter, 研磨机=Macerator(导出里没有叫粉碎机的条目), 离心机=Centrifuge.\n")
lines.append("重要限制: 该导出不含副产物概率字段(物品只有 a/uN/lN), 副产物对比均为名义数量, 不能做概率加权最优判定.\n")
lines.append("另一结构事实: 热力离心机对 (几乎) 所有材料都有 洗净->离心 配方 (见全量扫描计数), "
             "所以 '有热力配方' 本身不构成 mode4 证据; mode4 的取舍要看副产物, 本报告给出名义副产物对比.\n")

lines.append("\n## 特殊模式逐项结论\n")
for r in results:
    lines.append(f"### mode{r['mode']} {r['en']} ({r['zh_given']}) -> 基名「{r['base']}」")
    lines.append(f"- 形态: 粉碎={r['crushed_name']} 洗净={r['purified_name']} 离心={r['centrifuged_name']}")
    lines.append(f"- **VERDICT: {r['verdict']}**")
    for n in r["notes"]:
        lines.append(f"- {n}")
    if r["washer_water"]:
        lines.append(f"- 水洗(洗矿机): {r['washer_water']}")
    if r.get("chem_bath_crushed"):
        lines.append(f"- 化学浸洗(粉碎矿): {r['chem_bath_crushed']}")
    if r["thermal_from_purified"]:
        lines.append(f"- 热力(洗净): {r['thermal_from_purified']}")
    if r["sifter_from_purified"]:
        lines.append(f"- 筛选(洗净): {r['sifter_from_purified']}")
    if r["macerate_crushed"]:
        lines.append(f"- 研磨(粉碎): {r['macerate_crushed']}")
    if r["centrifuge_impure"]:
        lines.append(f"- 离心(含杂粉): {r['centrifuge_impure']}")
    if r["centrifuge_pure"]:
        lines.append(f"- 离心(洁净粉): {r['centrifuge_pure']}")
    if r.get("route_mode2") or r.get("route_mode1"):
        lines.append(f"- 名义总产出 mode2={r.get('route_mode2')} mode1={r.get('route_mode1')}")
    if r.get("route_mode4"):
        lines.append(f"- 名义总产出 mode4={r.get('route_mode4')} mode1={r.get('route_mode1')}")
    lines.append("")

lines.append("\n## 全量扫描 (mode1 候选 = 不在特殊名单内的材料) 异常旗标\n")
cnt = collections.Counter()
for s in scan:
    for fl in s["flags"]:
        cnt[fl] += 1
lines.append(f"全材料旗标计数: {dict(cnt)} (总材料 {len(scan)})\n")
lines.append("下列为非特殊名单材料中带 SIFTER / MERCURY / PERSULFATE / NO_WATER_WASHER / NO_*_CENTRIFUGE 旗标者 "
             "(THERMAL_PURIFIED 几乎人人都有, 单独有此旗标者不列):\n")
for s in scan_non_special:
    interesting = [f for f in s["flags"] if f != "THERMAL_PURIFIED"]
    if not interesting:
        continue
    lines.append(f"- 「{s['base']}」 flags={interesting}")
    if s["sifter"]:
        lines.append(f"  - 筛选: {s['sifter']}")
    if s["chem_mercury"]:
        lines.append(f"  - 汞浸洗: {s['chem_mercury']}")
    if s["chem_persulfate"]:
        lines.append(f"  - 过硫酸钠浸洗: {s['chem_persulfate']}")
    if "NO_WATER_WASHER" in interesting:
        lines.append(f"  - 粉碎名: {s['crushed_name']}, 洗矿机无配方")

with open(os.path.join(OUTDIR, "report.md"), "w") as f:
    f.write("\n".join(lines))

print(f"special: {len(results)}, scan bases: {len(BASES)}")
for r in results:
    print(r["mode"], r["en"], r["base"], "=>", r["verdict"])
print("flag counts:", dict(cnt))
