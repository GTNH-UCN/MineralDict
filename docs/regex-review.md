# GTNH 2.9.2 矿辞正则独立复审与变更说明

初次交付为 75 卡。首次复审补齐 11 个下游漏项和 233 个变种原矿矿辞，得到 86 卡。随后按挖矿机直出形态补录 21 种完整矿链材料，扩充其他入口并新增盐酸浴。当时按 14 个用途拆分，总计 113 卡、2,610 个应进矿辞。相对 86 卡版本新增 674 名，原有名称全部保留，只有 `crushedGlauconite` 从水洗改送粉碎机。

**暂定，未实机核对。** 14 种 GT++ 矿未逐矿详细核对，暂用文档默认的水洗 → 研磨 → 离心。收 40 种贫瘠矿石、9 种额外含杂粉和 4 种仅入口研磨的原矿，以及排除氯化镧的决定也都未实际核对。目前尚未遇到这些物品，待实际产出再验证。详见[名单和裁定](decisions-2026-12-24.md#挖矿机直出形态与补录路线)。

## 独立交叉检查

Git 基线 `bfebf2a` 包含 310 种材料、75 张卡。86 卡和 113 卡是复审过程中的本地中间结果，没有单独提交。下表旧卡数取自压缩前的 113 卡版本。当前交付为 331 种完整矿链材料、7 台机器、7 张卡。

1. 从[需求第 4 节](../REQUIREMENTS.md#4-机器清单与应进集合)、[材料表](../GTNH-MineralDict/Assets/datasource.json)及单一形态例外独立推导每台机器的应进集合。按实体机器合并各阶段，避免从生成器或正则反推期望。
2. 直接读取 `regex/*.json` 或[粘贴清单](regex-cards.md)里的交付串，用 Java 的 `find()` 语义逐名比对。复核现有文件时跳过[复跑步骤](#文件与复跑)里的生成器，避免覆盖待查内容。
3. 有 2.9.2 Oracle 导出时，按物品 ID 合并全部矿辞，检查任一别名命中后是否跨机、是否有对应配方。单列空注册、31 个缺直接配方的同名物品，以及共用浸洗机时有两种浴液可选的 2 种矿。仅有仓库文件时，可验证候选矿辞分流，无法复现完整的物品与配方检查。

## 换卡清单

**从上一版（`d006948`）升级，只需更新三张卡。** 先更新化学浸洗机（157 → 138 字符），让它停止抽取粉碎铂矿和粉碎硫铂矿。再更新工业离心机（341 → 351 字符）接收硫铂矿粉，最后更新洗矿机（456 → 437 字符）接收这两种粉碎矿。粉碎机和热力离心机已覆盖后续矿石形态。

若仍使用 `ca06208` 的配置，还需补上沥青铀矿的改动。先更新筛选机（727 → 715 字符），再更新粉碎机（1,005 → 1,001 字符），避免两台机器同时抽取洗净矿。

**[直接复制 7 张卡](regex-cards.md)**。每种实体机器一台，所有配方共用一张卡。旧方案按每形态分开枚举、每 250 字符拆卡，导致仅入口就要 38 张。现按 AE2 2.9.2 实际上限 1024 字符合并。由 113 卡降至 **7 卡**，加入硫铂矿粉后共 2,611 个应进矿辞。

从旧分组方案升级时，停用所有旧分组，按下表各配置一条，避免旧规则继续并行供料。复制粘贴清单中的整行，包含首尾 `^`、`$`。粉碎机输入框应显示 1001/1024。过滤串保存在总线部件上，单独移卡不能带走配置。

| 实体机器 | 旧卡 → 新卡 | 字符 | 应进矿辞 | 不同物品 ID | 说明 |
|---|---:|---:|---:|---:|---|
| [粉碎机](../regex/macerator.json) | 64 → 1 | 1001 | 1530 | 11241 | 入口 946、粉碎矿 6、洗净矿 247、离心矿 331 |
| [洗矿机](../regex/ore-washer.json) | 12 → 1 | 437 | 316 | 322 | 水洗，排除直接研磨和浸洗的粉碎矿 |
| [化学浸洗机](../regex/chem-bath.json) | 5 → 1 | 138 | 10 | 10 | 粉碎矿 9、洗净锂云母 1 |
| [热力离心机](../regex/thermal-centrifuge.json) | 1 → 1 | 155 | 13 | 13 | 洗净矿 |
| [离心机](../regex/centrifuge.json) | 27 → 1 | 351 | 672 | 670 | 含杂粉 340、洁净粉 331、硫铂矿粉 1 |
| [筛选机](../regex/sifter.json) | 3 → 1 | 715 | 68 | 70 | 洗净矿 |
| [化学反应釜](../regex/chem-reactor-indium.json) | 1 → 1 | 38 | 2 | 2 | 洗净方铅矿、洗净闪锌矿 |

**浸洗机要控制供液。** 过硫酸钠仅用于粉碎赛特斯石英 `crushedCertusQuartz`，硫酸用于粉碎钛铁矿，氢气用于粉碎氟石 F，盐酸用于洗净锂云母。其余 6 种粉碎矿使用汞。2.9.2 导出显示，其中镍和陨铁（`Nickel`、`MeteoricIron`）还能消耗过硫酸钠。矿辞卡无法指定机器选择哪条配方。若共用库存，须在供液或投料端隔离这两种矿与过硫酸钠，例如分批投料并确认余液已耗尽。未验证游戏内配方优先级。

**供料方向**。从 ME 网络向相邻机器库存供料时，过滤要放在实际向机器送货的 AE2 输出总线或对应的过滤链路上。AE2 的输入总线将物品从相邻库存抽回网络。GT 的 ME 输入总线又是另一种部件，自动拉取会遍历可见库存，按数量门槛配置最多 16 槽，不能假设它会执行这里的正则。使用子网时要确保没有绕过过滤的供料路径。依据为本机 AE2 rv3-beta-1104-GTNH 的 `PartExportBus.doOreDict`、[输入总线机制](ae2-oredict-filter.md)和 GregTech 5.09.54.277 的 `MTEHatchInputBusME.refreshItemList`。本次未改动游戏内配置。

## 复审发现和处理

黄铜矿恢复水洗 → 热力离心 → 研磨。锂云母水洗后用盐酸浴，Oracle 配方 `12fbe88a9109ddf6` 消耗 1,000 mB 盐酸。镓、碳、暗影秘银、𫓧按 Mode 1。海绿石与海绿石矿砂从原矿起连续研磨两次后离心。挖矿机直接给出洗净矿时，保留筛分、热力离心、盐酸浴和铟富集的专用去向，其余洗净矿研磨。直接给出离心矿或两种粉时，分别送研磨和离心。

| 材料 | 原因及处理 | 2.9.2 直接证据 |
|---|---|---|
| Platinum | Mode 5 → 4，水洗 → 热力离心 → 研磨，铂金属粉留存 | 水洗 `441a06a3abcedf71`、热离 `1ee9f43b2b62232c`、研磨 `53c05d7bcab80cbf` |
| Cooperite | Mode 5 → 4，水洗 → 热力离心 → 研磨。工业离心机每次消耗 6 份 `dustCooperite` | 水洗 `dea3b761055402ff`、热离 `b38d6913fe257013`、研磨 `f908b35435281d15`、离心 `c5f69147b6cb4898` |
| Pitchblende | Mode 3 → 1，洗净沥青铀矿只进粉碎机，洁净粉进离心机 | 水洗配方 `7a453db58649baa0` 产出洗净矿，研磨配方 `c844f554a7861fcf` 产出洁净粉，离心配方 `dd7fec16c23a25f5` 产出普通粉 |
| Arsenopyrite、Silicon | 中文名“砷铁矿、硅”未关联到“砷黄铁、生硅”。两者均保留 Mode 1，补收 `dustImpure` 和 `dustPure`，共 4 名 | BartWorks 的 `gt.bwmetagenerateddustimpure@10`、`gt.bwmetagenerateddustpure@10` 和 GT 的 `gt.metaitem.01@3020`、`gt.metaitem.01@4020` 各有离心配方 |
| FluoriteF | 氢气浴后补收 `crushedPurifiedFluoriteF` 研磨，两种粉离心，共 3 名 | 氢气浴配方 `dc22c64df9b36e2b` 的输出槽为洗净矿 ×4、含杂粉 ×2、洁净粉 ×1，见[原始核查](evidence/report.md)。洗净矿有研磨配方 `a2c206e9e22ca2aa` |
| Ilmenite | 粉碎矿只进硫酸浴。补收 `crushedPurifiedIlmenite`、`crushedCentrifugedIlmenite` 分别研磨，两种粉离心，共 4 名 | GT 的 `gt.metaitem.01` 元数据 6918、7918 有研磨配方，3918、4918 有离心配方。普通粉和钛铁矿渣粉均不在本轮粉处理范围 |
| 变种原矿 | 下界铁矿等只有带环境前缀的名字及 `variantOre` 等别名，原入口漏收。按材料表和实际注册交集首次加入 233 名，本轮再加 7 名 | 例如 `gregtech:gt.blockores2@1032` 注册了 `variantOreIron`，研磨配方 `1b6effc6d84de029`。9,568 个变种物品中 8 个已由旧入口覆盖，净增 9,560 个，全部有研磨配方 |

`AnyCopper` 已覆盖本次导出的铜矿链。铁和生铁都能注册到 `AnyIron`，去向相同。按物品 ID 去重后，672 个离心矿辞对应 670 种物品。普通粉仅收硫铂矿粉。方铅矿和闪锌矿洗净后只去铟富集，卡本身不控制 3 比 1 投料。

## 验收与边界

- [Java 报告](../tools/test-report.txt)按 AE2 的 `Pattern.asPredicate()` 对 344 × 10 = 3,440 个候选矿辞逐机比较独立推导的应进集合。7 条共 2,835 字符，最长 1,001 字符，均可编译。51 组近似名 × 2 个名称 × 10 形态 × 7 台机器共 7,140 项通过。与 `d006948` 对比全部注册名，只有 `crushedPlatinum`、`crushedCooperite` 从化学浸洗机改送水洗，离心机新增 `dustCooperite`。
- 2.9.2 中文 Oracle 导出 `gtnh-oracle-20261203-105337627.json` 共 57,070 个矿辞。Java 逐机核对全部 30,407 个有物品的名称，2,611 个命中名各自至少有一个物品满足相应机器的直接配方输入，洗矿和浸洗另查液体。12,328 个命中物品 ID 无跨机冲突，直接配方产出的粉碎矿、洗净矿、离心矿、含杂粉、洁净粉和硫铂矿粉均有下游接收。此检查不模拟库存、配方优先级、概率、并行或吞吐。
- **适用范围只到本次导出。** 26,663 个空注册名中有 6,575 个也能匹配压缩正则，当前没有对应物品，不会带入额外物品。新增注册或升级可能导致误收，届时必须重新核对实际物品和路线。不能将此版当作任意未来名称的严格白名单。
- **31 个同名物品仍需实机确认**。反查每个 ID 的全部矿辞后，均找到矿辞集合完全相同且有直接配方的物品。例如 IC2 粉碎铜矿与 GT 粉碎铜矿都只有 `crushedAnyCopper` 和 `crushedCopper`。矿辞卡无法单独排除其中一种。GT 的物品统一机制可能允许处理，单凭导出无法保证。建议在隔离库存逐种试送，若机器无法消耗，则在矿辞过滤之前按具体物品 ID 分流。
- 在临时目录重新生成，7 份 JSON 和粘贴清单逐字一致。此前沥青铀矿改线时，若只更新筛选机卡，洗净沥青铀矿没有去向。只更新粉碎机卡时，两台机器都会命中。两种情况及整套退回旧路线均被 Java 验收检出。
- 分别模拟粉碎机误收 `crushedCerium`、`crushedCertusQuartz` 和 `crushedCeruclase`，以及漏收星尘矿、单卡 1,025 字符、编译错误、重复卡和清单抄错，验收均报告失败。另模拟新增非空 `oreIronXxx`，现有短规则会放行，Java 实际注册检查能检出该误收。

| 目标 | 导出中没有直接配方的物品 ID | 数量 |
|---|---|---:|
| 粉碎机（入口） | `galacticraftcore:item.meteoricironraw` 生陨铁锭、`galacticraftmars:item.null` 未精炼戴斯矿，分别命中 `rawOreMeteoricIron`、`oreDesh` | 2 |
| 粉碎机（入口） | `hardcoreenderexpansion:stardust_ore` 元数据 1–15，和有直接配方的元数据 0 共用 `oreHeeStardust` | 15 |
| 水洗 | `ic2:itemcrushedore` 元数据 0–6 | 7 |
| 粉碎机（洗净矿） | `ic2:itempurifiedcrushedore` 元数据 0、1、2、5、6 | 5 |
| 筛选机 | `ic2:itempurifiedcrushedore` 元数据 3、4 | 2 |

**范围外发现**。油砂、氯化镧、矿莓和装甲碎片堆不收。另有 `hardcoreenderexpansion:sphalerite` 可研磨出粉碎闪锌矿，导出中没有对应矿辞，需按物品筛选才能单独接入。

## 文件与复跑

- [需求](../REQUIREMENTS.md)与[裁定](decisions-2026-12-24.md)同步本轮口径。README 指向本记录，[初次交付报告](regex-delivery.md)保留为历史资料。[材料表](../GTNH-MineralDict/Assets/datasource.json)由 310 条增至 331 条，海绿石改为 Mode 2，新设 Mode 8。[路线总表存档](route-table.html)对应 `ca06208` 的 331 条路线，其中沥青铀矿仍列在原筛选路线下，铂矿石和硫铂矿仍列在汞洗路线下。
- [变种清单](../tools/variant-ores.json)取 `datasource.Name` 中在 Oracle 的 `oreDictionary.entries` 里有非空 `variantOre{Name}` 注册的名称并排序。[贫瘠矿石清单](../tools/small-ores.json)同理取 `oreSmall`。额外 4 种原矿、9 种含杂粉在生成器中单独限定形态。
- [生成器](../tools/generate_regex.py)按实体机器合并形态，移除原来的四组 `macerator-*` 和五组 `chem-bath-*` 分卡。粉碎机把环境别名交给 `variantOre`，单列 `oreSmall` 和仅原矿例外。对变种、洗净矿和共用的排除项，剔除会串料的前缀或片段，按每字符覆盖的剩余名称数贪心选择，合并为负向前瞻。水洗和离心按形态排除例外。其他机器直接列全材料。生成时先自检，再同步写 JSON 和粘贴清单。
- [离心核定表](../tools/centrifuge-expected.json)保留原有记录，按实际输入 ID 修正两条漏判、两条特殊路线以及 AnyIron、PigIron、NaquadahOxideMixture 的粉名和配方数。同步材料表已改过的 Agardite 四项、Tartarite 和 TengamRaw 中文名。所有 331 条的两种粉名和配方数都已与 Oracle 逐项核对。
- [RecEx 核定脚本](../tools/derive_centrifuge.py)使用仓库内路线证据，显式处理中文别名，统一矿名后精确比较，防止把铁粉算进生铁粉。覆盖全部 Mode，区分钇和钇矿，按 GT++ 物品 ID 匹配重晶石（Ra）的别名，处理蕴魔石与魔晶粉的异名。中文导出的 U+E90A 按 𫓧 读取，矿辞保留 `Flerovium_GT5U`。任一完整矿链材料缺少粉配方时停止写表。本机没有旧版 `~/workspace/gtnh-recipe-web/recipes-gt.json`，用 Oracle 研磨和离心配方转换的临时 RecEx 格式样本验证了全部粉名和配方数。移除洁净生硅粉配方后，脚本报错且保留原表。未用原始 RecEx 文件复跑。
- [Java 测试](../tools/RegexTester.java)独立要求 331 种材料都有两种粉，避免沿用核定表中的假阴性。另核对每台一卡、粘贴清单、卡片长度标注、形态、重复命中、无效卡，以及 Niter 和 Saltpeter、FluoriteF 和 Fluorspar 等非子串近似名。表外反例包括 BauxiteSlag、Oilsands 和普通 Fluorite。
- [Oracle 复核脚本](../tools/verify_oracle.py)只读流式加载导出，核对变种清单、实际注册、配方、跨机冲突和中间产物去向。另从可加工物品的矿辞反查遗漏，不依赖材料表先收录。同名物品缺直接配方会逐项提示。脚本把非空矿辞送入 Java 独立验收，再用 Python 对全部注册名、物品和配方复核，逐个检查 10 个浸洗矿辞的指定浴液并报告其他可用浴液。

在仓库根目录执行。前三行按本机环境填写，生成器会重写正则文件，Java 脚本会刷新报告。仅复跑验收时跳过生成器。Oracle 检查额外依赖 `ijson`，本次使用已有 Python 环境的 3.5.0，原始导出不随仓库分发。

```bash
export JDK_HOME="$HOME/dev/jdk25"
ORACLE="$HOME/dev/gtnh-platform/gtnh-planner-data/Original_ZH/GTNH-Calc-Oracle/gtnh-oracle-20261203-105337627.json"
ORACLE_PYTHON="$HOME/dev/gtnh-platform/gtnh-knowledgebase/.local/python/bin/python"
python3 tools/generate_regex.py
bash tools/run_tests.sh
"$ORACLE_PYTHON" tools/verify_oracle.py "$ORACLE"
```
