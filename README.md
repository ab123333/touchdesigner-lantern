# 纸间游记 · Lantern

**打开 `Lantern_PaperTheatre_Campaign.toe` 开始。** 三页教学包含纸雕封面、风动背景和双指抓取。教学结束后按 **Z** 或 DualSense **×** 进入正式第一关「小人妖怪国 · 借影出阁」，通关后进入正式第二关「百鬼借道 · 夜巡封街」。请将 `Lantern_LittleFolk.toe`、`Lantern_SpiritFestival.toe` 和 `assets` 保存在主工程旁边。

刚拉取工程，可以先看[玩家交接日志与三关攻略](PLAYER_LOG.md)，里面有本版更新、双指抓取方法和手柄／键盘对照。

三张立体贺卡都可操作。翻页时能看到整本书，书页落平后镜头降低并推到小骑士身边。镜头前的人用手势激活机关，手柄玩家操作小骑士完成挑战。收齐本页的过关印后，走进右侧书签即可翻页。

![灯影巷实机画面](docs/paper-theatre.png)

[观看两次连续翻页的 TD 实机录制](docs/paper-theatre-turn.mp4)

| 书页 | 镜头前做什么 | 用小骑士做什么 |
| --- | --- | --- |
| 灯影巷 | 举起一只手，让纸灯接住光 | 面向每盏灯，在挥剑范围内按 □ 点亮它 |
| 潮汐折桥 | 向两侧张开双臂，等两片桥叶铺开 | 从左岸靠近中缝，向右按 ○ 或 R1 冲过水面，到对岸落地，然后靠近三盏纸灯，逐盏按十字键 ↑ 或 E 点亮 |
| 月下双铃 | 先放低双手选低铃，再举起一只手选高铃 | 面向铃，在月牙射程内按 △，让回刃依次敲响两只铃 |

面向摄像头，让肩膀和手腕进入画面。左下角显示当前需要的手势、跟踪状态和小骑士要做的动作。展臂和放低双手需要两侧手腕同时可见。手势信号直接来自摄像头，手柄和键盘控制骑士。第二页的纸灯可以按任意顺序点亮，灯绳上的光会指向下一盏。收齐本页过关印后，书签外框自下而上亮起，两枚箭头依次向右点亮。DualSense 在挥剑、收势、投掷和触发机关时会给出短震。

每页有一枚朱红纸星和一枚青绿纸花。把一只手张开放在镜头前，金色大圈跟随拇指，青色小圈跟随食指。让两圈在纸件上合拢即可拿起，保持捏合可拖动。张开手或移出镜头，纸件就会落回书页。

键盘用 **A / D** 移动、**Z** 跳跃、**X** 冲刺、**C** 挥剑、**V** 投掷、**R** 重试当前页。

想直接试玩正式第二关，可打开 `Lantern_SpiritFestival.toe`。小骑士用 **□** 或 **E** 操作机关。摄像头前先张开拇指和食指，再捏住横移来转动狐主的灯。拖过右上角的刻线会触发一次巡查或封袖，松手后可再次捏合。

双关卡战斗版可打开 `Lantern_LightPuzzle.toe`。这里可以试玩第二关祭典街点灯和动画出口，以及挥空、打中小怪和打中 Boss 的不同手柄震感。

## 下载与启动

开发与打包版本：Windows，TouchDesigner **2023.11600**。需要支持该版本的显卡和有效 TD 许可；TouchDesigner 本身不包含在仓库里。其他版本未验证。

1. 完整工程目录可直接使用。从 Git 检出时，在包含本篇的分支目录里取回 Git LFS 文件。

   ```powershell
   git lfs install
   git lfs pull
   ```

2. 在 TouchDesigner 中打开仓库根目录的 `Lantern_PaperTheatre_Campaign.toe`。保持 `assets` 与工程的相对位置，允许 TD 执行工程内 Python 脚本。
3. USB 连接 DualSense；需要时在 `/project1/knight_game/dualsense_raw` 选择手柄。没有手柄时可用键盘。
4. 在 `/project1/MediaPipe` 选择本机摄像头并允许访问。面向镜头，让肩膀和手腕入画。左下角会显示跟踪状态。骑士随时可以移动，机关会等待本页所需的手势。
5. 游戏窗口会自动打开，也可查看 `/project1/knight_game/OUT_GAME`，或打开 `PLAY` 的 Viewer。

不要直接使用 GitHub 的普通 “Download ZIP” 来获取大文件：它可能只含 Git LFS 指针。如果 Releases 中提供完整资源包，也可下载该 ZIP 并整体解压。

## 操作

| 动作 | DualSense 默认映射 | 键盘 |
| --- | --- | --- |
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
Lantern_PaperTheatre.toe  三页立体贺卡（Git LFS）
Lantern_LittleFolk.toe   正式第一关「借影出阁」
Lantern_SpiritFestival.toe 正式第二关「夜巡封街」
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

立体贺卡的纸件、折脚、投影和书页共用一个三维坐标系。翻页时，书页绕书脊转动，纸件绕自身底边折下或立起。骑士和月牙分别渲染到透明 TOP，再作为纸件参与深度判断。可以在 `touchdesigner/storybook/book.frag` 调整镜头、纸件位置和铰链，在 `src/tdmotion/storybook.py` 调整机关和翻页时序。摄像头手势读取 MediaPipe 的肩膀和手腕关键点，入口在 `touchdesigner/storybook/adapter.py`。

造型研究参考了 iam小韩展示的《The Folded Atlas》翻页，以及太阳系睡眠展示的插接式树冠、折屋和纸树立起的过程。本篇的纸景图集由仓库内的绘制程序生成。[翻页示例](https://www.douyin.com/video/7711158561259485923) · [纸艺风制作示例](https://www.douyin.com/video/7712495094833679865)

源码映射见 `docs/embedded_sources.json`。`touchdesigner/embedded` 是发布工程内实际 DAT／Shader 的导出；只修改外部 `.py` 不会自动覆盖已内嵌的 DAT。修改时应在 TD 对应 DAT 中更新，并另存工程。可复用算法位于 `src/tdmotion`。

启动后可在 `.runtime/release_check.json` 查看资源位置、贴图尺寸及 Shader、脚本错误。立体贺卡的 `.runtime/gesture_health.json` 每两秒更新一次，记录最近姿态包的年龄、是否看见肩腕和机关手势是否已激活。旧版战斗工程的诊断文件为 `game_health.json` 和 `retarget_health.json`。

单目摄像头在遮挡、出画和快速运动下可能丢失关节；当前实现使用限角、平滑和短时保持，不能保证动作捕捉与真人完全一致。本仓库是实验性项目，非《空洞骑士》官方项目。

## 资源与权利说明

第三方来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。模型和美术资源保留原权利归属；公开仓库不等于对全部素材授予再分发或商用许可。本次发布未对未确认权属的模型／美术附加通用开源许可。
