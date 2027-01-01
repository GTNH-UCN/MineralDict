import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.function.Predicate;
import java.util.regex.Pattern;
import java.util.regex.PatternSyntaxException;
import java.util.stream.Collectors;
import static java.util.Map.entry;

/**
 * 矿典过滤正则测试工具（REQUIREMENTS 第 7 节）。
 *
 * 语义严格复刻 GTNH 分叉 AE2 的 OreFilteredList：
 *   Pattern.compile(pattern).asPredicate() 对矿辞名做 find() 语义测试。
 *
 * 期望集合在本工具内按 REQUIREMENTS 第 4 节规则从 datasource.json 独立推导
 * 变种矿取实际注册清单。2.9.2 离心路线的两种粉均有配方，额外核对核定表，
 * 防止生成器与测试同时采信漏项。
 *
 * 用法: java RegexTester <repoRoot> [--registered]，可从标准输入逐行读取非空矿辞名
 * 退出码 0 = 全部通过；1 = 存在失败。
 */
public class RegexTester {

    // ---------- 极简 JSON 解析（对象/数组/字符串/数字/布尔/null） ----------
    static class Json {
        private final String s;
        private int p;
        Json(String s) { this.s = s; }
        static Object parse(String s) {
            Json j = new Json(s);
            Object v = j.value();
            j.ws();
            if (j.p != s.length()) throw new IllegalArgumentException("JSON trailing content at " + j.p);
            return v;
        }
        private void ws() { while (p < s.length() && Character.isWhitespace(s.charAt(p))) p++; }
        private Object value() {
            ws();
            if (p >= s.length()) throw new IllegalArgumentException("unexpected end of JSON");
            char c = s.charAt(p);
            switch (c) {
                case '{': return object();
                case '[': return array();
                case '"': return string();
                case 't': expect("true"); return Boolean.TRUE;
                case 'f': expect("false"); return Boolean.FALSE;
                case 'n': expect("null"); return null;
                default: return number();
            }
        }
        private void expect(String lit) {
            if (!s.startsWith(lit, p)) throw new IllegalArgumentException("bad literal at " + p);
            p += lit.length();
        }
        private Map<String, Object> object() {
            Map<String, Object> m = new LinkedHashMap<>();
            p++; ws();
            if (p < s.length() && s.charAt(p) == '}') { p++; return m; }
            while (true) {
                ws();
                String k = string();
                ws();
                if (s.charAt(p) != ':') throw new IllegalArgumentException("expected ':' at " + p);
                p++;
                m.put(k, value());
                ws();
                char c = s.charAt(p++);
                if (c == '}') return m;
                if (c != ',') throw new IllegalArgumentException("expected ',' at " + (p - 1));
            }
        }
        private List<Object> array() {
            List<Object> l = new ArrayList<>();
            p++; ws();
            if (p < s.length() && s.charAt(p) == ']') { p++; return l; }
            while (true) {
                l.add(value());
                ws();
                char c = s.charAt(p++);
                if (c == ']') return l;
                if (c != ',') throw new IllegalArgumentException("expected ',' at " + (p - 1));
            }
        }
        private String string() {
            if (s.charAt(p) != '"') throw new IllegalArgumentException("expected string at " + p);
            p++;
            StringBuilder sb = new StringBuilder();
            while (true) {
                char c = s.charAt(p++);
                if (c == '"') return sb.toString();
                if (c == '\\') {
                    char e = s.charAt(p++);
                    switch (e) {
                        case '"': sb.append('"'); break;
                        case '\\': sb.append('\\'); break;
                        case '/': sb.append('/'); break;
                        case 'b': sb.append('\b'); break;
                        case 'f': sb.append('\f'); break;
                        case 'n': sb.append('\n'); break;
                        case 'r': sb.append('\r'); break;
                        case 't': sb.append('\t'); break;
                        case 'u':
                            sb.append((char) Integer.parseInt(s.substring(p, p + 4), 16));
                            p += 4;
                            break;
                        default: throw new IllegalArgumentException("bad escape \\" + e);
                    }
                } else {
                    sb.append(c);
                }
            }
        }
        private Number number() {
            int start = p;
            while (p < s.length() && "+-0123456789.eE".indexOf(s.charAt(p)) >= 0) p++;
            String t = s.substring(start, p);
            try { return Long.parseLong(t); } catch (NumberFormatException ignored) { }
            return Double.parseDouble(t);
        }
    }

