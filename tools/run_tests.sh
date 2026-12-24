#!/bin/sh
# 编译并运行矿典过滤正则测试工具（Java 语义权威校验）。
# 用法: sh tools/run_tests.sh
set -e
REPO=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
JDK=${JDK_HOME:-"$HOME/workspace/tools/jdk25"}
OUT=$(mktemp -d)
"$JDK/bin/javac" -encoding UTF-8 -d "$OUT" "$REPO/tools/RegexTester.java"
set +e
"$JDK/bin/java" -cp "$OUT" RegexTester "$REPO" > "$REPO/tools/test-report.txt" 2>&1
code=$?
cat "$REPO/tools/test-report.txt"
exit $code
