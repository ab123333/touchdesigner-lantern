# 第三方来源与权利说明

- **纽约骑行** 在 `Lantern_Unified.toe` 中通过 TouchDesigner Web Render TOP 联网打开 Anmol Tukrel 的 [Bike NYC](https://bikenyc.netlify.app/?gl=1)。本仓库提供纸岛入口、中文操作提示和输入适配代码。骑行游戏、街区和地图数据由原站提供，未打包到仓库。站点内容和可用性可能变化。相关权利归各自权利人，复用或离线分发前请查阅[原站署名](https://bikenyc.netlify.app/files/credits__index-b68c093139.html)及[依赖许可](https://bikenyc.netlify.app/files/notices-ba4b257550.txt)，另行确认授权。
- **MediaPipe TouchDesigner**：原工程内嵌 [torinmb/mediapipe-touchdesigner](https://github.com/torinmb/mediapipe-touchdesigner) 的组件／浏览器程序，Torin Blankensmith、Dom Scott 及贡献者。上游使用 MIT License，原始许可随本仓库 `third_party/mediapipe-touchdesigner.LICENSE` 提供。内嵌版本保留原工程内容；不声称对应上游最新提交。
- **Google MediaPipe**：姿态、手部模型及运行时来自 Google MediaPipe；[上游仓库](https://github.com/google-ai-edge/mediapipe)，Apache License 2.0 文本见 `third_party/mediapipe.LICENSE`。打包组件内其他依赖保留其原有许可；模型／WASM 文件名见 `docs/embedded_resources.json`。
- **CT5 Sprint** 在 `Lantern_CT5.toe` 与 `Lantern_Unified.toe` 中调整了 MediaPipe 的浏览器启动脚本，随包只提供手部关键点与手势识别模型。其他纸岛工程保留原组件。赛车街区使用 Downtown West Modular Pack，车辆基于 David_Holiday 的 Cadillac CT5 (2020)，模型来源、修改记录和 CC BY 4.0 许可见 [车辆署名](CT5/Windows/CREDITS.txt)。
- **海湾入城过场** 使用 NASA Earth Observatory 的地球影像和 Solar System Scope 的云层素材。来源、作者、CC BY 4.0 许可和改动说明见[过场署名](CT5/Windows/Orbit/Credits.txt)。
- **Y Bot／Mixamo 骨架**：由项目原有用户资源导入，用于 Boss 显示及动作重定向。来源品牌／模型相关权利仍归原权利人，不能将本仓库视作独立模型素材授权。包含的 FBX 与原工程一致。
- **小骑士模型**：由项目使用者提供的 FBX，包含武器网格。该角色外观参考《空洞骑士》，相关角色与商标权利归其原权利人；本项目不附加模型商用或独立素材再分发许可。
- **攻击与闪避图集**：由项目使用者提供的两张 4×3 序列图，不含本机来源路径或个人摄像头图像。
- **暮雨海岸与 Grape** 使用 Grape（50000b26）离线生成和整理原创场景、装备网格。上游作者及授权见 [Grape MIT 许可](third_party/grape.LICENSE)。工程自带生成数据，游玩时无需运行 Grape。
- **地表、建筑、道具、衣甲、马具与天空** 使用 [Poly Haven](https://polyhaven.com/license) 的 CC0 1.0 材质、部分三维物件和天空。逐项原作者、网址和输入文件指纹见[模型和材质清单](unreal/Maps/sources.json)及[天空清单](unreal/Maps/sky.json)。36 套输入包含 5 套带模型的资源。原件经过缩放、材质通道重排、局部混色和引擎烘焙。仓库中的 55 个分卷保存运行所需的地图与烘焙容器。
- **构图参考** 用 [Steam 商店页的公开展示图](https://store.steampowered.com/app/1245620/)研究景深、尺度和光色分布，图片权利归原权利人。仓库保留几何估计、统计和示意图。场景、人物、装备、动作和路线由本项目搭建。离线测量使用 Depth Anything V2 Small、CLIPSeg 及 Grape 参考分析工具，游戏不需要研究图像或模型权重。
- **Unreal Engine** 海岸和赛车使用 Epic Games 的 Unreal Engine，随游戏提供 Windows 运行程序。使用或发布引擎相关内容应遵守 [Unreal Engine 许可](https://www.unrealengine.com/eula/unreal)及相关第三方条款。Lantern uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998–2026, Epic Games, Inc. All rights reserved.
- **全局配乐** 《三百六十五里路》（文章演唱）来自项目使用者提供的本地录音。项目代码涉及播放、循环和音量控制。词曲和录音权利归各自权利人，使用和对外发布前需另行确认授权。
- **TouchDesigner**：Derivative 的商业软件，须另行安装并遵守其许可；安装程序、许可文件和 SDK 未打包。

本仓库公开用于展示项目实现。未明确另行许可的原创代码和美术保留其权利；第三方内容始终遵循其自身条款。若要复用或再次分发角色／美术，需另行确认相应授权。
