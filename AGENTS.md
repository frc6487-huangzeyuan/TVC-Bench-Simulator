- 2026-11-29 飞控2.5.23超前反馈：真实飞控页新增独立超前卡片，configurePhaseLead 只发送 phase_lead_config，等待设备epoch及配置回读，不把草稿当设备状态。旧固件未提供control.phase_lead、非姿态模式、输出活动、校准或忙碌时禁用应用。初始80/40ms、重启默认关闭。TypeScript/Vite构建及隔离18770浏览器8项检查通过（JS异常0），证据 D:/Code/TVC-Build/phase-lead-20261129，独立测试服务和浏览器已关闭，未刷新或连接用户设备。不自动提交/推送。
- 2026-11-29 2.5.22 振荡工作：实际飞控工程保持 D:/Code/TVC_Electronics-legacy/TVC_Electronics，不修改本地 firmware 副本冒充所选工程。两仓库优化前分支 codex/oscillation-baseline-20261129，飞控 b6d6541、Studio e835dc0；优化分支 codex/oscillation-continuous-feedback-20261129。飞控修正低幅制动、分配残差、力矩模式阻尼轴；联动油门的基础值现在是运行请求下限。未变更 UI 控制或断开/刷新设备。证据 D:/Code/TVC-Build/oscillation-20261129，论文和移动重心限制见飞控 docs/oscillation-review-20261129.md。Studio 已建立独立 Git，原本的运行目录不迁移；runtime、bundled、会话和实验数据不入库，reports/model_metadata.json 为重载 CAD 必需文件，需保留。
- 2026-11-29 已实施半圈方位与 GPIO7 接入：旧飞控更新为 tvc-gimbal-2.5.13、协议仍为 10，工作目录 D:/Code/TVC_Electronics-legacy/TVC_Electronics；旧版 Studio 为 D:/Code/TVC-Studio-legacy（18768）。ServoCalibration.commandTravel 将原标定可达命令范围与手动刻度 180～360°（1500～2500 µs 逻辑指令）取交集，手动校验、普通 PID、推力力矩及最终输出层共用；不修改原 PWM 映射比例、cal-v7 或实测端点，窄标定可能使有效范围小于半圈。原始行程标定仍使用原硬边界。Studio 新增 GPIO7 启用、按住双向调节、松开保持、停用，沿用 500～2000 µs、120 ms 续期及固件 400 ms 超时；电机互锁保留，未新增自动配重闭环。前端构建、6 项隔离浏览器检查、4 项当前源码宿主检查、3600 方向半圈分配及原 1619 项云台测试通过，证据 D:/Code/TVC-Build/azimuth180-cg7-20261129-125703。宿主复用旧 Arduino 前置声明和硬件桩，函数体/头文件来自本次源码，不属于正式 ESP32/SIL 构建；未编译 ESP32 镜像、未烧录、未连接或驱动实物。板卡旧固件需用户自行编译烧录后再确认遥测与实际行程。

- 2026-11-29 2.5.21 振荡与自动推力：默认 `kd_x/kd_y` 显示0.12。目标倾角卡新增显眼的“目标误差联动自动推力”开关；“自动推力参数”默认基础25%、误差0.5%/°、误差变化率阻尼0.15%/(°/s)、上限60%、死区1°、斜率20%/s。启用后负误差变化率应当降低油门。不要把这些百分比当实测推力；必须带桨观察目标跟踪和过热。

- 2026-11-29 2.5.20 推力方向 UI：真实飞控页新增“喷气（正向）/吸气（反向）”选择，设备回传 `control.thrust_direction/sign` 后才更新。任何舵机、电调或配重输出活动时禁用；切换只改控制符号，不反转电调。浏览器测试覆盖吸气下发与设备回读、自动控制时锁定、停止后重新可编辑。不要在前端再次乘 `-1`。

- 2026-11-29 2.5.19 目标倾角与曲线：真实飞控页在姿态自动控制启动后显示目标 X/Y 输入，范围 ±20°；`setAttitudeTarget` 经 `attitude_target` 下发并等待 `control.tilt_target_deg` 回读。曲线实线是当前 X/Y 倾角，同色虚线是设备目标，禁止把目标线接到用户尚未应用的输入草稿。停止普通自动控制或模式切换后目标归零。浏览器测试覆盖解锁前禁用、目标 10/-5 下发与回读、目标回正、自动停止和两条虚线。

- 2026-11-29 2.5.18 正方向1.5倍：用户明确要求以当前正方向移动脉宽为基准再乘1.5。负方向保持1.5倍，正方向从2.0倍改为2.25倍；逻辑+20°由约222µs提升到约333µs，物理输出1776→约1443µs。cal-v8/cal-v7 一次性迁移到 cal-v9，正端目标为 `零位-333µs`，中位和负端不动。Studio 不重复放大。

- 2026-11-29 2.5.17 俯仰非对称修正：现场 v2.5.16 设备回传中位1776µs、下1553µs、上2003µs；同幅度+20°视觉只有-20°的一部分，用户确认正方向机械连杆仍可多走约5～10°。输出层保持负方向1.5倍，正方向改2.0倍；旧 cal-v7 首次加载一次性把正端外扩80µs并保存 cal-v8，中位和负端不改。Studio 不重复放大。宿主预期旧端点[1553,1776,2003]迁移为[1473,1776,2003]，逻辑+20°输出约1478µs。

- 2026-11-29 2.5.16 俯仰比例：Studio 的手动滑块、PID 角和 `servo_range_deg` 仍使用兼容旧协议的 270°逻辑刻度；实体俯仰舵机是 180°，由飞控输出层放大 1.5 倍。界面把通道1数值说明为“相对中位”，从 `servo_output_range_deg` 显示实体 [360,180] 能力。不要把 `protocol.mjs` 的 270°逻辑换算整体改成180，否则会破坏历史协议、中位和NVS；也不要在 Studio 再做1.5倍，飞控已映射。

