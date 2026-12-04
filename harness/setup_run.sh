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
