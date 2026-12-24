#!/usr/bin/env bash
# 从 OSM 数据重新生成 assets/ 里的全部素材（约 15–20 分钟，后台跑：nohup bash scripts/build_assets.sh > logs/assets_all.log &）
# 只想改代码时不用跑它：assets/ 已经提交在仓库里。
set -eu; cd "$(dirname "$0")/.."; mkdir -p logs; P=.venv/bin/python
$P scripts/fetch_assets.py            # 下载 CC0 贴图和天空（已有的跳过）
$P scripts/sky_measure.py             # HDR → npy，并量太阳方向
$P scripts/pack_textures.py; $P scripts/make_leaves.py; $P scripts/make_wear.py; $P scripts/pack_sky.py
[ -f data/terrain_dem.npy ] || $P scripts/fetch_dem.py   # 真实高程（结果已提交）
$P scripts/build_world.py             # 道路、建筑、树、路灯、掩膜
bash scripts/run_hero.sh              # 重点建筑
$P scripts/bake_gi.py                 # 三个时段的全局光照
npm run build
