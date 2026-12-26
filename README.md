# Android17 LineageOS PC ISO 解析

**LineageOS for PC · Android 17 · GApps · 可启动镜像技术解析**

对可启动镜像 `Android17 lineage-pc-gapps-20261205-0826.iso` 的完整结构分析与使用指南：涵盖 ISO 卷标信息、GRUB 启动项、system 分区镜像拆分原理、Secure Boot 注册流程，以及 U 盘/虚拟机启动步骤；并附 **U 盘镜像安装工具（balenaEtcher）** 说明。

---

## 项目背景

LineageOS for PC 是 LineageOS 在 x86_64 个人电脑上的移植发行版，让普通 PC / 笔记本通过 U 盘或虚拟机运行 Android 系统。本镜像特征：

| 项目 | 内容 |
|------|------|
| 系统 | Android 17（LineageOS PC 移植） |
| 附加组件 | GApps（Google 服务） |
| 构建日期 | 2026-12-05（文件名 `20261205-0826`） |
| 卷标 | `LINEAGE_PC` |
| 镜像体积 | 5,259,941,888 字节 ≈ 4.90 GiB |
| 制作工具 | xorriso 1.5.8 / libisoburn 1.5.8 |
| 启动方式 | 传统 BIOS（El Torito）+ UEFI（shim/GRUB） |

本仓库不包含 ISO 本体（体积过大且涉及第三方镜像分发），只提供**可复现的解析方法、结构文档与使用说明**。

## 主要功能

1. **ISO 元数据解析** — 读取 ISO 9660 主卷描述符、卷标、制作时间、工具链
2. **目录结构还原** — 完整列出 `boot/`、`EFI/`、`lineage/` 树形结构与关键文件大小
3. **启动配置解读** — 解析 `grub.cfg` / `loopback.cfg` 全部菜单项与内核命令行
4. **system.img 深度分析** — 识别因 ISO 4GiB 限制的双段拆分，验证为完整 ext4 文件系统
5. **Secure Boot 指南** — MokManager 密钥注册步骤（英文/葡萄牙文说明已收录）
6. **可复用脚本** — `scripts/inspect_iso.py` 无需第三方库，标准 Python 即可复现解析
7. **U 盘写入工具** — 附 balenaEtcher 使用说明与许可证（完整 exe 因体积原因不入库，见 `tools/etcher/`）

## 目录结构

```
lineage-pc-android17-iso-analysis/
├── README.md                 # 本文件：项目总览与使用说明
├── LICENSE                   # MIT 许可证
├── .gitignore                # 忽略临时文件、本地配置、ISO 大文件
├── docs/
│   ├── iso-structure.md      # ISO 卷信息与完整目录树
│   ├── boot-menu.md          # GRUB 启动项、内核参数详解
│   ├── system-image.md       # system.img 拆分机制与 ext4 超级块
│   ├── secure-boot.md        # Secure Boot / MOK 注册流程
│   └── usb-boot-notes.md     # U 盘启动盘注意事项（格式化/分区/红线/快捷键）
├── scripts/
│   └── inspect_iso.py        # 纯标准库 ISO 9660 解析脚本
└── tools/
    └── etcher/
        ├── README.md         # balenaEtcher 用法、下载与体积说明
        ├── LICENSE           # Apache-2.0（随工具分发）
        └── version.txt       # 版本号 44.9.1
```

## 依赖要求

| 依赖 | 版本 | 用途 | 必需 |
|------|------|------|------|
| Python | 3.8+ | 运行 `inspect_iso.py` | 是（仅脚本） |
| 第三方 Python 包 | 无 | 脚本只用标准库 | — |
| 7-Zip / xorriso 等 | 任意 | 可选，交叉验证目录 | 否 |
| U 盘写入工具 | balenaEtcher / Rufus / Ventoy | 实际启动安装 | 按需 |
| 虚拟机 | VMware / VirtualBox / QEMU | 试用启动 | 按需 |

> 解析文档本身不依赖任何运行环境，直接阅读 Markdown 即可。

## 使用说明

### 1. 解析本地 ISO

```bash
python scripts/inspect_iso.py "D:/下载/Android17 lineage-pc-gapps-20261205-0826.iso"
```

脚本输出：
- 文件大小、卷标、制作工具与时间戳
- Volume Descriptor 列表（含 El Torito 引导）
- 目录树（含 Rock Ridge 长文件名）
- `grub.cfg` 全文
- `system.img` 超级块与拆分信息

### 2. 制作启动 U 盘

1. 准备 **≥ 8GB** U 盘（建议 16GB，USB 3.0 蓝口更快）
2. 用 **balenaEtcher** / Rufus / Ventoy 将 ISO 写入 U 盘（DD 模式或 ISO 模式均可，视工具提示）
   - 工具用法与下载见 [`tools/etcher/README.md`](tools/etcher/README.md)
3. 笔记本开机进 Boot Menu，选择 UEFI: <U盘名> 或 USB-HDD
   - 品牌快捷键速查：华硕/微星 F8/F11 · 技嘉/联想/华为/荣耀/戴尔 F12 · 惠普 F9 · 通用 F12 或 Esc

**U 盘做启动盘注意事项（必读）** — 完整版见 [`docs/usb-boot-notes.md`](docs/usb-boot-notes.md)：

