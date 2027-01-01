# 矿典过滤正则需求（GTNH 2.9.2）

本文件是本次工作的需求基准：为矿物处理厂每台机器的 AE2 供料链路编写矿典过滤卡正则。总线方向与安装位置见[复审说明](docs/regex-review.md)。
写正则、改正则、验收，都以本文件为准；与本文件冲突的旧资料（old-archive、旧 Notion）只作参考。

## 1. 目标与总原则

- 每台机器只从 AE 网络抽取它该处理的物品：该材料的指定形态。不需要的物品绝对不能进，不能让物品走进错误的流程。
- 验收标准是**不多不漏**：对全部材料 × 全部形态的排列组合逐一断言，每台机器的正则并集命中的集合必须与本文件第 4 节推导出的「应进集合」完全相等。
- 每种机器只有一台，所有配方、入口和中间形态共用同一组过滤。按 2.9.2 实际物品优先压缩卡数，现有 7 台机器均为一台一卡。浸洗配方的液体必须另外控制。
- 每张卡一条正则，**最多 1024 字符**。本版采用 AE2 2.9.2 实际上限，撤销旧版项目自限的 250 字符。
- 导出中有物品的矿辞逐名验收，再按物品 ID 合并别名。空注册名的命中单列计数。新模组、新版本或新增物品注册可能触发短片段误收，需重新验收。

## 2. 数据基准

- 材料与路线：`GTNH-MineralDict/Assets/datasource.json`（331 条，字段 Name / NameZh / Mode）。仅开放单一形态的例外见第 4 节。
- Mode 定义（路线）：
  - 0 = 保留粉碎矿石（不进任何机器）
  - 1 = 洗矿厂（水洗）- 粉碎机 - 离心机
  - 2 = 粉碎机 - 离心机
  - 3 = 洗矿厂（水洗）- 筛选机
  - 4 = 洗矿厂（水洗）- 热力离心机 - 粉碎机
  - 5 = 已停用（原汞洗路线），保留编号，禁止使用
  - 6 = 洗矿厂（特殊浸洗）- 筛选机
  - 7 = 洗矿厂（水洗）- 保留洗净矿石
  - 8 = 洗矿厂（水洗）- 化学浸洗机（盐酸浴，仅洗净锂云母）
- 各 Mode 条数：0:2、1:243、2:6、3:66、4:10、5:0、6:1、7:2、8:1，合计 331。
- 特殊路线（datasource 的 Mode 表达不了，以本文件为准）：
  - **钛铁矿 Ilmenite**：粉碎矿形态走化学浸洗机硫酸浴（→ 金红石粉×2 ＋ 钛铁矿渣粉）；洗净矿和离心矿分别研磨，含杂粉、洁净粉进离心机，普通粉保留。datasource 中记 Mode 0 仅为占位。
  - **氟石 F FluoriteF**：粉碎矿形态走化学浸洗机氢气浴，洗净矿研磨，含杂粉和洁净粉进离心机。datasource 中记 Mode 0 仅为占位。
  - **方铅矿 Galena / 闪锌矿 Sphalerite**（Mode 7）：洗净后保留，并走铟富集：洗净方铅矿×3 ＋ 洗净闪锌矿×1 ＋ 硫酸×4000 → 铟富集溶液×8000（化学反应釜 / 大型化学反应釜）。

## 3. 形态全集与命名

每个候选后缀检查 10 种矿辞形态，前缀与 datasource 的 Name 直接拼接：

`ore`、`rawOre`、`variantOre`、`oreSmall`、`crushed`、`crushedPurified`、`crushedCentrifuged`、`dust`、`dustPure`、`dustImpure`

测试全集为（331 种完整材料 + 4 种仅原矿 + 9 种仅含杂粉）× 10 形态，共 3440 个候选矿辞。未注册的变种、贫瘠矿石和单一形态例外对应的其他形态也作为反例检查。

## 4. 机器清单与应进集合

下表按配方拆行，同名机器各行取并集。化学浸洗机只使用表中标注的四种浴液，不供汞。镍和陨铁虽有过硫酸钠配方，粉碎矿也只送水洗。

挖矿机可能直接给出主线中间产物。Mode 决定粉碎矿和洗净矿的分流，已有的离心矿一律研磨，含杂粉、洁净粉一律离心。每个非终点矿辞只去一台机器。

