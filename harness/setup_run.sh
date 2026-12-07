#!/bin/bash
# usage: setup_run.sh RUNNAME CASEDIR
set -e
R=/tmp/$1; CASE=$2
rm -rf "$R"; mkdir -p "$R/data" "$R/out"
cp -r /home/claude/work/repo/skill-test-/S-script-check "$R/skill"
cp -r "$CASE"/. "$R/data/"
BASE="https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/S-script-check"
grep -rl "$BASE" "$R/skill" | xargs sed -i "s#$BASE#$R/skill#g"
S="$R/skill/doc-precheck/SKILL.md"
sed -i "s#ROOTS = \[\"/mnt/data\", \"/mnt/user-data/uploads\"\]#ROOTS = [\"$R/data\"]#" "$S"
sed -i "s#OUT = \"/mnt/data/_ocr\" if os.path.isdir(\"/mnt/data\") and os.access(\"/mnt/data\", os.W_OK) else \"/tmp/_ocr\"#OUT = \"$R/ocr\"#" "$S"
grep -n "ROOTS =\|^OUT =" "$S"
sed -i "s#\"/mnt/data/_results.json\", \"/tmp/_results.json\", \"_results.json\"#\"$R/_results.json\"#" "$S"
python3 - "$S" "$R" <<'PY'
import sys
p, r = sys.argv[1], sys.argv[2]
s = open(p, encoding="utf-8").read()
s = s.replace("`/mnt/data/_results.json`（沒有 `/mnt/data` 就存 `/tmp/_results.json`；", "`" + r + "/_results.json`（")
open(p, "w", encoding="utf-8").write(s)
PY
grep -n "_results.json" "$S" | head -3