- **格式化选择**：UEFI 新电脑 → FAT32 + GPT（硬性要求）；Legacy 老电脑 → FAT32/NTFS + MBR；给 Etcher/Rufus 烧录 → NTFS 即可；单文件 >4GB → NTFS 或双分区
- **烧录后 Windows 提示「无法访问」「不含可识别文件系统」= 正常**（内部是 ext4），直接 U 盘启动即可
- **弹出「使用前需格式化」必须点「取消」**，格了启动盘就废了
- **烧录完成后千万不要格式化 U 盘**；清空分区前先备份；杀软报警放行
- **分区乱了**：`diskpart` → `clean` → `convert mbr` → `create partition primary` → `format fs=ntfs quick`
- Windows 自带工具无法把 >32GB 分区格成 FAT32，需 Rufus / GUIFormat

### 3. GRUB 菜单怎么选

| 场景 | 选择菜单项 |
|------|-----------|
| 普通试用/安装 | **LineageOS**（默认） |
| 想把数据留在 U 盘 | **LineageOS (persistent)** |
| 核显/集显花屏、黑屏 | **LineageOS (safe graphics)** |
| NVIDIA 独显异常 | **LineageOS (NVIDIA)** |
| 需要串口日志 | **LineageOS (debug: serial console)** |
| 需要网络 ADB | **LineageOS (debug: adb over network)** |
| Secure Boot 说明 | **Secure Boot: help** |

### 4. Secure Boot 电脑首次启动

若 BIOS 开启 Secure Boot，首次从 U 盘启动会进入蓝色 **MokManager** 界面：

1. 按 Enter，10 秒内任意键继续，选 **Enroll key from disk**
2. 选择卷标 `LINEAGE_PC`，再选文件 `ENROLL_THIS_KEY_IN_MOKMANAGER.der`
3. 选 **Continue → Yes → Reboot**
4. 重启后正常进入 LineageOS（每台电脑只需一次）

### 5. 虚拟机试用

- VMware Workstation / VirtualBox 新建虚拟机，内存 ≥ 4GB，磁盘随意（Live 模式可不落盘）
- 光驱挂载本 ISO，固件选 UEFI（推荐）或传统 BIOS
- 启动后选默认 **LineageOS** 菜单

## 示例：脚本解析结果摘要

```text
FILE_SIZE_BYTES=5259941888
VOLUME_ID: LINEAGE_PC
PREPARER: XORRISO-1.5.8
CREATED: 2026120512343600
EL_TORITO_CATALOG_LBA: 2628

lineage/
  kernel          18,458,192   # bzImage (HdrS)
  initrd.img       1,991,702   # gzip
  system.img   4,294,965,248   # 第 1 段（4GiB-2KB）
  system.img     924,870,656   # 第 2 段（扇区连续）
  shimx64.efi / grubx64.efi / mmx64.efi
  SECURE_BOOT.txt / ENROLL_THIS_KEY_IN_MOKMANAGER.der

system.img 合并后 = ext4 文件系统
  magic=0xEF53  block_size=4096  total=4.861 GiB
  uuid=d392d8bb-6c67-58f7-b0b2-091ad46c5bc2
```

### 截图说明（启动流程示意）

> 以下为关键界面文字示意，实际画面随机型/分辨率略有差异。

**GRUB 启动菜单（文字示意）**

```text
┌──────────────────────────────────────────────┐
│  LineageOS                                   │
│  LineageOS (persistent: keep data on USB)    │
│  LineageOS (safe graphics)                   │
│  LineageOS (NVIDIA)                          │
│  LineageOS (debug: serial console, ...)      │
│  LineageOS (debug: adb over network)         │
│  Secure Boot: help (ajuda)                   │
└──────────────────────────────────────────────┘
```

**MokManager 注册路径（Secure Boot）**

```text
UEFI Secure Boot → MokManager (蓝屏)
  → Enroll key from disk
  → LINEAGE_PC
  → ENROLL_THIS_KEY_IN_MOKMANAGER.der
  → Continue → Yes → Reboot
```

## 核心结论

1. 这是一份 **Live USB / 安装介质** 镜像（`install-live.id = live`），不是手机线刷包。
2. `system.img` 被拆成两段是 **ISO 9660 单文件 4GiB 上限** 所致，两段扇区连续，合并即完整 ext4。
3. 内核以 `androidboot.hardware=pc` 启动，`androidboot.selinux=permissive`（宽容模式），`pc.live=1` 表示 Live 模式。
4. 同时覆盖 BIOS + UEFI，且做了 Secure Boot（shim + MOK）适配，消费级电脑兼容性较好。
5. 文件名中的 `gapps` 表示内置 Google 服务，首次开机联网即可登录。

## 许可证

- 本仓库的文档与脚本采用 [MIT License](LICENSE)。
- 被解析的 ISO 镜像本身版权归原项目/制作者所有，**不在本仓库分发**，请从合法渠道获取。
- LineageOS 名称与商标归 LineageOS 项目所有，本仓库仅为技术解析笔记，非官方项目。

## 免责声明

刷写 U 盘、修改 Secure Boot 策略、从 U 盘启动系统均有风险。请备份重要数据，并在了解后果后操作。对因使用本仓库文档造成的任何损失，作者不承担责任。
