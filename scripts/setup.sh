#!/usr/bin/env bash
# 一键恢复环境（可重复执行，已装好的会跳过）。用法：bash scripts/setup.sh
set -eu
cd "$(dirname "$0")/.."; mkdir -p logs
PY=python3.13; command -v $PY >/dev/null || { echo "需要 Python 3.13（bpy 5.3.1 只支持它）"; exit 1; }
setup_py() {
  [ -x .venv/bin/python ] || $PY -m venv .venv
  .venv/bin/python -c "import importlib.metadata as m;assert m.version('bpy')=='5.3.1';m.version('shapely');m.version('matplotlib')" 2>/dev/null \
    || .venv/bin/pip install -q --disable-pip-version-check -r scripts/requirements.txt
}
setup_node() { [ ! -f package-lock.json ] || [ -d node_modules/three ] || npm ci --no-audit --no-fund; }
setup_py >logs/setup_py.log 2>&1 & P=$!
setup_node >logs/setup_node.log 2>&1 & N=$!
R=0; wait $P || { echo "Python 安装失败"; tail -20 logs/setup_py.log; R=1; }
wait $N || { echo "Node 安装失败"; tail -20 logs/setup_node.log; R=1; }
[ $R = 0 ] && echo "环境就绪"; exit $R