- 2026-11-29 2.5.15 方向显示修正：用户确认 X/Y 为交叉互换而非双轴反号。飞控已在 `gimbalLean` 源头交换 X/Y，Studio 以 `error_deg[1]/[0]` 显示 X/Y；`devicePose.ts` 的三维台架倾角从 `r_bw` 独立计算，因此也同步交换，其他位置不得再次交换或反号。舵机默认方向恢复 X=+1、Y=-1。竖直附近的 1°/0.5° 方位回差由飞控计算并体现在遥测。设备需刷写 2.5.15 后重启/刷新页面，旧进程或旧标签页不代表新配置生效。

- 2026-11-29 只读审计：旧飞控已有 GPIO7 配重舵机手动控制及 outputs.cg_servo 遥测；独立旧版 Studio 未提供配重舵机控制面板。自动配重未接入回正计算。用户最新确认所需方位实际 180° 对应旧界面 180°～360°；当前代码与界面尚未按此限制。本次未改执行器输出逻辑、未烧录或操作设备。

- 2026-11-29 独立旧版 Studio 0.1.2，基于正式 0.1.2 打包目录；端口 18768，默认工程 D:\Code\TVC_Electronics-legacy\TVC_Electronics，固件 2.5.12 协议 10。设备仍需另行核实当前实际固件，工程复制不等于烧录。

# AGENTS.md · TVC 仿真环境

- 2026-11-22，两个 Studio 的「IMU 安装方向标定」已同步工作台 2.5.12 的 `GUIDED_TILT_4`。同一 IMU 先采竖直，再依次采 +X、−X、+Y、−Y，回正后才向设备提交四组。工作区旧 `TWO_POSE` 专用路径继续按设备能力显示。验证目录 `D:\Code\TVC-Build\four-direction-mount-20261122`，实物方向需在标记台架轴后确认。

- 2026-11-22 完整方位链路排查与原理说明位于 `D:\Code\TVC-Build\azimuth-flow-audit-20261122\TVC飞控原理与方位异常排查.md`，2.5.11 完整宿主固件 24 个用例通过。有效逻辑范围若只剩单侧俯仰，等效解可以要求方位远转；再叠加窄方位范围时，即便 IMU 和 PID 有明确纠偏需求，两轴也可能保持中位。引导标定选 +Y 但沿 +X 倾斜时，安装矩阵可通过校验并将实际 X 倾解释为 Y。比对录制时 `control.error_deg` 是 Y/X，`control.thrust_torque.lean_deg` 是 X/Y；三维云台用的是指令，需与舵机端实测 PWM 和实际轴角配对。当天的实物原因尚未确认。

- 2026-11-22 方位窄范围排查 `D:\Code\TVC-Build\azimuth-routing-20261122`。2.5.11 从逻辑中位 180° 解算时，互反的纠偏向量可以保持同一方位，只反转俯仰偏转。双向俯仰对称且全方位可达时，从同一 180° 中位选最近等效解落在 90°～270°；这里的 90° 是单次转向距离。真实设备的总行程要查 `outputs.azimuth_limits_deg` 和 `control.servo_travel.effective_us[0]`，再对照 `outputs.servo_deg`、`outputs.servo_pwm_us` 与实际轴角。本次未取得观测当天的实物遥测和轴程。

- 2026-11-21 已将工作台 2.5.11 源码推送到两个仓库的 `codex/workbench-tvc-2.5.11`。飞控 `68200ca61722f645e8400ffb88ae9531f006e845`，Studio `d9fdd01f46fc0462a599653f5a8fef5f93220896`。已从远端复核 Studio 的 `firmware/TVC_Electronics` 指向该飞控提交。发布验证工作区在 `D:\Code\TVC-Build\github-workbench-2.5.11-20261121`。

- 2026-11-21 工作台实机固件升级源码至 2.5.11，改动与 13 项软件在环记录位于 D:\Code\TVC-Build\control-law-fix-20261121。D 盘与工作台的真实飞控页都支持设备声明的 X/Y 配平偏转、外倾速率和俯仰端点拒绝提示。18767 的已选 2.5.11 算法适配器已重编译，8765 的已选旧 SIL 独立维护。工作台保存工况收敛到约 0.29° 目标误差，默认闭环尚未验收，实物未烧录或运行。

- 2026-11-21 控制律专项审计位于 `D:\Code\TVC-Build\control-law-audit-20261121`。用 2.5.10 完整宿主飞控验证 ±5° 原始 IMU 输入至四路 PWM，以工作台当前 MuJoCo 逻辑舵角映射检查加速度方向。该模型对 X 产生反向、Y 产生同向加速度；工作台适配器方向为 +1/+1，固件为 +1/−1，实物方向仍需测量。俯仰中位在 140° 或 210° 可令一侧逻辑行程映射为固定 PWM。检查推力力矩模式时要同时记录 `requested_nm`、`allocated_nm`、`throttle_target_pct` 和 `outputs.esc_us`，其中 `allocated_nm` 采用目标油门，ESC 爬升时会高估当前效应。控制律专项报告还覆盖了死区、末端夹紧的限幅标志、跨 90° 倾角表达和反向力矩过渡。

- 2026-11-21 飞控逻辑审计及复现脚本保存在 `D:\Code\TVC-Build\flight-logic-audit-20261121`。8765 保存的是 2.4.4-mount 完整 SIL，18767 保存的是 2.5.10 算法适配器。新版完整宿主测试使用与当前 2.5.10 源码匹配的 Arduino 生成文件和四路虚拟 LEDC，仓库原 SIL 仍只支持三路，MuJoCo 准备流程仍依赖旧版 `MOUNT_REFERENCE_REQUIRED`。核验停止时应区分 `esc_armed`、`esc_us`、PWM 写入结果与电调输入端实测脉宽。虚拟 LEDC 写入失败时可出现 `PWM_INIT`、遥测 1500 µs 与输出继续保持约 1700 µs。普通模式的 Wi-Fi 应用心跳与 USB keepalive 续租、控制 IMU 样本年龄、姿态收敛均有独立复现。实物停转根因仍需同一事件的波形和遥测。

