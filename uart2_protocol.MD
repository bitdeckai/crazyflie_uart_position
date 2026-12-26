# Crazyflie UART2 遥测与目标点转发协议 v2

适用于本工程的 CF2、CF21BL 和 Bolt。**只支持 v2**，原 99 字节 v1 解码器不能使用，固件与接收端需一起更新。UART2 持续输出遥测，收到 PC 目标时插入一帧 GOTO，无需串口握手。

### RosMo 集群扩展

- 类型 3：每 500 ms 一次，载荷 7 字节。前 5 字节按地址显示顺序排列，随后是信道、速率（0/1/2 = 250K/1M/2M）。例如 `E7 E7 E7 E7 01 50 02` 表示 `80/2M/E7E7E7E701`。地址读取自飞控配置，不改写 EEPROM。
- 类型 4：30 字节 `RD` 单向下发包（与旧 `RS` 字段布局相同），每周期最多转发两包。ESP32 通过 Wi-Fi 直接向订阅会话回报状态。当前固件不转发旧 `RS`、不接收 `RT`，不支持无 Wi-Fi 的纯 Radio。原 GOTO 及其转发回执不变。

```text
PC → Crazyradio → CRTP App Channel → Crazyflie → UART2 TX2 → ESP32-S3 RX
PC ← Crazyradio ← 转发回执 ───────────┘
```

目标点不进入飞控的 High-Level Commander。示例不解锁、起飞或控制电机，ESP32-S3 仅解析、打印并调用处理函数。

- 发送端：[uart.c](./crazyflie-firmware/examples/app_uart/src/uart.c)
- 接收端：[uart_readout.py](./crazyflie-firmware/examples/app_uart/uart_readout.py)
- 集群发送：[swarm_goto.py](../bolt_py/swarm_goto.py)
- ESP32-S3：[main.py](./crazyflie-firmware/examples/app_uart/micropython/main.py) 和 [uart2_protocol.py](./crazyflie-firmware/examples/app_uart/micropython/uart2_protocol.py)

使用方法:
```powershell
python .\crazyflie-firmware\examples\app_uart\uart_readout.py COM25
```

## 1. 接线与串口参数

| 项目 | 约定 |
| --- | --- |
| 接线 | 飞控 TX2 → ESP32 GPIO18 RX，GND → GND。使用 3.3 V 逻辑电平，不接适配器供电线，RX2 不接线 |
| 串口 | 115200 bit/s，8 位数据，无校验，1 位停止位（8N1），无流控 |
| 启动 | 应用启动后等待约 2 秒，再初始化串口；若 UART2 或引脚已被占用、所需日志变量缺失，应用停止输出 |
| 发送周期 | 遥测目标 20 ms（50 Hz），每秒 5100 字节，另有身份帧约 46 字节/秒以及按需转发的指令帧 |
| 单向发送 | app_uart 初始化后关闭 UART2 接收器和接收中断。当前 Bolt 配置通过官方 UART2 DMA 接口发送；启用 DSHOT 时官方驱动会回退到普通中断发送。 |
| 编码 | 多字节数值均为小端；`float32` 为 IEEE 754 单精度；字段紧密排列，无填充、无转义 |

## 2. 帧结构

通用结构为 **12 字节帧头 + N 字节载荷 + 4 字节 CRC32**，无帧尾。帧头 Python 格式 `<2sBBHHI`，下表从帧首起算。

| 偏移 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- |
| 0 | 2 字节 | sync | 依次为 `AA 55` |
| 2 | uint8 | version | `02` |
| 3 | uint8 | type | `01` 实时遥测，`02` GOTO 目标点 |
| 4 | uint16 | length | 仅载荷长度 N，v2 上限 256 字节，当前固件发送缓冲区上限 86 字节 |
| 6 | uint16 | sequence | 所有帧共用序号，从 1 开始，65535 后回到 0 |
| 8 | uint32 | timestampMs | 飞控启动以来的毫秒数，约 49.71 天回绕。遥测为采样时间，目标为转发时间，不是 PC 时间 |
| 12 | N 字节 | payload | 按类型解释 |
| 12 + N | uint32 | crc | 帧头与载荷的 CRC32，低字节先发 |

**后续扩展规则**：保持通用帧头不变。新功能分配新类型。接收端校验后跳过未知类型，不能把未知消息当成 GOTO。已有类型的长度、字段顺序、单位和含义固定；需要改动时应使用新类型，改变通用帧结构才升级主版本。新增超过 86 字节的载荷需同时扩大固件缓冲区并复核带宽。

### 2.1 遥测 `0x01`

载荷 86 字节，整帧 **102 字节**。载荷格式 `<20fHBBbB`。以下偏移从**载荷首字节**起算，换算为整帧偏移时加 12。

