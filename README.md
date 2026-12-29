# NPUcore

NPUcore 是面向 LoongArch64 的 Rust 教学内核。两个分支都可以在 QEMU 模拟的龙芯 2K1000 上运行。要跑自动测试，选 `main`。要进 Bash 手动试验系统调用，选 `impact`。

| 分支 | 代码来源 | 默认启动行为 | FAT32 镜像 |
| --- | --- | --- | --- |
| `main` | NPUcoreLA | 运行时间测试、BusyBox、Lua、文件复制和 lmbench | 从 `rootfs-ubifs-ze.img.gz` 解压 |
| `impact` | NPUcore-IMPACT | 进入交互式 Bash | 编译 `initproc`，打包 Bash 和 `user/testcases/pre/` |

## 来源与许可

项目延续西北工业大学 NPUcore 系列的 LoongArch 移植工作。两个分支分别从 [NPUcoreLA](https://github.com/Baozixu99/NPUcoreLA.git) 和 [NPUcore-IMPACT](https://github.com/Fediory/NPUcore-IMPACT.git) 的源码快照建立，保留了本地启动修复。

主线技术资料位于 `docs/`，IMPACT 的比赛报告和演示资料位于其分支的 `Doc/`。

## 在 Linux 上启动

已验证的主机环境为 x86_64 Linux，编译器为 Rust 1.93.0-nightly（83e49b75e）。仓库保留了支持 `-M ls2k` 的 QEMU、U-Boot、mkimage 和 Rust 依赖源码。两个分支均使用单核、1 GiB 内存和串口控制台。

在 Debian 或 Ubuntu 上，先安装 rustup 和以下依赖。已有合适的 nightly 工具链时，可以直接补齐组件。

```sh
sudo apt install build-essential binutils gzip python3-pexpect dosfstools
rustup toolchain install nightly --profile minimal
rustup override set nightly
rustup component add rust-src llvm-tools-preview
rustup target add loongarch64-unknown-linux-gnu
```

在仓库根目录运行以下命令。建议用 Makefile 构建，以便内核和核心库共用禁用 LSX、LASX 的编译参数。

```sh
git switch main
make run
```

U-Boot 通过 QEMU 内置的 TFTP 服务读取内核。看到以下两行后，内核已完成文件系统初始化并将初始进程加入调度队列。

```text
[NPUcore] LoongArch64 / LS2K1000
[NPUcore] Starting initproc
```

主线镜像中的 `initproc` 会先等待约 9 秒，再运行测试。串口出现 `time-test` 或 `testcase busybox` 表示已经在执行用户程序。主线直接使用预构建镜像，编辑 `user/src/` 后需要另外重新制作镜像才能改变其中的程序。

### 进入交互式 Bash

结束当前模拟器后切换分支。若刚从单分支远端克隆，请先确认已取回 `impact` 分支。

```sh
git switch impact
make run
```

在 Bash 中输入以下命令。看到 `getpid success.` 表示进程创建、程序加载和获取进程号的路径已跑通。输入 `exit` 退出。

```sh
echo SHELL_OK
./getpid
exit
```

## 构建与排查

| 操作 | `main` | `impact` |
| --- | --- | --- |
| 只构建 | `make all` | `make build` |
| 构建并启动 | `make run` | `make run` 或 `make all` |
| 清理构建产物 | `make clean` | `make clean` |
| 启用警告日志 | `make run LOG=warn` | `make run LOG=warn` |

- 默认只显示内核启动状态、必要的异常信息和用户程序输出。可选日志级别有 `error`、`warn`、`info`、`debug` 和 `trace`。主线仅在 `LOG=trace` 时打印页表。
- 两个分支分别使用 `easy-fs-fuse/rootfs-ubifs-ze.img` 和 `easy-fs-fuse/impact-fat32.img`。切换分支后重新运行 `make run` 即可。若手工修改过镜像，请在 `make clean` 前备份。
- 如果报找不到 `llvm-objcopy`，检查当前工具链的 `llvm-tools-preview` 组件。若提示缺少 `pexpect`，请确认运行 Makefile 的 `python3` 能够导入它。
- 在 QEMU 中验证主线时，BusyBox 54 项和 Lua 9 项全部通过，文件复制测试的第 5 个用例也已通过。实板启动尚未验证。

### 同步到 GitHub 前清理

先退出 QEMU，备份需要保留的镜像改动，再在仓库根目录执行以下命令。

```sh
make clean
git status --short
git diff --cached --stat
```

两个分支都会清除内核和用户程序的构建目录、内核二进制、两个分支生成的运行镜像、QEMU 日志和构建脚本缓存。清理会保留原始压缩镜像、工具链文件、源码和编辑器配置，不会更改 Git 暂存区。提交前请检查上面两条 Git 命令的输出。

## 源码导读

从 [内核入口](os/src/main.rs) 的 `rust_main` 开始，按启动顺序可以查看以下模块。

| 位置 | 主要内容 |
| --- | --- |
| [os/src/arch/la64](os/src/arch/la64) | 启动汇编、CSR、异常入口、TLB 重填和上下文切换 |
| [os/src/mm](os/src/mm) | 物理页分配、地址空间、ELF 装载 |
| [os/src/fs](os/src/fs) | 虚拟文件系统、FAT32、设备和管道 |
| [os/src/task](os/src/task) | 进程、调度与信号 |
| [os/src/syscall](os/src/syscall) | 系统调用分派与实现 |
| [user/src/bin/initproc.rs](user/src/bin/initproc.rs) | 初始进程与用户程序启动流程 |

内核许可证见 [LICENSE](LICENSE)，第三方源码、工具及测试程序按各自许可证使用。