- 排查电调反复鸣叫或突然停转时，同一事件应对照固件 `boot`、`t_us`、故障码、`outputs.esc_signal_enabled`、`outputs.esc_us` 和电调输入端实测电压。2.5.9 冷启动未解锁时无电调 PWM，已建信号后的停止回到配置中位。2026-11-20 用户报告电机转起来或加油后才停。8765 的 USB 页面读取到 2.5.9、`SERVO_TEST`、无故障、1500 µs，页面曾报告 USB 数据帧校验失败。该快照未与故障时刻关联，尚无故障录制或输入电压波形。

- 2026-11-20，按用户要求删除预定位。8765 的 SIL 使用 `startup=esc_hold_only` 内核，旧 2.4 系列的启动分支仅在宿主 sketch 副本中适配。实验和训练从设定的舵机角度开始，虚拟上电校准、电调停止脉宽保持及姿态保护继续执行。旧内核需要重编译，旧实验记录仍可读。工作台实际 ESP32 2.5.10 与 18767 仿真同步取消预定位。

- Studio 窗口标题与页顶使用 `/api/bootstrap` 的应用版本。D 盘源码入口 8765 和工作台入口 18767 具有独立前端构建和后台进程。部署界面变更后，按桌面窗口实际连接的端口核对 `/api/bootstrap.root` 与浏览器页面。真实飞控标定进行中时，刷新或重启会中断 USB 会话并清除页面内未提交的采样。

- 真实飞控 2.5.9 提供 `GUIDED_TILT` 安装标定。Studio 支持沿台架 X/Y 的正负方向倾斜，8～30° 静止采样后回正提交。工作台固件源码在 `C:\Projects\工作台\01_硬件飞控\TVC_Electronics`，两个已存在的 Studio 入口（本目录 8765、工作台 18767）均适配。旧 `TWO_POSE` 流程仍限定于声明该能力的设备。ESP32 构建、软件在环和带虚拟设备的浏览器验证记录在 `D:\Code\TVC-Build\imu-guided-20261120-175840251`，实际装机方向待验证。

- 真实飞控连接区与实验台共用 `frontend/src/Scene.tsx` 和五个 CAD 网格。`/api/real/model` 从 MuJoCo 的竖直参考姿态导出各刚体的父级相对位姿及铰链轴，`devicePose.ts` 使用设备 `world.r_bw` 的重力方向驱动内外轴承，使用 `outputs.servo_deg`（旧固件回退到逻辑 `servo_us`）驱动云台。模型以 180°／135° 作为逻辑指令中位，视觉零点沿用仿真几何；航向角显示在遥测中。离线、过期或字段无效时，对应部分显示参考位。实物舵机位置和方向仍须核对。

- 2026-11-20，用户要求取消两路 IMU 共用的 −45° 安装偏角。新版工作台实际飞控在 `C:\Projects\工作台\01_硬件飞控\TVC_Electronics`，本仓库所选旧工程及固件子模块与其分别维护。新版飞控 2.5.7 使用 0°，沿用每路重力参考与陀螺零偏。验证实物时应核对设备回传的固件版本和 `control.mount_yaw_deg`。

- 独立舵机测试草图位于 `tools/ServoTest/ServoTest.ino`，假定 ESP32-S3 的 GPIO7 接普通位置舵机信号线；使用 50 Hz、小范围脉宽往返，尚未实物验证，不属于 Studio 或飞控主程序。

## 最新界面约定（2026-10-31）

- 2026-10-31 真实 .ino SIL 已接入 PID 调参：通过原固件 pid_config 命令设置六项增益与限幅；每个评估使用独立进程，避免固件静态状态残留。仅角度 PID 和模拟 IMU 可训练，旧控制器指纹不同的结果仍不可直接载入。

- 飞控工程页“选择文件夹”调用本机 Windows 文件夹对话框，经 `/api/project/choose-folder` 返回目录后扫描；路径通过环境变量传递，限制本机请求。

- ESP32 固件编译启用 Arduino CLI verbose，状态接口返回真实阶段、已用时间与日志，不伪造百分比；仿真算法编译显示等待时长。

- 2026-10-31 用户澄清：仿真重点是直接采用实际 .ino 中的飞控算法，不要求复刻全部硬件或通信。现有源码级 SIL 可继续复用，界面应明确区分它和旧算法级适配器；仿真与硬件差异仍需如实说明。

