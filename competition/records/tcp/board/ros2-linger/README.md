# ROCK 4D 原卡环境下的 TCP 与 ROS 2 检查

[运行入口](run)先调用 `./bin/tcp-probe`，再将 ROS 2 服务检查交给 [verify.py](verify.py)。仓库提供 [probe.c](probe.c)，可在 Linux 主机上为 ARM64 生成可执行文件。以下步骤适用于该目录的板端探针。主机 POSIX 对照另见[快速运行手册](../../../../../docs/快速运行手册.md)。

## 1. 生成 ARM64 探针

从仓库根目录执行。Debian 或 Ubuntu 主机需要 AArch64 Linux 交叉 GCC、binutils 和目标平台的 libc 开发头文件。若直接使用 ARM64 Linux，可将 `CC` 改为 `gcc`。

```bash
cd competition/records/tcp/board/ros2-linger
mkdir -p bin
CC=aarch64-linux-gnu-gcc
"$CC" -Os -ffreestanding -fno-builtin -fno-stack-protector \
    -fno-pie -no-pie -nostdlib -static -Wl,-e,_start \
    probe.c -o bin/tcp-probe
file bin/tcp-probe
sha256sum bin/tcp-probe
```

探针在 AArch64 下直接使用系统调用，并将入口定义为 `_start`。检查 `file` 输出中的 AArch64 架构和静态链接标识。复制整个 ros2-linger 目录到目标板时保留 bin 子目录、脚本执行权限与 LF 换行。若缺少目标头文件，请先核对交叉编译器的 sysroot。

## 2. 原卡 Humble

在板端进入复制后的目录。确认 Python 3 能导入 rclpy，ros2 命令来自 Humble。使用独立、空闲的 ROS_DOMAIN_ID，脚本会在该域启动并停止后台服务。

```bash
# 在需要时先加载板端已安装的 Humble 环境
test ! -r /opt/ros/humble/setup.sh || . /opt/ros/humble/setup.sh
python3 -c "import rclpy, ros2cli"
command -v ros2
test -x bin/tcp-probe && ROS_DOMAIN_ID=96 ./run --card
```

TCP 检查先读回选项，再比较普通关闭与零等待复位。服务检查在同一个探针节点存活时执行两轮启动、查询、停止，并检查服务端口释放。成功标记分别为 `PASS TCP SO_LINGER` 和 `PASS TCP + ROS 2 daemon (2 rounds)`。

## 3. 运行环境与历史记录

`--bundle` 使用 [env.sh](env.sh) 指定的外部 Ubuntu Jammy ARM64 运行包，需另备 bin/python3、bin/ros2、usr 和 ros 目录。普通源码检出推荐显式选择 `--card`。

[历史 QEMU 输出](../../results/starry-qemu.log) · [原卡报告入口](../../../README.md) · [内核构建日志](../../results/rock-4d-build.log)
