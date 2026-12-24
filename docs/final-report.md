# 矿辞原始数据逐项核查报告（2.7.x 表 → 2.9.2 现行）

核查日期：2026-12-24
原表：Notion「矿辞 / 矿物处理」矿辞原始数据，302 行 / 299 个唯一 Name；与 GitHub 仓库 GTNH-UCN/MineralDict 的 Assets/datasource.json 逐字一致（302 条，连重复与拼写都一致）。仓库最后推送 2025-02-21，无 2.8/2.9 适配分支。
现行数据源：① 用户 2026-12-03 从 2.9.2 客户端导出的 RecEx 全量配方（recipes-gt.json，216 台机器）程序化逐条验；② GTNH知识库 MCP 实读 packVersion 2.9.2（knowledge-292-v5-20261220）；③ GT5-Unofficial 源码 Materials.java + BartWorks/GT++ 注册名核拼写；④ 官方 Wiki 版本页 2.7.3–2.9.2 changelog。
限制：RecEx 导出无概率字段，副产物对比为名义数量，概率加权最优判定需 NEI 实机看。

## 总判定

**没有体系级推翻。** 水洗/汞洗（化学浸洗）/过硫酸钠洗/热离心/筛分框架在 2.9.2 全部仍在（2.9.0 EoH 条目仍以这三类洗法为官方口径）。
特殊模式 54 条实测：Mode3（29）全对、Mode4（4）全对、Mode5（8）全对、Mode6（1）全对、Mode2（6）链条全在但 2 条副产存疑、Mode0（6）物品全在且为用户确认的主动保留。
Mode1（248）：无一条缺水洗配方，无一条物品被删。
真正要改的集中在：拼写错误 11 条、重复 3 条、中文名错 1 条、待裁定若干（见下）。

## 一、必须改：矿辞拼写错误（代码实锤，非 2.9 改名，2.7 时代就错了）

病根统一：大写 I 被誊成小写 l。datasource 里错一字，生成器拼出的 8 种形态（ore/rawOre/crushed/crushedPurified/crushedCentrifuged/dust/dustPure/dustImpure）全错、全部漏过滤。

| 原表写 | 正确（Materials.java / MCP 2.9.2） | Mode |
|---|---|---|
| Meteoriclron | MeteoricIron | 5 |
| Darklron | DarkIron（2.9.2 显示名 Deep Dark Iron，物料名仍 DarkIron） | 1 |
| Deeplron | DeepIron | 1 |
| Roastedlron | RoastedIron | 1 |
| Callistolce | CallistoIce | 1 |
| RareEarthl | RareEarthI | 0 |
| RareEarthlII | RareEarthII（原写多一个字形） | 0 |
| RareEarthlIII | RareEarthIII（原写多一个字形） | 0 |
| Anycopper | AnyCopper（Any* 为通配物料，一般无实物形态，影响小但应改） | 1 |
| Anyiron | AnyIron（同上） | 1 |
| BArTiMaEuSNek | BArTiMaEuSNeK（末字大写 K，据 MCP 2.9.2 显示名，高置信） | 3 |

看着怪但经核是真名、不要改：FluoriteF、 CryoliteF、Fluorspar、Enriched-NaquadahOxideMixture（连字符保留）、Chromo-Alumino-Povondraite、Fluor-Buergerite、Vanadio-Oxy-Dravite。

## 二、必须改：重复 3 条（用户 2026-12-24 确认是真重复）

Scheelite、Molybdenite、Molybdenum 在表末各重复一次，Mode 均为 1。删末尾 3 条即可，路线不变。

## 三、必须改：中文名错 1 条

Lepersonnite：Name 正确，矿石本体在 2.9.2 叫「莱普生石」，原表 NameZh「绿泥石」对不上（绿泥石只是相关粉末名）。改 NameZh 为莱普生石。

## 四、特殊模式逐项结论（54 条）

- Mode3 筛分（29）：全 MATCH。琥珀、磷灰石、BArTiMaEuSNeK（改拼写后）、锡石、朱砂、煤、钻石、双锂、绿宝石、绿色蓝宝石、风/地/混沌/火/水/秩序蕴魔石、青金石、下界石英、下界之星、橄榄石、合成玉、堇云石、石英岩、红锆石、红宝石、蓝宝石、坦桑石、泰伯利亚、锡——洗净→筛选机配方逐个实查存在。
- Mode4 热离（4）：全 MATCH 且理由完整，四条热力路线都产 Mode1 出不了的独有副产物：铝土矿→镓粉（代价少 1 金红石）、烧绿石→铌粉（少 1 方解石）、软锰矿→铌粉（少 1 钽铁矿粉）、黄铁矿→铁粉（少 1 磷酸三钙）。
- Mode5 汞洗热离（8）：全 MATCH。汞浸洗（化学浸洗机，汞×1000/个）副产物：硫铂矿→硫铂矿粉、铱→铂金属粉×2、陨铁→铂金属粉×2、秘银→秘银粉、镍→铂金属粉×2、锇→稀有金属渣粉×2、铂→铂金属粉×2、铂金属粉→铂金属粉×1。其中镍/铂/陨铁/硫铂矿另有过硫酸钠浸洗（副产物换镍粉），是取舍不是对错。
- Mode6（1）：赛特斯石英 MATCH。过硫酸钠×100 浸洗→钡粉（水洗副产物是石英岩粉，不同）+ 洗净→筛选（赛特斯石英×5+粉），两步都在。
- Mode2 不洗（6）：链条全在。可靠 4 条：莱普生石（Mode2 独有镱粉）、磷钇矿（独有镱粉）、铈硅石（独有镧粉）、深空秘银（钐精名义 4 > Mode1 的 2）。存疑 2 条见待裁定。
- Mode0 保留（6）：物品全在，用户确认是当年主动保留待后续专用。钛铁矿在 2.9.2 多了可选路线（见待裁定）；铅的汞浸洗与水洗产出完全相同（银粉），汞洗无意义；稀土 I/II/III 三形态俱在、无特殊洗法；氟石(F) 无筛选（有筛选的是另一个材料普通氟石 Fluorspar），另有一条氢气浸洗怪配方。