- 完整固件仿真使用 `controllers/firmware_sil/` 与 `app/firmware_sil.py`，编译最近一次匹配源码的 ESP32 构建所生成的完整 `.ino.cpp`。宿主副本包含本文件顶部记录的预定位覆盖。`app/sil_plant.py` 负责模拟线路、已知虚拟安装矩阵及操作员命令步骤。SIL 模拟硬件接口和任务调度，Wi-Fi/USB、电气细节、MPU DLPF、机械参数与实物存在差异。
- 完整 SIL 的校准、预定位、故障、会话与 LEDC 输出必须来自原程序；不得直接设置 worldReady/servoEnabled 或借用算法适配器旁路。虚拟 NVS 仅属于实验，不写设备；真实 `NetworkSecrets.h` 不复制，宿主使用本地占位密码。原算法级模式用于快速调参，不能拿它的结果证明完整 SIL 或实物一致。
- 用户要求以后全面转向 TVC Studio，控制、遥测、校准与调参界面统一在本仓库维护；不再主动修改独立 `TVC控制台.html` 或飞控工程 `web/dist`，除非用户再次明确指定。
- 保留独立控制台已有改动，不擅自回退。两姿态安装标定已接入 Studio“真实飞控”页，适配 `mount_config` 与 `mount_method=TWO_POSE`；状态、三步按钮、旧固件禁用和 USB/Wi-Fi 模拟通信检查已完成，实物验证尚待设备到手。
- Studio 控制引擎、协议和预览资源在 `app/device_console/`，经 `/device-console/` 提供；`app/native_console.py` 仅加载本仓库资源，不再从外部固件 `web/dist` 生成。新增流程在此维护。检查命令：`node tools/check_mount_integration.mjs`、`npm run build`（frontend 目录）。
- 2026-10-31 用户确认同时提供两种编译：仿真算法 DLL 和 ESP32 固件 `.bin`，界面须明确区分。`app/firmware_build.py` 只离线编译，不连接串口/烧录；ESP32-S3 配置为 16 MB Flash、OPI PSRAM、原生 USB CDC。后台任务通过 `/api/firmware/build` 查询，输出追加到 `D:\Code\TVC-Build\studio-firmware`；`work/firmware_build.json` 为本机状态，不入 Git。源码刷新使用 `/api/project/refresh`，保留草稿并重新核对仿真快照。

本文件是 `TVC-Simulation` 仓库及其上下游目录的 Agent 工作约定。目标：让新的 Agent 在**不重新猜测架构、不破坏真实飞控源码、不污染本地运行数据**的前提下，直接继续开发和验证。

写任何结论前先读实际源码；文档与源码冲突时，以运行代码为准，然后把文档改回一致。

---

## 0. 作用域：三层拓扑

仿真环境不是单个仓库，而是三个目录的分工。改动前先确认自己在哪一层。

| 层 | 路径 | 角色 | 允许的操作 |
|---|---|---|---|
| 源头 | `C:\Projects`、`C:\Projects\代码\TVC_Electronics` | CAD 源装配、ESP32 飞控固件源码 | **只读**。不得为了迁就仿真器而改动固件；固件改动必须由用户明确要求 |
| 构建/验证 | `D:\Code\TVC-Build` | arduino-cli 构建产物、宿主端测试 exe、编译日志、预览图、备份 | **只追加**。产物与日志可新增，不改写历史结论 |
| 仿真 | `D:\Code\TVC-Simulation`（本文件所在） | TVC Studio：模型 + 物理 + 控制器接入 + UI | 主要工作面 |

- 本文件只约束仿真层；上游两层的规则见 §9。
- `TVC-Simulation` 已纳入 Git（当前 `git status` 干净）。上游两个目录**不是** Git 仓库，误删无版本可回滚。
- 默认飞控工程路径写死在 `app/compiler.py` 的 `DEFAULT_PROJECT`，但**实际生效路径以 `work/studio_project.json` 与 UI 选择为准**，不要假设默认值就是用户当前用的工程。

---

## 1. 事实基线

| 项 | 当前事实 | 事实来源 |
|---|---|---|
| 产品 | TVC Studio **0.1.0** | `app/server.py` `/api/bootstrap` |
| 形态 | 双轴被动轴承台架上的 TVC 姿态稳定仿真，**不是**六自由度自由飞行模拟器 | `README.md`、`mjcf/tvc_bench.xml` |
| 后端 | FastAPI + MuJoCo 3.17，`http://127.0.0.1:8765`，仅监听本机 | `run_studio.py` |
| 前端 | React 19 + TypeScript + Three.js + Recharts + CodeMirror | `frontend/package.json` |
| 控制器 ABI | `sim_api.h` **v1** | `controllers/sim_api.h` |
| 固件版本 | `tvc-gimbal-2.4.3`，协议 **10** | `bench_config.h` 的 `FW_VERSION` / `PROTOCOL_VERSION` |
| 频率 | 物理 **1000 Hz**、模拟 IMU **200 Hz**、控制 **100 Hz**、遥测帧 **50 Hz** | `app/simulation.py` 的 `tick%5 / %10 / %20` |
| 依赖锁定 | `requirements-lock.txt`、`frontend/package-lock.json` | 仓库根目录 |
| 当前集成验证 | 14 项通过，记录在 `reports/studio_validation.json` | `tools/check_studio.py` |

`TVC_Simulator_Project_Guide.md` 是早期目标与设计背景，其中"建议方案"**不能覆盖已实现的架构**。根目录 `TVC.ino` 是早期单轴示例草图，只被该指南引用，不参与 Studio 的编译与运行，**不要把它当作当前固件**。

---

## 2. 目录与职责

```text
app/            server.py(API/WebSocket) compiler.py(工程扫描/快照/编译) simulation.py(MuJoCo 实验进程)
controllers/    sim_api.h(ABI) tvc_adapter.cpp(当前 TVC 适配器) example/(自定义控制器模板)
frontend/       React/Vite 前端，src/App.tsx 为唯一页面与 API 调用入口
mjcf/           MuJoCo 主模型（含 ideal_gyro / ideal_accel / thrust_point / body_reference）
urdf/           可移植 URDF
meshes/         从 CAD 转换的 STL（5 个刚体 + 原始零件）
tools/          build_model.py / validate_model.py / check_studio.py / extract_cad.py 等
reports/        模型与 Studio 验证报告、预览图、运行日志
runs/           单次实验：run.json / summary.json / telemetry.json / telemetry.csv / error.log
work/           本地工程状态、源码快照与 DLL、浏览器 profile
backups/        CAD 引用修复前的原始装配备份
run_studio.py   后端启动入口（.exe / .cmd 最终都指向它）
preview.py      模型预览入口
mass_parameters.json  材料、密度与称重覆盖
```

不入库（`.gitignore` 已覆盖）：`.venv/`、`frontend/node_modules/`、`frontend/dist/`、`work/browser-profile/`（含 Cookies 与登录态）、`work/controllers/`（外部飞控源码快照与 DLL）、`__pycache__/`。

