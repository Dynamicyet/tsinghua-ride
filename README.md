# 清华园骑行
在网页里骑自行车逛清华大学校园。道路、建筑、水面的位置和轮廓来自 OpenStreetMap，二校门是坐标原点，1 单位 = 1 米。

## 怎么运行
**玩**：[点这里下载 index.html](https://github.com/Dynamicyet/tsinghua-ride/blob/main/dist/index.html)，在打开的页面右上角点下载图标（约 43 MB，一个文件，玩的时候不用联网），再双击它，用电脑版 Chrome 打开。第一次载入要等几秒。

| 按键 | 作用 |
|---|---|
| W / ↑ | 蹬车前进（约 15 km/h） |
| S / ↓ | 刹车，停住后慢慢倒车 |
| A D / ← → | 转向 |
| Shift | 加速（约 25 km/h） |
| 空格 | 急刹 |
| C | 第一人称 / 第三人称 |
| R | 回到上一个安全位置 |
| M | 大地图 |
| F | 铃铛 |
| 1–9 | 观景机位：镜头自动缓慢移动，按 W 或 Esc 回到骑行 |
| F3 | 性能面板 |
| 拖动鼠标 | 环顾 |

右上角可以换时段（傍晚 / 上午 / 雪天）、画质（低 / 中 / 高）和开关声音。手机上用左下角摇杆，推到顶是加速。

如果提示没有开启 WebGL2：Chrome 设置 → 系统 → 打开“使用图形加速功能”。

## 怎么修改
```bash
bash scripts/setup.sh
```
```bash
npm run dev
```
```bash
npm run build
```
第一条装环境，第二条边改边看，第三条打包出 `dist/index.html`。只改代码的话不需要重新生成素材，`assets/` 已经在仓库里。

| 想改什么 | 改哪里 |
|---|---|
| 傍晚/上午/雪天的曝光、雾、色调 | `src/main.ts` 的 `LOOK`（每个时段一行，每个数的含义写在上面的注释里） |
| 太阳高度和方位、天空图、云的颜色 | `scripts/presets.py`，然后运行 `pack_sky.py` 和 `bake_gi.py` |
| 地标简介和打卡半径 | `src/landmarks.ts` |
| 骑行速度、惯性、转弯 | `src/rider.ts` 的 `update` |
| 三档画质的预算 | `src/main.ts` 的 `TIER` |
| 树种、树形 | `src/trees.ts`；叶子图案在 `scripts/make_leaves.py` |
| 重点建筑 | `scripts/heroes1.py`、`heroes2.py`，改完 `bash scripts/run_hero.sh 名字` |
| 道路、树的分布 | `scripts/build_world.py` |

更新地图：`scripts/fetch_osm.sh --force` → `build_campus.py` → `bash scripts/build_assets.sh`（全部素材约 15–20 分钟）。

## 自检
| 命令 | 检查什么 |
|---|---|
| `npm run check` | 用 file:// 打开成品，检查报错、外部请求、文件大小 |
| `node tests/ride.mjs` | 直行、加速、刹车、转弯、草地、撞墙、冲水边、R 复位、随机骑行 20 分钟 |
| `node tests/motion.mjs 输出目录` | 边骑边截图，检查动态画面有没有拖影；观景机位进出 |
| `node tests/ui.mjs 输出目录 deskA` | 真实按键、切视角、F3（`deskB` 地图打卡，`deskC` 雪天和存档，`phone` 手机摇杆） |
| `node tests/shot.mjs 目录 dusk high 1600x900 "名字:x,y,朝向"` | 固定机位截图 |

## 素材来源和许可证
| 素材 | 来源 | 许可证 |
|---|---|---|
| 建筑轮廓、道路、水面、绿地 | © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) | ODbL 1.0 |
| 天空 HDRI、部分材质贴图、树叶扫描 | [Poly Haven](https://polyhaven.com/license)，清单见 `scripts/assets.json` | CC0 |
| 地形高程 | [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/)。© DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA; all rights reserved | 可免费使用，需注明来源 |
| 其余材质贴图、树皮、叶片、墙面雨痕与斑渍 | [ambientCG](https://docs.ambientcg.com/license/)，清单见 `scripts/assets.json` | CC0 |
| 匾额字体 Yuji Boku | [Fontsource](https://fontsource.org/fonts/yuji-boku) | SIL OFL 1.1 |
| three.js | <https://threejs.org> | MIT |
| glTF Transform、meshoptimizer | <https://gltf-transform.dev>、<https://github.com/zeux/meshoptimizer> | MIT |

傍晚的天空图做过处理：把太阳从 4.6° 抬到 18.5°，低空的脏云换成平滑的暖色渐变，蓝天略加饱和。自行车、骑车人、路灯、长椅、石狮和全部建筑模型都是本项目用脚本建的。清华官网照片只用来对照外形，没有放进仓库和成品。

## 地标简介的依据
- 清华大学官网·学校沿革：<https://www.tsinghua.edu.cn/zjqh/xyfg.htm>、<https://www.tsinghua.edu.cn/zjqh/xyfg/xyjg.htm?type=22>
- 二校门、大礼堂、清华学堂等：<https://www.tsinghua.edu.cn/info/2060/61176.htm>、<https://www.tsinghua.edu.cn/info/2116/81124.htm>、<https://www.tsinghua.edu.cn/info/2116/81139.htm>、<https://www.tsinghua.edu.cn/info/2116/81037.htm>、<https://www.tsinghua.edu.cn/info/2060/61170.htm>、<https://www.tsinghua.edu.cn/info/1183/94394.htm>
- 同方部：<https://www.tsinghua.edu.cn/info/1367/81660.htm>；日晷：<https://www.tsinghua.edu.cn/info/1367/81638.htm>；工字厅：<https://www.tsinghua.edu.cn/info/1367/81642.htm>、<https://www.tsinghua.edu.cn/info/1365/81268.htm>
- 主楼：<https://www.tsinghua.edu.cn/info/2060/61191.htm>、<https://www.tsinghua.edu.cn/info/1360/1408.htm>
- 新清华学堂与大礼堂：<https://www.hall.tsinghua.edu.cn/column/cgjs_xqhxt>、<https://www.hall.tsinghua.edu.cn/column/cgjs_dlt>、<https://www.tsinghua.edu.cn/info/1181/56908.htm>
- 综合体育馆：<https://www.tsinghua.edu.cn/info/2028/78499.htm>、<https://www.tsinghua.edu.cn/info/2030/78851.htm>
- 图书馆老馆外形（馆舍风貌照片）：<https://lib.tsinghua.edu.cn/gk/gsfm/lg.htm>
- 学堂路（原京张铁路路基、两侧白杨）：[维基百科·清华大学校园道路](https://zh.wikipedia.org/zh-cn/%E6%B8%85%E5%8D%8E%E5%A4%A7%E5%AD%A6%E6%A0%A1%E5%9B%AD%E9%81%93%E8%B7%AF)、[《水木湛清华——清华大学校园植物》](https://s.zhangyue.com/read?anchorId=&appId=9954df94&bid=11898724&cid=6&rentId=105720)
- 二校门前银杏：[人民网](http://finance.people.com.cn/n1/2026/1104/c1004-40827137.html)
- 校史馆：<https://xsg.tsinghua.edu.cn/info/1003/3153.htm>

## 哪些是估算的
位置和轮廓以 OSM 为准，但 OSM 里只有少数楼有层数。下列内容是估算，逐条记在 `data/estimated.json`：绝大部分建筑的高度、道路宽度、单棵树的位置、路灯/长椅/停放自行车的位置、重点建筑的高度和细部尺寸（按照片比例推算）、工字厅院内的树、石狮造型、荷叶的分布、图书馆老馆的背面。地形的大势来自真实高程（30 米精度，已滤掉树和楼），草地的小起伏和闻亭土丘的高度是估算。各条路的树高、绿篱、窗套样式、爬山虎和墙面旧痕的位置也是估算。逸夫馆、李文正馆、紫荆公寓还没有专门建模，用的是通用立面。
