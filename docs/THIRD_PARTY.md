# 来源、依赖和复用范围

- 系统源码沿用[上游许可证](../LICENSE)，保留各子项目版权声明。详见[来源和增量](基础版本与增量贡献.md)。课程记录、录像、报告及外部模型的授权需分别核实。
- [跟车手册](../benchmarks/starry/rock-4d-ros2-follow/README.md)列出 Zig 0.14.1、libuvc、ARM64 Humble、OpenCV 和板卡双 USB 依赖。原卡 /opt/rk3576-npu-demo/ 提供 librknnrt.so 与 tennis-rk3576-heads-fp16.rknn，模型摘要见手册第 3.3 节。未打包课程卡镜像。调试用 ONNX 与实测 RKNN 的权重和输入不同。
- [ESP32-C3 固件基线](https://github.com/chenlongos/esp32_base_control/tree/af71268c708b4554951579f20078ed1a637397d3)配合[看门狗补丁](../benchmarks/starry/rock-4d-ros2-follow/firmware/esp32-follow-watchdog.patch)使用。
- [原始日志和录像](https://github.com/ABYTH-hmb/tgoskits/tree/77d51388a4322748f6f2c1d741d44bbf6060e372/acceptance/rk3576-task5)保留原文件。仓库中的校验表用于核验内容一致性。
- 目录与文档组织参考 [Posad 参赛项目](https://github.com/rcore-os/tgoskits-aios-CSCC2026/tree/project3136859-388489)，其硬件、机械臂和实验结论不计入本项目。
