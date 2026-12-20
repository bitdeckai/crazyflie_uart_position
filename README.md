# crazyflie_uart_position

在 Windows 下编译 Crazyflie 固件，生成 STM32 应用 BIN 和 OTA ZIP。当前使用各机型的默认配置，尚未加入 UART 位置输出。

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
