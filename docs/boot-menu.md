# GRUB 启动菜单与内核参数

镜像同时支持传统 BIOS（`boot/grub/i386-pc/` + El Torito）和 UEFI（`EFI/BOOT/BOOTX64.EFI` → shim → grub）。

配置文件：`/boot/grub/grub.cfg`（直启）与 `/boot/grub/loopback.cfg`（loopback 挂载 ISO，附加 `iso-scan/filename`）。

## 菜单项一览

| # | 菜单标题 | 关键差异参数 |
|---|----------|--------------|
| 1 | LineageOS | 默认，`quiet` |
| 2 | LineageOS (persistent) | `pc.persist=1` 数据留 U 盘 |
| 3 | LineageOS (safe graphics) | `nomodeset` |
| 4 | LineageOS (NVIDIA) | `nouveau.modeset=0` |
| 5 | LineageOS (debug: serial console) | `loglevel=7` + `console=ttyS0,115200` |
| 6 | LineageOS (debug: adb over network) | `androidboot.pc.adb=1` |
| 7 | Secure Boot: help | 显示 SECURE_BOOT.txt |

## 默认启动命令行

```text
linux /lineage/kernel \
  androidboot.hardware=pc \
  androidboot.selinux=permissive \
  firmware_class.path=/vendor/firmware \
  console=tty0 loglevel=4 printk.devkmsg=on \
  pc.src=lineage pc.live=1 pc.id=live quiet

initrd /lineage/initrd.img
```

## 参数含义

| 参数 | 含义 |
|------|------|
| `androidboot.hardware=pc` | PC 硬件抽象层 |
| `androidboot.selinux=permissive` | SELinux 宽容模式 |
| `pc.src=lineage` | 系统源目录（`/lineage/`） |
| `pc.live=1` | Live 模式，从介质运行 |
| `pc.id=live` | Live 实例标识 |
| `pc.persist=1` | 持久化，数据写回 U 盘 |
| `nomodeset` | 不启用内核显示模式设置（排障） |
| `nouveau.modeset=0` | 禁用开源 NVIDIA 驱动 KMS |
| `androidboot.pc.adb=1` | 开启网络 ADB 调试 |

## 选型建议

- 有 NVIDIA 独显且花屏/黑屏 → NVIDIA
- 集显异常 → safe graphics
- 需要保存数据 → persistent
- 开发调试 → debug 两项

`lineage/kernel` 为 x86 bzImage（HdrS），`initrd.img` 为 gzip。`install-live.id` 内容 `live`，与 `pc.id=live` 对应。
