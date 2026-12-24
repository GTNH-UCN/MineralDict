# MineralDict（GTNH 2.9.2 矿辞与处理路线）

本仓库是 GTNH 2.9.2 矿物处理路线的定版资料库：材料清单、各机器的矿典过滤正则与自动验收工具。

## 结构

- `GTNH-MineralDict/Assets/datasource.json` — 材料定版数据（310 条，Name / NameZh / Mode），2026-12-24 完成 2.9.2 全量核查与裁定。
- `REQUIREMENTS.md` — 本次正则工作的需求基准：机器应进集合推导规则、AE2 过滤机制契约、验收标准。
- `regex/` — 13 台机器的矿典过滤正则（一机一文件，{machine, bus, form, pattern}），共 75 卡，每条 ≤250 字符、自带 ^$。
- `tools/` — 正则生成器（generate_regex.py）、AE2 语义测试工具（RegexTester.java + run_tests.sh）、离心机粉形态核定脚本与明细。
- `docs/` — 路线总表页面存档（route-table.html，即「GTNH 矿辞处理路线总表（2.9.2）」空间的导出副本）、核查总报告、裁定记录、Mode 3 期望产出、AE2 矿典卡核实报告、正则交付报告；`docs/evidence/` 为核查证据数据，`docs/analysis/` 为核查分析脚本。
- `archive/` — 2.7.2 时代旧资料归档（legacy-272 分类清单与生成脚本、旧 readme、.idea）。

## 验收

`bash tools/run_tests.sh`：对 310 材料 × 8 形态逐台断言不多不漏，当前全绿（近似名专项 9568 项失败 0）。
