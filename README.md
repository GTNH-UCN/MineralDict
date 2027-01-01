# MineralDict（GTNH 2.9.2 矿辞与处理路线）

本仓库是 GTNH 2.9.2 矿物处理路线的资料库：材料清单、各机器的矿典过滤正则与自动验收工具。

**[直接复制 7 台机器的 7 条正则](docs/regex-cards.md)**。每台机器共用一张卡。粉碎机 994 字符，已包括全部入口和中间研磨。化学浸洗机共用一张卡，须另按配方控制供液。

**已停用汞洗。** 独居石、秘银、镍、铂金属矿走粉碎 → 水洗 → 粉碎 → 离心。铱、陨铁、锇走粉碎 → 水洗 → 热力离心 → 粉碎。[按当前配置查看换卡顺序](docs/regex-review.md#换卡清单)。

[独立复审、换卡清单与验证边界](docs/regex-review.md)记录了挖矿机直接出料的分流、换卡位置和 31 个待核实的同名物品。**14 种 GT++ 矿按默认路线暂定，贫瘠矿石、额外含杂粉、氯化镧排除和 4 种单独原矿均未实机核对。** 见[裁定清单](docs/decisions-2026-12-24.md#挖矿机直出形态与补录路线)。

## 结构

- `GTNH-MineralDict/Assets/datasource.json` — 331 种完整矿链材料（Name / NameZh / Mode）。额外 4 种原矿和 9 种含杂粉只开放单一形态。
- `REQUIREMENTS.md` — 本次正则工作的需求基准：机器应进集合推导规则、AE2 过滤机制契约、验收标准。
- `regex/` — 7 台机器的矿典过滤正则（一机一文件，{machine, bus, form, pattern, chars}），共 7 卡，每条 ≤1024 字符、自带 ^$。
- `tools/` — 正则生成器（generate_regex.py）、AE2 语义测试工具（RegexTester.java + run_tests.sh）、离心机粉形态核定脚本与明细。
- `docs/` — [331 条路线总表存档](docs/route-table.html)（仍含旧汞洗及独居石、沥青铀矿筛选路线）、核查总报告、裁定记录、Mode 3 期望产出、AE2 矿典卡核实报告、正则交付报告。`docs/evidence/` 为核查证据数据，`docs/analysis/` 为核查分析脚本。
- `archive/` — 2.7.2 时代旧资料归档（legacy-272 分类清单与生成脚本、旧 readme、.idea）。

## 验收

[独立交叉检查入口](docs/regex-review.md#独立交叉检查)列出版本基线、分流依据和需要单独核对的物品与浴液。

将 `JDK_HOME` 指向本机 JDK 后运行 `bash tools/run_tests.sh`。Java 验收覆盖 344 个后缀 × 10 种形态和 7,140 项近似名检查。压缩版按 2.9.2 实际物品验收，发布前还需[复跑 Oracle](docs/regex-review.md#文件与复跑)，核对实际矿辞、物品 ID 和配方。升级整合包或改动矿辞后需重新验收。
