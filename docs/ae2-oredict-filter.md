# AE2 矿典卡（Ore Filter Card）过滤机制核实：2.7.2 时代 vs 2.9.2 现状

核实对象：GTNewHorizons/Applied-Energistics-2-Unofficial（GTNH 的 AE2 分叉）。
版本对应（据 GTNewHorizons/DreamAssemblerXXL 的逐版 changelog 文件）：

- GTNH 2.7.2（2024-12-31 发布）→ AE2 **rv3-beta-484-GTNH**（changelog from 2.7.1 to 2.7.2：rv3-beta-482 → 484）
- GTNH 2.9.2（2026-11-25 发布）→ AE2 **rv3-beta-1104-GTNH**（changelog from 2.9.0 to 2.9.1：rv3-beta-1095 → 1104；2.9.1 → 2.9.2 的 changelog 无 AE2 条目，即未更新）
- Notion 矿辞页自注「可用版本 2.7.1」→ AE2 rv3-beta-482-GTNH；该文件在此窗口内无字数上限相关提交（见 MEGuiTextField 提交史），机制与上限推定与 484 相同。

两个 tag 的源码均已完整克隆逐行核对（只读，未运行/构建）。

## 结论速览

| 项目 | 2.7.2 时（rv3-beta-484-GTNH） | 2.9.2 现状（rv3-beta-1104-GTNH） |
|---|---|---|
| 匹配机制 | 双模式：含正则特征字符 → 整串当 Java 正则原样编译；否则 → 通配符＋布尔模式（下详） | 相同（布尔解析器 2026-08 被重写修 bug，模式本身不变） |
| 作用对象 | 候选物品的**全部矿辞名**，任一命中即通过（anyMatch） | 相同 |
| 输入字数上限 | **256 字符**（MEGuiTextField 构造写死，矿典卡 GUI 未另行覆盖） | **1024 字符**（2026-05-20 PR #1250 改，首发 tag rv3-beta-941-GTNH；GUI 右上角有 n/1024 计数显示） |
| 前瞻（(?=) (?! ) (?<=) (?<!)） | **支持**（含括号即触发正则模式，Java Pattern 原生支持，两个时代无差别） | **支持** |
| 正则写错时 | 异常被吞，过滤谓词为 null → 输入总线经此路径**一件都不抽**（静默失效，无报错提示） | 相同 |
| 布尔模式细节 | 操作数按 \| / & 切分、! 取反；实现有「重复操作数被丢弃」的 bug | 已修（PR #1515，2026-08-16，makeBooleanMatcher 重写，1104 含此修复） |