---

## 3. 数据流：一次实验经过什么

```text
C:\Projects\代码\TVC_Electronics\*.h
  └─ compiler.scan_project()  识别 adapter = tvc（需要 5 个特征头文件同时存在）
  └─ build_project()          复制可达源码到 work/controllers/<build-id>/source/，算 SHA256 指纹
  └─ g++ -std=c++17 -O2 -shared → controller.dll
  └─ simulation.run_experiment()  ctypes 加载 DLL，按 sim_api v1 调用
        sim_reset(SimConfig) 一次 → sim_sample(SimInput) 200Hz → sim_step(SimInput, SimOutput) 100Hz
  └─ MuJoCo 1000Hz 步进：PWM → 关节目标 → 限速/限力矩 → 推力 → 积分
  └─ WebSocket /ws 推送 50Hz 帧 → Three.js 渲染 + Recharts 曲线
  └─ runs/<id>/ 落盘 → /api/runs 列表 → 报告页 / CSV
```

实验进程与 Web 服务**进程隔离**：控制器崩溃、NaN、超时都不得拖垮 Studio。

---

## 4. 物理与坐标约定

- 内部统一 **米、千克、秒、弧度**；控制器兼容层按 `sim_api.h` 使用 **秒、度/秒、g、微秒**。
- 世界 **Z 向上**，CAD→世界映射 `(X,Y,Z)世界 = (Y,-Z,-X)CAD`；原点在固定底部型材下表面、台架轴交点正下方。
- 四个关节顺序固定：`stand_outer`、`stand_inner`（两条互相垂直的**被动**轴承轴）→ `tvc_azimuth`（±180°）→ `tvc_elevation`（±50°）。顺序与惯量以 `reports/model_metadata.json` 的 `joint_order` / `inertials` 为准。
- **PWM → 关节目标**（`simulation.py`，不要另写一套）：
  - 方位：`q_az = (pwm0 - 1500) * π/1000 + trim`（1000 µs 对应 180°）
  - 俯仰：`q_el = (pwm1 - 1500) * radians(270)/2000`（中位 1500 µs = 135°）
- **舵机不是瞬时到位**：`desired_rate = clip((target-qpos)/servo_tau_s, ±servo_speed_deg_s)`，力矩 `clip(0.08*(desired_rate-qvel), ±servo_torque_nm)`。实际角速度上限还受控制器自身 PWM 限速约束（≈54°/s 方位、40.5°/s 俯仰），两者取小。
- **推力**必须在 `thrust_point` 沿 `thrust_direction_in_link` 经刚体旋转后的真实风扇轴施加，`F = max_thrust_n * (throttle/100)²`，再经 `motor_tau_s` 一阶滞后；力矩由力臂自然产生。**禁止**把 PID 输出直接写成理想恢复力矩。
- 初始条件按**机体 X/Y 倾角**给定，方位轴用 `atan(tan(x)*cos(y))` 补偿两轴耦合，不能把轴承转角直接当机体倾角。
- 方位零位 `trim` 由几何求解（让正俯仰时推力朝机体 -X），是**可调仿真外参**；`azimuth_trim_deg` 可再叠加。上实物前必须核对机械方向。
- 未标定项（不得声称已验证）：整机/分组质量、重心、推力曲线、舵机扭矩与响应、轴承摩擦阻尼、IMU 噪声与安装零位、舵机中位与几何零位的一致性。

---

## 5. 实验参数（`Experiment`，`app/simulation.py`）

| 参数 | 默认 | 范围 | 含义 |
|---|---|---|---|
| `duration_s` | 20 | 1–180 | 仿真时长 |
| `initial_x_deg` / `initial_y_deg` | 5 / 0 | ±30 | 初始机体倾角 |
| `kp_*` / `ki_*` / `kd_*` | 0.6 / 0 / 0.03 | 0–10 / 0–2 / 0–2 | 两轴 PID，单位同固件（舵机度/机体度） |
| `correction_limit_deg` | 15 | 1–50 | 最大修正角 |
| `slew_us` | 3 | 1–100 | 每 10 ms PWM 变化上限 |
| `throttle_pct` | 55 | 0–100 | 基准油门 |
| `max_thrust_n` | 12 | 0–100 | 满油门推力 |
| `motor_tau_s` / `servo_tau_s` | 0.08 / 0.06 | — | 电机/舵机一阶时间常数 |
| `servo_torque_nm` / `servo_speed_deg_s` | 1.5 / 180 | — | 舵机能力上限 |
| `bearing_damping` | 0.01 | 0–1 | 轴承阻尼 |
| `mass_scale` / `cg_offset_mm` | 1 / 0 | — | 质量倍率、重心轴向偏移 |
| `gyro_noise_dps` / `accel_noise_g` | 0.03 / 0.003 | — | IMU 噪声 |
| `latency_ms` / `drop_pct` | 5 / 0 | 0–300 / 0–80 | 测量延迟、丢帧率 |
| `imu_height_mm` / `azimuth_trim_deg` | 0 / 0 | — | IMU 距支点、方位零位微调 |
| `use_truth` | false | — | 直接使用真实姿态（仅用于隔离估计误差） |
| `realtime` / `seed` | true / 42 | — | 按实际时间运行、随机种子 |

实验参数会写入 `work/studio_settings.json` 作为下次默认值；`tools/check_studio.py` 运行结束会还原它。

---

## 6. 飞控接入边界（最容易踩错的地方）

ABI 只有四个函数：

```cpp
int  sim_abi_version();                                  // 必须返回 1
void sim_reset(const SimConfig* config);
int  sim_sample(const SimInput* input);                  // 200 Hz，返回非 0 视为样本被拒
int  sim_step(const SimInput* input, SimOutput* output); // 100 Hz，返回非 0 视为控制器故障
```

