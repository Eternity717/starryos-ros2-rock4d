# 开发过程与验证范围

本记录于 2026 年 12 月 21 日依据公开仓库和本地测试整理。

| 时间 | 工作与来源 | 验证边界 |
| --- | --- | --- |
| 12 月 14 日 | [任务 2](https://github.com/MF-B/tgoskits/issues/17) 记录 ROS 2 daemon 设置 TCP SO_LINGER 失败。ABYTH-hmb 在 [PR #41](https://github.com/MF-B/tgoskits/pull/41) 提交选项处理、TCP 关闭语义和测试。 | 精简提交 6b26e834b 的 QEMU 记录显示启动、查询成功，停止超时。完整分支 6b2712f82 的实板记录单列。 |
| 12 月 19 日 | ABYTH-hmb 在 [个人验收 #49](https://github.com/MF-B/tgoskits/issues/49) 登记视觉跟随实现。 | 305.16 秒、2343 帧检测消息、506 条非零指令回执来自封装前实车运行。134.69 ms 为非零与零速回执的间隔。轮端停稳时间未测得。 |
| 12 月 20 日 | [f7c0e85](https://github.com/ABYTH-hmb/tgoskits/commit/f7c0e8569e2a38c99c93148744ed4924f207773f) 合并 6b26e834b 与视觉分支 0926f5dd1。 | 代码合入同一版本，尚无同一镜像的全流程实车结论。 |
| 12 月 21 日 | 在 WSL Ubuntu 22.04 下运行应用目录的 Python 单元测试，见[输出](unittest.txt)。 | 10 项通过，覆盖策略、串口和 USB CDC。未运行 ROS 2 跨进程回放或实板测试。 |

## 上游与既有成果

工程继承 MF-B/tgoskits 的 rk3576/integration 基线 62ecd8516。网球 RKNN 模型来自课程卡，双 USB Host 测试内核为实车环境依赖。其他开发者的[同题实现 #33](https://github.com/MF-B/tgoskits/pull/33)、[系统回归 #24](https://github.com/MF-B/tgoskits/pull/24) 和 [daemon 关闭处理 #30](https://github.com/MF-B/tgoskits/pull/30) 分别保留原作者归属。
