# 纸间游记 · Lantern

**打开 `Lantern_PaperTheatre_Campaign.toe` 开始。** 一份主工程包含纸间岛、单关教学和两幕剧情。将这个文件单独复制到可写目录即可运行，首次启动会在旁边的 `assets` 目录释放缺少的素材。其他工程保留作历史对照。

![纸间岛实机全景](docs/island.jpg)

用 **WASD / 左摇杆** 自由移动，按 **E / □** 进入建筑或互动。**V / △** 切换全景，**X / ○** 冲刺。在关内按 **M / Options** 翻回岛上。通关后建筑会升起红旗。收集进度保留到关闭工程。

| 入口 | 玩法 |
| --- | --- |
| 左侧书本 · 风铃学堂 | 向右走、跳过木箱、挥剑斩封条、冲过逆风、投月牙敲铃、开门回岛 |
| 中央抽屉楼 · 借影出阁 | 拔销，跳上抽屉和托盘，敲铃升高，插楔并用手影开闩 |
| 右侧狐面门 · 夜巡封街 | 推车过帘，拉铃引狐，收袖后绕绳，掀开锁罩并分两次拉闩 |

在风车磨坊、码头和花树旁收集三枚风物印，可以解锁环岛传送。全程可用键盘或手柄，摄像头用于可选的双指互动。详见[操作与通关攻略](PLAYER_LOG.md)、[学堂实机](docs/primer.jpg)、[钓鱼实机](docs/angling.jpg)。

## 下载与启动

开发与打包版本：Windows，TouchDesigner **2023.11600**。需要支持该版本的显卡和有效 TD 许可；TouchDesigner 本身不包含在仓库里。其他版本未验证。

1. 完整工程目录可直接使用。从 Git 检出时，在包含本篇的分支目录里取回 Git LFS 文件。

   ```powershell
   git lfs install
   git lfs pull
   ```

2. 在 TouchDesigner 中打开仓库根目录的 `Lantern_PaperTheatre_Campaign.toe`。允许 TD 执行工程内 Python 脚本。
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
| 上劈／空中下劈 | 摇杆上／下 + 攻击 | W / S + C |
| 重置 | — | R |

不同系统的手柄轴和按键编号可能不同；Controls 页可以调整按钮，`Invertattacky` 可以反转手柄上下攻击方向。键盘输入需要 TD／游戏窗口拥有焦点。下劈只在空中触发。

## 仓库内容

```text
Lantern_PaperTheatre_Campaign.toe  纸雕教学与正式关卡的主入口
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

## 修改和排查

地图由 `src/tdmotion/island.py` 与 `touchdesigner/storybook/island.frag` 驱动。教学使用 `src/tdmotion/primer.py`、`touchdesigner/storybook/primer.glsl`。共用路由与提示位于 `chapters.py`、`chapter_turn.frag`。文字由 `tools/island_type.py` 排版。[地图美术记录](docs/ISLAND_ART.md) 保留生成提示词。工程内的对应节点位于 `/project1/knight_game`，分别是 `book_lifecycle`、`island_pixel`、`book_callbacks`、`book_spread_pixel` 和 `chapter_pixel`。

立体贺卡的纸件、折脚、投影和书页共用一个三维坐标系。翻页时，书页绕书脊转动，纸件绕自身底边折下或立起。骑士和月牙分别渲染到透明 TOP，再作为纸件参与深度判断。可以在 `touchdesigner/storybook/book.frag` 调整镜头、纸件位置和铰链，在 `src/tdmotion/storybook.py` 调整机关和翻页时序。双指抓取读取 MediaPipe 的手部关键点，入口在 `touchdesigner/storybook/adapter.py`。

造型研究参考了 iam小韩展示的《The Folded Atlas》翻页，以及太阳系睡眠展示的插接式树冠、折屋和纸树立起的过程。本篇的纸景图集由仓库内的绘制程序生成。[翻页示例](https://www.douyin.com/video/7711158561259485923) · [纸艺风制作示例](https://www.douyin.com/video/7712495094833679865)

源码映射见 `docs/embedded_sources.json`。`touchdesigner/embedded` 是发布工程内实际 DAT／Shader 的导出；只修改外部 `.py` 不会自动覆盖已内嵌的 DAT。修改时应在 TD 对应 DAT 中更新，并另存工程。可复用算法位于 `src/tdmotion`。

启动后可在 `.runtime/release_check.json` 查看资源位置、贴图尺寸及 Shader、脚本错误。立体贺卡的 `.runtime/gesture_health.json` 每两秒更新一次，记录最近手部数据的时间、指尖可见性及抓取的纸件。旧版战斗工程的诊断文件为 `game_health.json` 和 `retarget_health.json`。

单目摄像头在遮挡、出画和快速运动下可能丢失关节；当前实现使用限角、平滑和短时保持，不能保证动作捕捉与真人完全一致。本仓库是实验性项目，非《空洞骑士》官方项目。

## 资源与权利说明

第三方来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。模型和美术资源保留原权利归属；公开仓库不等于对全部素材授予再分发或商用许可。本次发布未对未确认权属的模型／美术附加通用开源许可。
