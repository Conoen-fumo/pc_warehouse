---
name: build-installer
description: 一键打包「电脑零件仓库」：先跑测试，再用 PyInstaller 出单文件 exe，最后用 Inno Setup 生成正式安装包（含开始菜单/桌面快捷方式、控制面板卸载项、自动覆盖升级）。用户说 /build-installer、"打个安装包"、"打包发版"、"重新打包" 时使用。
---

# 打包安装包

## 一条命令

在项目根目录执行：

```bash
python .claude/skills/build-installer/build.py
```

它会依次做：

1. **跑测试**（`tests/` 下的 5 个）——不过就停，绝不打出坏版本
2. 发现程序还开着就先关掉（不然 exe 被占用）
3. 清理 `build/` 和旧 `.spec`，用 PyInstaller 生成 `dist/电脑零件仓库.exe`
4. **启动自检**：真启动一次 exe，等 6 秒确认没闪退，再关掉
5. 用 Inno Setup 生成 `dist/电脑零件仓库-<版本号>-Setup.exe`
6. 打印产物大小和 SHA256（发给别人时可让对方核对文件没被改过）

## 变体

| 目的 | 命令 |
| --- | --- |
| 正式安装包（默认） | `python .claude/skills/build-installer/build.py` |
| 只出绿色版 exe | `... build.py --portable` |
| 指定版本号（不改 VERSION 文件） | `... build.py --version 1.0.1` |
| 跳过测试（不推荐） | `... build.py --skip-tests` |

## 版本号

- 版本号存在项目根目录的 `VERSION` 文件里（一行，如 `1.0.0`）。
- 发新版本：改 `VERSION` 再打包；临时试版本用 `--version`。
- 安装包文件名带版本号，避免新旧混淆。

## 安装包的行为（和用户确认过的设计）

- **装到哪**：默认 `%LocalAppData%\Programs\电脑零件仓库`（用户目录，**不需要管理员权限**，
  而且程序能往自己旁边写数据）。安装向导里可以改成 D 盘等任意位置。
- **数据和程序在一起**：数据在安装目录下的 `data/inventory.db`，跟绿色版一致。
- **注册表里能看到**：写 `HKCU\Software\电脑零件仓库`（版本号、安装位置），并生成标准的
  卸载登记项——「设置 → 应用」里能看到、能卸载。
- **再次安装 = 覆盖升级**：`AppId` 固定，新安装包会自动关闭正在运行的旧程序、覆盖 exe、
  沿用上次的安装目录，`data` 文件夹里的库存数据不会被删。
- **卸载不会删数据**：卸载只删安装包管理的文件（exe 等），`data` 文件夹留在原地，
  防止手滑丢库存。

## 前提条件

- PyInstaller：`python -m pip install pyinstaller`
- Inno Setup 6：本机已装（**`D:\Inno Setup 6\`**，2026-11-27 安装）。脚本会自动从
  **注册表**和常见目录找 `ISCC.exe`，装在 C 盘/D 盘都不影响。
  换电脑需要重装：`winget install JRSoftware.InnoSetup`，或官网 https://jrsoftware.org/isdl.php
- 找不到 ISCC 时脚本会提示并退出（退出码 3）。

## 出问题时

| 现象 | 处理 |
| --- | --- |
| 「测试没通过」 | 先修测试，别用 `--skip-tests` 绕过 |
| exe 无法覆盖 / PermissionError | 程序还开着；脚本会自动关，若失败手动关掉再看 |
| 没找到 Inno Setup | 按上面方法装；装完重跑 |
| 安装包装到 `C:\Program Files` 后提示「无法保存数据」 | Windows 权限限制（程序不能往系统目录写数据），换装到 D 盘或默认用户目录 |
| 安装包体积很大 | 正常，onefile exe 约 79MB，打包后的安装包约 81MB（exe 本身已压缩，再压空间不大） |
| 安装向导是英文 | 本机 Inno Setup 没带简体中文语言文件；可把 `ChineseSimplified.isl`
  放进 `D:\Inno Setup 6\Languages\` 后重打，脚本会自动启用中文 |
| 中文安装向导没生效 | 同上，属于语言文件缺失，不影响功能 |

## 纪律

- **不动 `dist/data/`**：那是真实数据；脚本只清理 `build/`、`.spec`、旧 exe。
- 打包完成后不要自动提交 git；要不要提交由用户决定。
- 给用户汇报时用大白话：产物路径、大小、怎么发给别人、升级时数据是否安全。
