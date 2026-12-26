# Secure Boot / MOK 注册指南

## 背景

开启 UEFI Secure Boot 的电脑默认只信任微软/OEM 证书链。本镜像使用 **shim + MOK** 方案：

```text
UEFI 固件
  → shimx64.efi          # 过渡信任层
    → grubx64.efi        # GRUB
      → kernel + initrd  # LineageOS
    → mmx64.efi          # MokManager（首次注册密钥）
```

需要一次性注册的公钥文件：`ENROLL_THIS_KEY_IN_MOKMANAGER.der`（根目录与 `/lineage/` 各一份）。这是**公钥证书**（DER），不是私钥。

## 注册步骤

**English**

1. With Secure Boot on, the first start from this drive shows a blue screen (MokManager).
2. Press Enter, then any key within 10 seconds, and choose **Enroll key from disk**.
3. Choose **LINEAGE_PC** and the file **ENROLL_THIS_KEY_IN_MOKMANAGER.der**.
4. Choose **Continue**, **Yes** and **Reboot**.
5. LineageOS starts after the restart. Each computer needs this once.

**中文对照**

1. Secure Boot 开启时，首次启动会出现蓝色 MokManager 界面。
2. 按 Enter，10 秒内按任意键，选择 **Enroll key from disk（从磁盘注册密钥）**。
3. 选择卷标 **LINEAGE_PC**，再选 **ENROLL_THIS_KEY_IN_MOKMANAGER.der**。
4. 选择 **Continue → Yes → Reboot**。
5. 重启后进入 LineageOS。每台电脑只需注册一次。

## 流程图

```text
开机 → Boot Menu 选 U 盘
  → (Secure Boot 开启) MokManager 蓝屏
      → Enroll key from disk
      → LINEAGE_PC
      → ENROLL_THIS_KEY_IN_MOKMANAGER.der
      → Continue → Yes → Reboot
  → 正常 GRUB 菜单 → LineageOS
```

## 常见问题

| 现象 | 处理 |
|------|------|
| 看不到 U 盘启动项 | BIOS 关闭 Fast Boot；确认 U 盘为 UEFI 模式写入 |
| 没进 MokManager 直接拒绝启动 | 固件里手动选 `EFI/BOOT/BOOTX64.EFI`，或临时关闭 Secure Boot |
| 注册后仍进 MokManager | 确认选的是 `.der` 公钥文件；重试一次 |
| 不想动 Secure Boot | BIOS 临时关闭，仅本次启动使用 |
| 多台电脑 | 每台首次启动都要注册一次，密钥存在主板 NVRAM |

## 安全提示

- 注册的是镜像自带的 **MOK 公钥**，用于校验 shim/GRUB/内核。
- 来源不可信请勿注册；可先校验 ISO 的 SHA256。
- OEM 预装 Windows 机器一般不需卸载微软密钥，只需**追加** MOK。
