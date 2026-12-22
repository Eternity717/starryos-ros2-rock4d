# 分阶段记录与源码对应关系

原始材料来自 [ABYTH-hmb/OpenCamp](https://github.com/ABYTH-hmb/OpenCamp/tree/dcc777f7486a3d6980f69dc0c931b0c2ae7b88b1)。这里保留采集时的环境和版本。UDP 说明中的相对链接已按目录调整。

| 内容 | 代码来源与整合版本 | 可查记录 |
|---|---|---|
| TCP 关闭与重启 | 6b26e834b 之后的 6b2712f82 补丁对应 c9112ba | [补丁](tcp/patches/02-ros2-shutdown.patch) · [两轮命令输出](tcp/results/starry-qemu.log) · [原卡实验报告](https://github.com/ABYTH-hmb/OpenCamp/blob/dcc777f7486a3d6980f69dc0c931b0c2ae7b88b1/coursework/rock4d/01-tcp-so-linger/docs/实验报告.docx) · [板端脚本](tcp/board/ros2-linger/run) |
| UDP 调容 | 16e3f10ed 系列对应 7de5b54、b812015、e42038c | [宿主实验](udp/README.md) · [原始报告](https://github.com/ABYTH-hmb/OpenCamp/blob/dcc777f7486a3d6980f69dc0c931b0c2ae7b88b1/docs/task1/任务一——UDP接收缓冲区按套接字生效实验报告.docx) |
| 视觉跟随 | 0926f5dd1 应用，双 USB Host 测试内核的封装前实车记录 | [摘要](follow/evidence/summary.json) · [时序](follow/evidence/detection-command-motor-timeline.csv) · [回放](follow/evidence/replay/final-replay-20261219-135458.summary.json) · [架空台架](follow/evidence/board/wheel-bench.jsonl) |

回放中，左右目标对应角速度 +0.24 和 −0.24 rad/s，目标消失与断流零速间隔分别为 99.41 和 400.06 ms。台架中，最后有效速度命令至读到看门狗动作相隔 415.1 ms。实车示例中，末次非零回执与丢球零速回执相隔 134.69 ms。三个时间起点和观测对象不同。
