# 纸间游记 · Lantern

**完整拉取 Git LFS 后，请打开 [Lantern_CT5.toe](Lantern_CT5.toe)**。从学堂走到风车和码头之间的「海湾车赛」。靠近黑色小车，等三盏灯亮绿，按 **E / □** 或张手后捏合即可发车。用 **M** 切换路线，按 **4** 或长按 **Options** 回岛。快捷键 **4 / L3 + R3** 也可直接入场。

本版海湾车赛增加了两段近 800 米的城市直道。接好 USB DualSense，保持自然握姿，按住 **R3** 点 **十字键左** 开启陀螺仪方向盘，按 **L3** 回中。按住 **R3** 点 **十字键右** 切换灵敏度。查看[新赛道图](CT5/Windows/立交环道.png)。

赛车运行包已放在 `CT5/Windows`，与 [纯赛车工程](CT5_Play.toe) 和 [可复用组件](CT5_Race.tox) 共用。无需安装虚幻编辑器。若只拿到小型指针文件，请在仓库目录执行 `git lfs install` 和 `git lfs pull`。详见 [接入与操作](docs/CT5.md)。

**原版纸岛打开 `Lantern_PaperTheatre_Hybrid.toe`。** 一份主工程包含纸间岛、单关教学和两幕剧情。将这个文件单独复制到可写目录即可运行，首次启动会在旁边的 `assets` 目录释放缺少的素材。其他工程保留作历史对照。

![纸间岛实机全景](docs/festival-island.jpg)

用 **WASD / 左摇杆** 自由移动，按 **E / □** 进入建筑或互动。**V / △** 切换全景，**X / ○** 冲刺。在原三幕内按 **M / Options** 翻回岛上。通关后建筑会升起红旗。**Q / L1** 打开十二印手账。通关、收藏、昼夜和音效保存在 `.runtime/album.json`。

| 入口 | 玩法 |
| --- | --- |
| 风车右侧 · 海湾车赛 | 走到黑车旁按 E / □ 或捏合，进入四条计时赛道 |
| 左上红棚 · 听风铃 | 看铃的摆动，依次重奏两段短旋律 |
| 右上青棚 · 转花窗 | 一次转动相邻的花窗，让三枚花尖全部朝上 |
| 码头右侧蓝棚 · 放河灯 | 手柄按住升灯或捏合上提，让灯心对齐金线后放开 |
| 左侧书本 · 风铃学堂 | 跳箱、破封、冲过逆风、投月牙敲铃，再用星纹板架桥开门 |
| 中央抽屉楼 · 借影出阁 | 拔销，跳到最上层抽屉，拼好菱形和圆形桥板，过桥敲铃升高，插楔并用手影开闩 |
| 右侧狐面门 · 夜巡封街 | 推车过帘，拉铃引狐，收袖后绕绳，掀开锁罩并分两次拉闩 |

三座灯摊都盖印后解锁夜游，在手账里按 **X / ○** 切换昼夜。用 **WASD / 左摇杆** 在手账中选地点，按 **E / □** 指路。按 **N** 开关音效。

## 借影出阁的纸板剧场

![守灯人与装帧猫的纸窗影子](docs/lantern-hybrid.png)

点击游戏画面，按 **2** 进入灯房。守灯人的侧脸、双角和蓑衣沿用原画。他会眨眼、低头，提灯时肩头的蓑衣也会掀起。三维手掌托起装帧猫，纸窗上会映出猫的动作。按字母 **O** 暂停，**A / D** 在左右各约 30° 内转动视角，**W / S** 缩放，再按 **O** 继续。详见[原画分层、贴图与关节控制](docs/灯房三维.md)。

## 搭桥机关

![借影出阁的两块桥板](docs/hybrid-bridge.png)

走到断口后，分开拇指和食指，对准悬挂的木板再捏住。拖到相同图案的槽位，边框变绿再张开。放错会回弹，跟踪中断会取消抓取。也可按 **Q / L1** 切换光标，按住 **E / □** 用 **WASD / 左摇杆** 拖动，松开放置。放好的板会成为可以行走的平台。只有整座桥拼好才能继续。

抓住、对准、放错、扣入和成桥都有各自的反馈。[对照 38 种 DualSense 震动节奏](docs/DualSense.md) · [查看学堂](docs/workshop-school.png) · [查看夜巡](docs/workshop-parade.png)

在风车磨坊、码头和花树旁收集三枚风物印，可以解锁环岛传送。全程可用键盘或手柄，摄像头用于可选的双指互动。详见[操作与通关攻略](PLAYER_LOG.md)、[灯摊实机](docs/festival-bells.jpg)、[夜游实机](docs/festival-night.jpg)。

## 下载与启动

开发与打包版本：Windows，TouchDesigner **2023.11600**。需要支持该版本的显卡和有效 TD 许可；TouchDesigner 本身不包含在仓库里。其他版本未验证。

1. 完整工程目录可直接使用。从 Git 检出时，在包含本篇的分支目录里取回 Git LFS 文件。

   ```powershell
   git lfs install
   git lfs pull
   ```

2. 在 TouchDesigner 中打开仓库根目录的 `Lantern_PaperTheatre_Hybrid.toe`。允许 TD 执行工程内 Python 脚本。
3. USB 连接 DualSense；需要时在 `/project1/knight_game/dualsense_raw` 选择手柄。没有手柄时可用键盘。
4. 如要双指抓取或控制狐主，在 `/project1/MediaPipe` 选择摄像头，让手掌、拇指和食指入镜。
5. 游戏窗口会自动打开，也可查看 `/project1/knight_game/OUT_GAME`，或打开 `PLAY` 的 Viewer。

不要直接使用 GitHub 的普通 “Download ZIP” 来获取大文件：它可能只含 Git LFS 指针。如果 Releases 中提供完整资源包，也可下载该 ZIP 并整体解压。

## 风铃学堂操作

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
Lantern_PaperTheatre_Hybrid.toe    纸景与三维机关混合版，当前入口
Lantern_PaperTheatre_Campaign.toe  全三维灯房对照版
Lantern_LightPuzzle.toe  双关卡点灯与 Boss 震动版
Lantern_AnimatedDoors.toe 双关卡动画门版
assets/storybook/        纸雕部件与中文页脚字样图集
assets/tutorial_art/     教学封面、三页场景及标题贴图
assets/little_folk/      「借影出阁」背景、拆分纸件与字幕
assets/night_watch/      「夜巡封街」背景、活动纸件与机关提示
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

历史源码映射见 `docs/embedded_sources.json`。本版剧情工程以 `tools/pack_festival.py` 中的嵌入清单为准。只修改外部文件不会更新已内嵌的 DAT，需重新打包或在 TD 内修改对应节点后另存。

启动后可在 `.runtime/release_check.json` 查看资源位置、贴图尺寸及 Shader、脚本错误。立体贺卡的 `.runtime/gesture_health.json` 每两秒更新一次，记录最近手部数据的时间、指尖可见性及抓取的纸件。旧版战斗工程的诊断文件为 `game_health.json` 和 `retarget_health.json`。

单目摄像头在遮挡、出画和快速运动下可能丢失关节；当前实现使用限角、平滑和短时保持，不能保证动作捕捉与真人完全一致。本仓库是实验性项目，非《空洞骑士》官方项目。

## 资源与权利说明

第三方来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。模型和美术资源保留原权利归属；公开仓库不等于对全部素材授予再分发或商用许可。本次发布未对未确认权属的模型／美术附加通用开源许可。
