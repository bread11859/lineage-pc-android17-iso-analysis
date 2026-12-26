# ISO 卷信息与目录结构

## 文件基本信息

| 项目 | 值 |
|------|-----|
| 文件名 | `Android17 lineage-pc-gapps-20261205-0826.iso` |
| 字节大小 | 5,259,941,888 |
| GiB | 4.899 GiB |
| 文件类型 | ISO 9660 可启动混合镜像 |

## 主卷描述符（PVD）

| 字段 | 值 |
|------|-----|
| STD ID | `CD001`（ISO 9660） |
| VOLUME_ID | `LINEAGE_PC` |
| Block Size | 2048 字节 |
| Volume Space | 2,568,331 扇区（= 4.899 GiB） |
| PREPARER | `XORRISO-1.5.8, LIBISOBURN-1.5.8, LIBISOFS-1.5.8, LIBBURN-1.5.8` |
| CREATED | 20261205 12:34:36.00 |
| Root Dir | extent=19, size=2048 |

## 卷描述符序列

| 扇区 | 类型 | 说明 |
|------|------|------|
| 16 | Type 1 PVD | 主卷描述符 |
| 17 | Type 0 Boot Record | **El Torito**（BIOS 光盘引导），Catalog LBA = 2628 |
| 18 | Type 255 | 卷描述符终止符 |

## 完整目录树（关键项）

```text
/
├── boot.catalog                 2,048        El Torito 引导目录
├── efi.img                   5,242,880        FAT 镜像（UEFI 引导）
├── ENROLL_THIS_KEY_IN_MOKMANAGER.der    829   Secure Boot MOK 公钥
├── SECURE_BOOT.txt                     816   Secure Boot 说明
├── boot/grub/
│   ├── grub.cfg                    1,884
│   ├── loopback.cfg                2,064
│   └── i386-pc/                  （约 250+ GRUB 模块）
├── EFI/BOOT/
│   ├── BOOTX64.EFI             1,036,008     UEFI 入口（shim）
│   ├── grubx64.efi             1,754,704
│   └── mmx64.efi                 874,360     MokManager
└── lineage/
    ├── kernel                 18,458,192     Linux bzImage
    ├── initrd.img              1,991,702     gzip initramfs
    ├── system.img          4,294,965,248     system 第 1 段
    ├── system.img            924,870,656     system 第 2 段
    ├── install-live.id                 5     内容: "live"
    ├── shimx64.efi / grubx64.efi / mmx64.efi
    └── grub-pc/
```

## 文件识别特征

| 文件 | 魔数/特征 | 判定 |
|------|-----------|------|
| `lineage/kernel` | `MZ` + `HdrS` | 标准 x86 bzImage |
| `lineage/initrd.img` | `1f 8b 08` | gzip initramfs |
| `efi.img` | `mkfs.fat` | FAT 文件系统镜像 |
| `system.img`（合并） | magic `0xEF53` | ext4 文件系统 |

## 为什么有两个 `system.img`？

ISO 9660 单文件有 **4GiB 上限**，完整 system 镜像被切成两段：

| 段 | 大小 | 扇区范围 |
|----|------|----------|
| 第 1 段 | 4,294,965,248（= 4GiB − 2048） | 19416 … 2116566 |
| 第 2 段 | 924,870,656 | 2116567 … |

两段扇区首尾相接，拼接后 5,219,835,904 字节 = ext4 完整容量。详见 [system-image.md](system-image.md)。

## 安全/隐私检查

- 卷内无用户个人文件、密钥口令、本地配置
- 仅含 Secure Boot 公钥证书（`.der`），属正常分发内容
- 仓库不提交 ISO 本体，避免大文件与版权风险