## 五、Mode1（248 条）全量扫描结果

- 无一条缺水洗配方；热力离心是通用配方（332 个材料中 331 个都有），不能单独当 Mode4 证据。
- 另有筛分配方的 Mode1 条目共 38 条（见待裁定）：黄玉、紫水晶、蛋白石、碧玉、尖晶石、蓝黄玉、红/黄石榴石、方钠石、蓝金石、玉、火石、独居石、温特姆、孔雀石、锂辉石、岩盐、盐、褐煤、磷酸三钙、钾硝石、氟石(Fluorspar)、泡铋、四种电气石、铁/镁橄榄石、钙铁辉石、方钍石、晶质铀矿、钍、铀-238、力量、力之宝石、力场宝石。筛分配方对宝石类材料是普遍存在的，存在 ≠ 当年判错，需按用户当年 Mode3 的取舍标准裁定。
- 另有汞浸洗的 Mode1 条目 9 条：铜、银、金、琥珀金、注魔金、方铅矿、钨酸锂、黄铜矿、磁铁矿（副产物多为金粉/银粉，是收益取舍）；另有过硫酸钠浸洗的 Mode1 条目约 30 条（副产物换本金属粉/镍/锌/钴等），同为取舍。
- 表外材料提示：沥青铀矿（Pitchblende）、充能赛特斯石英在 2.9.2 有筛分配方但原表未收；是否收录待裁定。

## 六、版本变更（2.7.2 → 2.9.2，changelog 实锤）对本表的影响

- 2.8.0：Garnierite、Banded Iron 粉碎不再焙烧——经 RecEx 实查，两者在 2.9.2 的 Mode1 链完整，本表条目不需改（影响的是矿石本体直粉碎的产物预期，焙烧铁/焙烧镍本就是表内独立条目）。Rare Earth II 新增可选 HCl 步（buff，旧路线不废，Mode0 不受影响）。王水配方稀硫酸→盐酸（铂线入口成本，非矿辞段）。
- 2.9.0：GT++ 矿全面补齐 washer/热离心等步骤与副产物（#7305）——本表 GT++ 条目原本就是 Mode1 全链，无一条因此要换 Mode；Fluorite 点名改走正常矿链，但原表无 plain Fluorite 条目（只有 FluoriteF 与 Fluorspar），且 MCP 2.9.2 未查到 crushedFluorite 形态，此项待 NEI 实机确认。WroughtIron→CastIron 矿辞改名——原表无 WroughtIron 条目，无需改（但下游产物名已变，如钛铁矿筛选出铸铁粉）。White Metal 材料删除——原表无此条。Ore Washing Plant 新多方块不再跑化学浸洗配方、拆给 Industrial Chemical Bath（机器层面，旧控制器仍可全包，副产物不变）。铂族 PT concentrate 段输入输出减半（下游数字，非 crushed 段）。
- 2.8 新增 Netherite / Prismarine 处理线、Tuff 配方：三者在 MCP 2.9.2 未见 crushed 矿石形态，不属于矿辞表收录范围（Netherite 是 LuV 材料线，非挖矿矿链）。
- 2.9.1 / 2.9.2：无矿处理变化。

## 七、待用户裁定

1. 褐铜 Rubracium、碘钙石 Lautarite 是否改 Mode1：名义副产物 Mode1 占优（褐铜钐精 6 vs 4；碘钙石钙 3 vs 1 且无独有产物），但 RecEx 无概率字段，需 NEI 看概率再定。链条本身都能跑，不改也不会卡。
2. Mode1 里 38 条带筛分配方的，是否按当年标准维持 Mode1，还是挑一部分改 Mode3——需要你当年区分 Mode1/Mode3 的标准（我推测是：Mode3 那批筛分是拿宝石本体的主路线，这 38 条你当年是有意走粉路线的）。
3. 钛铁矿 Mode0 是否重估：2.9.2 洗净钛铁矿有筛选配方（铁粉/铸铁粉/锆粉×2/铪粉×2），粉碎矿有硫酸浸洗（→金红石粉×2+钛铁矿渣粉，渣粉可离心出镁/锰/铁/铌/钽）。你说保留用途已记不清——如果想不起来，当年保留的理由可能已经不存在，可考虑改走筛选或硫酸线。
4. plain Fluorite 是否补收：NEI 里搜 crushedFluorite / 粉碎的萤石矿石，有就补 Mode1，没有就关掉此项。
5. 沥青铀矿、充能赛特斯石英是否补收进表（都有筛分配方，补的话是 Mode3）。
6. Mode7（水洗→保留）定义了但零条目：是预留还是漏填，你定。

## 证据文件

- ~/workspace/mineral-dict-check/report.md（RecEx 逐项配方证据，70KB）
- ~/workspace/mineral-dict-check/results.json（原始扫描数据）
- ~/workspace/mineral-dict-check/changelog-research.md（版本变更研究）
- ~/workspace/mineral-dict-check/oredict-spelling.md（拼写与仓库核查）
- ~/workspace/mineral-dict-check/check_minerals.py（核查脚本）
