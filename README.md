# crazyflie_uart_position

在 Windows 下编译 Crazyflie 固件，生成 STM32 应用 BIN 和 OTA ZIP。三种机型均通过 [app_uart](./crazyflie-firmware/examples/app_uart/readme.md) 从 UART2 单向输出遥测，不切换 Crazyradio 的 CRTP 链路。

仅支持 [UART2 v2 协议](./uart2_protocol.MD)，需同步更新固件和接收脚本。[集群发送脚本](./crazyflie-firmware/examples/app_uart/swarm_goto.py) 通过 Crazyradio App Channel 下发目标点，飞控仅转发到 UART2。[ESP32-S3 MicroPython 示例](./crazyflie-firmware/examples/app_uart/micropython/main.py) 解析遥测和目标，不控制电机。接线、双车命令及回执说明见协议第 7 节。

升级后将 TX2 接 3.3 V USB 转串口的 RX，连接 GND，不接电源线。拆桨台架验证，按实际端口运行：

```powershell
python -m serial.tools.list_ports
python .\crazyflie-firmware\examples\app_uart\uart_readout.py COM13
```

首次从旧版构建切换到本应用时，如出现 `undefined reference to appMain`，删除旧链接缓存 `crazyflie-firmware\build\.firmware.cmd` 后重新编译。

## 获取工程

在 PowerShell 中执行，建议使用不含空格的短路径：

```powershell
git clone --recurse-submodules https://github.com/bitdeckai/crazyflie_uart_position.git
cd crazyflie_uart_position
```

外层 `main` 记录两个子模块的确切提交，不自动跟随最新版本：

