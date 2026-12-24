# 矿辞路线裁定记录（2026-12-24，泡菜裁定）

裁定原文：「裁定的01-04除了钛铁矿使用硫酸配方，其他使用新路线，但同时钛铁矿的其他形态（例如粉和含杂）需要正常处理；05中铅使用水洗方案，稀土使用正常配方，氟石F使用氢气那条路线；可选优化中全都不优化，保留现状不变；沥青铀矿、充能赛特斯石英漏的，需要补充进去，软矿一族、矿砂一族也收录进去，油砂依旧不处理。另外，还有方铅矿和闪锌矿只进行到洗净然后就进行保留，需要进行铟富集溶液的配方。」

## 落地（datasource.json，本地已改未推送）

- 01：Rubracium、Lautarite Mode 2 → 1。
- 02：原 Mode 1 中带筛分配方的 39 个条目（名单 38 行，Saltpeter 与 Niter 为两条）全部 Mode 1 → 3（其中 1 条原本已是 Mode 3，实际改动 38 条）。
- 03：Ilmenite 走硫酸线——datasource 的 Mode 字段无法表达此路线（生成器只定义 0–7），暂保留 Mode 0 并以本文件与页面标注为准：粉碎矿走硫酸浸洗（硫酸×1000 → 金红石粉×2 + 钛铁矿渣粉）；其粉、含杂等其他形态仍按正常处理，不走硫酸。
- 04：plain Fluorite 补收——但 2.9.2 数据中仍未查到 crushedFluorite 形态，datasource 暂无法落条目；页面保留「待 NEI 实机确认后补 Mode 1」标注。此为唯一未完全落地的裁定。
- 05：Lead Mode 0 → 1（水洗方案）；RareEarthI/II/III Mode 0 → 1（正常配方）；FluoriteF 走氢气浸洗路线——同样无法用 Mode 字段表达，暂保留 Mode 0 并以标注为准。
- 可选优化（汞洗 9 条、过硫酸钠洗约 30 条）：全部不优化，保留现状，未改动。
- 补录：Pitchblende（沥青铀矿）Mode 3、ChargedCertusQuartz（充能赛特斯石英）Mode 3、Talc（滑石）/Bentonite（膨润土）/Kaolinite（高岭石）/Vermiculite（蛭石）/FullersEarth（漂白土）Mode 1，已写入 datasource。
- 矿砂一族（玄武岩矿砂、花岗岩矿砂、石榴石矿砂、石英矿砂）：已收录进页面清单；英文矿辞名未确认，datasource 暂未落条目，待 NEI 确认英文名后补（乱填会让生成器拼出错误矿辞）。
- 油砂 Oilsands：明确不处理，未收录。
- Galena（方铅矿）、Sphalerite（闪锌矿）Mode 1 → 7（水洗到洗净后保留），正好落进原空置的 Mode 7 定义。
  - 铟富集溶液配方（2.9.2 RecEx 实查）：化学反应釜/大型化学反应釜：洗净的方铅矿矿石×3 + 洗净的闪锌矿矿石×1 + 硫酸×4000 → 铟富集溶液×8000（150 EU/t，60 ticks）；大型釜批量版：×27 + ×9 + 硫酸×36000 → ×72000（480 EU/t，160 ticks）。下游：铟富集溶液×8000 + 铝粉×4（编程电路 1）→ 小撮铟粉×1 + 铅锌溶液×8000。

## 改后条目统计

共 306 条：Mode 0 = 2（Ilmenite、FluoriteF，均特殊路线标注）、Mode 1 = 216、Mode 2 = 4、Mode 3 = 69、Mode 4 = 4、Mode 5 = 8、Mode 6 = 1、Mode 7 = 2（Galena、Sphalerite）。

## 2026-12-24 晚 NEI 实机确认（泡菜截图）

