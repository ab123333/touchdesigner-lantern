# 第三方来源与权利说明

- **纽约骑行** 在 `Lantern_Unified.toe` 中通过 TouchDesigner Web Render TOP 联网打开 Anmol Tukrel 的 [Bike NYC](https://bikenyc.netlify.app/?gl=1)。本仓库提供纸岛入口、中文操作提示和输入适配代码。骑行游戏、街区和地图数据由原站提供，未打包到仓库。站点内容和可用性可能变化。相关权利归各自权利人，复用或离线分发前请查阅[原站署名](https://bikenyc.netlify.app/files/credits__index-b68c093139.html)及[依赖许可](https://bikenyc.netlify.app/files/notices-ba4b257550.txt)，另行确认授权。
- **MediaPipe TouchDesigner**：原工程内嵌 [torinmb/mediapipe-touchdesigner](https://github.com/torinmb/mediapipe-touchdesigner) 的组件／浏览器程序，Torin Blankensmith、Dom Scott 及贡献者。上游使用 MIT License，原始许可随本仓库 `third_party/mediapipe-touchdesigner.LICENSE` 提供。内嵌版本保留原工程内容；不声称对应上游最新提交。
- **Google MediaPipe**：姿态、手部模型及运行时来自 Google MediaPipe；[上游仓库](https://github.com/google-ai-edge/mediapipe)，Apache License 2.0 文本见 `third_party/mediapipe.LICENSE`。打包组件内其他依赖保留其原有许可；模型／WASM 文件名见 `docs/embedded_resources.json`。
- **CT5 Sprint** 在 `Lantern_CT5.toe` 与 `Lantern_Unified.toe` 中调整了 MediaPipe 的浏览器启动脚本，随包只提供手部关键点与手势识别模型。其他纸岛工程保留原组件。赛车街区使用 Downtown West Modular Pack，车辆基于 David_Holiday 的 Cadillac CT5 (2020)，模型来源、修改记录和 CC BY 4.0 许可见 [车辆署名](CT5/Windows/CREDITS.txt)。
- **海湾入城过场** 使用 NASA Earth Observatory 的地球影像和 Solar System Scope 的云层素材。来源、作者、CC BY 4.0 许可和改动说明见[过场署名](CT5/Windows/Orbit/Credits.txt)。
- **Y Bot／Mixamo 骨架**：由项目原有用户资源导入，用于 Boss 显示及动作重定向。来源品牌／模型相关权利仍归原权利人，不能将本仓库视作独立模型素材授权。包含的 FBX 与原工程一致。
- **小骑士模型**：由项目使用者提供的 FBX，包含武器网格。该角色外观参考《空洞骑士》，相关角色与商标权利归其原权利人；本项目不附加模型商用或独立素材再分发许可。
- **攻击与闪避图集**：由项目使用者提供的两张 4×3 序列图，不含本机来源路径或个人摄像头图像。
- **TouchDesigner**：Derivative 的商业软件，须另行安装并遵守其许可；安装程序、许可文件和 SDK 未打包。

本仓库公开用于展示项目实现。未明确另行许可的原创代码和美术保留其权利；第三方内容始终遵循其自身条款。若要复用或再次分发角色／美术，需另行确认相应授权。
