# 进度（新会话先读这里）
## 恢复环境
`bash scripts/setup.sh`（Python 3.13 + bpy 5.3.1，Node 22）。完整需求见 `docs/需求.md`，用户最看重画面：通透、金色低角度光、不要蒙雾。各阶段做完直接往下做，不用停下来问。

## 状态
- [x] 阶段 0：环境、OSM 数据、俯视图
- [x] 阶段 1：骑行、碰撞、小地图
- [x] 阶段 2：样板区（二校门、大草坪、大礼堂、清华学堂、科学馆、同方部、日晷）
- [x] 阶段 3：全校园道路、677 栋建筑、1.5 万棵树、停放自行车和路灯；重点建筑另有工字厅院落群、古月堂、水木清华亭、天文台、图书馆老馆、主楼、新清华学堂、综合体育馆、艺术博物馆
- [x] 阶段 4：22 个地标简介和打卡、声音、手机摇杆、三档画质、三个时段
- [ ] 还可以做：逸夫馆/李文正馆、西体育馆、紫荆公寓专门建模（现在是通用立面）；老馆爬山虎；真实显卡上的帧率调优

## 约定
- 远端仓库 Dynamicyet/tsinghua-ride（公开），直接推 main，不开 PR。官网照片只放 data/cache，不提交。
- 坐标：二校门中心为原点，campus.json 里 x=东、y=北（米）；three.js 用 (x, 高, -y)。
- 位置只认 OSM，不手动对齐。大草坪、大礼堂方位角约 176–177°，日晷在二校门正北线以东约 14 m。
- 估算的东西都记在 `data/estimated.json`。

## 画面怎么调
- 每个时段一行参数：`src/main.ts` 的 `setExpo`。雾从 45 m 以外才开始；光晕只取高光；色调曲线 ACES。
- 目标（参考图量出来的）：亮度 1%/5%/50%/95% 分位约 15/24/122/225，暗部暖褐，高光奶油色。
- 改太阳或天空：`scripts/presets.py` → `pack_sky.py` → `bake_gi.py`。

## 自检怎么跑
`npm run check`、`node tests/ride.mjs`、`node tests/ui.mjs 目录 deskA|deskB|deskC|phone`、`node tests/shot.mjs …`。云端没有显卡，中画质一张图要 5–20 秒，不能用来判断真实帧率。

## 网络
- overpass-api.de、download.geofabrik.de 连接被重置；实际用 maps.mail.ru 的 Overpass 镜像（数据时间 2026-12-22）。
- Poly Haven、ambientCG、npm、PyPI、清华官网和图书馆官网可访问。Wikimedia Commons 搜索接口频繁 429。
## 实测耗时（4 核 CPU，无显卡）
世界数据约 70–110 秒；三个时段光照探针约 60 秒；每个重点建筑 20–120 秒；打包约 2 秒。
