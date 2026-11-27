# -*- coding: utf-8 -*-
"""一键打包：跑测试 → PyInstaller 出 exe → Inno Setup 出安装包。

用法（在项目根目录执行）：
    python .claude/skills/build-installer/build.py                  # 出正式安装包
    python .claude/skills/build-installer/build.py --portable       # 只出绿色版 exe
    python .claude/skills/build-installer/build.py --version 1.0.1  # 指定版本号
    python .claude/skills/build-installer/build.py --skip-tests     # 跳过测试（不推荐）

产物：
    dist/电脑零件仓库.exe                      绿色版（双击即用）
    dist/电脑零件仓库-<版本号>-Setup.exe        正式安装包

注意：dist/data 里是用户的真实数据，脚本只清理构建垃圾，绝不动它。
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
APP_NAME = "电脑零件仓库"
EXE_NAME = f"{APP_NAME}.exe"
ISS_PATH = ROOT / "installer" / "setup.iss"
VERSION_FILE = ROOT / "VERSION"
DIST = ROOT / "dist"

# Git Bash 控制台默认 GBK，中文会乱码，统一改 UTF-8
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def say(msg):
    print(msg, flush=True)


def read_version():
    """从 VERSION 文件读版本号（一行，如 1.0.0）。"""
    try:
        text = VERSION_FILE.read_text(encoding="utf-8").strip()
        return text or "1.0.0"
    except OSError:
        return "1.0.0"


def kill_running_app():
    """关掉正在运行的程序，否则 exe 被占用没法覆盖。"""
    out = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {EXE_NAME}", "/NH"],
        capture_output=True, text=True, errors="replace",
    ).stdout
    if EXE_NAME.lower() not in out.lower():
        return
    say("发现程序正在运行，先关掉它……")
    subprocess.run(["taskkill", "/F", "/IM", EXE_NAME],
                   capture_output=True, text=True, errors="replace")
    time.sleep(1.5)


def run_tests():
    """跑测试，不过就中止打包。"""
    say("① 运行测试……")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q"],
        cwd=ROOT, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    tail = (result.stdout or "").strip().splitlines()[-5:]
    say("   " + ("\n   ".join(tail) if tail else "(没有输出)"))
    if result.returncode != 0:
        say("✗ 测试没通过，已停止打包（修好再打，避免发出坏版本）。")
        sys.exit(1)


def build_exe():
    """用 PyInstaller 生成单文件 exe。"""
    say("② 生成 exe……")
    kill_running_app()
    # 只清理构建目录和旧 spec，dist/data（真实数据）不碰
    shutil.rmtree(ROOT / "build", ignore_errors=True)
    for spec in ROOT.glob("*.spec"):
        try:
            spec.unlink()
        except OSError:
            pass

    cmd = [sys.executable, "-m", "PyInstaller", "--onefile", "--windowed",
           "--name", APP_NAME, "--noconfirm"]
    icon = ROOT / "installer" / "icon.ico"
    if icon.exists():
        cmd += ["--icon", str(icon)]
    cmd.append("main.py")

    result = subprocess.run(cmd, cwd=ROOT)
    exe = DIST / EXE_NAME
    if result.returncode != 0 or not exe.exists():
        say("✗ PyInstaller 打包失败，看上面的报错。")
        say("  （最常见原因：程序还开着、或 PyInstaller 没装：python -m pip install pyinstaller）")
        sys.exit(2)
    say(f"   已生成 {exe}（{exe.stat().st_size / 1024 / 1024:.0f} MB）")
    # PyInstaller 会在根目录再生成一个 .spec，构建完删掉，保持目录干净
    for spec in ROOT.glob("*.spec"):
        try:
            spec.unlink()
        except OSError:
            pass
    return exe


def verify_exe(exe):
    """启动一下刚打出来的 exe，确认它不会一闪就退。"""
    say("③ 启动自检……")
    proc = subprocess.Popen([str(exe)], cwd=str(exe.parent))
    time.sleep(6)
    alive = proc.poll() is None
    kill_running_app()  # onefile 会派生子进程，按进程名统一关掉
    if alive:
        say("   自检通过：程序能正常启动并保持运行。")
    else:
        say("   ⚠ 警告：程序启动后立刻退出了，先别把这个版本发出去。")
        sys.exit(2)


def _iscc_from_registry():
    """从注册表找 Inno Setup 的安装位置（装在 D 盘等非默认位置也能找到）。"""
    keys = [
        r"HKLM\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1",
        r"HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1",
        r"HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1",
    ]
    for key in keys:
        try:
            out = subprocess.run(
                ["reg", "query", key, "/v", "Inno Setup: App Path"],
                capture_output=True, text=True, errors="replace",
            ).stdout
        except OSError:
            continue
        # 输出形如：    Inno Setup: App Path    REG_SZ    D:\Inno Setup 6
        for line in out.splitlines():
            if "Inno Setup: App Path" in line:
                parts = line.split("REG_SZ")
                if len(parts) == 2:
                    exe = Path(parts[1].strip()) / "ISCC.exe"
                    if exe.exists():
                        return exe
    return None


def find_iscc():
    """找 Inno Setup 的命令行编译器 ISCC.exe。"""
    found = _iscc_from_registry()
    if found is not None:
        return found
    candidates = [
        os.environ.get("ISCC_PATH", ""),
        r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        r"C:\Program Files\Inno Setup 6\ISCC.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""),
                     "Programs", "Inno Setup 6", "ISCC.exe"),
    ]
    for cand in candidates:
        if cand and Path(cand).exists():
            return Path(cand)
    which = shutil.which("iscc") or shutil.which("ISCC")
    return Path(which) if which else None


def ensure_iss_bom():
    """Inno Setup 对中文脚本要求 UTF-8 BOM，缺了就补上（补的是我们自己的文件）。"""
    raw = ISS_PATH.read_bytes()
    if not raw.startswith(b"\xef\xbb\xbf"):
        ISS_PATH.write_bytes(b"\xef\xbb\xbf" + raw)


def build_installer(version):
    """用 Inno Setup 生成安装包。"""
    say("④ 生成安装包……")
    iscc = find_iscc()
    if iscc is None:
        say("✗ 没找到 Inno Setup（ISCC.exe）。")
        say("  安装方法：winget install JRSoftware.InnoSetup")
        say("  或从 https://jrsoftware.org/isdl.php 下载安装后重试。")
        sys.exit(3)

    ensure_iss_bom()
    cmd = [str(iscc), f"/DMyAppVersion={version}"]
    # Inno Setup 不一定自带简体中文语言文件，有才启用中文安装向导
    if (iscc.parent / "Languages" / "ChineseSimplified.isl").exists():
        cmd.append("/DUseChinese=1")
    cmd.append(str(ISS_PATH))

    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    setup = DIST / f"{APP_NAME}-{version}-Setup.exe"
    if result.returncode != 0 or not setup.exists():
        say("✗ 安装包生成失败，编译器输出：")
        for line in (result.stdout or "").splitlines()[-15:]:
            say("   " + line)
        sys.exit(4)
    return setup


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    args = sys.argv[1:]
    portable = "--portable" in args
    skip_tests = "--skip-tests" in args
    version = read_version()
    if "--version" in args:
        idx = args.index("--version")
        if idx + 1 < len(args):
            version = args[idx + 1]

    say(f"打包 {APP_NAME}  v{version}    （项目：{ROOT}）")
    if not skip_tests:
        run_tests()
    else:
        say("① 已按要求跳过测试")

    exe = build_exe()
    verify_exe(exe)

    if portable:
        say("")
        say("完成（绿色版）：")
        say(f"  {exe}   {exe.stat().st_size / 1024 / 1024:.0f} MB")
        say("  拷到任何文件夹双击即可使用；数据会存在 exe 旁边的 data 文件夹里。")
        return 0

    setup = build_installer(version)
    say("")
    say("完成：")
    say(f"  安装包：{setup}   {setup.stat().st_size / 1024 / 1024:.0f} MB")
    say(f"  绿色版：{exe}")
    say(f"  SHA256：{sha256(setup)}")
    say("")
    say("发给别人时，只需发安装包；对方双击 → 下一步 → 可改安装位置 → 完成。")
    say("已经装过旧版的电脑再运行新安装包，会自动覆盖升级，库存数据不受影响。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