    @SuppressWarnings("unchecked")
    static Map<String, Object> asMap(Object o) { return (Map<String, Object>) o; }
    @SuppressWarnings("unchecked")
    static List<Object> asList(Object o) { return (List<Object>) o; }
    static String asStr(Object o) { return (String) o; }
    static int asInt(Object o) { return ((Number) o).intValue(); }
    static boolean asBool(Object o) { return Boolean.TRUE.equals(o); }

    static final String[] FORMS = {"ore", "rawOre", "variantOre", "oreSmall", "crushed", "crushedPurified",
            "crushedCentrifuged", "dust", "dustPure", "dustImpure"};
    static final int LIMIT = 1024;

    int failures = 0;
    StringBuilder report = new StringBuilder();
    void line(String s) { report.append(s).append('\n'); }
    void fail(String s) { failures++; line("  [FAIL] " + s); }

    public static void main(String[] args) throws IOException {
        // 强制 UTF-8 输出，避免 POSIX locale 下中文报告被写成 '?'
        System.setOut(new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out),
                true, StandardCharsets.UTF_8));
        RegexTester t = new RegexTester();
        t.run(Path.of(args.length > 0 ? args[0] : "."), args.length > 1 && args[1].equals("--registered"));
        System.out.print(t.report);
        System.out.println(t.failures == 0 ? "== 全部通过 ==" : "== 存在 " + t.failures + " 项失败 ==");
        System.exit(t.failures == 0 ? 0 : 1);
    }

    void run(Path repo, boolean checkRegistered) throws IOException {
        // ---------- 读 datasource ----------
        Object dsObj = Json.parse(Files.readString(
                repo.resolve("GTNH-MineralDict/Assets/datasource.json"), StandardCharsets.UTF_8));
        Map<String, Integer> modeOf = new LinkedHashMap<>();
        for (Object o : asList(dsObj)) {
            Map<String, Object> e = asMap(o);
            String name = asStr(e.get("Name"));
            if (modeOf.put(name, asInt(e.get("Mode"))) != null) fail("材料名重复: " + name);
        }
        List<String> allNames = new ArrayList<>(modeOf.keySet());
        line("datasource 材料数: " + allNames.size());
        if (allNames.size() != 331) fail("2.9.2 基准应为 331 种材料");
        List<String> extraImpure = List.of("Stone", "Flint", "Netherrack", "Endstone", "Basalt",
                "Marble", "Redrock", "GraniteBlack", "GraniteRed");
        List<String> extraOres = List.of("HeeEndPowder", "HeeStardust", "HeeIgneousRock", "Steel");
        if (!Collections.disjoint(extraImpure, allNames) || !Collections.disjoint(extraOres, allNames))
            fail("仅收单一形态的材料不应加入完整矿链");
        List<String> candidates = new ArrayList<>(allNames);
        candidates.addAll(extraImpure);
        candidates.addAll(extraOres);
        List<String> variants = asList(Json.parse(Files.readString(
                repo.resolve("tools/variant-ores.json"), StandardCharsets.UTF_8)))
                .stream().map(RegexTester::asStr).collect(Collectors.toList());
        if (variants.size() != 240 || new HashSet<>(variants).size() != 240 || !allNames.containsAll(variants))
            fail("2.9.2 变种原矿清单应含 240 个不同的已知材料名");
        List<String> small = asList(Json.parse(Files.readString(
                repo.resolve("tools/small-ores.json"), StandardCharsets.UTF_8)))
                .stream().map(RegexTester::asStr).collect(Collectors.toList());
        if (small.size() != 40 || new HashSet<>(small).size() != 40 || !allNames.containsAll(small))
            fail("2.9.2 贫瘠矿石清单应含 40 个不同的已知材料名");

        // ---------- 读离心机核定 ----------
        Object cenObj = Json.parse(Files.readString(
                repo.resolve("tools/centrifuge-expected.json"), StandardCharsets.UTF_8));
        Map<String, Object> cenMats = asMap(asMap(cenObj).get("materials"));

        // ---------- 按 REQUIREMENTS 第 4 节独立推导应进集合 ----------
        Map<String, Set<String>> expected = new LinkedHashMap<>();
        java.util.function.BiConsumer<String, Set<String>> put =
                (m, set) -> expected.computeIfAbsent(m, k -> new TreeSet<>()).addAll(set);
        java.util.function.Function<Collection<Integer>, List<String>> byModes =
                modes -> allNames.stream().filter(n -> modes.contains(modeOf.get(n))).collect(Collectors.toList());
        java.util.function.BiFunction<String, List<String>, Set<String>> formSet =
                (form, names) -> names.stream().map(n -> form + n).collect(Collectors.toCollection(TreeSet::new));

        // 主线由 Mode 决定，挖矿机直接给出的中间形态也必须有唯一去向。
        Map<String, Integer> confirmed = Map.ofEntries(
                entry("Chalcopyrite", 4), entry("Platinum", 4), entry("Cooperite", 4),
                entry("Iridium", 4), entry("MeteoricIron", 4), entry("Osmium", 4),
                entry("Lepidolite", 8), entry("Gallium", 1), entry("Carbon", 1),
                entry("Ceruclase", 1), entry("Flerovium_GT5U", 1), entry("Pitchblende", 1),
                entry("Monazite", 1), entry("Glauconite", 2), entry("GlauconiteSand", 2));
        confirmed.forEach((name, mode) -> {
            if (!mode.equals(modeOf.get(name)) || !variants.contains(name))
                fail("已裁定的路线或变种原矿缺失: " + name + " 应为 Mode " + mode);
        });
        // 铂金属矿没有 variantOre，单独核对这组粉洗粉离路线。
        for (String name : List.of("Mithril", "Nickel", "PlatinumMetallicPowder"))
            if (!Integer.valueOf(1).equals(modeOf.get(name))) fail("粉洗粉离材料应走 Mode 1: " + name);
        for (String name : List.of("AncientGranite", "Koboldite", "Yttriaite", "Lafossaite",
                "DemicheleiteBr", "Comancheite", "Perroudite", "Honeaite", "Alburnite", "Miessiite",
                "Kashinite", "Irarsite", "BariteRa", "RadioactiveMineralMix"))
            if (!Integer.valueOf(1).equals(modeOf.get(name))) fail("GT++ 补录矿应走 Mode 1: " + name);
        put.accept("粉碎机", formSet.apply("ore", allNames));
        put.accept("粉碎机", formSet.apply("ore", extraOres));
        put.accept("粉碎机", formSet.apply("rawOre", allNames));
        put.accept("粉碎机", formSet.apply("variantOre", variants));
        put.accept("粉碎机", formSet.apply("oreSmall", small));
        put.accept("洗矿机（水洗）", formSet.apply("crushed", byModes.apply(List.of(1, 3, 4, 7, 8))));
        put.accept("化学浸洗机", formSet.apply("crushed", byModes.apply(List.of(6))));
        put.accept("化学浸洗机", formSet.apply("crushed", List.of("Ilmenite")));
        put.accept("化学浸洗机", formSet.apply("crushed", List.of("FluoriteF")));
        put.accept("化学浸洗机", Set.of("crushedPurifiedLepidolite"));
        put.accept("热力离心机", formSet.apply("crushedPurified", byModes.apply(List.of(4))));
        put.accept("粉碎机", formSet.apply("crushedPurified", byModes.apply(List.of(0, 1, 2))));
        put.accept("粉碎机", formSet.apply("crushedCentrifuged", allNames));
        put.accept("粉碎机", formSet.apply("crushed", byModes.apply(List.of(2))));
        if (!cenMats.keySet().equals(modeOf.keySet())) fail("离心机核定材料与路线不一致");
        for (String n : allNames) {
            Map<String, Object> r = asMap(cenMats.get(n));
            if (r == null || !asBool(r.get("dustImpure")) || !asBool(r.get("dustPure"))
                    || asInt(r.get("mode")) != modeOf.get(n))
                fail("2.9.2 离心核定应匹配当前 Mode 并有两种粉配方: " + n);
        }
        put.accept("离心机", Set.of("dustCooperite"));
        put.accept("离心机", formSet.apply("dustImpure", allNames));
        put.accept("离心机", formSet.apply("dustImpure", extraImpure));
        put.accept("离心机", formSet.apply("dustPure", allNames));
        put.accept("筛选机", formSet.apply("crushedPurified", byModes.apply(List.of(3, 6))));
        put.accept("化学反应釜（铟富集）", formSet.apply("crushedPurified", List.of("Galena", "Sphalerite")));

        // ---------- 读 regex/*.json 并逐条校验 ----------
        Map<String, List<Predicate<String>>> preds = new LinkedHashMap<>();
        Map<String, Integer> cardCount = new LinkedHashMap<>();
        Map<String, Integer> charCount = new LinkedHashMap<>();
        List<Path> files;
        try (var stream = Files.list(repo.resolve("regex"))) {
            files = stream.filter(p -> p.toString().endsWith(".json")).sorted().collect(Collectors.toList());
        }
        String guide = Files.readString(repo.resolve("docs/regex-cards.md"), StandardCharsets.UTF_8)
                .replace("\r\n", "\n");
        int totalCards = 0, totalChars = 0;
        for (Path f : files) {
            Object arr = Json.parse(Files.readString(f, StandardCharsets.UTF_8));
            if (asList(arr).size() != 1) fail(f + " 应只有一张卡");
            for (Object o : asList(arr)) {
                Map<String, Object> e = asMap(o);
                String machine = asStr(e.get("machine"));
                int bus = asInt(e.get("bus"));
                String form = asStr(e.get("form"));
                String pattern = asStr(e.get("pattern"));
                if (asInt(e.get("chars")) != pattern.length()) fail(machine + " 总线" + bus + " 字符数标注错误");
                totalCards++;
                totalChars += pattern.length();
                cardCount.merge(machine, 1, Integer::sum);
                charCount.merge(machine, pattern.length(), Integer::sum);
                if (bus != 1 || cardCount.get(machine) != 1) fail(machine + " 应共用总线 1 的一张卡");
                String block = "## " + machine + "（" + pattern.length() + " 字符）\n\n```text\n" + pattern + "\n```";
                if (!guide.contains(block)) fail(machine + " 粘贴清单与 JSON 不一致");
                if (pattern.length() > LIMIT)
                    fail(machine + " 总线" + bus + " 长度 " + pattern.length() + " 超过 " + LIMIT);
                if (!pattern.startsWith("^") || !pattern.endsWith("$"))
                    fail(machine + " 总线" + bus + " 缺少 ^$ 锚定: " + pattern);
                try {
                    Pattern p = Pattern.compile(pattern);
                    Set<String> actualForms = new LinkedHashSet<>();
                    for (String prefix : FORMS)
                        if (candidates.stream().anyMatch(n -> p.matcher(prefix + n).find()))
                            actualForms.add(prefix);
                    if (actualForms.isEmpty() || !String.join("|", actualForms).equals(form))
                        fail(machine + " 形态字段与实际命中不符: " + form + " / " + actualForms);
                    for (String rejected : List.of("BauxiteSlag", "Oilsands", "Fluorite", "LanthanumChloride",
                            "Knightmetal", "berryIron", "Flerovium"))
                        for (String prefix : FORMS)
                            if (p.matcher(prefix + rejected).find())
                                fail(machine + " 总线" + bus + " 误收 " + prefix + rejected);
                    preds.computeIfAbsent(machine, k -> new ArrayList<>()).add(p.asPredicate());
                } catch (PatternSyntaxException ex) {
                    fail(machine + " 总线" + bus + " 正则编译失败: " + ex.getMessage());
                }
            }
        }
        if (guide.lines().filter("```text"::equals).count() != totalCards) fail("粘贴清单卡数错误");
        line("正则文件: " + files.size() + "，总卡数: " + totalCards + "，总字符: " + totalChars);

        // ---------- 全集断言：每台机器并集命中 == 应进 ----------
        List<String> universe = new ArrayList<>();
        for (String n : candidates) for (String form : FORMS) universe.add(form + n);
        line("测试全集: " + universe.size() + " 个矿辞名");
        Map<String, Set<String>> hitsByMachine = new LinkedHashMap<>();
        for (String machine : expected.keySet()) {
            List<Predicate<String>> ps = preds.getOrDefault(machine, List.of());
            Set<String> hits = new TreeSet<>();
            for (String u : universe)
                for (Predicate<String> pr : ps) {
                    if (!pr.test(u)) continue;
                    if (!hits.add(u)) fail(machine + " 多张卡重复匹配: " + u);
                }
            hitsByMachine.put(machine, hits);
            Set<String> exp = expected.get(machine);
            Set<String> extra = new TreeSet<>(hits); extra.removeAll(exp);
            Set<String> missing = new TreeSet<>(exp); missing.removeAll(hits);
            line(machine + ": 卡 " + cardCount.getOrDefault(machine, 0)
                    + "，字符 " + charCount.getOrDefault(machine, 0)
                    + "，命中 " + hits.size() + " / 应进 " + exp.size()
                    + (extra.isEmpty() && missing.isEmpty() ? "  OK" : "  不一致"));
            for (String x : extra) fail(machine + " 多命中: " + x);
            for (String x : missing) fail(machine + " 漏命中: " + x);
        }
        for (String machine : preds.keySet())
            if (!expected.containsKey(machine))
                fail("正则中存在规则之外的机器: " + machine);

        // 只计有物品 ID 的实际矿辞，期望仍由上面的独立路线表给出。
        if (checkRegistered) {
            Set<String> registered = new HashSet<>();
            try (var reader = new java.io.BufferedReader(
                    new java.io.InputStreamReader(System.in, StandardCharsets.UTF_8))) {
                reader.lines().forEach(registered::add);
            }
            for (String machine : expected.keySet()) {
                Set<String> exp = expected.get(machine);
                for (String tag : exp)
                    if (!registered.contains(tag)) fail(machine + " 应进矿辞没有实际物品: " + tag);
                for (Predicate<String> pr : preds.getOrDefault(machine, List.of()))
                    for (String tag : registered)
                        if (pr.test(tag) != exp.contains(tag)) fail(machine + " 注册矿辞分流错误: " + tag);
            }
            line("Java 非空注册矿辞检查: " + registered.size() + " 名");
        }

        // 不依赖上面的 Mode 推导，防止机器表和生成器同时漏掉一类直出形态。
        for (String name : allNames) {
            for (String form : FORMS) {
                String tag = form + name;
                long count = hitsByMachine.values().stream().filter(set -> set.contains(tag)).count();
                boolean required = (!form.equals("dust") || tag.equals("dustCooperite"))
                        && (!form.equals("variantOre") || variants.contains(name))
                        && (!form.equals("oreSmall") || small.contains(name));
                if (count != (required ? 1 : 0)) fail("形态去向数量错误: " + tag + " 命中 " + count + " 台");
            }
        }

        // ---------- 专项断言：近似名材料对不串机器 ----------
        List<String[]> pairs = new ArrayList<>();
        pairs.add(new String[]{"Niter", "Saltpeter"});
        pairs.add(new String[]{"FluoriteF", "Fluorspar"});
        for (String a : candidates)
            for (String b : candidates)
                if (!a.equals(b) && b.contains(a)) pairs.add(new String[]{a, b});
        line("近似名专项断言: 材料对 " + pairs.size() + " 组 × " + FORMS.length + " 形态 × "
                + expected.size() + " 台机器");
        int pairChecks = 0, pairFailsBefore = failures;
        for (String[] pr : pairs) {
            for (String form : FORMS) {
                for (String machine : expected.keySet()) {
                    for (String nm : pr) {
                        String item = form + nm;
                        boolean hit = hitsByMachine.get(machine).contains(item);
                        boolean exp = expected.get(machine).contains(item);
                        pairChecks++;
                        if (hit != exp)
                            fail("近似名串扰: " + machine + " 对 " + item
                                    + " 命中=" + hit + " 应为 " + exp
                                    + "（材料对 " + pr[0] + " / " + pr[1] + "）");
                    }
                }
            }
        }
        line("近似名专项断言执行 " + pairChecks + " 项，失败 " + (failures - pairFailsBefore) + " 项");
        line("范围: 按矿辞名验收。物品任一矿辞命中即通过，跨机冲突和同名物品见 docs/regex-review.md。");
        line("总计: " + totalCards + " 张卡，" + totalChars + " 字符，失败 " + failures + " 项");
    }
}
