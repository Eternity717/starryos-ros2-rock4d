# 基于 StarryOS 的 ROS 2 系统适配与智能视觉跟随系统

2026 年全国大学生计算机系统能力大赛 · 操作系统设计赛 · 华东区域赛 · 操作系统应用开发赛道

**作品演示视频**　[百度网盘（占位，分享链接待更新）](https://pan.baidu.com/)　提取码待更新　·　[仓库备用版 · 4 分 31 秒](video/demo.mp4)

**[答辩 PPT](slides/汇报演示.pptx)　[设计方案 · 44 页](docs/设计方案（初赛）.pdf)　[实车演示 · 35 秒](video/tennis-follow-demo.mp4)　[快速运行](docs/快速运行手册.md)　[实验数据](competition/offline_lab/results/实验记录.md)　[阶段汇报](slides/README.md)**

当网球移动到画面左侧，双轮小车如何决定转多少、何时停？这套系统在 ROCK 4D（RK3576）上运行 StarryOS 和 ROS 2 Humble，由板载 NPU 识别网球，控制节点根据球心与框宽调整前进速度和转向。开发者可以通过 ROS 2 命令行查询节点，后台服务与车辆控制分别运行。

![系统运行路径](docs/figures/rock4d/01-system.png)

## 系统设计

| 模块 | 设计与实现 | 源码入口 |
|---|---|---|
| UDP 接收队列 | 按套接字设置接收上限，缩容时保留排队报文及顺序。 | [源码](net/ax-net/src/udp.rs) · [宿主实验](competition/records/udp/README.md) |
| 操作系统兼容性 | 实现 ROS 2 后台服务使用的 TCP SO_LINGER 选项，处理读写、连接关闭与复位错误。 | [系统调用](os/StarryOS/kernel/src/syscall/net/opt.rs) · [TCP](net/ax-net/src/tcp.rs) · [探针](test-suit/starryos/qemu/system/bugfix-tcp-so-linger/src/main.c) |
| 边缘视觉感知 | 按需读取 UVC 图像，通过 RKNN 执行单类网球模型，恢复检测框坐标并保留采集时间。 | [相机采集](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/vision.py) · [模型解码](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/tennis_rknn.py) |
| 机器人运动控制 | 根据目标偏移和接近程度计算速度，按同一比例限制双轮请求，经 USB CDC 发至 ESP32-C3。 | [控制策略](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/policy.py) · [双轮分配](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/esp32.py) |
| 系统可靠性 | 主控按采集时间判断检测是否过期，底盘独立监视速度命令，超时撤销驱动。 | [控制节点](benchmarks/starry/rock-4d-ros2-follow/rock4d_follow/nodes.py) · [固件补丁](benchmarks/starry/rock-4d-ros2-follow/firmware/esp32-follow-watchdog.patch) |

视觉节点通过 `/follow/detections` 发布检测结果，控制节点通过 `/follow/cmd_vel` 发布带时间戳的速度消息。部署参数、话题类型和启动命令见[应用手册](benchmarks/starry/rock-4d-ros2-follow/README.md)。

## 功能与性能验证

**网络接口**　[Linux 回环实验](competition/task2-linux-wsl.txt)对照普通关闭、零等待复位和带背压的正等待行为。6b2712f82 的 [QEMU 记录](competition/records/tcp/results/starry-qemu.log)与 ROCK 4D 原卡实验均覆盖两轮启动、查询和停止。各版本的测试范围及退出行为见[验证记录](competition/history.md)。

**实车跟随**　下表统计应用封装前的[同轮日志](competition/offline_lab/data/run-logs.zip)。从相机接收完成计时，到主控收到设备应答为止。

| 日志跨度 | 检测 | 完整配对 | 平均采集至回执 | P95 | 非零请求 |
|---|---|---|---|---|---|
| 305.16 s | 2,343 | 2,342 | 100.69 ms | 135.51 ms | 506 |

一条空目标记录未匹配到命令。回执时延衡量指令确认时间，未计入机械制动过程。[逐帧数据](competition/offline_lab/results/frames.csv)可按采集时间戳查询。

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

本项目基于课程工程，整合 ABYTH-hmb 的网络与视觉跟随实现。源码冻结于 e42038c，见[补丁与原始记录](competition/records/README.md)。各阶段改动和作者见[提交记录](report/commits.txt)。
