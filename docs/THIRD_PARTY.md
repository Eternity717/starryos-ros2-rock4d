# 来源、依赖和复用范围

- 系统源码沿用[上游许可证](../LICENSE)，保留各子项目版权声明。详见[来源和增量](基础版本与增量贡献.md)。课程记录、录像、报告及外部模型的授权需分别核实。
- [跟车手册](../benchmarks/starry/rock-4d-ros2-follow/README.md)列出 Zig 0.14.1、libuvc、ARM64 Humble、OpenCV 和板卡双 USB 依赖。原卡 /opt/rk3576-npu-demo/ 提供 librknnrt.so 与 tennis-rk3576-heads-fp16.rknn，模型摘要见手册第 3.3 节。未打包课程卡镜像。调试用 ONNX 与实测 RKNN 的权重和输入不同。
- ESP32-C3 课程固件基线 af71268c 配合[看门狗补丁](../benchmarks/starry/rock-4d-ros2-follow/firmware/esp32-follow-watchdog.patch)使用。
- [实车日志](../competition/offline_lab/data/run-logs.zip)及[原片](../video/tennis-follow-demo.mp4)均保留原始内容，校验值见[文件清单](../report/SHA256SUMS)。
