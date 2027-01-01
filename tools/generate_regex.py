#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
矿典过滤正则生成器（REQUIREMENTS 第 4、6 节）。

输入：
  GTNH-MineralDict/Assets/datasource.json  —— 材料与 Mode（不修改）
  tools/centrifuge-expected.json           —— 离心机粉形态核定结果
  tools/variant-ores.json                  —— 2.9.2 实有变种原矿的材料名
  tools/small-ores.json                    —— BartWorks 贫瘠矿石材料名
输出：
  regex/<machine>.json —— 每台机器一个文件，数组元素
                          {machine, bus, form, pattern, chars}

方法：按实体机器合并形态。大集合用负向前瞻和能区分路线的短片段，
小集合精确列名。同步输出 docs/regex-cards.md 供游戏粘贴。
"""
from collections import defaultdict
import json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 1024
FORMS = ["ore", "rawOre", "variantOre", "oreSmall", "crushed", "crushedPurified",
         "crushedCentrifuged", "dust", "dustPure", "dustImpure"]

def read_json(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as source:
        return json.load(source)

ds = read_json("GTNH-MineralDict/Assets/datasource.json")
BY_MODE = {}
for e in ds:
    BY_MODE.setdefault(e["Mode"], []).append(e["Name"])
if 5 in BY_MODE:
    sys.exit(f"Mode 5（汞洗）已停用，请调整路线：{', '.join(BY_MODE[5])}")
ALL = [e["Name"] for e in ds]

variants = read_json("tools/variant-ores.json")
small = read_json("tools/small-ores.json")
for form, names in (("variantOre", variants), ("oreSmall", small)):
    if not names or len(names) != len(set(names)) or set(names) - set(ALL):
        sys.exit(f"{form} 清单为空、重复或含未知材料")

# 只有单一形态需要加工的材料，不对其开放其他入口。
EXTRA_ORES = ["HeeEndPowder", "HeeStardust", "HeeIgneousRock", "Steel"]
EXTRA_IMPURE = ["Stone", "Flint", "Netherrack", "Endstone", "Basalt",
                "Marble", "Redrock", "GraniteBlack", "GraniteRed"]

cen = read_json("tools/centrifuge-expected.json")["materials"]
if set(cen) != set(ALL) or any(not (r["dustImpure"] and r["dustPure"]) for r in cen.values()):
    sys.exit("离心机核定清单与当前路线不一致，请重新核定")

# 同一台机器的不同形态和浴液共用一张卡。供液由机器侧控制。
MACHINES = [
    ("macerator", "粉碎机", [
        ("ore", ALL + EXTRA_ORES), ("rawOre", ALL), ("variantOre", variants), ("oreSmall", small),
        ("crushed", BY_MODE[2]), ("crushedPurified", BY_MODE[0] + BY_MODE[1] + BY_MODE[2]),
        ("crushedCentrifuged", ALL)]),
    ("ore-washer", "洗矿机（水洗）",
     [("crushed", BY_MODE[1] + BY_MODE[3] + BY_MODE[4] + BY_MODE[7] + BY_MODE[8])]),
    ("chem-bath", "化学浸洗机", [
        ("crushed", BY_MODE[6] + ["Ilmenite", "FluoriteF"]),
        ("crushedPurified", BY_MODE[8])]),
    ("thermal-centrifuge", "热力离心机", [("crushedPurified", BY_MODE[4])]),
    ("centrifuge", "离心机", [
        ("dust", ["Cooperite"]), ("dustPure", ALL), ("dustImpure", ALL + EXTRA_IMPURE)]),
    ("sifter", "筛选机", [("crushedPurified", BY_MODE[3] + BY_MODE[6])]),
    ("chem-reactor-indium", "化学反应釜（铟富集）", [("crushedPurified", ["Galena", "Sphalerite"])]),
]

# 2.9.2 中的其他注册名、同物品别名及近似名反例。Copper 由 AnyCopper 接收。
REJECT = {"BauxiteSlag", "Oilsands", "Fluorite", "LanthanumChloride", "Knightmetal",
          "berryIron", "Flerovium", "Copper", "AnyCarbon"}
ORE_ONLY_REJECT = {"Quartz", "Aluminum", "Peridot", "HeeInstabilityOrb", "NaturalAluminum",
                   "Adamantite", "Ironwood", "Debris", "Ammonia", "CarbonDioxide",
                   "Hydrogen", "Methane", "Nitrogen", "Oxygen", "SulfurDioxide"}
# 环境前缀走 variantOre，贫瘠矿石走 oreSmall。保留 CallistoIce、BasalticMineralSand 等。
ENVIRONMENT = ("Alp|Anu|Ast|Barn|Blackg|BlueI|Callisto(?!Ice$)|Cere|Dei|Deeps|Enc|End|Europa|"
               "Gan|Ha|Hor|Io|Mak|Mer|Miran|Moo|Netherr|Ob|Pac|Phob|(Basalt|Pluto|Titan)[A-Z]|"
               "Prot|Redg|Se|Sm|TC|Trito|Tuf|Ve[gn]")
CANDIDATES = set(ALL + EXTRA_IMPURE + EXTRA_ORES) | REJECT
if any(not re.fullmatch("[A-Z][A-Za-z0-9_-]*", n) for n in ALL + EXTRA_IMPURE + EXTRA_ORES):
    sys.exit("材料名超出正则生成器支持的字符范围")


def fragments(names):
    """列出每个前缀、任意位置片段及其命中集合。末尾 $ 区分短名与长名。"""
    result = defaultdict(set)
    for name in names:
        word = name + "$"
        for end in range(1, len(word) + 1):
            result[word[:end]].add(name)
            for start in range(end):
                result[".*" + word[start:end]].add(name)
    return result


def distinguish(wanted, others):
    """丢弃可能串料的片段，贪心选择每字符能覆盖最多剩余名称的片段。"""
    candidates = fragments(wanted)
    for key in fragments(others):
        candidates.pop(key, None)
    left = set(wanted)
    chosen = []
    while left:
        def score(key):
            cost = 1 + len(key.removeprefix(".*"))
            return (-len(candidates[key] & left) / cost, len(key), key)

        best = min(candidates, key=score)
        if not candidates[best] & left:
            raise ValueError(f"无法区分 {sorted(left)}")
        left -= candidates[best]
        chosen.append(best)
    prefixes = sorted(k for k in chosen if not k.startswith(".*"))
    loose = sorted(k[2:] for k in chosen if k.startswith(".*"))
    if loose:
        prefixes.append(".*(" + "|".join(loose) + ")")
    return "|".join(prefixes)


def exact(names):
    return "(" + "|".join(sorted(names)) + ")"


def build_pattern(slug, groups):
    forms = dict(groups)
    if slug == "macerator":
        materials = set(ALL)
        purified = set(forms["crushedPurified"])
        # 先排除非本机路线，再对五种共享材料范围的形态统一排除表外后缀。
        variant_ex = distinguish(materials - set(variants), variants)
        purified_ex = distinguish(materials - purified, purified)
        common_ex = distinguish((CANDIDATES - materials) | ORE_ONLY_REJECT, materials)
        small_in = distinguish(small, CANDIDATES - set(small))
        # 只用前缀，防止跨过 Purified / Centrifuged 匹配后面的材料名。
        others = (CANDIDATES - set(forms["crushed"])) | {"PineMaterial", "Purified", "Centrifuged"}
        prefixes = {next(n[:i] for i in range(1, len(n) + 1)
                         if not any(t.startswith(n[:i]) for t in others)) for n in forms["crushed"]}
        return (f"^((ore(?!{ENVIRONMENT})|rawOre|variantOre(?!{variant_ex})|"
                f"crushed(Centrifuged|Purified(?!{purified_ex})))(?!{common_ex})[A-Z].*|"
                f"ore(Small({small_in}).*|{exact(EXTRA_ORES)})|crushed{exact(prefixes)}.*)$")
    if slug == "ore-washer":
        excluded = (CANDIDATES - set(forms["crushed"])) | {"PineMaterial"}
        return f"^crushed(?!Purified|Centrifuged|{exact(excluded)}$)[A-Z].*$"
    if slug == "centrifuge":
        excluded = CANDIDATES - set(ALL)
        return (f"^dust({'|'.join(forms['dust'])}|(Impure|Pure)(?!{exact(excluded)}$)[A-Z].*|"
                f"Impure{exact(EXTRA_IMPURE)})$")
    # 小集合一张就能写全，使用精确名称。
    return "^(" + "|".join(form + exact(names) for form, names in groups) + ")$"


# 全部自检通过后才写文件。真实注册、配方与同物品别名另由 verify_oracle.py 核对。
universe = {form + n for form in FORMS for n in CANDIDATES}
cards = {}
guide = ["# GTNH 2.9.2 矿辞卡粘贴清单", "",
         "每台机器只装一张。复制对应代码块整行，从 `^` 到 `$`，无需转义。旧卡整组停用。",
         "粉碎机共用所有入口和研磨阶段。独居石、秘银、镍、铂金属矿走粉碎 → 水洗 → 粉碎 → 离心。",
         "铱、陨铁、锇、铂矿石和硫铂矿走粉碎 → 水洗 → 热力离心 → 粉碎。",
         "化学浸洗机不供汞，其他浴液按[换卡清单](regex-review.md#换卡清单)配置。",
         "普通粉中仅硫铂矿粉进工业离心机（下方离心机卡）。",
         "仅按 2.9.2 核定。换版本或新增矿辞后先[重新验收](regex-review.md#文件与复跑)。",
         "此页由 `tools/generate_regex.py` 与 JSON 同步生成。", ""]
for slug, machine, groups in MACHINES:
    pattern = build_pattern(slug, groups)
    if len(pattern) > LIMIT:
        sys.exit(f"{machine} 超过单卡上限 {len(pattern)} / {LIMIT}")
    rx = re.compile(pattern)
    hits = {u for u in universe if rx.search(u)}
    expected = {form + n for form, names in groups for n in names}
    if hits != expected:
        sys.exit(f"{machine} 多收 {sorted(hits - expected)}，漏收 {sorted(expected - hits)}")
    cards[slug] = [{"machine": machine, "bus": 1, "form": "|".join(dict(groups)),
                    "pattern": pattern, "chars": len(pattern)}]
    guide.extend([f"## {machine}（{len(pattern)} 字符）", "", "```text", pattern, "```", ""])
    print(f"{machine} 1 卡，{len(pattern)} 字符，应进 {len(expected)}，自检通过")

os.makedirs(os.path.join(REPO, "regex"), exist_ok=True)
for slug, entries in cards.items():
    with open(os.path.join(REPO, "regex", slug + ".json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
        f.write("\n")
with open(os.path.join(REPO, "docs", "regex-cards.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(guide))
