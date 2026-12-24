# Task C — MineralDict 仓库核查 + 2.9.2 矿辞拼写核对

日期：2026-12-24。执行说明：MineralDict 克隆内容触发了执行风险检查，此后**只用纯文本方式读了它的文件，没有运行/构建其中的 C# 程序、没有在仓库目录里跑 git 或任何脚本**。结论不依赖运行该程序。

---

## 1. GTNH-UCN/MineralDict 仓库

- **公开仓库**，HTTPS 无凭据克隆成功：https://github.com/GTNH-UCN/MineralDict
- 创建 2025-01-06，**最后推送 2025-02-21**（`pushed_at`/`updated_at` 均为 2025-02-21），共 32 个提交，全部由 Ruikoto 本人提交。
- **只有一个分支 `main`**，无 tag、无 release。HEAD = `da6361b`（2025-02-21，"update CassiteriteSand"）。
- **结论：没有任何比 Notion 页面（2025-02）更新的分支/提交。** 仓库在 2025-02-21 之后就没动过，不存在针对 2.8/2.9 的更新版。

### 结构

```
MineralDict/
├─ readme.md                  # 一句话说明 + 指向 Notion 正则页
├─ GTNH-MineralDict.sln / global.json
├─ GTNH-MineralDict/
│  ├─ Program.cs              # 唯一的生成器（C#）
│  ├─ GTNH-MineralDict.csproj
│  └─ Assets/datasource.json  # 测试用例数据源：物料名(EN/ZH) + Mode
└─ old-archive/               # 旧版手搓归档
   ├─ 完整矿辞.txt / 完整矿辞生成脚本.py
   └─ 1汞洗/ 2水洗/ 3粉/ 4筛/ 5热离/ 6离心/ 7电解/ 8熔炉/
```

### 测试用例针对哪个版本

- **仓库里没有任何版本号声明**：readme、Program.cs、datasource.json 里都找不到 "2.7.x / 2.8 / 2.9" 字样。
- 时间线只能佐证年代：2025-01-06～2025-02-21 集中开发，正是用户玩 2.7.2 的时期。**即：这套测试用例是按 2.7.x 时代的物料表手搓的，仓库本身从未对 2.9 做过适配。**

### Mode（处理路线）是怎么生成的

- `datasource.json`：约 290 条物料（末尾还有 Scheelite / Molybdenite / Molybdenum 三条**重复条目**），每条只有 `Name` / `NameZh` / `Mode` 三个字段。
- `Program.cs` 的 `MineralDictProcessor.GenerateDict()`：
  1. 读 datasource，按 Name 字母序排序；
  2. 对每个物料用字符串拼接生成 8 种矿辞名：`ore{Name}`、`rawOre{Name}`、`crushed{Name}`、`crushedPurified{Name}`、`crushedCentrifuged{Name}`、`dust{Name}`、`dustPure{Name}`、`dustImpure{Name}`；
  3. 按 `Mode`（枚举 `ProcessMode`）决定每个形态下一步去哪台机器：
     `Ignore=0, XiFenLi=1（洗-粉-离）, FenLi=2（粉-离）, XiShai=3（洗-筛）, XiReFen=4（洗-热离-粉）, HgReFen=5（汞洗-热离-粉）, SpXiShai=6（过硫酸钠洗-洗-筛）, Xi=7（只洗）`；
  4. 导出到 `./Artifacts/` 共 **16 个 txt**：8 个环节（水洗 / 汞洗 / 过硫酸钠洗 / 粉碎 / 筛选 / 热离 / 离心 / 中间产物）× Include / Exclude 两份。**正则本身不在仓库里**，readme 明确说正则在 Notion 页面。
- 关键含义：**矿辞名对不对，完全取决于 datasource 里 `Name` 的拼写**——生成器只是加前缀，不做任何校验。所以 datasource 拼错一个字母，生成的 8 种形态矿辞全错。

---

## 2. 2.9.2 一手数据源（本次核对用的）

| 来源 | 说明 |
|---|---|
| GTNH MCP（custom.gtnh）`pack_info` | `packVersion: 2.9.2`，release `knowledge-292-v5-20261220`，来源日期 2026-12-03，Planner `local-2.9.2`。以下 `resolve` 结果全部出自这一版。 |
| GT5-Unofficial 源码 `Materials.java`（master，经 GitHub API 定位文件后读原文） | GT 本体物料的字段名即物料名，如 `MeteoricIron`、`DarkIron`、`DeepIron`、`RoastedIron`、`AnyCopper`、`AnyIron`、`CallistoIce`、`Fluorite`、`RareEarth`。注意 master 比 2.9.2 略新，单条结论已尽量用 MCP 2.9.2 交叉验证。 |
| GitHub 代码搜索（api.github.com/search/code） | 用于区分大小写/真伪：如 `RareEarthI` 在 GTNH 翻译 lang 文件等有 479 处命中，而 `RareEarthl` 全网相关命中只有 MineralDict 自己的旧脚本。 |

