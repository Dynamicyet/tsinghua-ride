# 清华园骑行
在网页里骑自行车逛清华大学校园。目前处于阶段 0（数据与环境），还不能玩。

## 怎么运行
- 玩：下载 `dist/index.html`，双击用 Chrome 打开（目前只是工具链测试画面）。
- 开发：`bash scripts/setup.sh` 装环境 → `npm run dev`；打包 `npm run build`；自检 `npm run check`。

## 怎么更新地图数据
1. `scripts/fetch_osm.sh --force` 重新下载 OSM
2. `.venv/bin/python scripts/build_campus.py` 生成 `data/campus.json` 和 `data/estimated.json`
3. `.venv/bin/python scripts/plot_map.py 全图 核心 高度 对照` 重画核对图

## 素材来源和许可证
| 素材 | 来源 | 许可证 |
|---|---|---|
| 建筑、道路、水面、绿地 | © OpenStreetMap 贡献者 <https://www.openstreetmap.org/copyright> | ODbL 1.0 |
| 对照图底图 | OpenStreetMap 标准瓦片 | 同上 |
| three.js | <https://threejs.org> | MIT |
