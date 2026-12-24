#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
矿典过滤正则生成器（REQUIREMENTS 第 4、6 节）。

输入：
  GTNH-MineralDict/Assets/datasource.json  —— 材料与 Mode（不修改）
  tools/centrifuge-expected.json           —— 离心机粉形态核定结果
                                             （由 derive_centrifuge.py 从 RecEx 导出）
输出：
  regex/<machine>.json —— 每台机器一个文件，数组元素
                          {machine, bus, form, pattern, chars}

方法：每台机器按形态分组，组内材料名建字符 trie 做公共前缀因子化，
同构子树合并为字符类；整组模式超 250 字符时按名字典序贪心分卡，
每条正则自带 ^...$ 锚定（AE2 为 find 语义，必须自锚定）。
生成后用 Python re 做一遍自检（权威校验是 tools/RegexTester.java）。
"""
import json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 250
FORMS = ["ore", "rawOre", "crushed", "crushedPurified",
         "crushedCentrifuged", "dust", "dustPure", "dustImpure"]

ds = json.load(open(os.path.join(REPO, "GTNH-MineralDict/Assets/datasource.json")))
BY_MODE = {}
for e in ds:
    BY_MODE.setdefault(e["Mode"], []).append(e["Name"])
ALL = [e["Name"] for e in ds]

cen = json.load(open(os.path.join(REPO, "tools", "centrifuge-expected.json")))["materials"]
CEN_IMPURE = sorted(n for n, r in cen.items() if r["dustImpure"])
CEN_PURE = sorted(n for n, r in cen.items() if r["dustPure"])

# (文件 slug, 机器名, [(形态, 材料名列表), ...]) —— 顺序即总线顺序
MACHINES = [
    ("macerator-intake", "粉碎机（入口）",
     [("ore", ALL), ("rawOre", ALL)]),
    ("ore-washer", "洗矿机（水洗）",
     [("crushed", BY_MODE[1] + BY_MODE[3] + BY_MODE[4] + BY_MODE[7])]),
    ("chem-bath-mercury", "化学浸洗机（汞浴）",
     [("crushed", BY_MODE[5])]),
    ("chem-bath-persulfate", "化学浸洗机（过硫酸钠浴）",
     [("crushed", BY_MODE[6])]),
    ("chem-bath-sulfuric", "化学浸洗机（硫酸浴）",
     [("crushed", ["Ilmenite"])]),
    ("chem-bath-hydrogen", "化学浸洗机（氢气浴）",
     [("crushed", ["FluoriteF"])]),
    ("thermal-centrifuge", "热力离心机",
     [("crushedPurified", BY_MODE[4] + BY_MODE[5])]),
    ("macerator-purified", "粉碎机（洗净矿）",
     [("crushedPurified", BY_MODE[1])]),
    ("macerator-centrifuged", "粉碎机（离心矿）",
     [("crushedCentrifuged", BY_MODE[4] + BY_MODE[5])]),
    ("macerator-crushed", "粉碎机（粉碎矿）",
     [("crushed", BY_MODE[2])]),
    ("centrifuge", "离心机",
     [("dustImpure", CEN_IMPURE), ("dustPure", CEN_PURE)]),
    ("sifter", "筛选机",
     [("crushedPurified", BY_MODE[3] + BY_MODE[6])]),
    ("chem-reactor-indium", "化学反应釜（铟富集）",
     [("crushedPurified", ["Galena", "Sphalerite"])]),
]

# ---------------- trie 因子化 ----------------
ESCAPED = set("\\.^$|?*+()[]{}-")

def esc(ch):
    return "\\" + ch if ch in ESCAPED else ch

def esc_class(ch):
    return "\\" + ch if ch in "\\]^-" else ch

class Node:
    __slots__ = ("children", "terminal", "_sig")
    def __init__(self):
        self.children = {}
        self.terminal = False
        self._sig = None

def build_trie(names):
    root = Node()
    for name in names:
        node = root
        for ch in name:
            node = node.children.setdefault(ch, Node())
        node.terminal = True
    return root

def sig(node):
    if node._sig is None:
        node._sig = (node.terminal,
                     tuple(sorted((ch, sig(c)) for ch, c in node.children.items())))
    return node._sig

def emit(node):
    """生成恰好匹配该子树全部后缀串的正则片段。"""
    if not node.children:
        return ""
    groups = {}
    for ch, child in node.children.items():
        groups.setdefault(sig(child), []).append(ch)
    alts = []
    for s, chars in sorted(groups.items(), key=lambda kv: sorted(kv[1])):
        child = node.children[chars[0]]
        sub = emit(child)
        if len(chars) >= 2:
            head = "[" + "".join(esc_class(c) for c in sorted(chars)) + "]"
        else:
            head = esc(chars[0])
        alts.append(head + sub)
    if len(alts) == 1:
        return f"({alts[0]})?" if node.terminal else alts[0]
    body = "(" + "|".join(alts) + ")"
    return body + "?" if node.terminal else body

def build_pattern(form, names):
    return "^" + form + emit(build_trie(names)) + "$"

def pack(form, names):
    names = sorted(set(names))
    chunks, cur = [], []
    for n in names:
        trial = cur + [n]
        if not cur or len(build_pattern(form, trial)) <= LIMIT:
            cur = trial
        else:
            chunks.append(cur)
            cur = [n]
    if cur:
        chunks.append(cur)
    return [build_pattern(form, c) for c in chunks]

# ---------------- 生成 + 自检 ----------------
os.makedirs(os.path.join(REPO, "regex"), exist_ok=True)
universe = [f + n for n in ALL for f in FORMS]
total_cards = total_chars = 0
summary = []
for slug, machine, groups in MACHINES:
    entries = []
    bus = 0
    expected = set()
    for form, names in groups:
        expected |= {form + n for n in names}
        for pat in pack(form, names):
            bus += 1
            entries.append({"machine": machine, "bus": bus, "form": form,
                            "pattern": pat, "chars": len(pat)})
    path = os.path.join(REPO, "regex", slug + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
    # Python re 自检（find 语义 == re.search）
    hits = set()
    for e in entries:
        assert len(e["pattern"]) <= LIMIT, (machine, e["bus"])
        assert e["pattern"].startswith("^") and e["pattern"].endswith("$")
        rx = re.compile(e["pattern"])
        hits |= {u for u in universe if rx.search(u)}
    status = "OK" if hits == expected else f"MISMATCH extra={sorted(hits - expected)[:5]} missing={sorted(expected - hits)[:5]}"
    total_cards += len(entries)
    total_chars += sum(e["chars"] for e in entries)
    summary.append(f"{machine}: 卡 {len(entries)}，字符 {sum(e['chars'] for e in entries)}，"
                   f"应进 {len(expected)}，自检 {status}")
    if hits != expected:
        print("\n".join(summary))
        sys.exit(f"自检失败: {machine}")
print("\n".join(summary))
print(f"合计: {total_cards} 张卡，{total_chars} 字符（Python 自检全过；权威校验见 Java 测试工具）")
