# system.img 分析

## 结论摘要

`lineage/` 下两个同名 `system.img` 是**同一个 ext4 镜像的两段**，因 ISO 单文件 4GiB 上限被拆开；扇区连续，按顺序拼接即可还原。

## 拆分细节

| 段 | 大小 | 说明 |
|----|------|------|
| 第 1 段 | 4,294,965,248 B | = 4 × 1024³ − 2048 |
| 第 2 段 | 924,870,656 B | 紧接第 1 段 |
| **合计** | **5,219,835,904 B** | **≈ 4.861 GiB** |

第 1 段起始扇区 19416，第 2 段起始扇区 2116567：

```text
19416 + 4294965248 / 2048 = 19416 + 2097151 = 2116567
```

正好首尾相接。

## ext4 超级块（合并镜像偏移 1024）

| 字段 | 值 |
|------|-----|
| Magic | `0xEF53` |
| State | 1（干净） |
| Block Size | 4096 |
| Blocks Count | 1,274,374 |
| 总容量 | 4.861 GiB（与拼接大小一致） |
| Inodes Count | 22,464 |
| Inode Size | 256 |
| UUID | `d392d8bb6c6758f7b0b2091ad46c5bc2` |
| incompat features | `0x42` = filetype + extents |

## 与其他格式的区别

| 检查项 | 结果 | 含义 |
|--------|------|------|
| 偏移 0 魔数 | 全 0（前 1KB） | 非 sparse / squashfs |
| 超级块 `0xEF53` | 命中 | **ext4** |
| `0xED26833F` | 无 | 非 Android sparse image |

## 本地合并验证（可选）

```bash
cat system.img.1 system.img.2 > system-full.img
# 只读查看：
sudo mount -o loop,ro system-full.img /tmp/sysmnt
```

> 请勿写入挂载。合并文件放非系统盘，确认空间充足。

## 启动时如何使用

内核参数 `pc.src=lineage` 与 `pc.live=1` 指示 initrd 从 `/lineage/` 装载 system；initrd 负责把两段拼成块设备再挂载。普通用户用 Etcher 写入 U 盘即可，无需手动合并。
