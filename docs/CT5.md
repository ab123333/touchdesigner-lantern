# 纸间游记 · 海湾车赛与 CT5 Sprint

## 从岛上进入海湾车赛

1. 完整拉取 Git LFS，保留工程旁的整个 `CT5/Windows` 运行包，尤其是 `Orbit/Crossing.mp4` 和 `Orbit/Crossing.wav`。若大文件只有几百字节，请在仓库根目录执行 `git lfs install` 和 `git lfs pull`。
2. 打开 [Lantern_Unified.toe](../Lantern_Unified.toe)，点一下 TouchDesigner 窗口。若看到节点，按 **F1** 进入演出模式。保持时间轴播放。合版从岛上出发，按 **4** 可直接进入海湾车赛。其他入口为 **1** [纽约骑行](../PLAYER_LOG.md#纽约骑行)、**2** 借影出阁、**3** 一纸惊龙、**5** [暮雨海岸](../PLAYER_LOG.md#暮雨海岸怎么玩)。
3. 用 **WASD / 左摇杆** 走到风车和码头之间的方格旗门。靠近黑车，三盏灯亮绿时按 **E / □**，或让镜头看见手掌、拇指和食指，先张手再捏合。也可在岛上按 **4** 或同时按下 **L3 + R3** 进入赛车。

![海湾车赛的进场提示](ct5-gate.jpg)

## 归航钟的计时轮

从合版或海岸直达版的岛上进入，绿灯后按下表取得计时轮。计时轮会保存在 `.runtime/return-light.json`，在钟炉蒸汽喷口旁显示通过时机。换线或离场会重置没完成的挑战。独立赛车和早期纸岛入口没有这盏灯。

| 模式 | 取得计时轮 | 有一纸惊龙的风纸 |
| --- | --- | --- |
| 追逐 | 穿过两道蓝门，或穿过一道蓝门并完成一次超车 | 一道蓝门 |
| 单人计时 | 依次通过两道普通计时门 | 一道普通计时门 |

## 双车追逐

![海湾追逐，越过红车后冲向蓝门](court/pursuit.png)

四条路线都能跑追逐。绿灯后先跟在对手身后积攒尾流能量，走蓝门正中能获得更多能量。直道上错开车身，按住油门和 **Shift / 十字键右** 助推超车。松开助推、踩刹车或拉手刹会停止助推。追尾会拖慢速度，碰撞会打断连击。蓝门与普通计时门分别计数。

按 **Tab / 十字键左** 在追逐和单人计时之间切换。使用陀螺仪时，按住 R3 再按十字键左右仍是陀螺仪设置。旧版 TD 入口没有新版键盘映射，建议使用 [Lantern_Unified.toe](../Lantern_Unified.toe) 或独立赛车程序。

## 入城片与发车

- **首次入场**　镜头从纸岛升向太空，绕过地球再穿过海湾与市区，约 **24.5 秒** 后来到 CT5 车尾。按一下 **空格 / ×** 可跳过，松开后等待赛道加载。开车时空格是手刹，× 切换视角。
- **起跑**　倒数时可以踩下 **W / R2**，绿灯发车。第一段直道尽头是大右弯，看到 BRAKE 就收油制动。
- **返回**　按主键区 **4** 或长按 **Options** 约 1.1 秒回到入场位置。松开按键、让摇杆回中后继续玩纸岛。赛车内 **M** 用来切换路线，短按 **Options** 暂停。
- **再次入场**　回岛后 **10 分钟内** 再进会直接加载赛道。按键跳过也算看过，每次离场重新计时。`.runtime/ct5_crossing.json` 单独记录时间，重新打开同目录的工程也会沿用。想立即重看，可先关闭工程，把该文件改名留作备份，再打开合版进场。

## 运行包和其他入口

使用 Windows 64 位、支持 DirectX 12 SM6 的显卡和 VC++ 运行库。TD 工程建议使用 TouchDesigner 2023.11600。赛车由本机 UE 进程实时渲染，画面通过共享内存回传。无需安装 Unreal 编辑器或额外的视频传输插件。海湾车赛可离线游玩，纽约骑行需要联网。仅进场时启动赛车，退出后通常再用一两秒释放资源。

保留 `CT5/Windows` 下的 `CT5-Sprint.v1`、`CT5-TD.v1` 标记和 `Orbit` 目录。入城片的画面和音轨分开存放，单独打开 MP4 没有声音。[赛车源码](../unreal/CT5Race/Source/CT5Race)随仓库保存，完整的 UE 城市与车辆编辑资源另行保管。[车辆与场景署名](../CT5/Windows/CREDITS.txt) · [入城片素材署名](../CT5/Windows/Orbit/Credits.txt)

| 入口 | 启动方式 |
| --- | --- |
| [Lantern_Unified.toe](../Lantern_Unified.toe) | 主入口。岛上按 3 进入一纸惊龙，按 4 进入含入城片的海湾车赛 |
| [Lantern_CT5.toe](../Lantern_CT5.toe) | 原 CT5 Sprint 版。岛上按 3 进入夜巡封街，按 4 直接加载赛道 |
| [CT5_Play.toe](../CT5_Play.toe) | 纯赛车。点一下 TD 窗口，按 4 进入或返回 |
| [DowntownCT5.exe](../CT5/Windows/DowntownCT5.exe) | 独立试车，按 Alt + F4 退出 |

还可打开 [Lantern_Dragon.toe](../Lantern_Dragon.toe) 直接试玩第三幕，一纸惊龙独立预览不含赛车。[查看各入口玩法](../PLAYER_LOG.md)

## 驾驶

| 操作 | 键盘 | USB DualSense |
| --- | --- | --- |
| 加速、制动或倒车 | W、S | R2、L2 |
| 转向、手刹 | A / D、空格 | 左摇杆、□ |
| 切视角、就近复位 | C、R | ×、△ |
| 回起点、换线 | Home、M | ○、十字键上 |
| 助推、切换追逐与单人 | 按住 Shift、Tab | 按住十字键右、十字键左 |
| 暂停或继续 | P | 短按 Options |
| 开关反馈、开关握把震动 | F、V | R1、十字键下 |
| 返回 | 4 | 长按 Options 约 1.1 秒 |

## 陀螺仪方向盘

用 USB 数据线连接标准版 DualSense。右下显示 DUALSENSE 后，双手握平，按住 **R3** 再点 **十字键左**。看到 GYRO 后像转方向盘一样倾斜手柄。压低右手向右转，压低左手向左转，左摇杆仍可补舵或反打。

- **L3** 以当前握姿回中。再次按 **R3 + 十字键左** 关闭。重新连接后默认使用摇杆。
- **R3 + 十字键右** 循环切换满舵角。默认 35°，25° 最灵敏，50° 方便高速微调。

## 赛道

[立交环道](../CT5/Windows/立交环道.png) 长 4.347 公里，共 96 道计时门。两条商业街各有近 800 米的直线。起跑后先右转上桥，下桥左转进入第二条直道，再左转穿过桥下，最后右转冲线。

**M** 依次切换立交环道、市场街、西区外环和折返赛道。赛车中切出 TD 会暂停，回到窗口后按 **P** 继续。手柄直接交给 UE 读取。赛车不使用手势输入。[完整驾驶说明](../CT5/Windows/操作说明.txt)和赛道图在 `CT5/Windows` 目录内，里面的独立版窗口操作只适用于双击 `DowntownCT5.exe` 启动时。

## 纸岛联动

进入赛车时，纸岛剧情、原有手柄反馈和摄像头手势识别暂停，返回后恢复。赛车独立于三幕和十二印进度。合版与同目录的《一纸惊龙》预览共用 `.runtime/album-dragon.json`。首次打开合版时若没有这份手账，合版会从 `.runtime/album.json` 继承除「夜巡封街」通关印以外的印记。《一纸惊龙》需另行通关，旧档保持原样。

轻量版只带游戏使用的手部关键点和手势识别模型。需要其他 MediaPipe 识别功能或只玩原版纸岛可以打开 `Lantern_PaperTheatre_Hybrid.toe`。

## 重建合版

完整拉取 Git LFS 后，在仓库根目录从原 CT5 Sprint 工程依次构建基础合版、暮雨海岸和带纽约骑行的正式合版。各输出路径都要使用尚未创建的新目录。

```powershell
python tools/pack_unified.py Lantern_CT5.toe dist/base
python tools/pack_sump.py dist/base/Lantern_Unified.toe dist/sump
python tools/pack_bike.py dist/sump/Lantern_Sump.toe dist/unified
```

已有仓库根目录的 `Lantern_Sump.toe` 时，可直接[执行最后一步](../README.md#重建合版工程)。可在打包命令末尾加 `--bin` 和 TouchDesigner 的 `bin` 目录路径。输出为 `dist/unified/Lantern_Unified.toe`。构建后需保留工程旁的完整 `Court` 文件夹。赛车运行包可任选一种方式接入。

- 按上面的示例构建后，新建 `dist/unified/CT5Sprint.path`，文件中只写一行 `../../CT5/Windows`。这样就能共用仓库内的运行包。
- 单独分发时，保留新工程旁的完整 `CT5/Windows`，包括其中的 `Orbit/Crossing.mp4` 和 `Orbit/Crossing.wav`。若存在 `CT5Sprint.path`，请确保它指向随包附带的 `CT5/Windows`。

## 任意已有 TD 工程

1. 将 `CT5_Race.tox` 拖入网络，确认工程时间轴在播放。此组件直接加载赛道，不播放纸岛入城片。默认关闭时只输出一张 1 × 1 透明图和全零状态。
2. 将引擎包的 `Windows` 目录放在当前 `.toe` 旁边。已有安装只需在当前 `.toe` 旁边放一个 `CT5Sprint.path` 文本文件，内容为 `Windows` 文件夹的绝对路径或相对于工程的路径。例如可填 `CT5/Windows`。多个工程可共用一份引擎包。
3. 在组件 **Racing** 页打开 **Enter race**，或用 Python 设为 `op('CT5_Race').par.Raceactive = True`。若主动关闭，改为 `False`。若由其他节点驱动开关，在赛道内退出后先给一次低电平，再重新拉高。
4. 从组件的 TOP 输出取得 1280 × 720 画面，从 CHOP 输出取得状态。用 `active` 驱动自己的 Switch TOP，就能在菜单和赛道间切换。TD 窗口须在前台才能接收驾驶输入。

## 接口

| 节点或通道 | 内容 |
| --- | --- |
| `OUT_RACE` | RGBA 画面，加载时显示赛道卡片 |
| `OUT_STATUS` | 21 个单采样通道 |
| `active` / `phase` | 组件会话开关与赛道状态。phase 为 0 时等待引擎，为 1 时初始化，为 2 时可驾驶 |
| `speed` / `rpm` | 时速，单位 km/h，以及发动机转速 |
| `course` / `lap` | 线路编号和圈数 |
| `time` / `last` / `best` | 计时、上一圈与最佳圈速，单位秒 |
| `distance` / `length` | 里程与路线全长，单位米 |
| `gate` / `gates` / `hits` | 检查点进度、总数和碰撞累计 |
| `connected` / `paused` / `focused` | 手柄连接、暂停与 TD 前台状态 |
| `view` / `sent` / `received` / `unsupported` | 视角、发帧数、最近接收帧序号和底盘支撑异常计数 |

Python 读取快照可用 `op('CT5_Race/ct5_router').module.status()`，空闲时返回空字典。纸剧场版在 `/project1/knight_game` 下使用同名的 `ct5_router`、`ct5_stats` 和总输出 `OUT_GAME`，无需再添加一份组件。

在自己的工程中，也可用 Select TOP 选择 `/project1/CT5_Race/OUT_RACE`，用 Select CHOP 选择 `/project1/CT5_Race/OUT_STATUS`。请按组件的实际路径修改。可在 `CT5_Play.toe` 中按 Esc 查看最小接线示例。手柄交给 UE 期间，请暂停原有的手柄反馈输出。

## 排查

- 若未能启动，先确认时间轴播放，再核对运行包路径和标记文件。解压到可写目录，避免直接在压缩软件里运行。
- 若没看到入城片，确认使用 `Lantern_Unified.toe`、上次离场已满 10 分钟，且 `CT5/Windows/Orbit` 里的 `Crossing.mp4` 和 `Crossing.wav` 都是完整文件。使用 `CT5Sprint.path` 时，核对它指向的运行包也包含这两份文件。
- 入城片有画面却听不到音乐时，先检查 `Crossing.wav`。片头音乐跟随纸岛音效开关，在岛上按 **N** 开启音效后再进场。
- 切回窗口后若车辆不动，松开按键，按 **P**。若 TD 时间轴停下约 10 秒，UE 会收不到心跳而自行退出，重新进入赛道即可。
- 需要 1080p 独立游玩时，使用 `CT5/Windows/DowntownCT5.exe`。TD 内固定回传 1280 × 720，渲染上限为 60 fps，实际接收率受显卡和其余 TD 节点的负载影响。