- 氟石 F 粉碎形态 = crushedFluoriteF，与 datasource 现有条目 FluoriteF 拼接结果一致，条目名无误；其氢气浸洗特殊路线标注不变。
- 石英矿砂：oreQuartzSand / rawOreQuartzSand / dustQuartzSand（GregTech），另有 Witching Gadgets 的 clusterQuartzSand。按生成器拼接规则 Name = QuartzSand，已落入 datasource（Mode 1）。
- plain 氟石 crushedFluorite 本次截图未覆盖，仍无据，继续保留「待确认」标注。
- 玄武岩矿砂、花岗岩矿砂、石榴石矿砂仍待确认，不套用 QuartzSand 命名规律硬拼。

## 2026-12-24 晚第二轮 NEI 实机确认（泡菜补图）

- 玄武岩矿砂 dustBasalticMineralSand → Name = BasalticMineralSand，已落 datasource（Mode 1）。
- 花岗岩矿砂 dustGraniticMineralSand → Name = GraniticMineralSand，已落 datasource（Mode 1）。
- 石榴石矿砂 dustGarnetSand → Name = GarnetSand，已落 datasource（Mode 1）。（三种矿砂命名规律各不相同，幸未套用 QuartzSand 硬拼。）
- 氟石：gemFluorspar 只证明 BartWorks 材料 Fluorspar 的宝石形态存在（该条目本已在表中，现 Mode 3）；plain Fluorite（GT 本体）的 crushedFluorite 仍无任何实据，继续待确认，不得以 gemFluorspar 冒充证据。
- datasource 现共 310 条（Mode 1 = 220）。

## 2026-12-24 晚第三轮 NEI 实机确认（泡菜补图，全表收尾）

- 滑石 dustTalc、膨润土 dustBentonite、高岭石 dustKaolinite、蛭石 dustVermiculite、漂白土 dustFullersEarth、沥青铀矿 dustPitchblende、充能赛特斯石英 dustChargedCertusQuartz：七个实机名与 datasource 现有条目名逐一核对，全部一致，无需改名，均标已实机确认。
- plain Fluorite：泡菜实机确认「粉碎的萤石矿石不存在」，crushedFluorite 条目彻底关闭、不收录（2.9.0 changelog 所说 Fluorite 改走正常矿链，实机无此形态，以实机为准）。
- 至此全表无待确认项残留。剩余未闭环事项均非实机确认类：datasource 未推 GitHub（等泡菜发话）；钛铁矿/氟石 F 特殊路线无生成器 Mode（等他决定是否改 Program.cs）；筛选段概率数据缺失（期望产量维持槽位口径）；页面分享链接需同步新版。

## 2026-12-24 生成器 Program.cs 事项关闭（泡菜说明）

- 泡菜原话：「那个我记得是用来生成测试用例的，那是前AI时代的产物，现在应该不需要了」——生成器 Program.cs 已弃用，不为它改代码。
- 「给钛铁矿硫酸线、氟石 F 氢气线加 Mode 定义」事项直接关闭，不再是待办。
- 钛铁矿、氟石 F 两条特殊路线以 datasource 的 Mode 0 ＋ 页面/裁定记录标注为正式口径，不算缺陷、不算未闭环项。
- 此后全表未闭环仅剩：Mode 3 筛选概率核实（进行中）；页面分享链接同步新版（泡菜操作）。

## 正则交付后裁定（2026-12-24 20:51，泡菜）
- 离心机口径：保持现状——Mode 1、2 材料按 RecEx 有配方即收，含杂粉与洁净粉都进离心机（应进 446 名 / 18 卡），不做 Mode 间严格分工。此口径定版，REQUIREMENTS 第 8 节该未定项关闭。
- Arsenopyrite、Silicon：先按现在来（datasource 保持 Mode 1 不动）。泡菜说明：这两条不是格雷的矿，他在游戏里能搜到物品，但不像格雷物品那样能看到矿辞，实际情况未明；待日后查清再议。正则侧维持按 Mode 规则的现状（洗矿机/粉碎机（洗净矿）收其对应形态；离心机因 RecEx 无配方不收其粉）。