- 铂矿石 `Platinum` 和硫铂矿 `Cooperite` 均走 Mode 4（粉碎 → 水洗 → 热力离心 → 粉碎）。普通硫铂矿粉 `dustCooperite` 继续送工业离心机，铂金属粉 `dustPlatinumMetallicPowder` 留存。
- 铱 `Iridium`、陨铁 `MeteoricIron`、锇 `Osmium` 走 Mode 4（粉洗热离粉）。粉碎矿水洗，洗净矿进热力离心机，离心矿再研磨。
- 秘银 `Mithril`、镍 `Nickel`、铂金属矿 `PlatinumMetallicPowder` 走 Mode 1（粉洗粉离）。粉碎矿水洗，洗净矿只进粉碎机，洁净粉进离心机。洗净铂金属矿 `crushedPurifiedPlatinumMetallicPowder` 与洗净铂矿石 `crushedPurifiedPlatinum` 分开处理。
- 黄铜矿 `Chalcopyrite` 走 Mode 4，水洗、热力离心、研磨。锂云母 `Lepidolite` 走 Mode 8，粉碎矿先水洗，洗净矿进盐酸浴。
- 镓 `Gallium`、碳 `Carbon`、暗影秘银 `Ceruclase`、𫓧 `Flerovium_GT5U` 走 Mode 1。
- 沥青铀矿 `Pitchblende` 走 Mode 1（粉洗粉离）。原矿研磨后水洗，洗净矿 `crushedPurifiedPitchblende` 只进粉碎机，产出的洁净粉 `dustPurePitchblende` 进离心机。
- 独居石 `Monazite` 走 Mode 1（粉洗粉离）。洗净矿 `crushedPurifiedMonazite` 只进粉碎机，洁净粉 `dustPureMonazite` 进离心机，普通粉 `dustMonazite` 留存。
- 海绿石 `Glauconite` 和海绿石矿砂 `GlauconiteSand` 走 Mode 2。原矿研磨成粉碎矿，再研磨成含杂粉，最后离心。直接收到的洗净矿研磨成洁净粉后离心。