| 字节偏移 | 类型 | 字段（固件来源） | 含义与单位 |
| --- | --- | --- | --- |
| 0、4、8 | 3 × float32 | stateEstimate.x、y、z | 世界坐标系位置估计，m |
| 12、16、20 | 3 × float32 | stateEstimate.roll、pitch、yaw | 横滚、俯仰、偏航，°；俯仰沿用 Crazyflie 的传统反号约定 |
| 24、28、32 | 3 × float32 | stateEstimate.vx、vy、vz | 世界坐标系速度，m/s |
| 36、40、44 | 3 × float32 | stateEstimate.ax、ay、az | 世界坐标系加速度，g；Z 不含重力 |
| 48、52、56 | 3 × float32 | gyro.x、y、z | 机体三轴滤波角速度，°/s，不是欧拉角的直接差分 |
| 60、64、68、72 | 4 × float32 | stateEstimate.qx、qy、qz、qw | 姿态四元数，顺序为 **x、y、z、w**，无单位 |
| 76 | float32 | pm.vbat | 电池电压，V |
| 80 | uint16 | supervisor.info | 飞行状态位掩码，见第 3 节 |
| 82 | uint8 | pm.batteryLevel | 按电压估算的剩余电量，%，不是精确容量测量 |
| 83 | uint8 | radio.rssi | 无线 RSSI 原始值，不是链路质量百分比 |
| 84 | int8 | pm.state | 电源状态枚举，见第 3 节 |
| 85 | uint8 | radioActive | 近期收到无线数据为 1，否则为 0 |

**数据有效性：** 时间戳记录本帧开始读取变量的时间。各变量按顺序读取，可能来自不同的传感器更新周期。协议没有定位有效标志，CRC 正确也不代表位置可信。没有有效定位源时，位置和速度可能漂移；Z 是估计坐标，不等于离地距离。

### 2.2 GOTO `0x02`

载荷 25 字节，整帧 **41 字节**。格式 `<IfffffB`，偏移从载荷首字节起算。

| 偏移 | 类型 | 字段 | 说明 |
| --- | --- | --- | --- |
| 0 | uint32 | command_id | PC 随机生成的命令标识，用于回执关联，不是串口序号 |
| 4、8、12 | 3 × float32 | x_m、y_m、z_m | 目标位置或位移，m；平面小车可传 Z=0 |
| 16 | float32 | yaw_rad | 目标偏航或偏航增量，**弧度**，不同于遥测的度 |
| 20 | float32 | duration_s | 期望时长，秒，必须大于 0，不是自动执行的定时器 |
| 24 | uint8 | relative | 0：绝对目标；1：相对于当前位置及偏航的增量，XYZ 沿世界坐标轴 |

所有浮点参数必须有限。固件只转发，不会把相对目标换算成绝对坐标。每台车由独立 Crazyradio URI 寻址，不在载荷里重复编码车号。

无线段使用 CRTP App Channel，单包最多 30 字节。PC 发送 `AA 55 02 02` 加上述 25 字节载荷，共 29 字节。固件添加串口长度、序号、时间戳及 CRC 后转发。UART 发送函数返回后，固件尝试通过无线返回 `AA 55 02 82` 加原载荷。`82` 只用于无线回执，**不证明 ESP32 已接收或小车已到达**。4 秒超时表示结果未知，不自动重试，尤其不要盲目重复相对目标。集群是并发发送，不保证同步到达或全部成功。

## 3. 状态字段

### 电源与无线

`pm.state`：`0` 电池供电，`1` 充电中，`2` 已充满，`3` 低电量，`4` 关机。其他值按未知状态处理。

`radioActive` 判断距最近一次无线单播或广播收包的时间是否小于 `CONFIG_RADIO_ACTIVITY_TIMEOUT_MS`（当前 CF2 构建为 1000 ms）。为 0 时 RSSI 可能保留上次读数，应显示为不可用。该标志不代表 UART2 是否连通。

### 飞行状态 `supervisor.info`

多个标志可以同时置位。最低位为 bit 0，使用 `(flags & mask) != 0` 判断。

| 位 | 掩码 | 置位含义 |
| --- | --- | --- |
| 0 | `0x0001` | 当前允许解锁 |
| 1 | `0x0002` | 已解锁（Armed） |
| 2 | `0x0004` | 启用自动解锁 |
| 3 | `0x0008` | 飞控判定可以飞行 |
| 4 | `0x0010` | 正在飞行 |
| 5 | `0x0020` | 已翻倒 |
| 6 | `0x0040` | 进入锁定状态，需重启 |
| 7 | `0x0080` | 检测到碰撞或坠机 |
| 8 | `0x0100` | 高层控制正在执行飞行任务，含降落 |
| 9 | `0x0200` | 高层轨迹已结束 |
| 10 | `0x0400` | 高层控制已禁用，不产生设定值 |
| 11 | `0x0800` | 扩展板报告硬件故障 |
| 12–15 | `0xF000` | 保留，接收端忽略 |