**当前 TVC 适配器实际编译的源码只有 6 个文件**：`tvc_adapter.cpp` + `GimbalControl.h` + `AutoLevelPid.h` + `ServoLimits.h` + `Attitude.h` + `HistoryAttitude.h`（后四个经 `#include` 可达）。

因此以下内容**不在**仿真内，改动它们不会影响仿真结果，也不能声称"仿真已验证"：

- `TVC_Electronics.ino` 主循环、FreeRTOS 任务与调度、I2C/UART/WiFi 时序与寄存器
- 自动油门（`TiltThrottle.h`）、心跳告警、会话超时、网页控制台、`WebAssets.h`
- IMU2 监测与来源切换逻辑（`Imu2Monitor*`）、采集板固件
- 因此 `bench_config.h` 里除被上述头文件真正引用到的常量外，其余都**不参与**仿真编译

**两份来源，必须手工同步**：`app/simulation.py` 的 `load_native()` 把 `integral_limit=3`、`derivative_filter=0.03`、`sign=(1,1)`、`azimuth_zero=180`、`max_gap_us=50000` **硬编码**传入，不随 UI 变化。这些值与固件 `bench_config.h` 的 `AUTO_INTEGRAL_LIMIT_DEG`、`AUTO_D_FILTER_SECONDS`、`GIMBAL_VECTOR_*_SIGN`、`GIMBAL_AZIMUTH_ZERO_DEG`、`PID_MAX_TICK_GAP_US` 是**两份独立来源**。改动其中一侧，必须同步另一侧并在说明中明确指出。

其他硬约束：

- **不得修改原飞控工程来迁就仿真器**。所有改动落在 `controllers/tvc_adapter.cpp`、`controllers/sim_api.h` 或适配层。
- 编译会复制可达源码到 `work/controllers/<build-id>/source/`，计算 SHA256 指纹；`build_is_current()` 逐文件比对。源码变化后必须重新编译，**不能拿过期快照冒充当前代码**。
- 自定义控制器：工程根目录放 `sim_controller.cpp`；多编译单元用 `sim_project.json` 的 `sources` / `include_dirs` 声明。上限 30 个编译单元，头文件搜索目录必须在工程内部，单文件 2 MB 上限。
- 扫描时跳过 `.git`、`.venv`、`node_modules`、`build`、`dist`、`backups`、`tests` 与点开头目录。
- 编译器固定为 `C:\msys64\ucrt64\bin\g++.exe`（`app/compiler.py` 的 `GXX`），编译超时 60 s。换机器要改这里。
- 控制器在独立进程运行。编译失败、返回非 0、异常退出、10 s 无响应、NaN/Inf、输出越界都必须**以明确错误暴露给 UI 并落盘故障报告**，不允许静默降级或自动"修好"。

---

## 7. 前端与交互原则

- 六个页面：`仿真实验台`（实验 + 实时 3D + 曲线）、`模型参数`、`PID 与飞控调参`（差分进化 / REINFORCE + 独立验证 + 候选载入）、`真实飞控`（串口/网络采集与记录）、`飞控工程`（源码只读浏览 / 自定义适配器编辑编译）、`测试记录`（历史报告 + CSV 导出）。
- 曲线三档语义固定：`姿态响应`（真实 vs 估计，估计为虚线）、`执行器`（方位角 / 俯仰偏转）、`PID 贡献`（P/I/D 三项）。
- 真实姿态、估计姿态、命令 PWM、实际舵机角、推力、IMU、PID、故障状态必须**语义清楚、不得混用**。
- 不要用大块滚动日志替代主要状态；错误走对话框与状态徽标。
- API 约定以 `frontend/src/App.tsx` 与 `app/server.py` 当前实现为准，不维护第二套重复接口。现有端点：`/api/bootstrap`、`/api/project/{scan,source,build}`、`/api/adapter/{template,save}`、`/api/parameters/{preview,save}`、`/api/tuning/{start,stop,state,history,select,apply,comparison}`、`/api/real/*`、`/api/simulation/{start,action,state}`、`/api/runs[/{id}][/csv]`、`/api/shutdown`、`/ws`。
- 训练记录的"最近一次"必须按记录内 `created_at`（或 `result.json` 写入时间）判定，**不能按目录名字典序**：外部脚本产出的目录名（如 `geometric-search-*`）会排在所有 `2xxxxxxxx-*` 之后，把旧记录当成最新。
- 候选载入时，控制律、模型加速度上限与姿态输入源（`use_truth`）属于候选自身的定义，由训练记录决定并自动恢复；增益单位在两种控制律下不同（模型换算为 °/s²，角度 PID 为舵机度/机体度），不得跨控制律解释。
- 后端改动不会热加载：改完 `app/` 后必须重启引擎，否则 UI 仍在旧进程上运行（表现为“改了没用”）。
- 修改可见行为后，除 `npm run build` 外还要实际打开页面或通过 API/运行结果确认状态真的变了。

---

## 8. CAD / URDF / MJCF 修改规则

- 源装配：`C:\Projects\机械部分\04-总装配.SLDASM`（路径属本机环境，使用前重新确认）。
- 现有模型从 101 个组件实例中提取 80 个实体零件实例，合并为 **5 个刚体**。改结构前先读 `reports/cad_extract.json`、`reports/component_manifest.csv`、`reports/model_metadata.json`。
- `tools/extract_cad.py` 只在确实需要从当前 SolidWorks 装配重新提取时使用；`tools/save_repaired_references.py` 是历史引用修复记录脚本，**不是**常规构建步骤，不要重复跑来"刷新模型"。
- 改质量、质心、惯量、关节轴、推力点或网格后，必须同步更新模型与报告，并重跑 `build_model.py` + `validate_model.py`。
- `validate_model.py` 的断言不可放宽：URDF/MJCF 位姿误差 < 1e-8、惯量正定且满足三角不等式、CAD 保存姿态可重建、竖直轴与推力轴对齐、四关节独立运动、1 s 重力积分数值有限。
- **不根据视觉外形臆造**材料、机械限位、摩擦、舵机扭矩，也不凭空加入缺位置/质量的电池、电调。

