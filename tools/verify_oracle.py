#!/usr/bin/env python3
"""只读核对 2.9.2 Oracle 的矿辞、物品 ID 和启用的配方。用法见 docs/regex-review.md。"""
import argparse
from collections import defaultdict
import json
import os
import subprocess
from pathlib import Path
import re

import ijson

ROOT = Path(__file__).resolve().parents[1]
# 同一张浸洗卡按矿辞逐项核对浴液，不能用五种配方的并集替代。
BATH = {
    **{"crushed" + name: "mercury" for name in (
        "Iridium", "MeteoricIron", "Mithril", "Nickel", "Osmium", "PlatinumMetallicPowder")},
    "crushedCertusQuartz": "sodiumpersulfate",
    "crushedIlmenite": "sulfuricacid",
    "crushedFluoriteF": "hydrogen",
    "crushedPurifiedLepidolite": "hydrochloricacid_gt5u",
}
MACHINES = {
    "macerator": ("macerator", None),
    "ore-washer": ("orewasher", "water"),
    "chem-bath": ("chemicalbath", None),
    "chem-reactor-indium": ("chemicalreactor", "sulfuricacid"),
    "thermal-centrifuge": ("thermalcentrifuge", None),
    "centrifuge": ("centrifuge", None),
    "sifter": ("sifter", None),
}


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_oracle(path):
    # 导出约 420 MiB，逐配方表读取，避免一次展开所有模组的数据。
    inputs = defaultdict(set)
    outputs = defaultdict(set)
    bath_fluids = defaultdict(set)
    with path.open("rb") as source:
        ores = next(ijson.items(source, "domains.item.entries"))
        source.seek(0)
        for table in ijson.items(source, "domains.item.recipeMaps.item"):
            users = [(m, f) for m, (k, f) in MACHINES.items() if table["id"] == "gt.recipe." + k]
            if not users:
                continue
            for recipe in table["recipes"]:
                if not recipe["enabled"]:
                    continue
                fluids = {x["id"] for x in recipe["fluidInputs"]}
                ids = {x["id"] for x in recipe["itemInputs"]}
                for machine, fluid in users:
                    if fluid is None or fluid in fluids:
                        inputs[machine].update(ids)
                        for item in ids:
                            if machine == "chem-bath":
                                bath_fluids[item].update(fluids)
                            outputs[machine, item].update(x["id"] for x in recipe["itemOutputs"])
    return ores, inputs, outputs, bath_fluids


def verify(path):
    ores, inputs, outputs, bath_fluids = load_oracle(path)
    registered = {k for k, items in ores.items() if items}
    java = Path(os.environ["JDK_HOME"]) / "bin/java" if "JDK_HOME" in os.environ else "java"
    subprocess.run([java, "-Dfile.encoding=UTF-8", ROOT / "tools/RegexTester.java", ROOT, "--registered"],
                   input="".join(t + "\n" for t in sorted(registered)), encoding="utf-8", check=True)
    names = {d["Name"] for d in read("GTNH-MineralDict/Assets/datasource.json")}
    routes = defaultdict(set)
    errors = []
    for prefix, filename in (("variantOre", "variant-ores"), ("oreSmall", "small-ores")):
        materials = sorted(n for n in names if ores.get(prefix + n))
        if materials != read(f"tools/{filename}.json"):
            raise SystemExit(f"{prefix} 清单与 Oracle 不一致")
        for name in materials:
            for item in ores[prefix + name]:
                if item["id"] not in inputs["macerator"]:
                    errors.append(f"{prefix} 无研磨配方 {item['id']}")

    forms = ("ore", "rawOre", "variantOre", "oreSmall", "crushed", "crushedPurified",
             "crushedCentrifuged", "dust", "dustPure", "dustImpure")
    universe = {f + n for n in names for f in forms}
    universe.update(("oreHeeEndPowder", "oreHeeStardust", "oreHeeIgneousRock", "oreSteel",
                     "dustImpureStone", "dustImpureFlint", "dustImpureNetherrack", "dustImpureEndstone",
                     "dustImpureBasalt", "dustImpureMarble", "dustImpureRedrock", "dustImpureGraniteBlack",
                     "dustImpureGraniteRed"))
    # 空注册也计数，只有绑定实际物品的名字参与分流。
    empty_hits = set()
    for machine in MACHINES:
        cards = read(f"regex/{machine}.json")
        patterns = [re.compile(c["pattern"]) for c in cards]
        matches = {k for k in ores if any(p.search(k) for p in patterns)}
        empty_hits.update(matches - registered)
        tags = matches & registered
        if machine == "chem-bath" and tags != set(BATH):
            errors.append(f"浸洗矿辞与浴液清单不符 {sorted(tags ^ set(BATH))}")
        expected = {k for k in universe if any(p.search(k) for p in patterns)}
        if tags != expected:
            errors.append(f"{machine} 实际注册与测试全集的命中差异 {sorted(tags ^ expected)}")
        ids = set()
        for tag in sorted(tags):
            tag_ids = {it["id"] for it in ores[tag]}
            ids.update(tag_ids)
            if machine == "chem-bath" and tag in BATH:
                for item in tag_ids:
                    if BATH[tag] not in bath_fluids[item]:
                        errors.append(f"{tag} {item} 缺少 {BATH[tag]} 配方")
                    other = (bath_fluids[item] & set(BATH.values())) - {BATH[tag]}
                    if other:
                        print(f"  {tag} 应供 {BATH[tag]}，另可用 {sorted(other)}")
            if not tag_ids & inputs[machine]:
                errors.append(f"{machine} {tag} 没有对应的直接输入配方")
        for item in ids:
            routes[item].add(machine)
        # 同名异物可能由 GT 统一处理，保留逐 ID 差异，不能据此断言游戏会拒收。
        indirect = ids - inputs[machine]
        print(f"{machine}: {len(tags)} 名，{len(ids)} 个物品，缺直接配方 {len(indirect)}")
        for item in sorted(indirect):
            print(f"  待核实 {item}")
    intermediates = {it["id"]: tag for tag, values in ores.items()
                     if tag.startswith(("crushed", "dustImpure", "dustPure")) or tag == "dustCooperite"
                     for it in values}
    for item, machines in routes.items():
        if len(machines) > 1:
            errors.append(f"{item} 跨机器命中 {sorted(machines)}")
        for machine in machines:
            for output in outputs[machine, item]:
                if output in intermediates and output not in routes:
                    errors.append(f"{machine} {item} 产出的 {intermediates[output]} 无下游接收")
    # 反查实际有加工配方的矿石与中间产物，不以 datasource 是否收录为前提。
    # 同物品的 Copper / AnyCopper 等别名只需一条生效。排除项不得被其他别名带入。
    processable = set().union(*inputs.values())
    for tag, entries in ores.items():
        if tag != "dustCooperite" and not tag.startswith(
                ("ore", "rawOre", "variantOre", "crushed", "dustPure", "dustImpure")):
            continue
        excluded = (tag.endswith("Oilsands") or tag.startswith("oreberry")
                    or tag in ("oreKnightmetal", "dustImpureLanthanumChloride"))
        for entry in entries:
            item = entry["id"]
            if excluded and item in routes:
                errors.append(f"排除物品被收取 {tag} {item}")
            elif not excluded and item in processable and item not in routes:
                errors.append(f"有配方但未分流 {tag} {item}")
    print(f"Oracle 共 {len(ores)} 名，非空 {len(registered)} 名，另匹配 {len(empty_hits)} 个空注册名，正则命中 {len(routes)} 个不同物品")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oracle", type=Path)
    verify(parser.parse_args().oracle)