例如，截图中的十进制 `526 = 0x020E`，置位的是 1、2、3、9：已解锁、启用自动解锁、可飞、轨迹已结束。**第 4 位未置位，因此不是正在飞行。**

## 4. 同步、校验与丢帧检测

1. 搜索 `AA 55`，未找到时保留末尾可能属于下一帧的 `AA`。累积满 12 字节再读帧头。
2. 检查版本和长度，收齐 `16 + N` 字节。载荷中可能包含同步字，不按分隔符截断。
3. 校验成功则消费整帧；失败只丢弃候选帧的第一个字节，保留其余数据重新搜索。
4. 同一次启动内，对**全部帧**计算 `(当前序号 - 上次序号) & 0xFFFF`，正常为 1。只观察遥测 CSV 时，插入 GOTO 也会导致跳号，不一定是丢包。

CRC 使用 [固件 CRC32 实现](./crazyflie-firmware/src/utils/src/crc32.c)，即 CRC-32/ISO-HDLC。反射多项式 `0xEDB88320`，初值和最终异或值均为 `0xFFFFFFFF`，输入输出反射。标准测试串 `123456789` 的校验值为 `0xCBF43926`。不含 CRC 自身。CRC 可能未对齐，MCU 端建议用 `memcpy` 或逐字节读取。

## 5. 完整测试帧与解析示例

以下为 GOTO 合成帧，序号 42，时间 23964 ms，命令 ID 123，相对位移 (0.4, 0, 0) m，偏航增量 1.57 rad，期望时长 2 秒。

```python
import struct
import zlib

raw = bytes.fromhex("""
AA 55 02 02 19 00 2A 00 9C 5D 00 00 7B 00 00 00
CD CC CC 3E 00 00 00 00 00 00 00 00 C3 F5 C8 3F
00 00 00 40 01 1B 4B 33 7C
""")
sync, version, kind, size, seq, ms = struct.unpack("<2sBBHHI", raw[:12])
assert (sync, version, kind, size) == (b"\xaa\x55", 2, 2, 25)
assert len(raw) == size + 16
assert zlib.crc32(raw[:-4]) == int.from_bytes(raw[-4:], "little") == 0x7C334B1B
print(seq, ms, struct.unpack("<IfffffB", raw[12:-4]))
```

## 6. 实机读取

在工程根目录运行，按实际端口替换 `COM13`：

```powershell
python -m pip install pyserial
python -m serial.tools.list_ports
python .\crazyflie-firmware\examples\app_uart\uart_readout.py COM13
python .\crazyflie-firmware\examples\app_uart\uart_readout.py COM13 --csv > flight.csv
```

最后两条命令二选一。面板每秒最多刷新 5 次并保留最近的 GOTO。CSV 只保存遥测 27 列，GOTO 另写入标准错误。按 `Ctrl+C` 停止。

## 7. ESP32-S3 与集群联调

1. 更新对应机型的固件，拆桨、断开驱动电源后测试。复制 `micropython` 目录内的 `main.py` 和 `uart2_protocol.py` 到 ESP32-S3 文件系统根目录，先备份已有启动脚本。使用支持 `binascii.crc32` 的 MicroPython。
2. 示例使用 UART1，RX=GPIO18，TX=GPIO17（不接线），请根据实际板卡调整。飞控 TX2 接 ESP32-S3 RX，双方共地。重启后串口控制台每秒显示一次位置与电压；每条有效目标调用 `on_goto(target, state)`。`state` 是最近遥测，可能为空或过期。
3. PC 安装 `cflib`，退出占用 Crazyradio 的 CFclient。以下为两车示例，替换实际 URI；单车只保留一组 `--target`。先离线检查，确认后去掉 `--dry-run` 发送。

```powershell
python -m pip install cflib
python ..\bolt_py\swarm_goto.py `
  --target radio://0/80/2M/E7E7E7E701 0.4 0 0 0 `
  --target radio://0/80/2M/E7E7E7E702 0 -0.4 0 1.57 `
  --duration 2 --relative --dry-run
```

对照 PC 回执与 ESP32-S3 打印的 `command_id` 核实是否收到。不要在原飞行脚本中直接调用 `high_level_commander.go_to()`，它不会经过本转发通道。未来接入小车运动控制前，需另行处理去重、目标时效、定位有效性、限速与失联停车。
