# U 盘镜像安装工具（balenaEtcher）

本目录收录用于把 ISO 写入 U 盘的安装工具相关文件。

## 工具说明

| 项目 | 内容 |
|------|------|
| 工具 | [balenaEtcher](https://etcher.balena.io/)（开源免费） |
| 本地版本 | 文件夹 `Etcher-win32-x64-2.1.12`（Electron 打包） / 内部版本 `44.9.1` |
| 许可证 | Apache License 2.0（见 [LICENSE](LICENSE)） |
| 用途 | 将 `Android17 lineage-pc-gapps-*.iso` 等镜像写入 U 盘 / SD 卡 |

## 为何仓库不含完整 exe

本地工具包约 **742 MB**，其中 `Etcher.exe` ≈ 246 MB、`etcher-util.exe` ≈ 384 MB，均**超过 GitHub 单文件 100 MB 上限**。仓库只保留 LICENSE 与 version.txt。

完整程序请从官方渠道获取：

1. 官网下载：<https://etcher.balena.io/>
2. GitHub Releases：<https://github.com/balena-io/etcher/releases>
3. 本地已有副本：`D:\实用软件\U盘镜像安装\Etcher-win32-x64-2.1.12\`（便携版）

## 推荐用法（写入 LineageOS PC 镜像）

1. 打开 Etcher → **Flash from file** → 选择 ISO
2. **Select target** → 选中 U 盘（≥ 8 GB，注意备份数据）
3. **Flash!** 等待完成并校验
4. 重启进 Boot Menu，从 U 盘启动

> 写入会**清空 U 盘全部数据**，请提前备份。

## 备选工具

| 工具 | 特点 |
|------|------|
| [Rufus](https://rufus.ie/) | Windows 轻量，支持 DD/ISO 模式 |
| Ventoy | 一盘多镜像，免反复写盘 |
| `dd` / Etcher CLI | 脚本化写入 |
