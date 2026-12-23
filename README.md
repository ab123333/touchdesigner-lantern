# 纸间游记 · Lantern

**主入口是 [Lantern_Unified.toe](Lantern_Unified.toe)**。完整拉取 Git LFS，保留工程旁的 `CT5/Windows` 目录，包括 `Orbit/Crossing.mp4` 和 `Orbit/Crossing.wav`。用 TouchDesigner 打开工程，点击游戏窗口，从纸间岛出发。[下载与启动](#下载与启动) · [玩家攻略](PLAYER_LOG.md) · [合版重建](#重建合版工程)

| 岛上快捷键 | 地点 | 玩法 |
| --- | --- | --- |
| **1** | 左侧书本 · [纽约骑行](#纽约骑行) | 联网进入街区，骑到 5 mph 盖印，之后可自由探索 |
| **2** | 中央抽屉楼 · 借影出阁 | 拔销登楼、拼两块桥板、敲铃升降，再插楔用手影开闩 |
| **3** | 右侧铜钟牌 · 一纸惊龙 | 抬扇送金纸，用龙的喷嚏鸣钟锁桥 |
| **4** | 风车与码头之间 · 海湾车赛 | 从纸岛飞入市区，驾驶 CT5 挑战四条路线 |
| **5** | 井盖 · 沉井 | 响指点燃火把，打开西阀和东阀，从井底闸门离开 |

用 **WASD / 左摇杆** 移动，**X / ○** 冲刺，**V / △** 切换全景。走近建筑后按 **E / □** 进入。三幕和沉井内按 **M / Options** 回岛。赛车里 **M** 切换路线，回岛按 **4** 或长按 **Options** 约 1.1 秒。

**按 F2 调节背景音乐。** 合版和沉井独立版从启动起循环播放文章的《三百六十五里路》，切换场景不断歌。音乐从 40% 开始，每播完一遍加 1 个百分点，最高 100%。纸岛上离沉井越近声音越大。菜单中可拖动滑杆，按 **0** 静音或恢复。[音量菜单与手柄按键](PLAYER_LOG.md#全局音乐与音量菜单)

## 纽约骑行

岛上按 **1**，或在左侧书本前按 **E / □**。首次进入通常需要 **1–2 分钟**。看到街道和车速表后，按住 **W / R2 / RT** 踩踏，用 **A、D / 左摇杆** 转向，**S / L2 / LT** 刹车。车速达到 **5 mph** 自动获得第一枚通关印，可以继续骑行。

按住 **Q / L1 / LB** 查看操作。加载期间也能按 **M / Options / Menu** 回岛。若加载失败，按 **R** 或同时按住双肩键 **1 秒** 重载。[完整键位和存档说明](PLAYER_LOG.md#纽约骑行)

本关通过 TouchDesigner 的 Web Render TOP 联网打开 Anmol Tukrel 的 [Bike NYC](https://bikenyc.netlify.app/?gl=1)。加载时间和帧率受网络、站点更新和本机负载影响，无法保证稳定 30 FPS。站点不可用时仍可回岛进入其他关卡。[第三方来源说明](THIRD_PARTY_NOTICES.md)

## 沉井

在合版岛上按 **5**，或打开 [Lantern_Sump.toe](Lantern_Sump.toe) 直达暗井战斗版。无战斗的灰盒探索版保留在 [Lantern_Sump_Traversal.toe](Lantern_Sump_Traversal.toe)。[重建沉井工程](#重建沉井工程)

**打响指点燃火把。** 火把熄灭时，画面会逐步提示动作。对着摄像头张开手掌，用拇指尖抵住中指尖，停一瞬，再让中指快速弹向掌心。食指与拇指保持分开，无需发声。再次响指会保持点亮，也可按 **G** 开关火把。

走近入口右侧的听水师，按 **E / □** 交谈。拇指与食指捏合也可用来对话、操作机关和拾取。

**鼠标视角**　在 `PLAY` 画面里单击左键接管镜头，第一次点击只接管视角。松开左键即可移动鼠标看四周。**WASD** 跟随镜头方向移动。按 **Alt**、打开地图、切出窗口或回岛都会释放鼠标，返回后再单击画面。

| 井内操作 | 键鼠 | DualSense |
| --- | --- | --- |
| 移动、跳跃 | WASD、空格或 Z | 左摇杆、× |
| 翻滚闪避 | C | 轻点 ○ 或按 L2 |
| 疾跑 | 按住左 Shift、右 Shift、鼠标右键或 X | 按住 ○ |
| 轻击 | 左键或 U | R1 |
| 重击 | Ctrl + 左键或 Y | R2 |
| 防御、弹反 | 按住 F | 按住 L1 |
| 锁定或取消锁定 | 中键或 H | R3 |
| 切换目标 | B | L3 |
| 喝恢复瓶 | 数字 1 | △ |
| 转动镜头 | 鼠标或 J / L 左右转、I / K 调俯仰 | 右摇杆 |
| 切换第一人称 | V | — |
| 展开或收起地图 | Q | 按下触摸板 |

**交手**　锁定后会切回第三人称。中枢的巡铃会连打两次，测压会蓄力重砸。西管的封流会直突，东管的清淤会横扫。面对来袭方向按住 **F / L1** 可格挡，在命中前 **0.16 秒** 内按下可弹反。精力不足会破防。

**补给**　起步带一瓶，每瓶最多恢复 **48** 点生命，生效前受击会打断。西支梯下和底层暗渠各有一瓶，靠近按 **E / □** 拾取，每次增加一瓶和一格容量，最多三瓶。休息或倒下后补满。

**路线**　向西跳过断口，下井开西阀，穿过塌口再开东阀，搭底部电梯去闸门。想绕开巡守，可在西梯前向北改走西支梯，或落到底层后沿东管外侧的检修道南下。两阀都开后，去沉池途中向北拐，能从暗渠绕回沉池。三层井道有三架检修梯、两条从背面开启的捷径和三个可选补给箱。[详细路线与拾取位置](PLAYER_LOG.md#沉井怎么玩)

按 **R** 回检查点，**T** 重开井内关卡，纸岛进度保留。

过关后按 **M / Options** 回岛。在这份工程的岛上按 **5**，或靠近井盖按 **E / □**、张手后捏合，即可再次下井。

## 一纸惊龙

在合版岛上按 **3**，也可打开 [Lantern_Dragon.toe](Lantern_Dragon.toe) 直接从左岸的纸扇开始。[独立预览重建方法](#重建一纸惊龙预览)

1. **抬扇。** 按住 **E + W**，或按住 **□** 并上推左摇杆。装帧猫会自己走到扇轮旁。也可以让摄像头看见手掌、拇指和食指，对准扇骨捏住，慢慢抬手。
2. **稳住。** 听到两声上行音或看到「稳住」时，松开 **W** 或让摇杆回中，**继续按住 E / □**。用手势时停在原处，保持捏合。若金纸飞向鬃毛，按 **S**、下推摇杆或稍稍放低手。等龙吸气就可以松开了。
3. **进门。** 喷嚏吹响铜钟，桥销落下。按住 **D** 或向右推左摇杆，走过整座桥，进入最右边亮起的门。

**R** 重试，**N** 开关音效，**V / △** 切换提示。按 **O** 暂停观景，用 **A / D** 转动、**W / S** 缩放，再按 **O** 继续。合版在进门时记下通关印，按 **M / Options** 回岛。详见[三种操作与通关步骤](PLAYER_LOG.md#一纸惊龙怎么玩)。

## 海湾车赛

在岛上靠近黑车，等三盏灯亮绿，按 **E / □** 或张手后捏合。也可按主键区 **4** 或同时按下 **L3 + R3**。合版的镜头会从纸岛升到太空，再穿过海湾和市区，约 **24.5 秒** 后停在车尾。按一下 **空格 / ×** 可跳过，松开后等发车倒数。回岛后 **10 分钟内** 再进会直接加载赛道，手动跳过也算看过。每次离场重新计时。

倒数时按住 **W / R2**，绿灯起跑。用 **A、D / 左摇杆** 转向，**S / L2** 制动。立交环道有两段近 800 米的城市直道。USB 连接标准版 DualSense 后，按住 **R3** 点 **十字键左** 开启陀螺仪方向盘，按 **L3** 回中，**R3 + 十字键右** 切换灵敏度。[赛道图](CT5/Windows/立交环道.png) · [驾驶、过场与接入](docs/CT5.md)

## 纸岛灯会与手账

![原版纸间岛全景](docs/festival-island.jpg)

| 灯摊 | 玩法 |
| --- | --- |
| 左上红棚 · 听风铃 | 看铃的摆动，依次重奏两段短旋律 |
| 右上青棚 · 转花窗 | 一次转动相邻的花窗，让三枚花尖全部朝上 |
| 码头右侧蓝棚 · 放河灯 | 手柄按住升灯或捏合上提，让灯心对齐金线后放开 |

通关后建筑会升起红旗。用 **Q / L1** 打开十二印手账，按 **WASD / 左摇杆** 选地点，按 **E / □** 指路。三座灯摊都盖印后，在手账里按 **X / ○** 切换昼夜。按 **N** 开关音效。

合版与同目录的《一纸惊龙》预览共用 `.runtime/album-dragon.json`。旧版风铃学堂的第一枚通关印保留，纽约骑行沿用同一格。若首次打开合版时没有这份手账，合版会从 `.runtime/album.json` 继承除「夜巡封街」通关印以外的印记。《一纸惊龙》需要另行通关，旧档保持原样。

## 其他入口

| 工程 | 保留的玩法 |
| --- | --- |
| [Lantern_Dragon.toe](Lantern_Dragon.toe) | 独立预览，直接进入《一纸惊龙》，回岛后按 1 可玩原风铃学堂 |
| [Lantern_CT5.toe](Lantern_CT5.toe) | 原 CT5 Sprint 版，从岛上进赛车时直接加载赛道，按 3 仍是「夜巡封街」 |
| [Lantern_PaperTheatre_Hybrid.toe](Lantern_PaperTheatre_Hybrid.toe) | 原版纸岛，第三幕为「夜巡封街」。可单独复制到可写目录，首次启动在旁边的 `assets` 目录释放缺少的素材 |
| [CT5_Play.toe](CT5_Play.toe) | 纯赛车，按 4 进入或返回。也可用 [CT5_Race.tox](CT5_Race.tox) 接到自己的工程 |

在原版纸岛或原 CT5 Sprint 版，走到右侧狐面门进入「夜巡封街」。推车过帘，拉铃引狐，趁收袖绕绳，掀开锁罩并分两次拉闩。[夜巡通关步骤](PLAYER_LOG.md#夜巡封街)

## 借影出阁的纸板剧场

![守灯人与装帧猫的纸窗影子](docs/lantern-hybrid.png)

点击游戏画面，按 **2** 进入灯房。守灯人的侧脸、双角和蓑衣沿用原画。他会眨眼、低头，提灯时肩头的蓑衣也会掀起。三维手掌托起装帧猫，纸窗上会映出猫的动作。按字母 **O** 暂停，**A / D** 在左右各约 30° 内转动视角，**W / S** 缩放，再按 **O** 继续。详见[原画分层、贴图与关节控制](docs/灯房三维.md)。

## 搭桥机关

![借影出阁的两块桥板](docs/hybrid-bridge.png)

走到断口后，分开拇指和食指，对准悬挂的木板再捏住。拖到相同图案的槽位，边框变绿再张开。放错会回弹，跟踪中断会取消抓取。也可按 **Q / L1** 切换光标，按住 **E / □** 用 **WASD / 左摇杆** 拖动，松开放置。放好的板会成为可以行走的平台。只有整座桥拼好才能继续。

抓住、对准、放错、扣入和成桥都有各自的反馈。[对照 38 种 DualSense 震动节奏](docs/DualSense.md) · [查看学堂](docs/workshop-school.png) · [查看夜巡](docs/workshop-parade.png)

在风车磨坊、码头和花树旁收集三枚风物印，可以解锁环岛传送。全程可用键盘或手柄，摄像头用于可选的双指互动。详见[操作与通关攻略](PLAYER_LOG.md)、[灯摊实机](docs/festival-bells.jpg)、[夜游实机](docs/festival-night.jpg)。

## 下载与启动

使用 Windows 64 位和有效的 TouchDesigner 许可。开发与打包使用 TouchDesigner **2023.11600**，其他版本未验证。赛车还需要支持 DirectX 12 SM6 的显卡和 VC++ 运行库，无需安装 Unreal 编辑器。

1. 完整工程目录可直接使用。从 Git 检出时，在包含本篇的分支目录里取回 Git LFS 文件。

   ```powershell
   git lfs install
   git lfs pull
   ```

2. 保留完整的 `CT5/Windows`，确认 `Orbit` 里的 `Crossing.mp4` 和 `Crossing.wav` 已下载。打开仓库根目录下的 `Lantern_Unified.toe`，允许 TD 执行工程内 Python 脚本。
3. 用 USB 连接 DualSense，需要时在 `/project1/knight_game/dualsense_raw` 选择手柄。没有手柄时可用键盘。
4. 如要双指抬扇、抓取桥板或控制狐主，在 `/project1/MediaPipe` 选择摄像头，让手掌、拇指和食指入镜。
5. 游戏窗口会自动打开，也可查看 `/project1/knight_game/OUT_GAME`，或打开 `PLAY` 的 Viewer。

不要直接使用 GitHub 的普通 “Download ZIP” 来获取大文件：它可能只含 Git LFS 指针。如果 Releases 中提供完整资源包，也可下载该 ZIP 并整体解压。

## 风铃学堂操作

以下键位适用于 `Lantern_Dragon.toe` 等保留风铃学堂的旧版工程。合版第一关请看[纽约骑行](#纽约骑行)。

| 动作 | DualSense 默认映射 | 键盘 |
| --- | --- | --- |
| 开门或操作机关 | □ | E |
| 左右移动 | 左摇杆 | A / D |
| 跳跃／二段跳 | × | Z |
| 闪避 | ○ 或 R1 | X |
| 攻击 | □ | C |
| 月牙回刃 | △ | V |
| 搭桥时切换双指与光标 | L1 | Q |
| 光标抓取与摆放 | 按住 □ 后移动左摇杆，松开放置 | 按住 E 后用 WASD 移动，松开放置 |
| 上劈／空中下劈 | 摇杆上／下 + 攻击 | W / S + C |
| 重置 | — | R |

不同系统的手柄轴和按键编号可能不同；Controls 页可以调整按钮，`Invertattacky` 可以反转手柄上下攻击方向。键盘输入需要 TD／游戏窗口拥有焦点。下劈只在空中触发。

## 仓库内容

```text
Lantern_Unified.toe                合版主入口，从岛上进入纽约骑行、借影出阁、一纸惊龙、海湾车赛和沉井
Lantern_Sump.toe                  《沉井》暗井战斗版，打开直达井内
Lantern_Sump_Traversal.toe        《沉井》无战斗灰盒探索版
Lantern_Dragon.toe                 《一纸惊龙》独立预览入口
Lantern_CT5.toe                    原 CT5 Sprint 与夜巡封街
CT5/Windows/                       赛车运行包，含 Orbit 入城画面与音轨
Lantern_PaperTheatre_Hybrid.toe    原版纸岛，纸景与三维机关混合版
Lantern_PaperTheatre_Campaign.toe  全三维灯房对照版
Lantern_LightPuzzle.toe  双关卡点灯与 Boss 震动版
Lantern_AnimatedDoors.toe 双关卡动画门版
assets/storybook/        纸雕部件与中文页脚字样图集
assets/tutorial_art/     教学封面、三页场景及标题贴图
assets/little_folk/      「借影出阁」背景、拆分纸件与字幕
assets/night_watch/      「夜巡封街」背景、活动纸件与机关提示
assets/dragon_bell/      《一纸惊龙》龙身、山谷、鳞片与提示字样
assets/bike/              纽约骑行入口和操作提示图集
touchdesigner/storybook/bike/  纽约骑行的 TD 接入、手柄映射和提示界面
touchdesigner/storybook/dragon_bell/  纸扇、铜钟、桥梁、舞台与音效
touchdesigner/storybook/ 贺卡输入、角色渲染、纸件折叠和页脚的源码
assets/models/           小骑士和 Boss 的 FBX 原始模型
assets/vfx/              刀光、闪避的原始序列图集
src/tdmotion/            游戏、动画、骨架重定向的独立 Python 算法
touchdesigner/           Script CHOP 回调与原工程中的实现源码导出
docs/                    结构说明、内嵌资源清单和校验清单
tests/                   与当前游戏有关的算法回归测试
tools/                   TD 冷启动检查和本地资源校验工具
third_party/             第三方许可文本
```

MediaPipe 的网页程序、WASM 和模型位于 `.toe` 的 Virtual File System 内，清单见 `docs/embedded_resources.json`。TD 的标准摄像机／坐标轴几何仍由 TD 安装目录提供；这些标准程序资源无需另行复制。

运行时脚本已内嵌，不要求安装独立 Python、OpenCV 或 Python MediaPipe。算法测试可使用 Python 3.11+：

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
python tools/verify_bundle.py
```

## 重建沉井工程

背景音乐和菜单在这一步接入。配乐与菜单逻辑见 [music.py](touchdesigner/storybook/sump/music.py)，界面见 [music.frag](touchdesigner/storybook/sump/music.frag)。如需重绘图集，先在装有 Pillow 和相应字体的 Windows 环境中运行 `python tools/music_type.py`。重建生成的沉井版也是下一步骑行合版的输入。

在仓库根目录运行以下命令。从原 CT5 Sprint 版生成基础合版，再加入沉井。每个输出目录都需使用尚不存在的新路径。仓库根目录的新版 `Lantern_Unified.toe` 已包含沉井，不能重复添加。

```powershell
python tools/pack_unified.py Lantern_CT5.toe dist/base
python tools/pack_sump.py dist/base/Lantern_Unified.toe dist/sump
```

可在命令末尾加 `--bin` 和 TouchDesigner 的 `bin` 目录路径。关卡与战斗逻辑见 [sump.py](src/tdmotion/sump.py)，响指识别见 [sump_snap.py](src/tdmotion/sump_snap.py)，探索路线回放见 [sump_walk.py](tools/sump_walk.py)。

## 重建合版工程

完整拉取 Git LFS 后，在仓库根目录使用已打包的沉井工程，生成带纽约骑行的合版。请使用尚不存在的输出目录。

```powershell
python tools/pack_bike.py Lantern_Sump.toe dist/unified
```

若从 CT5 Sprint 开始构建，先按[重建沉井工程](#重建沉井工程)生成 `dist/sump/Lantern_Sump.toe`，再将上面命令的输入改为这份文件。若修改了骑行提示图集，打包前运行 `python tools/bike_type.py` 重新生成 `assets/bike/island.png` 和 `assets/bike/ticket.png`。

若 TouchDesigner 安装在其他位置，在打包命令末尾加 `--bin` 和实际的 `bin` 目录路径。脚本生成 `dist/unified/Lantern_Unified.toe`，赛车运行包需另行配套。

- **在仓库内试玩**　按示例路径构建后，新建 `dist/unified/CT5Sprint.path`，只写一行 `../../CT5/Windows` 即可共用仓库中的运行包。
- **单独分发**　在新工程旁保留完整的 `CT5/Windows` 和其中的入城影音文件。若使用过 `CT5Sprint.path`，请确认分发包不会继续指向开发机的目录。[查看路径设置](docs/CT5.md#重建合版)

## 重建一纸惊龙预览

在仓库根目录运行 `python tools/pack_dragon.py Lantern_PaperTheatre_Hybrid.toe <全新空目录>`。将占位符换成尚不存在的目录路径，例如下面的 `dist/dragon`。脚本会创建目录，保留原工程。若 TouchDesigner 安装在其他位置，在命令末尾加 `--bin` 和实际的 `bin` 目录路径，默认使用 `F:/TouchDesigner/bin`。

```powershell
python tools/pack_dragon.py Lantern_PaperTheatre_Hybrid.toe dist/dragon
```

打开输出目录里的 `Lantern_Dragon.toe`。关卡判定在 [dragon_game.py](src/tdmotion/dragon_game.py)，舞台和输入接入在 [stage.py](touchdesigner/storybook/dragon_bell/stage.py)，音效与震动映射在 [sound.py](touchdesigner/storybook/dragon_bell/sound.py)。预览用分层纸景表现龙的呼吸和喷嚏，纸扇、钟舌和两段桥面由三维机关驱动。

已在 TouchDesigner 2023.11600 中用模拟按键和模拟指尖坐标分别跑通关卡，核对回岛存档和重新进关。启动后能收到 MediaPipe 数据，真人捏合和实体手柄震动仍待试玩。

## 机关与灯会版源码打包

`src/tdmotion/fair.py` 负责灯摊、双指判定、手账和存档。`island.py` 处理地图移动和地点触发。`touchdesigner/storybook/chapters.py` 连接四个场景，`chapter_turn.frag` 绘制公共界面和小游戏。`island.frag` 与 `stalls.glsl` 合并为岛屿着色器。学堂、夜巡使用 `school.frag` 和 `parade.frag`。借影的三维模型、动作和着色器在 `touchdesigner/storybook/lantern_room/`。`attic.frag` 只保留作旧版对照。主角保留 [装帧猫两种画法](docs/装帧猫.md)。

只改游戏逻辑或着色器时，运行下面的命令把源文件嵌入工程副本。输出目录需要是新目录。若 TD 安装在其他位置，用 `--bin` 指定其 bin 目录。

```powershell
python tools/pack_festival.py Lantern_PaperTheatre_Hybrid.toe dist/festival
```

可选用 Python 和 NumPy 在仓库根目录运行 `python tools/export_lantern_room.py Lantern-Hybrid-Actors.glb --hybrid`，导出带贴图和循环动作的双臂、灯和三维机关。分层人物和纸景在 TD 中合成。TD 运行时直接从内嵌脚本生成模型，无需加载 GLB。

重绘灯摊图集时运行 `python tools/fair_art.py`，需 Node.js 和 `@resvg/resvg-js`。中文图集由 `python tools/island_type.py` 生成，依赖 Pillow、微软雅黑和思源宋体对应的 Noto Serif SC 文件。两份成品图集均已内嵌，游玩不需要这些工具。

## 修改和排查

地图由 `src/tdmotion/island.py` 与 `touchdesigner/storybook/island.frag` 驱动。教学使用 `src/tdmotion/primer.py` 和 `touchdesigner/storybook/school.frag`。共用路由与提示位于 `chapters.py`、`chapter_turn.frag`。文字由 `tools/island_type.py` 排版。[地图美术记录](docs/ISLAND_ART.md) 保留生成提示词。工程内的对应节点位于 `/project1/knight_game`，分别是 `book_lifecycle`、`island_pixel`、`book_callbacks`、`book_spread_pixel` 和 `chapter_pixel`。

借影的守灯人由七张分层纸片和两条三维手臂组成。两组 Script SOP 和骨骼版装帧猫、提灯、木柜、托盘共用深度缓冲。墙面、茶桌、炉灶使用二维绘景，纸窗影子、门闩和滑门由独立着色器绘制。学堂与夜巡的木件、齿轮和连杆由场景着色器分件绘制。地图建筑固定在插画坐标上，水波、风车、灯光和旗子独立更新。切页效果由 `chapter_turn.frag` 合成。

`src/tdmotion/planks.py` 负责捏合、吸附判定和手动光标，搭桥界面由 `assembly.glsl` 绘制。`primer.py` 和 `attic.py` 分别根据已装板创建碰撞面。岛上、学堂、借影共用内嵌 `book_callbacks` 的 `CameraHand`，夜巡使用 `night_callbacks`。动作到震动的映射见 `src/tdmotion/tactile.py`，双通道波形和 HID 输出见 `touchdesigner/storybook/feedback.py`。

造型研究参考了 iam小韩展示的《The Folded Atlas》翻页，以及太阳系睡眠展示的插接式树冠、折屋和纸树立起的过程。本篇的纸景图集由仓库内的绘制程序生成。[翻页示例](https://www.douyin.com/video/7711158561259485923) · [纸艺风制作示例](https://www.douyin.com/video/7712495094833679865)

历史源码映射见 `docs/embedded_sources.json`。当前合版的最后一步使用 `tools/pack_bike.py`，原版纸岛使用 `tools/pack_festival.py`，《一纸惊龙》独立预览使用 `tools/pack_dragon.py`。只修改外部文件不会更新已内嵌的 DAT，需重新打包或在 TD 内修改对应节点后另存。

启动后可在 `.runtime/release_check.json` 查看资源位置、贴图尺寸及 Shader、脚本错误。立体贺卡的 `.runtime/gesture_health.json` 每两秒更新一次，记录最近手部数据的时间、指尖可见性及抓取的纸件。旧版战斗工程的诊断文件为 `game_health.json` 和 `retarget_health.json`。

单目摄像头在遮挡、出画和快速运动下可能丢失关节；当前实现使用限角、平滑和短时保持，不能保证动作捕捉与真人完全一致。本仓库是实验性项目，非《空洞骑士》官方项目。

## 资源与权利说明

第三方来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。模型和美术资源保留原权利归属；公开仓库不等于对全部素材授予再分发或商用许可。本次发布未对未确认权属的模型／美术附加通用开源许可。