Deck 上的 `~/dev/gtnh-planner-data` Oracle 数据未用（本 VM 无已记录的直达读取方法，未尝试 SSH）。

---

## 3. 可疑拼写逐项核对（重点）

图例：✅ 已验证 / ⚠️ 高置信但矿辞后缀本身未直接读到 / ❌ datasource 写错

| # | Notion / datasource 写法 | 2.9.2 正确矿辞后缀 | 判定 | 证据 |
|---|---|---|---|---|
| 1 | `RareEarthl`（稀土I，末尾是小写 L） | **`RareEarthI`**（大写 i） | ❌ 写错 | MCP 2.9.2：`miscutils:itemdustrareearthi`「稀土（I）粉」；代码搜索 `RareEarthI` 479 处命中（GTNH lang 文件），`RareEarthl` 只有 MineralDict 自己。GT 本体另有无后缀的 `RareEarth`（Materials.java），是另一个物料，别混。 |
| 2 | `RareEarthII`（任务里问的写法） | **`RareEarthII`** | ✅ 本身正确 | MCP：`miscutils:itemdustrareearthii`「稀土（II）粉」、`orerareearthii` 等全套形态都在。**但 datasource 里实际写的是 `RareEarthlII`（l+II，共 3 个罗马字形），比正确写法多一个字形 ❌。** |
| 3 | `RareEarthIII`（任务里问的写法） | **`RareEarthIII`** | ✅ 本身正确 | MCP：`miscutils:itemdustrareearthiii`「稀土（III）粉」全套在。**datasource 里实际是 `RareEarthlIII`（l+III，共 4 个字形）❌，同样多一个。** |
| 4 | `Meteoriclron` | **`MeteoricIron`** | ❌ 写错（l 应为 I） | Materials.java L195 `public static Materials MeteoricIron;`；MCP 2.9.2「陨铁锭/粉/矿石」英文名 Meteoric Iron。 |
| 5 | `Darklron` | **`DarkIron`** | ❌ 写错（l 应为 I） | Materials.java L470 `DarkIron;`。注意 MCP 按 "Dark Iron" 搜到的显示名是 **Deep Dark Iron**（玄铁，gt.metaitem.01@…342）——2.9.2 里该物料的英文显示名带 Deep 前缀，但物料/矿辞名仍是 `DarkIron`；datasource 把它译作「玄铁」与 MCP 的玄铁条目一致。 |
| 6 | `Deeplron` | **`DeepIron`** | ❌ 写错（l 应为 I） | Materials.java L892 `DeepIron;`；MCP「深渊铁」Deep Iron 全套在。 |
| 7 | `Roastedlron` | **`RoastedIron`** | ❌ 写错（l 应为 I） | Materials.java L1246（Roasted Ores 区）`RoastedIron;`；MCP「焙烧铁粉/矿石」Roasted Iron 在。datasource 里同区的 `RoastedNickel` 没写错，只有 Iron 这条中招。 |
| 8 | `FluoriteF` | **`FluoriteF`** | ✅ 正确，别"纠正"成 Fluorite | 这是 GT++（miscutils）的独立物料：MCP 2.9.2 `miscutils:itemdustfluoritef`「氟石（F）粉」、`orefluoritef`、`dustpure/impurefluoritef`、`crushedfluoritef` 等全套在；代码搜索 `FluoriteF` 在 GTNH lang 文件 386 处命中。F 后缀是真的（氟化物变体）。 |
| 9 | `CryoliteF` | **`CryoliteF`** | ✅ 正确 | 同上：MCP `miscutils:itemdustcryolitef`「冰晶石（F）粉」全套在；它与 GT 本体的 `Cryolite`（冰晶石，gt.metaitem.01@2699）是两个物料，datasource 两条都列了，没问题。 |
| 10 | `Fluorspar` vs `Fluorite` | **两个都存在，是不同物料** | ✅ datasource 用 Fluorspar 没错；⚠️ 但要注意缺项问题 | `Fluorspar` = BartWorks Werkstoff @91：MCP「氟石」`bartworks:gt.bwmetageneratedgem@91`，且有 crushed/crushedPurified/dustPure/dustImpure 全套矿处形态。`Fluorite` = GT 本体 Materials.java L498 的物料，但 MCP 2.9.2 按 Fluorite 只查到 Chisel 装饰块 + 上面的 FluoriteF，**没查到 plain Fluorite 的 crushed/dust 矿处形态**——datasource 里也确实没有 plain `Fluorite` 条目，这一点是否遗漏**未验证**（可能 plain Fluorite 根本不产矿处形态，也可能 2.7 时代就没有）。 |
| 11 | `Anycopper` | **`AnyCopper`**（C 大写） | ❌ 大小写写错 | Materials.java L324 `AnyCopper;`。附带提醒：Any* 是通配/归一化用物料，本身一般没有 ore/crushed 等实物形态，它出现在"穷举矿辞"测试表里更多是占位，路线怎么标都不产生实际物品。 |
| 12 | `Anyiron` | **`AnyIron`**（I 大写） | ❌ 大小写写错 | Materials.java L328 `AnyIron;`。同上。 |
| 13 | `BArTiMaEuSNek`（datasource 原写，末尾小写 k） | **`BArTiMaEuSNeK`**（末尾大写 K） | ❌ 末字大小写写错 | MCP 2.9.2 显示名逐字为 `BArTiMaEuSNeK`（BartWorks Werkstoff @43，gem/dust/ingot/ore 全套在 BartWorks 形态下）。矿辞后缀未直接读到 BartWorks 注册源码，该项以 MCP 显示名为据（BW 物料名与显示名通常一致），置信度高但标 ⚠️。 |
| 14 | `Enriched-NaquadahOxideMixture`（带连字符） | **`Enriched-NaquadahOxideMixture`** | ✅ 正确，连字符要保留 | MCP 2.9.2 显示名 "Enriched-Naquadah Oxide Mixture"（BartWorks @10067，ore/crushed/dustPure/dustImpure 全套在）；代码搜索带连字符的完整串在 GTNH lang 文件有 52 处命中（lang key 即源于物料名）。同系列 datasource 里的 `NaquadahOxideMixture`、`NaquadriaOxideMixture`（无连字符）是 BW 的另外两个物料名，别统一改。 |
| 15 | `Chromo-Alumino-Povondraite`（带连字符） | **`Chromo-Alumino-Povondraite`** | ✅ 正确，连字符要保留 | MCP 2.9.2 显示名逐字一致（BartWorks Werkstoff @7，gem/ore/crushed 等全套在）。datasource 同区还有 `Fluor-Buergerite`、`Vanadio-Oxy-Dravite`，都是这类带连字符的电气石族 BW 物料名，风格一致。 |
| 16 | `Callistolce` | **`CallistoIce`** | ❌ 写错（l 应为 I） | Materials.java L1685 `CallistoIce;`；MCP 2.9.2「木卫四冰」Callisto Ice 全套在。 |

