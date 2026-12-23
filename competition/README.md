# 开发过程与实验记录

[项目首页](../README.md) · [设计说明书](../docs/设计方案（初赛）.pdf) · [运行手册](../docs/快速运行手册.md)

## 版本与工作来源

| 阶段 | 原始提交 | 本仓库提交 | 内容 |
|---|---|---|---|
| 课程基线 | `62ecd8516` | `0af1a18` | RK3576 集成工程 |
| TCP 选项与关闭语义 | `6b26e834b` | `33dc0e9` | SO_LINGER、复位错误与待读数据处理 |
| 视觉跟随 | `0926f5dd1` | `0de7844` | UVC、RKNN、ROS 2 节点与底盘固件补丁 |
| 初次合并 | `f7c0e8569` | `f0ace18` | 合并网络与应用开发线 |
| 服务关闭修复 | `6b2712f82` | `c9112ba` | 监听队列复位及写端关闭时的响应发送 |
| UDP 扩展 | 至 `16e3f10ed` | `7de5b54` 至 `e42038c` | 引入宿主用例、固定 smoltcp 依赖及独立调容实现 |

上游实现和整合工作按[原始提交映射](../report/commits.txt)、[补丁历史](../report/release-history.txt)与[时间线](history.md)追溯。导入基线时父提交发生变化，原始哈希与本仓库哈希分别列出。完整开发历史可在仓库根目录通过 `git log --graph --oneline HEAD` 查看。

## 按任务查证

| 评审问题 | 记录与操作入口 |
|---|---|
| 套接字关闭是否符合预期？ | [Linux 回环输出](task2-linux-wsl.txt) · [ARM64 探针构建](records/tcp/board/ros2-linger/README.md) |
| 后台服务重启后能否查询同一节点？ | [原卡实板报告及提交来源](records/README.md) · [QEMU 两轮记录](records/tcp/results/starry-qemu.log) · [实板内核构建日志](records/tcp/results/rock-4d-build.log) |
| 左右转向、目标消失和停发消息如何判定？ | [回放摘要](records/follow/evidence/replay/final-replay-20261219-135458.summary.json) · [台架原始记录](records/follow/evidence/board/wheel-bench.jsonl) · [单元测试输出](unittest.txt) |
| 一次检测如何对应到轮端指令？ | [实车原片](../video/tennis-follow-demo.mp4) · [原始日志包](offline_lab/data/run-logs.zip) · [时序表](records/follow/evidence/detection-command-motor-timeline.csv) |
| 平均时延和 P95 如何计算？ | [分析方法](offline_lab/README.md) · [逐帧数据](offline_lab/results/frames.csv) · [策略比较](offline_lab/results/comparison.csv) |
| UDP 缩容是否保留已入队报文？ | [宿主内存网卡与 Linux 回环对照](records/udp/README.md) |

## 文件使用

- [阶段资料](archive/README.md)保留早期课程汇报、工程审查和分镜。正式答辩材料见 [slides](../slides/README.md)。
- [跟随应用 LF 源码包](docs/rock4d-follow-source-lf.zip)仅含应用目录的 24 个文件，便于恢复 Linux 换行与脚本权限。完整内核构建请使用仓库根目录。
- 在 Linux 仓库根目录执行 `sha256sum -c report/SHA256SUMS` 可核对交付文件。清单按 Git 中的文件字节计算，自动转换换行会影响结果。
