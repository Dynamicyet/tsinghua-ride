#!/usr/bin/env bash
# 重建重点建筑：建模 → 烘 AO → 压缩。用法：bash scripts/run_hero.sh gongzi hall …（不带参数=全部；已完成的会覆盖）
cd "$(dirname "$0")/.."; mkdir -p logs
[ $# -gt 0 ] || set -- gate hall sundial xuetang science tongfang mainb newhall museum gym observatory gongzi guyue tings library westgym
for n in "$@"; do f=$(grep -l "'$n':" scripts/heroes?.py | head -1); s=$(date +%s); timeout 600 .venv/bin/python "$f" "$n" >"logs/hero_$n.log" 2>&1; echo "$n 退出码 $? $(( $(date +%s)-s )) 秒"; done
node scripts/pack_glb.mjs
