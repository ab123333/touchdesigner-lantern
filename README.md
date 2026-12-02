# 纸间游记 · Lantern

打开 **Lantern_PaperTheatre.toe**，进入三张可以玩的立体贺卡。一个人用摄像头操作纸机关，另一个人用手柄控制小骑士。先看守书人示范，再看页脚提示和场景中亮起的机关。每页收齐过关印后，走进右侧书签即可翻页。

![灯影巷实机画面](docs/paper-theatre.png)

[观看两次连续翻页的 TD 实机录制](docs/paper-theatre-turn.mp4)

| 书页 | 镜头前做什么 | 用小骑士做什么 |
| --- | --- | --- |
| 灯影巷 | 举起一只手，让纸灯接住光 | 面向每盏灯，在挥剑范围内按 □ 点亮它 |
| 潮汐折桥 | 向两侧张开双臂，等两片桥叶铺开 | 从左岸靠近中缝，向右按 ○ 或 R1 冲过水面，到对岸落地 |
| 月下双铃 | 先放低双手选低铃，再举起一只手选高铃 | 面向铃，在月牙射程内按 △，让回刃依次敲响两只铃 |

摄像头能看见肩、腕时，守书人跟随真人动作。没有有效姿态时，守书人会循环示范；单人可按住手柄 **L1** 代做当前手势，或用键盘 **J** 举手、**K** 展臂、**L** 放低手。键盘玩家用 **A / D** 移动、**Z** 跳跃、**X** 冲刺、**C** 挥剑、**V** 投掷、**R** 重试当前页。

本版从双关卡分支的动画门版本继续制作。旧版战斗仍可打开 `Lantern_AnimatedDoors.toe` 游玩，其中保留真人 Boss 四肢碰撞、击退和动画出口。贺卡篇中，原先的 Boss 扮演协作守书人。

## 下载与启动

开发与打包版本：Windows，TouchDesigner **2023.11600**。需要支持该版本的显卡和有效 TD 许可；TouchDesigner 本身不包含在仓库里。其他版本未验证。

1. 完整工程目录可直接使用。从 Git 检出时，在包含本篇的分支目录里取回 Git LFS 文件。

   ```powershell
   git lfs install
   git lfs pull
   ```

2. 在 TouchDesigner 中打开仓库根目录的 `Lantern_PaperTheatre.toe`。保持 `assets` 与工程的相对位置，允许 TD 执行工程内 Python 脚本。
3. USB 连接 DualSense；需要时在 `/project1/knight_game/dualsense_raw` 选择手柄。没有手柄时可用键盘。
4. 在 `/project1/MediaPipe` 选择本机摄像头并授权相机访问。保证光照、手部和关节可见。首次打开可能需要刷新组件；此时游戏仍可使用键盘操作。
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
Lantern_PaperTheatre.toe  三页立体贺卡（Git LFS）
Lantern_AnimatedDoors.toe 双关卡动画门版
assets/storybook/        纸雕部件与中文页脚字样图集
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

立体贺卡的正面、折脚、投影和书页都在同一三维坐标系中。书页绕书脊转动，纸片在它所属书页的局部空间绕底边折下或立起。骑士、守书人和月牙分别渲染到独立的透明 TOP，再作为纸件参与深度判断。原始 FBX、手部骨架和游戏碰撞仍驱动这些画面。查看 `touchdesigner/storybook/book.frag` 可以调整纸件的尺寸、前后位置和铰链；`src/tdmotion/storybook.py` 管理机关、通关和翻页时序。

造型研究参考了 iam小韩展示的《The Folded Atlas》翻页，以及太阳系睡眠展示的插接式树冠、折屋和纸树立起的过程。本篇的纸景图集由仓库内的绘制程序生成。[翻页示例](https://www.douyin.com/video/7711158561259485923) · [纸艺风制作示例](https://www.douyin.com/video/7712495094833679865)

源码映射见 `docs/embedded_sources.json`。`touchdesigner/embedded` 是发布工程内实际 DAT／Shader 的导出；只修改外部 `.py` 不会自动覆盖已内嵌的 DAT。修改时应在 TD 对应 DAT 中更新，并另存工程。可复用算法位于 `src/tdmotion`。

启动后 `.runtime/release_check.json` 检查资源位置、贴图尺寸、Shader／脚本错误；`game_health.json` 和 `retarget_health.json` 提供运行诊断。该目录不进入 Git。未连接手柄时的 joystick warning 属于硬件状态；摄像头权限、驱动和 USB 手柄映射需要在使用者机器上配置。

单目摄像头在遮挡、出画和快速运动下可能丢失关节；当前实现使用限角、平滑和短时保持，不能保证动作捕捉与真人完全一致。本仓库是实验性项目，非《空洞骑士》官方项目。

## 资源与权利说明

第三方来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。模型和美术资源保留原权利归属；公开仓库不等于对全部素材授予再分发或商用许可。本次发布未对未确认权属的模型／美术附加通用开源许可。