---

## 9. 构建与固件侧（`D:\Code\TVC-Build`）

这是仿真环境的上游验证区，**没有 Git**，产物不可重建时要靠 `backups/`。

- `arduino-cli.yaml`：`data` 指向全局 `AppData\Local\Arduino15`，`downloads` 与 `user`（sketchbook）**重定向到本目录**，避免污染全局 Arduino 配置。
- `gimbal-native/`、`gimbal-source/`、`imu23-test/`、`mpu-single-test/`、`native-usb/`：各次构建输出（`.bin/.elf/.map`）。不要手改这些产物。
- `checks/*.exe`：宿主端测试二进制，源码在固件工程 `tests/*.test.cpp`（`tests/host-stubs/`、`tests/stubs/` 提供 Arduino 桩）。改固件控制逻辑后应重跑对应测试，而不是只看编译通过。
- `*.log`：命名约定 `<主题>-<版本>-compile.log` / `-final.log`。日志是**证据**，不要覆盖同名日志去"更新结果"，新一次构建用新文件名。
- `preview/*.png|jpg`：界面与安装方向的实拍/截图核对记录。
- `backups/before-<主题>-<时间戳>/`：改动前的源码快照，只增不改。
- 固件侧的量化基线（2.4.3）：程序 1 098 754 B / 静态 RAM 52 948 B；云台几何与 PID 805 项、三维几何 223 项、网页启停 31 项、独立 IMU2 监测 11 项检查通过。**这些都不等于实物已验证**，上传与通电测试必须由用户执行。

---

## 10. 运行数据与提交卫生

- 不覆盖用户已有运行记录、参数与源码改动，除非任务明确要求。
- `runs/`、`reports/` 保留有价值的代表性结果；临时验证数据不要无意义地堆进提交。
- 不提交本机环境、浏览器状态、编译 DLL、第三方依赖、凭据、Cookies、令牌或其他个人数据。
- 新增外部飞控适配时优先改通用接口/适配层，不把某一份用户源码复制成仓库内长期分叉。
- 提交前先看 `git diff` 与 `git status`，只提交与当前任务相关的文件；推送后用远端分支 SHA 验证，不把本地 commit 当成已发布。

---

## 11. 命令清单

```powershell
# 前端
cd frontend; npm ci; npm run build; cd ..

# 启动 Studio（后台服务）
.\.venv\Scripts\python.exe run_studio.py --no-browser

# 模型重建与验证（仅 CAD/模型相关改动后）
.\.venv\Scripts\python.exe tools\build_model.py
.\.venv\Scripts\python.exe tools\validate_model.py

# Studio 集成验证（需先启动后端，会写 runs/ 与 reports/studio_validation.json）
.\.venv\Scripts\python.exe tools\check_studio.py

# 模型预览
.\.venv\Scripts\python.exe preview.py
```

`check_studio.py` 覆盖 14 项：初始倾角对应、原 C++ 输出影响真实关节、固定种子可复现、自定义/多文件控制器、编译错误诊断、源码变更失效、控制器进程异常隔离与报告、启动/暂停/继续/扰动/停止、CSV 导出。

---

## 12. 验证矩阵（按改动范围选最小充分集）

| 改动范围 | 必须做的验证 |
|---|---|
| 纯文档 | 路径、命令、版本号与当前仓库逐条核对 |
| 前端 | `npm run build`；可见交互改动再实际打开页面核对 |
| 后端 / API | 启动 Studio 后调用相关端点或跑 `check_studio.py` |
| 控制器 / 编译器 / 适配器 | 编译当前 TVC 工程 + `controllers/example`，核对指纹与错误路径 |
| MJCF / URDF / CAD / 质量参数 | `build_model.py` + `validate_model.py`，涉及可见几何时查看渲染图 |
| 固件（上游） | 重跑 `TVC-Build\checks\*.exe` 对应项 + arduino-cli 编译，日志用新文件名 |

命令返回 0 只证明"能跑通"，**不证明**实物 TVC、舵机、IMU 或推力已验证。

---

## 13. 故障信息 → 含义

| 界面/日志信息 | 根因位置 | 处理方向 |
|---|---|---|
| `控制器接口版本不匹配，需要 sim_api v1` | `sim_abi_version()` ≠ 1 | 检查适配器与 `sim_api.h` 是否同源 |
| `源码尚未编译，或编译后已有改动` | `build_is_current()` 失败 | 重新编译，别绕过 |
| `姿态估计初始化失败，请检查控制器输入单位` | `sim_sample` 返回非 0 | 单位/初始静止假设问题 |
| `原生姿态估计拒绝样本（sim_sample）` | 采样间隔或返回码异常 | 查 `sample_age_s`、丢帧配置 |
| `IMU 连续 2 秒无有效数据` | 历史外推窗口耗尽 | 查 `drop_pct` / `latency_ms` |
| `控制器输出出现 NaN/Inf` / `超出舵机／油门范围` | 控制器数值发散或越界 | 查增益与限幅，不要放宽检查 |
| `轴承转角超过 180°` | 姿态发散（`status=failed`） | 属正常失效判据，不是 bug |
| `当前控制器与训练快照不一致（训练 x / 当前 y）` | 训练记录的指纹与当前 DLL 不同（重编译过或选了旧记录） | 重新训练，或在“训练记录”里换用与当前指纹匹配的记录 |
| `工况已改变，该候选不适用于当前实验台：…` | 除增益/初始角/控制律/姿态输入源外的工况或模型参数与训练快照不同（报错会列出具体字段） | 按提示把参数改回训练值，或用当前工况重新训练 |
| 训练记录下拉里的 `· 控制器已变` | 该记录源码指纹与当前 DLL 不同，载入必失败 | 用当前控制器重训，或换未标记的记录；此时载入按钮会被禁用 |
| `控制器进程异常退出（代码 N）` | 控制器进程崩溃 | 已落盘 `runs/<id>/`，保留证据 |
| `控制器超过 10 秒无响应` | 死循环或阻塞 | 同上，不要改成静默重启 |
| `C++ 编译超过 60 秒` | 适配工程异常 | 检查编译单元数量与模板膨胀 |