- [crazyflie-firmware](https://github.com/bitdeckai/crazyflie-firmware) 是固件 fork，定位开发分支为 `crazyflie-uart-position`。
- [github/crazyflie-release](https://github.com/bitcraze/crazyflie-release) 提供官方 OTA 清单模板。

新克隆时如果漏了子模块，在外层执行 `git submodule update --init --recursive`。旧工程若已手动解压过 `vendor` 依赖，请先备份，建议另建目录递归克隆，不要覆盖已有文件。

## 恢复本地环境

1. 安装 Git for Windows（含 Git LFS）、Python 3 和 [Arm GNU Toolchain](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads) 的 Windows `arm-none-eabi` 版本。已验证 GCC 13.2.Rel1。在 PowerShell 确认 `python --version`、`arm-none-eabi-gcc --version` 可用。
2. 从 [MSYS2 官方发行页](https://github.com/msys2/msys2-installer/releases) 下载 x86_64 基础包，解压至工程根目录，确保存在 `msys64\usr\bin\bash.exe`。在根目录运行：

   ```powershell
   .\msys64\usr\bin\bash.exe -lc "pacman -Syu"
   .\msys64\usr\bin\bash.exe -lc "pacman -S --needed make gcc python git flex bison"
   ```

   若更新提示关闭终端，请重新打开并重复更新，直到完成。不要从其他电脑复制 MSYS2 的密钥或用户配置。
3. `archive` 是旧的下载缓存和日志，无需恢复。`output` 由编译生成。可选的官方参考 ZIP 可从 [2026.10 发布页](https://github.com/bitcraze/crazyflie-release/releases/tag/2026.10) 下载到 `github\crazyflie-release_ota_file`，不参与本地打包。

## 编译和升级

```powershell
.\build.bat             # 菜单
.\build.bat cf2         # Crazyflie 2.0 / 2.1
.\build.bat cf21bl      # Crazyflie 2.1 Brushless
.\build.bat bolt        # Bolt
.\build.bat all         # cf2、cf21bl、bolt，最后保留 Bolt 配置
```

[build.bat](./build.bat) 调用 [package_ota.py](./package_ota.py)。例如 Bolt 输出 `output\bolt.bin` 和 `output\bolt.zip`。在 CFclient 的 **Firmware source → From file** 选择对应机型的 ZIP。包内只有 STM32 应用和清单，不包含无线固件、引导程序或扩展板固件。

### 无线 OTA（Crazyradio）

[ota.bat](./ota.bat) 调用 [ota.py](./ota.py)，使用已有的 `output` 同名 ZIP 和 BIN，不会重新编译。实际刷写需要 CFclient 提供的 `cfloader` 在 PATH 中（可用 `python -m pip install cfclient` 安装）。

```powershell
.\ota.bat cf2 --dry-run   # 离线检查，不连接飞行器
.\ota.bat cf2             # 也可用 python .\ota.py cf2
```

刷写前退出 CFclient 释放 Crazyradio，拆桨、断开电机动力电源，保持飞控供电。只让目标飞行器进入冷启动 Bootloader 模式。脚本不能自动确认实际机型，请核对后输入 `cf2`、`cf21bl` 或 `bolt` 确认。刷写期间不要断电，结束后检查是否正常重启。若连接超时，重新进入 Bootloader 模式再试。

### Lighthouse V7 扩展板 OTA（Warm boot）

仅使用 `output\cf2-lighthouse-only.zip`，校验唯一目标 `bcLighthouse4`、位流大小 104092 字节及 CRC32 `563A0D3E`。此包独立于 STM32 编译产物，不可用完整固件包替代。

```powershell
.\ota.bat lighthouse --dry-run
.\ota.bat lighthouse                                  # 默认 radio://0/80/2M/E7E7E7E7E7
.\ota.bat lighthouse --uri radio://0/80/2M/E7E7E7E701  # 非默认地址示例
```

安装好扩展板，拆桨、断开电机动力电源，飞控**正常开机**，不要手动进入冷启动 Bootloader。退出 CFclient，确认显示的 URI 与目标一致后输入 `lighthouse`。升级期间保持供电。工具可能跳过未检测到的扩展板，完成后重新连接 CFclient，确认 Console 显示 `LHFL: Bitstream CRC32: 563A0D3E [PASS]`。

### 有线 SWD

有线烧录使用 [flash.bat](./flash.bat) 和 [flash.py](./flash.py)。将 STM32CubeProgrammer 的 `STM32_Programmer_CLI.exe` 或 SEGGER 的 `JLink.exe` 加入 PATH。先离线检查：

```powershell
.\flash.bat stlink bolt --dry-run
.\flash.bat jlink cf21bl --dry-run
```

仅用于带标准 16 KiB Bootloader 的 STM32F405 板。确认机型、拆下桨叶、断开电机动力电源，只连接目标板后才可去掉 `--dry-run`，并输入机型确认。脚本从 `0x08004000` 写入应用，比较烧录前后的引导区，不执行全片擦除。首次使用前请备份，尚未完成实机验证。

## 开发与更新

新克隆的子模块通常处于分离 HEAD 状态。开始修改固件前，在外层执行：

```powershell
git -C crazyflie-firmware fetch origin
git -C crazyflie-firmware switch crazyflie-uart-position
git -C crazyflie-firmware remote -v
# 仅当没有 upstream 时添加：
git -C crazyflie-firmware remote add upstream https://github.com/bitcraze/crazyflie-firmware.git
```

需要同步官方代码时，先提交手头改动，再在开发分支执行：

```powershell
git -C crazyflie-firmware fetch upstream
git -C crazyflie-firmware merge upstream/master
git -C crazyflie-firmware submodule update --init --recursive
.\build.bat all
```

如有冲突，先解决并提交；验证通过后先推送内层固件提交，再更新外层指针：

```powershell
git -C crazyflie-firmware push -u origin crazyflie-uart-position
git add crazyflie-firmware
git commit -m "Update Crazyflie firmware revision"
git push origin main
```

其他电脑在工作区干净时执行 `git pull --ff-only` 和 `git submodule update --init --recursive` 即可恢复外层锁定版本。继续开发前重新切换到固件开发分支。
