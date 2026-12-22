# 基于 StarryOS 的 ROS 2 适配与智能视觉跟随系统

2026 年全国大学生计算机系统能力大赛 · 操作系统设计赛 · 华东区域赛 · 操作系统应用开发赛道

**[设计方案 · 37 页](docs/设计方案（初赛）.pdf)　[实车演示 · 35 秒](video/tennis-follow-demo.mp4)　[快速运行](docs/快速运行手册.md)　[实验数据](competition/offline_lab/results/实验记录.md)　[阶段汇报](slides/README.md)**

ROCK 4D 在 RK3576 上识别网球，并根据球心和框宽控制双轮小车。另一条工作线从 ROS 2 后台服务启动时出现的 Errno 92 入手，补齐 TCP 的 SO_LINGER 设置、读取与关闭行为。后台服务负责节点查询，车辆控制由两个 ROS 2 节点独立完成。

![系统运行路径](docs/figures/rock4d/01-system.png)

## 两项任务的实现与验证

| 任务 | 实现入口 | 实测范围与待验证项 |
|---|---|---|
| 2 · ROS 2 后台服务 | [系统调用](os/StarryOS/kernel/src/syscall/net/opt.rs) · [TCP](net/ax-net/src/tcp.rs) · [回归探针](test-suit/starryos/qemu/system/bugfix-tcp-so-linger/src/main.c) | [Linux 对照](competition/task2-linux-wsl.txt)通过。精简版 QEMU 可启动并查询，停止超时。同镜像停止、重启、再次查询待验证。 |
| 5 · YOLO 驱动实车 | [双节点与底盘](benchmarks/starry/rock-4d-ros2-follow/README.md) · [速度决策](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/policy.py) | 有封装前实车录像和[同轮日志](competition/offline_lab/data/run-logs.zip)。运动中断流、断链与实际停轮时间待补证。 |

视觉节点向 `/follow/detections` 发布带采集时间的 String 消息。控制节点发布 `/follow/cmd_vel`（TwistStamped），并通过 USB CDC 向 ESP32-C3 下发双轮请求。检测超时由主控处理，命令中断由固件独立处理。

## 一轮实车记录

| 日志跨度 | 检测 | 完整配对 | 平均采集至回执 | P95 | 非零请求 |
|---|---|---|---|---|---|
| 305.16 s | 2,343 | 2,342 | 100.69 ms | 135.51 ms | 506 |

一条空目标记录未匹配到命令。回执表示设备已确认请求，轮端停稳仍需要同步录像或可靠的编码器反馈。[逐帧数据](competition/offline_lab/results/frames.csv)可按采集时间戳查询。

![从采集到设备回执的时延分布](competition/offline_lab/results/figures/02-latency.png)

## 在电脑上复核

在 Linux 仓库根目录运行，离线回放需要 Python 3.10 以上、Matplotlib 和中文字体。命令不会启动小车。

```bash
(cd benchmarks/starry/rock-4d-ros2-follow && python3 -B -m unittest -v)
python3 -m pip install -r competition/offline_lab/requirements.txt
python3 -B competition/offline_lab/reproduce.py
```

[离线实验方法](competition/offline_lab/README.md) · [单测记录](competition/unittest.txt) · [系统构建与板端部署](docs/快速运行手册.md) · [TGOSKits 中文说明](README_CN.md)

## 交付资料与来源

| 内容 | 入口 |
|---|---|
| 工程与历史 | [基线与增量贡献](docs/基础版本与增量贡献.md) · [开发时间线](competition/history.md) · [问题与解决记录](docs/问题与解决记录.md) |
| 设计与分析 | [可编辑报告](report/README.md) · [同类项目对比](docs/与类似项目对比分析.md) · [工程审查](competition/docs/工程审查记录.md) |
| 展示材料 | [实车录像说明与分镜](video/演示视频说明.md) · [课程汇报和讲稿](slides/README.md) |
| 依赖与复用 | [第三方依赖](docs/THIRD_PARTY.md) · [辅助工具使用说明](docs/AI使用说明.md) · [源码许可证](LICENSE) · [文件校验表](report/SHA256SUMS) |

本仓库以 [ABYTH-hmb 的整合提交](https://github.com/ABYTH-hmb/tgoskits/commit/f7c0e8569e2a38c99c93148744ed4924f207773f) 为源码依据。历史从课程基线快照开始，后续七条提交保留作者、内容和分支关系，提交号见[对照表](report/commits.txt)。完整双任务演示视频及最终镜像复验仍待补充。
