# 基于 StarryOS 的 ROS 2 系统适配与智能视觉跟随系统

2026 年全国大学生计算机系统能力大赛 · 操作系统设计赛 · 华东区域赛 · 操作系统应用开发赛道

在 ROCK 4D 上，视觉节点用 RK3576 的 NPU 检测网球，控制节点按球心位置和球框宽度计算双轮速度。系统同时支持 ROS 2 命令行节点查询，并在图像断流与控制进程退出时分别由主板和底盘处理超时。

| 项目 | 信息 |
|---|---|
| 方向 | 基于开源操作系统的应用程序开发 |
| 学校与队伍 | 杭州电子科技大学 · 动启神原 |
| 队员 | 宋艺多（队长）、王文丰、翁鑫杰 |
| 指导教师 | 刘真、王俊美 |
| 运行平台 | ROCK 4D / RK3576 · StarryOS · ROS 2 Humble · ESP32-C3 |

## 提交材料

| 材料 | 入口 |
|---|---|
| 设计说明书 | [PDF · 45 页](docs/设计方案（初赛）.pdf) · [Word](report/设计方案（初赛）.docx) · [同类项目对比](docs/与类似项目对比分析.md) |
| 演示视频 | [动启神原队 演示视频.mp4（百度网盘）](https://pan.baidu.com/s/1_-5viY1BDKKKy1wFy7cEFw) · 提取码 `3uxk` · [仓库备用版 · 4 分 31 秒](video/demo.mp4) · [视频说明](video/演示视频说明.md) |
| 答辩材料 | [PPT · 15 页](slides/汇报演示.pptx) · [PDF](slides/汇报演示.pdf) · [逐页讲稿](slides/逐页讲稿.md) |
| 过程性资料 | [开发过程与证据索引](competition/README.md) · [提交映射](report/commits.txt) · [文件校验表](report/SHA256SUMS) |
| 工程复现 | [运行手册](docs/快速运行手册.md) · [板端应用](benchmarks/starry/rock-4d-ros2-follow/README.md) · [环境与依赖](docs/THIRD_PARTY.md) |

## 任务与验证结果

| 任务 | 结果及测量条件 | 记录 |
|---|---|---|
| 任务 2 · TCP SO_LINGER | ROCK 4D 原卡 Humble 的 6b2712f82 记录覆盖两轮服务启动、已知节点查询和停止。Linux 探针对照普通关闭与立即复位。 | [实板报告入口](competition/records/README.md) · [Linux 探针](competition/task2-linux-wsl.txt) · [QEMU 日志](competition/records/tcp/results/starry-qemu.log) |
| 任务 5 · YOLO 驱动实车 | 实车运行覆盖前进、转向和丢球响应。回放中断流后约 400.06 ms 发出零速，架空台架在末次有效命令后 415.1 ms 读到驱动撤销。 | [实车原片 · 35 秒](video/tennis-follow-demo.mp4) · [时序记录](competition/records/follow/evidence/summary.json) · [回放与台架](competition/records/README.md) |
| 扩展工作 · UDP 接收管理 | ax-net 宿主实验每组发送 192 个 1 KiB 报文。申请 8 和 128 KiB 时分别接收 16 和 192 个，缩容后仍可按序读取原有报文。 | [宿主实验与 Linux 对照](competition/records/udp/README.md) |

## 工程导航

![系统运行路径](docs/figures/rock4d/01-system.png)

| 模块 | 设计与实现 | 源码入口 |
|---|---|---|
| UDP 接收队列 | 按套接字设置接收上限，缩容时保留排队报文及顺序。 | [源码](net/ax-net/src/udp.rs) · [宿主实验](competition/records/udp/README.md) |
| 操作系统兼容性 | 实现 ROS 2 后台服务使用的 TCP SO_LINGER 选项，处理读写、连接关闭与复位错误。 | [系统调用](os/StarryOS/kernel/src/syscall/net/opt.rs) · [TCP](net/ax-net/src/tcp.rs) · [探针](test-suit/starryos/qemu/system/bugfix-tcp-so-linger/src/main.c) |
| 边缘视觉感知 | 按需读取 UVC 图像，通过 RKNN 执行单类网球模型，恢复检测框坐标并保留采集时间。 | [相机采集](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/vision.py) · [模型解码](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/tennis_rknn.py) |
| 机器人运动控制 | 根据目标偏移和接近程度计算速度，按同一比例限制双轮请求，经 USB CDC 发至 ESP32-C3。 | [控制策略](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/policy.py) · [双轮分配](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/esp32.py) |
| 系统可靠性 | 主控按采集时间判断检测是否过期，底盘独立监视速度命令，超时撤销驱动。 | [控制节点](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/nodes.py) · [固件补丁](benchmarks/starry/rock-4d-ros2-follow/firmware/esp32-follow-watchdog.patch) |

视觉节点通过 `/follow/detections` 发布检测结果，控制节点通过 `/follow/cmd_vel` 发布带时间戳的速度消息。部署参数、话题类型和启动命令见[应用手册](benchmarks/starry/rock-4d-ros2-follow/README.md)。

## 实车性能

下表统计应用封装前的[同轮日志](competition/offline_lab/data/run-logs.zip)。从相机接收完成计时，到主控收到设备应答为止。

| 日志跨度 | 检测 | 完整配对 | 平均采集至回执 | P95 | 非零请求 |
|---|---|---|---|---|---|
| 305.16 s | 2,343 | 2,342 | 100.69 ms | 135.51 ms | 506 |

一条空目标记录未匹配到命令。回执时延衡量指令确认时间，未计入机械制动过程。[逐帧数据](competition/offline_lab/results/frames.csv)可按采集时间戳查询。

![从采集到设备回执的时延分布](competition/offline_lab/results/figures/02-latency.png)

[分阶段测量与策略比较](competition/offline_lab/results/实验记录.md) · [离线报告使用方法](competition/offline_lab/README.md)

## 基础版本与增量贡献

工程沿用 TGOSKits 的 RK3576 课程基线 `62ecd8516`。TCP 适配、UDP 调容、视觉跟随程序及相应历史记录来自 ABYTH-hmb 的开发分支与 OpenCamp。仓库保留原作者与版本映射。

本次整合将 TCP 服务关闭补丁与 UDP 系列接入跟随工程，整理分阶段实验记录，按采集与发令时间关联检测、速度和底盘回执，并提供固定输入下的控制策略对照。源码版本为 `e42038c`，各项数据按采集环境归档。

[基础版本与增量](docs/基础版本与增量贡献.md) · [补丁提交](report/release-history.txt) · [问题与解决记录](docs/问题与解决记录.md)

## 构建与运行

在 Linux 仓库根目录运行，离线回放需要 Python 3.10 以上、Matplotlib 和中文字体。命令不会启动小车。

```bash
(cd benchmarks/starry/rock-4d-ros2-follow && python3 -B -m unittest -v)
python3 -m pip install -r competition/offline_lab/requirements.txt
python3 -B competition/offline_lab/reproduce.py
```

[离线实验方法](competition/offline_lab/README.md) · [单测记录](competition/unittest.txt) · [系统构建与板端部署](docs/快速运行手册.md) · [TGOSKits 中文说明](README_CN.md)

板端网络检查另见 [ARM64 探针构建与服务检查](competition/records/tcp/board/ros2-linger/README.md)。运行实车前请按应用手册核对相机、模型、固件与轮向配置。

## 许可与辅助工具

系统工程沿用 [Apache-2.0](LICENSE)，子组件以各自许可证为准。团队原创文档与答辩材料采用 [CC BY-SA 4.0](LICENSE-docs)。[第三方材料清单](docs/THIRD_PARTY.md)列出课程模型、固件及原始记录的来源。

使用 Codex 辅助源码梳理、离线评测工具编写、图表制作和文档整理。详见 [AI 使用说明](docs/AI使用说明.md)。