用户两条记忆的核对结果：①「有字数上限」——属实，2.7.x 时代是 **256**（不是 250/255，见实物证据节的对照）；②「前瞻不管用」——**与源码和实物都对不上**：两个时代都支持，而且当年最终定稿的正则里负向前瞻 (?! 一共用了 18 处（见实物证据节）。可能的误会来源见文末「对不上的地方」。

## 1. 匹配机制（源码证据）

核心类（两版同路径）：`src/main/java/appeng/util/prioitylist/OreFilteredList.java`

- `makeMatcher(String f)` 先调 `notAWildcard(f)`：字符串只要含有 `\ ^ $ + ( ) [ ]` 中任一字符，就判定为「正则模式」——整串直接 `Pattern.compile(f).asPredicate()`，对矿辞名做测试。Java 8 的 `Pattern.asPredicate()` 语义是 `matcher(s).find()`（子串查找，不是全串匹配），所以要精确匹配须自己写 `^...$`。
- 否则进入「通配符布尔模式」：操作数以 `|`（或）/`&`（与）连接、行首 `!` 取反；单个操作数按 `*` 的位置走 equals / startsWith / endsWith / contains；含多个 `*` 时把 `*` 换成 `.*` 并包 `^...$` 编译成正则（`filterToPredicate`）。
- 作用对象：`OreDictionary.getOreIDs(itemStack)` 取该物品注册的**全部矿辞名**逐个测，任一命中即通过（`anyMatch`）。测的是矿辞名字符串，不是物品名/注册名。
- 异常处理：`makeFilter` 把整段包在 try/catch 里，异常只写 debug 日志并返回 null；调用方（输入总线）对 null 谓词的判断是「不通过」，即正则写错 = 静默地什么都抽不进来，游戏里没有任何报错提示。
- 两版差异仅在布尔模式的解析实现：484 版用 split＋indexOf 推断运算符，有已知的重复操作数丢失 bug；1104 版改为 `BOOLEAN_OPERAND_PATTERN` 逐段扫描（`makeBooleanMatcher`），对应提交 631b7ac11c「Fix repeated ore filter operands (#1515)」2026-08-16，1104 版源码内还带了针对此 bug 的单元测试 `OreFilteredListTest.repeatedConjunctiveOperandIsNotDropped`。正则模式分支两版逐字相同。

功能出处：b494bad196「Oredictionary filter card」2021-04-13 引入；1f4ac27684「Make oredictionary filter safer」2021-05-30 加入异常吞没＋null 守卫（双模式结构在此之前已存在）。即 2.7.x 时代面对的就是这套机制，不是后来才加的。

## 2. 字数上限（源码证据）

- 矿典卡过滤 GUI 是独立子界面 `appeng/client/gui/implementations/GuiOreFilter.java`（经 GuiBridge.GUI_ORE_FILTER 打开，容器 `ContainerOreFilter`，过滤串以 @GuiSync(2) String 同步、Enter 时另发 PacketValueConfig("OreFilter", …)）。输入框是 `MEGuiTextField(231, 12)`，GuiOreFilter 两版都**没有**再调 setMaxStringLength 覆盖。
- 上限由 `appeng/client/gui/widgets/MEGuiTextField.java` 构造器写死：484 版第 72 行 `field.setMaxStringLength(256)`；1104 版第 75 行 `field.setMaxStringLength(1024)`。
- 改动定位：提交 0fc1a72d59「Fix: OreDictionaryFilter text field too short for long ore names (#1250)」2026-05-20，diff 就是 256 → 1024 一行。逐 tag 验证：rv3-beta-940 仍 256、**rv3-beta-941 起 1024**。另，1104 版 GUI 右上角的「当前字数/上限」计数显示是提交 b012665b7e「Add text length counter for oredict card GUI (#900)」2025-10-30 加的，484 版没有这个显示（drawFG 只画标题）。
- 服务端/存储侧未见二次截断：过滤串存在总线部件自身的 NBT 字段 `"filter"`（PartSharedItemBus readFromNBT/writeToNBT，两版同），`setFilter` 原样赋值（PartSharedItemBus，两版同）。有效上限就是客户端文本框这一个数。
- 历史参考：功能刚引入时（2021-05 的 1f4ac27684）GUI 用的是原版 GuiTextField，上限曾是 32 → 100；换成 MEGuiTextField 后为 256。这些都早于 2.7.x，与本对照无关，仅备查。

## 3. 前瞻支持（源码证据）

- 四种前瞻 (?=) (?! ) (?<=) (?<!) 都含 `(`，必然触发正则模式，整串由 Java `java.util.regex.Pattern` 编译——前瞻是 Java 正则的原生语法，`find()` 语义下同样有效。**两个时代都支持，机制从未变过。**
- 使用注意（机制决定，非 bug）：一旦进入正则模式，整串就是**一条**正则——通配符模式的 `|`（或）/`&`（与）/`!`（非）语义全部失效：`|` 变成正则 alternation、`&` 是普通字符、`*` 是量词（前面没东西可重复时直接编译报错 → 静默失效）。想在正则里做「或」要用 `(a|b)` 这种正则原生写法。
- 正向/负向无区别对待：源码对 (?= 与 (?! 一视同仁（都只是 Pattern 的语法），不存在「只支持负向」之类的限制。

## 4. 卡与总线的关系（一句话确认）

对：矿典卡是 `MaterialType.CardOreFilter`（id 55，对应 `Upgrades.ORE_FILTER`），插在 ME 输入总线（PartImportBus）的**升级卡槽**里；过滤串不写在卡上、存在总线部件自身；装卡且过滤串非空时，总线逐格检查相邻库存里每个物品的矿辞名、只把命中的抽进 ME 网络（484 版在 `PartImportBus.doBusWork`，1104 版拆到 `doOreDict`，逻辑同）。同一套过滤也用于输出总线、存储总线、存储元件等所有 IOreFilterable 宿主，但输入总线这条路径与用户记忆一致。

## 5. 实物证据（Notion 页面正则＋old-archive，两处分开标注）

### 5.1 Notion 页面「矿物处理正则」全 13 条（页面自注可用版本 2.7.1）

逐条实测长度与前瞻计数（字符数按页面代码块原文计）：

| 出处 | 长度 | (?! 负向前瞻 | (?= / (?<= |
|---|---|---|---|
| §1 洗矿场[水洗] | 129 | 1 | 0 |
| §2 洗矿场[汞洗] | 64 | 0 | 0 |
| §4 粉碎机 筛选1 | **243** | **15** | 0 |
| §4 粉碎机 筛选2 | 117 | 1 | 0 |
| §5 筛选机 | 137 | 1 | 0 |
| §6 热力离心机 | 79 | 0 | 0 |
| §7 离心机 筛选1 | 37 | 0 | 0 |
| §7 离心机 筛选2 | 48 | 0 | 0 |
| §7 电解机（主） | 97 | 0 | 0 |
| §7 电解机（蓝河·拆分1） | 70 | 0 | 0 |
| §7 电解机（蓝河·拆分2） | 44 | 0 | 0 |
| §8 熔炉 | 71 | 0 | 0 |
| §主网/子网运输 | 43 | 0 | 0 |

- **负向前瞻 (?! 全页共 18 处**，是定稿方案的主力语法：§1 用一条 (?!…) 排除 20 个前缀；§4 筛选1 用「单字母分发＋逐字母 (?!…) 排除」的写法把本需逐个枚举的名字压进 243 字符。正向前瞻 (?= 与后向 (?<=/(?<! 全页 0 处。
- **极限压缩痕迹明确**：§4 筛选1（243 字符）里 `^c.+Pur.{5}`（用 .+ 和定长 .{5} 跳过 "rushed"/"ified"）、`Cas.{8}\b`、单字母分支、`Quan` 代表 Quartzite 等，全是为省字符的写法；这条距 256 上限只剩 13 字符。
- §7 电解机另有一组「蓝河」拆分版（把 97 字符的主条拆成 70＋44 两条），页面未注明拆分原因，是否与长度有关无法确认，不猜。
- 页面内部一处对不上：§7 离心机筛选1 旁注「正则（24字符）」，但该条现文实测 37 字符——标注与现文不一致（可能标注对应早期草稿），如实记录，不圆。

### 5.2 old-archive（仓库 MineralDict/old-archive/）

- 8 类的 *-Include / *-Exclude 文件是**矿辞名清单**（每行一个矿辞名＋中文注释），不是写进卡里的正则串本身；全仓 grep `(?=` / `(?!` / `(?<` **零命中**——这里本来就不存正则，无从提供前瞻用没用的证据。
- 清单最长行 84 字符（含注释），与卡内字数上限无关。生成脚本 完整矿辞生成脚本.py 内无 250/255/256 之类的长度常
...[truncated 2058 chars]