**暂定范围，未实机核对。** 补录的 14 种 GT++ 矿没有逐矿详细核对，暂按文档默认 Mode 1 处理。收取 40 种贫瘠矿石、9 种额外含杂粉，排除含杂氯化镧粉，以及额外 4 种原矿直接研磨的决定也未实际核对。现阶段尚未遇到，待实际产出后复查。详见[裁定与完整名单](docs/decisions-2026-12-24.md#挖矿机直出形态与补录路线)。

应进集合按 Mode、形态和明确的单一形态例外推导。RecEx 实证锚点（2.9.2）：研磨机吃粉碎矿出含杂粉、吃洗净矿出洁净粉（dustPure）；热力离心机吃洗净矿出离心矿。含杂粉和洁净粉按有离心配方即收的原则核定。2.9.2 Oracle 矿辞及离心机输入 ID 证实，范围内 331 种完整矿链材料都收两种粉，包括砷黄铁 Arsenopyrite 和生硅 Silicon。中文显示名有歧义时以矿辞和物品 ID 为准。

| 机器 | 应进形态 | 材料范围 |
|---|---|---|
| 粉碎机 | ore、rawOre | 全部 331 种完整材料 |
| 粉碎机 | ore | 额外仅收 HeeEndPowder、HeeStardust、HeeIgneousRock、Steel |
| 粉碎机 | variantOre | 331 种中的 240 种，见 `tools/variant-ores.json` |
| 粉碎机 | oreSmall | 331 种中的 40 种，见 `tools/small-ores.json`。研磨产出小撮粉和石头粉 |
| 洗矿机（水洗） | crushed | Mode 1、3、4、7、8 |
| 化学浸洗机（过硫酸钠浴） | crushed | Mode 6 |
| 化学浸洗机（硫酸浴） | crushed | Ilmenite（特殊路线） |
| 化学浸洗机（氢气浴） | crushed | FluoriteF（特殊路线） |
| 化学浸洗机（盐酸浴） | crushedPurified | Mode 8（Lepidolite） |
| 热力离心机 | crushedPurified | Mode 4 |
| 粉碎机 | crushedPurified | Mode 0、1、2 |
| 粉碎机 | crushedCentrifuged | 全部 331 种完整材料 |
| 粉碎机 | crushed | Mode 2 |
| 离心机 | dust | 仅 Cooperite，每次消耗 6 份硫铂矿粉 |
| 离心机 | dustImpure、dustPure | 全部 331 种完整材料 |
| 离心机 | dustImpure | 额外仅收 Stone、Flint、Netherrack、Endstone、Basalt、Marble、Redrock、GraniteBlack、GraniteRed |
| 筛选机 | crushedPurified | Mode 3、6 |
| 化学反应釜（铟富集） | crushedPurified | Galena、Sphalerite |

除硫铂矿粉外，普通粉和小撮粉均为处理终点。油砂、氯化镧、矿莓和装甲碎片堆不收。

## 5. 过滤机制契约（AE2 源码核实结论，2026-12-24）

对象：GTNH 分叉 AE2（2.9.2 为 rv3-beta-1104-GTNH），类 `appeng.util.prioitylist.OreFilteredList`。

- **双模式**：过滤串只要含 `\ ^ $ + ( ) [ ]` 任一字符，整串原样 `Pattern.compile` 后以 `find()` 语义匹配物品的矿辞名；不含这些字符则走通配符布尔模式。本项目的正则一律走正则模式。
- **find 语义**：不是全串匹配。每条正则必须自带 `^...$` 锚定，否则会子串误命中（如 `crushedIron` 命中 `crushedIronXxx` 类名字）。
- **anyMatch 语义**：一个物品有多个矿辞名时，任一名命中即抽取。测试以矿辞名为粒度；有 Oracle 导出时再按物品 ID 检查跨机冲突，单列同名但缺直接配方的物品。
- **环视**：四种环视（`(?=`、`(?!`、`(?<=`、`(?<!`）在当前运行时（现代 Java）全部可用，实测通过；负向前瞻是旧矿典的主力排除写法，可继续用。
- **静默失败**：正则有任何语法错误，异常被吞（只记 debug 日志），过滤器变 null，总线一件不抽、游戏内无提示。因此测试工具必须逐条实际编译校验，不许只查长度。
- **服务端无二次截断**：上限只在 GUI 文本框；本项目按第 1 节的 1024 字符契约执行。

## 6. 写法规约

- 沿用旧矿典的压缩思路：公共前缀因子化、字符类、 alternation 分组、必要时用负向前瞻做排除；但一切以测试通过为准，不为压缩牺牲正确性。
- 每条正则自带 `^` 与 `$`；形态前缀必须可区分，分支共用首尾锚点时必须分组。可用短片段和负向前瞻区分材料，要求通过第 7 节的两套验收。
- 同名近似材料（如 Niter 钾硝石 / Saltpeter 硝石、Bauxite / BauxiteSlag 类）必须逐一核对归属机器，测试用例里设专项断言。
- 正则按机器存放在 `regex/` 目录，一台机器一个文件，文件头注明：机器名、总线序号、形态、字符数。文件格式用 JSON：`{machine, bus, form, pattern, chars}` 数组。`bus` 为 1，`form` 按第 3 节顺序用 `|` 连接实际接收的形态。另同步生成[可粘贴清单](docs/regex-cards.md)。

## 7. 测试工具要求

- 输入：`regex/` 全部正则 ＋ datasource 推导出的应进集合（按第 4 节规则生成，不许把正则反推成期望）。
- 对 3440 个矿辞名逐一断言：每台机器正则并集的命中集合 == 应进集合，多一个、少一个都算失败并逐项列出。
- 逐条校验：可编译（用 Java 语义的正则引擎验证；注意 Java 与其他引擎在后向长度等细节上的差异，优先用本机 JDK 跑）、长度 ≤ 1024、带 `^$` 锚定。验证实际命中的形态、单卡数量与粘贴清单。
- Oracle 验收用 Java 逐机核对实际非空矿辞与第 4 节期望集合，按物品 ID 检查跨机冲突、配方、浴液和下游去向。未找到直接配方的同名物品逐项披露，待实机验证。
- 输出报告：每台机器命中数 / 应进数、失败明细、总字符数与卡数统计。
- 工具放在 `tools/` 目录，可重复运行；datasource 或正则任一变更后必须重跑并全绿才算交付。

## 8. 未定事项

- 下游粉处理机器（旧分类的电解机、熔炉等）是否纳入本次范围，未定：本次先覆盖第 4 节清单。纳入时在本文件追加机器行，再补正则与测试。
- 离心机粉形态已按第 4 节定版，含杂粉和洁净粉的核定明细见 `tools/centrifuge-expected.json`。