### 错误的统一规律（重要）

第 1、4、5、6、7、16 条是**同一个病**：大写字母 **I 被写成了小写 l**——`Iron→lron`、`Ice→lce`、`RareEarthI→RareEarthl`。这不是 2.9 改名，**2.7.2 时代这些名字也是带大写 I 的**，是当年誊抄/字体辨认时就埋下的错。后果很实在：矿典卡/正则按矿辞精确匹配的话，这 6 个物料（陨铁、玄铁、深渊铁、焙烧铁、木卫四冰、稀土 I）的全部 8 种形态都会漏过滤。稀土 II/III 在 datasource 里还额外多拼了一个字形（`lII`/`lIII`），同样全漏。

另外两条是大小写问题：`Anycopper/Anyiron`（应 AnyCopper/AnyIron）、`BArTiMaEuSNek` 末字（应大写 K）。矿辞匹配是否大小写敏感取决于矿典卡实现，这三条建议按正确大小写改，不要赌不敏感。

**反过来，以下"看着怪"的写法经核对是真名，不要改**：`FluoriteF`、`CryoliteF`、`Fluorspar`、`Enriched-NaquadahOxideMixture`、`Chromo-Alumino-Povondraite`（以及同类的 `Fluor-Buergerite`、`Vanadio-Oxy-Dravite`）。

---

## 4. 未验证 / 留给后续的问题

1. plain `Fluorite` 在 2.9.2 是否有矿处形态、是否该进表（见 #10），MCP 证据倾向"没有实物矿处形态"，未实锤。
2. `BArTiMaEuSNeK` 的矿辞后缀以 MCP 显示名为据，未直接读 BartWorks Werkstoff 注册源码逐字确认。
3. 本文件只核了任务点名的可疑拼写；datasource 其余约 280 条**尚未逐条与 2.9.2 对完**（有没有物料在 2.8/2.9 被删/改名/新增，属于 Task 主线的逐项核查范围）。
4. MineralDict 生成器未实际运行（克隆内容触发执行风险检查后按要求只读文本），"16 个 Artifacts txt"是从 Program.cs 源码读出的行为，未实跑验证。