---

## 14. 红线

1. 不改上游固件源码来让仿真通过；不在 `TVC-Build` 覆盖历史日志与备份。
2. 不把 PID 输出直接变成理想力矩，不把舵机改成瞬时到位，不绕过推力点施加推力。
3. 不放宽 `simulation.py` 的 NaN / 越界 / 发散检查，不把故障吞成"运行完成"。
4. 不把仿真调通描述成实物参数已验证；`mass_calibrated` 始终为 `false`。
5. 不提交 `.venv/`、`node_modules/`、`dist/`、`work/controllers/`、`work/browser-profile/`。
6. 不臆造材料、限位、摩擦、扭矩或缺失硬件的质量。
7. 不因为命令返回 0 就宣称已完成验证。

---

## 15. 任务完成标准

最终说明必须包含：

1. 实际修改了哪些文件，行为如何变化。
2. 做了哪些与本次改动**直接相关**的验证，以及真实结果（含失败项）。
3. 哪些参数或实物结论仍未验证。
4. 若涉及固件，说明是否同步了 `load_native()` 里的硬编码常量与 `bench_config.h`。
5. 若已推送，给出实际远端、分支与提交 SHA。

- 2026-10-31 run 20261031-193333-e5deb：Y 初始 5°，2.84 秒仿真倾倒；估计与真实姿态接近，真实固件限幅 15°、方位转向超过 5° 时俯仰回中，约 1.5 秒后持续回中并损失纠偏。该现象涉及参数与执行器动力学，未证明实物方向，变更控制律需同工况验证。

- 2026-10-31 排查训练不可开始：仿真实验处于 starting/running/paused 时禁用训练；实验结束后应恢复。UI 可因浏览器缓存显示旧状态，需结合 /api/simulation/state 和页面按钮共同检查。

- 2026-10-31 云台方位转向期间使用期望向量在当前指令方位上的投影，保留可实现纠偏；模型参数只在 pid_config 显式提供时启用，不预置仿真参数到真实设备。六组 ±5° 初始姿态在估算模型上完成 60 秒，物理安装方向、推力和惯量尚待实测，结果不可视为实物验证。

- 2026-11-01 用户指定自动油门共同使用倾角与横向角速度；仿真关闭预定位选项表示台架不等待，真实飞控仍强制预定位。油门、方向和实物安全尚须设备验证；不主动提交或烧录。

- 2026-11-01 初步模型测试：Y=5°、模型控制、基准油门 55%，联合油门增益 1/0.2 在 2.74 s 倾倒；0.1/0.02 使用正式 ESP32 生成的 SIL 在 X=±5°、Y=±5° 和 X=Y=5° 五个工况均运行满 60 s，最大峰值倾角约 25.6°；仅为有限工况、未实测模型，不代表全工况稳定或实物适用。关闭台架等待时该工况触发 PREPOSITION_MOVED。

- 2026-11-08 用户要求将 TVC Studio 和运行、仿真、ESP32 编译依赖打包为可独立安装的 Windows 发行版并上传 GitHub Release。真实飞控安装方向与物理稳定性仍未验证；不得包含本机 Wi-Fi 凭据、浏览器资料及真实遥测。

- 2026-11-08 独立安装版使用 runtime 内 Python、Chromium、MSYS2 C++、Arduino CLI 和 ESP32-S3 3.3.12；固件构建输出位于 work/firmware-build。隔离 PATH 的安装版固件、SIL 编译和 2 秒闭环已通过；飞控的 Wi-Fi 密码不打包，SIL 使用无实物用途的占位头文件。

- 2026-11-13 代码核对：REINFORCE 对六项固定 PID 的成对扰动使用工况表现排序名次作为策略更新信号；排序先比较稳定数、失稳数和失稳坚持时间，再比较平均奖励，不直接将原始奖励作为梯度权重。

- 逐步 PPO 策略由 `tools/train_neural_policy.py` 训练，Windows SIL 每个回合独立启动；策略在 MuJoCo 宿主侧每 10 ms 推理，使用飞控估计姿态和模拟 IMU，当前为仿真执行器接口。实物推理、方向与控制周期须单独验证。
- 2026-11-13 首轮 8,192 步 PPO，每种用相同 8 个独立工况（20 s）验证。模型换算 PID 基线稳定 8/8、提前停止 0/8；普通补偿稳定 0/8、提前停止 0/8；近零渐退补偿稳定 5/8、提前停止 3/8；纯网络稳定 0/8、提前停止 8/8。提前停止阈值 65°，稳定要求最后一秒始终小于 2°。三种均保留为仿真实验策略。

- 0.1.1 安装包预置与首批 PPO 策略匹配的 SIL DLL 和三组实验权重。首次启动按安装目录解析随包内核。版本升级保留已选工程，并可用实验台「使用随包仿真内核」恢复随包匹配配置。

## 2026-12-12 工作台源码提交范围

- 工作台界面、飞控 IDE 与主题设置以 frontend/src、frontend/public 和配套 Python 服务源码为准。使用 frontend 目录下的 npm ci 和 npm run build 重建 dist。IDE 语言服务依赖本地 clangd，断点调试依赖 GDB，静态检查依赖 Cppcheck。
- 本次 GitHub 分支保留 Chromium 入口的构建缓存修复。本机 Tauri 迁移、签名证书、启动测试程序及独立设备实验属于其他工作。
