# 进度（新会话先读这里）
## 恢复环境
`bash scripts/setup.sh`（Python 3.13 + bpy 5.3.1，Node 22）。完整需求见 `docs/需求.md`，用户最看重画面：通透、金色低角度光、不要蒙雾。各阶段做完直接往下做，不用停下来问。

## 状态
- [x] 阶段 0：环境、OSM 数据、俯视图
- [x] 阶段 1：骑行、碰撞、小地图
- [x] 阶段 2：样板区（二校门、大草坪、大礼堂、清华学堂、科学馆、同方部、日晷）
- [x] 阶段 3：全校园道路、677 栋建筑、1.5 万棵树、停放自行车和路灯；重点建筑另有工字厅院落群、古月堂、水木清华亭、天文台、图书馆老馆、主楼、新清华学堂、综合体育馆、艺术博物馆
- [x] 阶段 4：22 个地标简介和打卡、声音、手机摇杆、三档画质、三个时段
- [x] 阶段 5（2026-12-24 画质大改）：时间性抗锯齿、AgX 胶片曲线、近实远虚阴影、光束；叶团生长的树；真实凸出的立面构件；墙面旧化；真实高程地形；路缘高差、湿痕、裂缝、砖缝视差；绿篱、爬山虎、落叶、浮尘、飞鸟；9 个观景机位；西体育馆、工字厅大门、清华学堂门面按照片重做
- [ ] 还可以做：逸夫馆/李文正馆、紫荆公寓专门建模；法国梧桐树种；真实显卡上的帧率调优

## 约定
- 远端仓库 Dynamicyet/tsinghua-ride（公开），直接推 main，不开 PR。官网照片只放 data/cache，不提交。
- 坐标：二校门中心为原点，campus.json 里 x=东、y=北（米）；three.js 用 (x, 高, -y)。
- 位置只认 OSM，不手动对齐。大草坪、大礼堂方位角约 176–177°，日晷在二校门正北线以东约 14 m。
- 估算的东西都记在 `data/estimated.json`。

## 画面怎么调
- 每个时段一行参数：`src/main.ts` 的 `LOOK`。雾从 45 m 以外才开始；`shaft` 是逆光浮尘光束，太大会发蒙。
- 改太阳或天空：`scripts/presets.py` → `pack_sky.py` → `bake_gi.py`（缺 giScale 会直接报错，这是故意的）。
- 树：`src/trees.ts` 的 `SP` 表；路树高度：`build_world.py` 的 `RH`。立面构件：`src/facade.ts`。旧化强度：`uber(..., wear)`，重点建筑在 `heroes.ts` 里单独给。
- 地形：`data/terrain_dem.npy` → `build_world.py` 的 HG → `src/terrain.ts`（CPU 与着色器同一种插值；任何新东西都要加 `H(x,y)`）。

## 自检怎么跑
`npm run check`、`node tests/ride.mjs`、`node tests/ui.mjs 目录 deskA|deskB|deskC|phone`、`node tests/motion.mjs 目录`、`node tests/shot.mjs …`（环境变量 ACC=累积帧数）、`node tests/views.mjs`（自动找机位）。云端没有显卡，中画质一张图要 5–20 秒，不能用来判断真实帧率。

## 网络
- overpass-api.de、download.geofabrik.de 连接被重置；实际用 maps.mail.ru 的 Overpass 镜像（数据时间 2026-12-22）。
- Poly Haven、ambientCG、npm、PyPI、清华官网和图书馆官网可访问。Wikimedia Commons 搜索接口频繁 429。
## 实测耗时（4 核 CPU，无显卡）
世界数据约 70–110 秒；三个时段光照探针约 60 秒；每个重点建筑 20–120 秒；打包约 2 秒。
