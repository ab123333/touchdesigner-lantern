# 暮雨海岸的场景与人物

[新旧材质同机位对照](court/tidehall.html) · [逐帧取景](court/tidehall.mp4) · [原速游玩与三场首领战](court/playtime.mp4) · [前版人物与场景图册](court/gallery.html) · [前版实录](court/rain-coast.mp4) · [身形前后对照](court/figure-scale.png) · [操作与路线](../PLAYER_LOG.md#暮雨海岸怎么玩) · [验证记录](VERIFICATION.md)

打开 [海岸直达版](../Lantern_Sump.toe)，或在[合版](../Lantern_Unified.toe)岛上按 **5**。Windows 运行包、四份世界数据和工程需要放在同一个仓库里。玩家端无需安装建模工具。改动渲染程序、材质或模型后，再按文末对应步骤重建。

首次加载时请在工程盘预留 2 GB。Windows 短暂锁住待写入的文件时，后台会重试。地图和材质完整时，即使无法保存校验缓存也可以继续进入关卡。下次启动会重新核对文件。

[日蚀环](court/arrival.png)按地形与材质的总字节数计算百分比。首次还原时，每个分卷通过检查并写入后推进。重新核对已有文件时，每读完 2 MiB 推进一次。最后一块等整件文件校验通过并就位才计入。若旧缓存对应的文件与新版大小一样，先判定是否需要替换，以免进度倒退。回岛后沿用原来的还原任务，再次入场才启动渲染程序。

「正在进入海岸」表示正在等渲染程序。超过 12 秒后，环内显示这一阶段已经等待的秒数。海岸等待首帧的上限为 240 秒，赛车仍为 100 秒。收到首帧后，连续 15 秒收不到新画面才判定卡住。进程退出时立即结束等待。

海岸默认帧率上限为 60 FPS。[30 FPS 直达](../Lantern_Sump_30.cmd)只为本次打开的海岸设置上限。需要其他上限时，在启动 TouchDesigner 的进程环境中设置 `LANTERN_COAST_FPS`，选用 `24`、`30`、`40`、`45`、`50` 或 `60`。两份工程都支持，其他值会被忽略。此设置不改变材质、阴影或 TD 的逻辑更新频率。

DX11 有时会在一次回读中交付两张新画面。现在传输程序按当前帧率上限计算回读间隔。遇到连续的成对回读时，最多保留一张新画面给下一帧。发生停顿或恢复正常节奏后会排空队列。详见[地下对照测试](VERIFICATION.md#地下转向与点火)。

## 在游戏里看细节

| 位置 | 操作 | 能看到的细节 |
| --- | --- | --- |
| 风起台 | 按 O、E 隐藏提示，W 推近，鼠标绕到侧后 | [分瓣钢盔](court/helm.png)、护颊链节、肩甲、[披风](court/cloak.png)。稍微拉远后按 C 向下看[护胫和靴甲](court/boots.png) |
| 野外 | X 召马，停稳后按 O | [骑乘](court/mount.png)时骨盆、膝、靴和马镫的位置 |
| 潮镜关 | 上西阶，助跑过断口，面朝镜架打响指 | [潮镜](court/lens.png)绕轴翻转，远处门栅升起 |
| 长明冶塔 | 在一层按 E，上塔后向火盆走，出现提示再互动 | 卷筒、配重、平台和井盖按同一行程联动，点火取得东印 |
| 灰烬王庭 | 接近后锁敌，在攻击任一阶段按 O、Q | [摄政王](court/regentfull.png)的双尖权杖、手指和提灯。按 W 可近看面甲 |
| 陨星海岬与地下 | 在食星者或铸钟人附近按 O、Q | [食星者](court/spectrefull.png)的分离岩片、[铸钟人](court/smithfull.png)的熔炉背甲和盾面 |
| 野外仓房 | 在门前按 V、O，W 变焦 | [门环](court/door-ring.png)、铜钉、木门和侧墙。仓房是封闭的外景，通行点以互动提示为准 |

观景时先保留该帧全部姿态和灯光，切换近处人物时优先选定 9.5 米内可见的锁定对象。推近后焦点移向面甲。眼平景物模式保留照明并隐藏骑士和马。回到游玩时恢复原来的镜头、朝向、锁定与动作阶段。镜头遇到柱、门板或尖塔会收近，避免从物体内部取景。**O** 或先按住 **L1 再按触摸板** 继续游戏。

## 人物的比例和接地

新旧身形对照的每一组使用相同的装备、站姿、镜头距离和焦距。各组分别取景。比较角色之间的实际身高，请看[全员身高对照](court/assembly.png)或[骑士与三位首领同框](court/lineup.png)。

![四组身形同机位对照](court/figure-scale.png)

11 套人形中，骑士的骨盆基准从 0.929 米提高到 1.085 米。站立盔顶约 2.06 米，算上盔缨约 2.10 米。行脚僧约 2.17 米，六类守卫约 2.31 至 2.77 米。铸钟人约 3.39 米，食星者约 3.79 米，失冠的摄政王约 4.39 米。按站立时靴底到头盔、冠或斗笠顶端量取，排除武器、盔缨、背饰与烟雾。铸钟人的背炉和烟雾跟随躯干，测量时只取头部的实体网格。

![风起台上两排身高对照，左一均为远行骑士](court/assembly.png)

- [人物构件](../tools/court/regalia.py)和[服饰](../tools/court/loom.py)分别处理胸腰、臂甲、指节、腰扣、垂布和鞋甲。刀、盾、锤、灯和权杖用握持关节驱动。行脚僧和盲钟僧的斗笠有内衬、封顶、缝线和包边。念珠穿在绳上，转头时领巾留在胸甲上。[Grape 主体导出](../tools/court/grape_regalia.py)和[守卫导出](../tools/court/grape_watchmen.py)保留网格分组、材质和关节编号。
- [姿态计算](../touchdesigner/storybook/sump/court_pose.py)使用不同身形的腿长、肩宽、握持位置与脚底轮廓，按前后掌接触点适应坡度。冲刺、翻滚、骑乘、重击和受击各自有落脚和重心变化。摄政王、食星者、铸钟人保留各自的武器轨迹与动作。
- [旅马和鞍具](../tools/court/palfrey.py)有 353,022 个三角形。[马身](../tools/court/courser.py)从颈部到四肢球节连成同一张闭合曲面。转颈、屈膝和抬蹄时，[渲染端](../unreal/Cairn/Source/Cairn/Private/Coat.inl)围绕 14 个关节的共用转轴计算表面形变。短毛材质沿体表铺开。[马头](../tools/court/chamfron.py)的鼻腔、唇缘和下颌有连续的轮廓，额甲顺着鼻梁收窄。可拖动查看[马头对照](court/gallery.html#bridle)。
- 左右两条缰绳各用六段连接口衔和持缰手。肚带沿马腹横截面贴合，鞍包有扣针和包边，鞍毯垂下双股流苏。马镫的踏面比踝关节低 10.6 厘米，镫圈随靴尖各向外偏约 8 度。[前掌特写](court/stirrup.png)和[镫圈与踏板](court/gallery.html#stirrup)可看两者如何接触。
- 四蹄各取蹄铁底缘的 10 个点贴合坡面。上陡坡会缩短步幅，腾跃时先收前腿，再收后腿，落地前按离地高度伸腿。沿坡面下跳时检查起跳点与落点之间的地势，长下坡和断崖分别处理。看[骑乘与腾跃](court/gallery.html#gallop)或在[图册](court/gallery.html)打开短片，选「腾跃与疾驰」。
- [观景镜头](../touchdesigner/storybook/sump/portrait.py)读取每套装备的支撑点，按当前动作求上下边界。抬起的权杖也参与全身取景。门板、尖塔、灯柱、绞架等使用额外的镜头避让范围，独立于移动、战斗和敌人视线。

## 悬潮圣堂与三场首领战

从风起台就能望见悬潮钟。到潮镜关北面再看，原先像一根塔柱的东西分成了两列拱廊、中央转桥和吊在高处的钟。西阶是入口，东阶绕回正上方，北边用一条铜索锁住东门，南边的断口把额外药瓶留给愿意冒险的人。[实机画面](court/tidehall.html) · [游玩路线](../PLAYER_LOG.md#悬潮圣堂与返响)

- [钟体和拱口](../tools/court/grape_choir.py)在 Grape 中生成四件厚壁铸件、四组拱口、棘刺、风化分布与三维噪声。[圣堂结构](../tools/court/basilica.py)、[桥台](../tools/court/choir.py)和[廊内陈设](../tools/court/cloister.py)按米制坐标装配。钟身随轴摆动，钟舌有自己的滞后。彩窗、守像、滑轮与吊索都可以绕到侧面看。
- [机关](../touchdesigner/storybook/sump/tidehall.py)提供转轴、梯级与站台高度、摆锤弧线和吊台行程。转桥和角色共用每帧的角度差，乘客在桥上的偏移随之转动。局部图从同一组落脚面绘制，转桥、门、吊台、旅人与余烬按当前状态叠加。圣堂额外的墙面和镜头遮挡在运行时计算。
- [首领铸件](../tools/court/grape_vows.py)在 Grape 中生成三件双槽翼刃、三件回转铸件与三块陨铁。[装备](../tools/court/vestments.py)沿原始闭合网格切出陨铁的斜断面，在交界处嵌入晶脉。[王冠、星骸和炉柱](../tools/court/tribunal.py)延续场内材质，分别响应首领动作和战斗进度。
- [三套战斗行为](../touchdesigner/storybook/sump/duels.py)共 22 招。金线、星圈、熔沟和锤波的[可见位置](../touchdesigner/storybook/sump/vow_pose.py)取自命中判定所用的轴线与时钟。返响和近战弹反是两次不同的时机判断。游戏只持久化北索、钟舌、返响三项进度，不保存半途的桥角或出招计时。

### 交击与冷却

[交击火星](../unreal/Cairn/Source/Cairn/Private/Strikes.inl)读取剑柄、剑刃方向和命中位置。防御时只溅出 8 粒，普通命中时散出 14 粒，精准格挡时 23 粒向两侧飞散，返响时 28 粒冷光从剑边散开。飞出的碎屑仍沿原来的方向运动，人物转身时不会把它们一起带走。

火星共用一批网格，每粒单独计算水平减速、重力、落点和冷却。接触面取角色脚下的局部水平面，最多弹起一次，楼梯边缘和斜坡处会有偏差。按 **O** 暂停时跟随战斗时钟停在空中。切换地上和地下，或传送到远处时清空。火星仅用于提示，不改变判定、伤害和进度。

## 从海边到炉底

走出风起台时，先看湿地、石阶和远处钟楼的明暗。再靠近骑士，转到背光面。钢片高光收得窄，铜边显出磨损，暗红布面的绒纹和皮革上的褶皱保留在阴影里。坐骑的短毛、鬃毛、缰带、鞍毯和镫铁采用不同的反光方式。锁敌时，首领的翼刃、流星和炉膛各自呈现不同的蓄力信号。地下保留近身微光，用火把看清远一点的路和机关。

- [石作与花窗](../tools/court/grape_vigil.py)用 Grape 原生几何接口另做了九种闭合构件。尖拱、飞扶壁、四叶饰、彩窗、卷叶与滴水兽有独立的厚度和侧面。沿转桥往两侧走，可以透过尖拱看见后面的山脊。
- [材质准备](../unreal/prepare.py)为 36 套输入生成 108 张 2048 × 2048 的表面贴图。颜色、法线、粗糙度与遮蔽在烘焙时分开处理。[着色与烘焙](../unreal/Cairn/Tools/Bake.py)也处理水面、岸边泡沫、树叶、火焰、特效和天空。不同物体根据材质选择纹理与程序细节。
- [山坡地被](../unreal/Cairn/Source/Cairn/Private/Heath.inl)另有 4,033 个母丛、15,784 个子丛，共 193,093 片叶。子丛从同一生境的母丛向外扩散。根部采样当地地面，沿路肩与裸岩边缘逐渐变色。叶尖保持本色，远处受光法线逐渐转向地面。数据与下表的野外草丛分开统计。

## 构图和空间

使用 Grape 50000b26 的原生接口与本项目编写的生成脚本，单独输出场景数据。没有载入 Grape 的成品案例。参考研究保留[五张画面的三维尺度估计](screen-survey.png)、[场地推算](field-survey.png)及[测量统计](../tools/court/data/Survey.json)。每幅参考选三个主体，标出五面、遮挡边和估计纵深。使用 Depth Anything V2 Small、CLIPSeg、ReferenceBeltGuide 分析景深与材质带。远近比例、拱门净宽、柱距、雾层、岩层走向和色调只作设计依据。画面里各个主体都有独立几何，侧背面同样可以观察。

| 数据 | 来源及运行用途 |
| --- | --- |
| `Court/Kingdom.site` | 地形、建筑、装备、机关和灯光。2,060 个批次，11,622,178 个顶点，13,908,346 个三角形，275 个灯位。包括独立的桥板、阀柄、门扇、绞盘、钟舌、镜架和井盖 |
| `Court/World.stands` | 54 组原型各有三档精度，合计 165,181 个实例。含乔木、地被、层理岩、岸边碎石、拱廊、门环、旗、灯和仓房等 |
| `Court/World.clumps` | 3,475 个分区。先依坡度、湿度、土壤和道路排除带放置 528,783 个母丛，随后招募 3,551,446 个子丛。共 4,080,229 丛、32,641,832 片叶，按区取用 |
| `Court/Region.npz` | 577 × 577 高程网格、36,553 个场景碰撞体、938 个镜头补充范围，以及 11 套人形的部件支撑点。运行时按近邻分区查询 |

地图基底 1,152 × 1,152 米，含海水约 1.33 平方公里。13 条道路中心线共约 5.95 公里，路段有交会和重叠。地面有 13 处火盆、7 件遗物。主陆有 38 座仓房和 30 座塔，外岛另有 93 座建筑。外岛和远山负责远景，不能把海面、全部建筑和外岛都算作可进入区域。

Grape 初次整地在 13 轮后仍报告 `converged: false`。[整地修正](../tools/court/terraces.py)和[道路](../tools/court/oldroad.py)随后约束道路纵坡、路肩、门前平台和通行点。按实际通行、落脚和路线回放验收。石板顶面与断边分别展开纹理。岩石使用三轴混合的石纹、裂隙和法线，岩层与卵石在斜面和断口保留细纹。乔木主干使用单独的 [2K 树皮材质](court/bark.png)。[树干分叉](court/gallery.html#tree8)共用母枝的截面、法线和木纹起点，分枝向上延伸时逐渐转向自己的生长方向。三档远近模型都保留这一连接。

[根部避让](../tools/court/rootbed.py)读取近景岩板、岸石和树干下段的实际轮廓，沿实例的朝向和缩放保留空间。树冠下仍能生长。先按生境分布母丛，再招募子丛。周围有岩石时，[重新寻找落点](../tools/court/heathers.py)优先移动整丛，排除水面、道路和陡坡，并复查子丛与母丛的关系。共调整了 549,414 丛的位置。植被根部按本地地表采样混色，向叶尖衰减，受光法线随视距连续混向当地地面法线。近处草叶用四层横截面加叶尖，沿中脉弯曲并带细褶。远处保留两层横截面和叶尖。远近切换时保持根部、叶尖、颜色和风向一致。[近处草坡](court/grass.png)和[同一位置远景](court/grass-far.png)使用相同地面目标。

在浏览器里打开[本地图册](court/gallery.html)，可看 11 套人形的正侧背和局部，点「身形对照」左右拖动。点[身高同框](court/gallery.html#company)可以比较角色身高，点[巡道者](court/gallery.html#blade)的「峡谷」或[王路守卫](court/gallery.html#mason)的「王路」能在实际场地看他们的身形。建筑、草木和岩石按原型分组，标注的面数只指对应近景网格。定点镜头可从高处和背面观察同一结构，游戏内可走到的范围以实际地形和碰撞为准。仓房门板和门环分别统计，实景中两者装在同一门框内。

## 从缓存重建

以下命令在仓库根目录运行。本次在 Windows 上使用 Python 3.14.3、NumPy 2.4.2、SciPy 1.17.0、Pillow 12.2.0、OpenCV 4.13.0.92、scikit-image 0.26.0 和 trimesh 5.1.0。准备全新输出目录，确认 Git LFS 文件完整。运行包已经随工程提供，重建只用于开发。

1. [材质清单](../unreal/Maps/sources.json)和[天空清单](../unreal/Maps/sky.json)固定了 36 套 CC0 输入和天空的来源与 SHA-256。初次重建需联网取原件，请为本版新建 2K 缓存。老版本的 1K 缓存和本次校验值不同，请勿覆盖。已有完整的本版缓存时，把 `--download` 换为 `--offline`。

```powershell
python -m pip install numpy==2.4.2 scipy==1.17.0 Pillow==12.2.0 opencv-python==4.13.0.92 scikit-image==0.26.0 trimesh==5.1.0
python unreal/prepare.py --download --cache unreal/haven/vigil-2k
python tools/court/rebuild.py dist/coast --haven unreal/haven/vigil-2k
python tools/court/specimens.py dist/coast --soil
python tools/court/crossings.py dist/coast --hz 30
python tools/court/passage.py dist/coast --route shore
python tools/court/choir_walk.py dist/coast
python tools/court/choir_walk.py dist/coast --pilgrimage --hz 30
python tools/court/trial.py dist/coast
```

2. 离线重建可直接读取 [Grape 生成数据](../tools/court/data)。若原件在别处，给 `prepare.py` 指定 `--cache`，给 `rebuild.py` 指定相同的 `--haven`。保留 `reports` 目录用于统计。验收后关闭正在使用这些文件的工程，把其余四件同名数据一起替换到 `Court`。程序仍使用同一份 `Region.npz` 版本号，旧旅途存档可以继续。

3. 需要重新制作人物时，在能导入 Grape 原生模块和 NumPy 的环境中导出到独立目录。下面的路径参数分别是 Grape 工作树和新建的角色数据目录。将输出的两组 JSON 和 NPZ 配对放进一份独立的 `tools/court/data` 副本，并给 `rebuild.py` 传入 `--data` 指向此副本。只修改服饰时可以复用其余所有缓存。

```powershell
New-Item -ItemType Directory -Path dist/cast
& $GrapePython -B tools/court/grape_regalia.py $GrapeRoot dist/cast
& $GrapePython -B tools/court/grape_watchmen.py $GrapeRoot dist/cast
```

4. 需要修改圣堂或首领的原生铸件时，先取好当前仓库的绝对路径。在 Grape 的工作树调用原生运行器，将输出放在全新目录。三个脚本都会拒绝覆盖已有文件。把新的 `Choir.npz`、`Vows.npz`、`Vigil.npz` 放进第 3 步准备的数据副本，再用 `--data` 重建。无需修改 Grape 的源文件或运行案例。

```powershell
$CourtTools = (Resolve-Path tools/court).Path
$CastDir = (New-Item -ItemType Directory -Path dist/tide-cast).FullName
Push-Location -LiteralPath $GrapeRoot
try {
    python -B scripts/grapy_dev.py run -- "$CourtTools/grape_choir.py" "$CastDir/Choir.npz"
    python -B scripts/grapy_dev.py run -- "$CourtTools/grape_vows.py" "$CastDir/Vows.npz"
    python -B scripts/grapy_dev.py run -- "$CourtTools/grape_vigil.py" "$CastDir/Vigil.npz"
} finally {
    Pop-Location
}
```

5. 修改材质或渲染器后，用 UE 5.6 和对应的 Windows C++ 工具链重建。先按第一步生成 `unreal/Maps` 输入，指定实际引擎安装目录。将输出中 Windows 下的运行文件放入 `Court/Windows`，跳过 `Saved` 和打包报告。打包日志里如果出现材质回退或着色器失败，即便引擎退出码为零也会中止。改动玩法或观景代码还需[重新打包两个 TD 工程](../README.md#重建沉井工程)。

```powershell
.\unreal\build.ps1 -Unreal $UE56 -Destination "$PWD\dist\coast-renderer"
```

6. 发布前保留独立的开发副本。把本次生成的 `Kingdom.site` 和与渲染程序配套的 `Cairn-Windows.ucas` 放在开发副本的对应路径，然后在空目录写出分卷。确认后用新的两套完整目录替换开发副本的 `Court/Volumes/world` 与 `Court/Volumes/textures`，保留各自的 `index.json`。提交分卷，展开后的两个大文件由 Git 忽略。

```powershell
python tools/court/volumes.py Court dist/Volumes
```

两份工程调用同一个[还原程序](../touchdesigner/storybook/sump/restore.py)。它先按分卷核对长度与 SHA-256，再对还原后的内容做整体验证。地图采用无损压缩，烘焙材质保留原字节。程序拒绝替换未识别的本地编译版本，开发者可先将其备份到工程外。首次运行需在工程盘预留 2 GB。

```powershell
python -m pytest -q
python tools/update_manifest.py
python tools/verify_bundle.py
```

开发中由 TD 计算输入、战斗、存档、碰撞和动作，UE 负责三维画面。直接双击 `Cairn.exe` 缺少主工程的动作数据和共享画面连接。试玩请从 `.toe` 启动。[第三方材料说明](../THIRD_PARTY_NOTICES.md)
