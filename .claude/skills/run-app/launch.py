# -*- coding: utf-8 -*-
"""启动本项目的源码版，用于预览和测试。

做的事：
1. 上一轮预览进程如果还活着，先结束它（避免数据库被占用、窗口叠在一起）。
2. 把 dist/data/inventory.db 复制到 data/inventory.db —— 预览看的是真实数据的副本，
   在预览里怎么改都不会动到你的真实数据。
3. 后台启动 python main.py，日志写到 data/preview.log（不弹额外控制台窗口）。
4. 等窗口出现，报告进程号和窗口标题；如果起不来，把日志尾部打出来方便排查。

用法（在项目根目录下）：
    python .claude/skills/run-app/launch.py            # 常规预览（真实数据副本）
    python .claude/skills/run-app/launch.py --empty    # 用空白测试数据（删掉 data/inventory.db）
    python .claude/skills/run-app/launch.py --keep     # 沿用上次预览留下的数据，不覆盖
    python .claude/skills/run-app/launch.py --stop     # 只关掉正在运行的预览，不启动
"""
import os
import shutil
import subprocess
import sys
import time

# 项目根目录：本脚本在 .claude/skills/run-app/ 下，往上三层
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA_DB = os.path.join(ROOT, "data", "inventory.db")
REAL_DB = os.path.join(ROOT, "dist", "data", "inventory.db")
LOG_PATH = os.path.join(ROOT, "data", "preview.log")
PID_PATH = os.path.join(ROOT, "data", ".preview.pid")

DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200

# Git Bash 控制台默认是 GBK，中文会乱码、个别符号直接报错，统一改成 UTF-8
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def say(msg):
    try:
        print(msg, flush=True)
    except UnicodeEncodeError:
        print(msg.encode("gbk", "replace").decode("gbk"), flush=True)


def read_pid():
    try:
        with open(PID_PATH, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return 0


def pid_alive(pid):
    if pid <= 0:
        return False
    out = subprocess.run(
        ["tasklist", "/FI", f"PID eq {pid}", "/NH"],
        capture_output=True, text=True, errors="replace",
    ).stdout
    return str(pid) in out


def main_window_title(pid):
    """用 PowerShell 查进程的主窗口标题；窗口还没建好时返回空串。"""
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"(Get-Process -Id {pid} -ErrorAction SilentlyContinue).MainWindowTitle"],
            capture_output=True, text=True, errors="replace", timeout=10,
        ).stdout.strip()
        return out
    except (OSError, subprocess.SubprocessError):
        return ""


def stop_preview():
    pid = read_pid()
    if pid_alive(pid):
        subprocess.run(["taskkill", "/F", "/PID", str(pid)],
                       capture_output=True, text=True, errors="replace")
        # 等它真正退出，避免下次启动时数据库还被占着
        for _ in range(20):
            if not pid_alive(pid):
                break
            time.sleep(0.15)
        say(f"已关闭上次的预览进程（PID {pid}）")
    try:
        os.remove(PID_PATH)
    except OSError:
        pass


def prepare_data(mode):
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    if mode == "keep":
        say("数据：沿用上次预览留下的 data/inventory.db（不覆盖）")
        return
    if mode == "empty":
        try:
            os.remove(DATA_DB)
        except OSError:
            pass
        say("数据：空白测试库（首次启动会自动建好默认分类）")
        return
    # 默认：真实数据的副本
    if os.path.exists(REAL_DB):
        shutil.copy2(REAL_DB, DATA_DB)
        say("数据：已把真实数据复制一份到 data/inventory.db，预览里的改动只落在副本上")
    else:
        try:
            os.remove(DATA_DB)
        except OSError:
            pass
        say(f"数据：没找到 {os.path.relpath(REAL_DB, ROOT)}，改用空白测试库")


def tail_log(lines=25):
    try:
        with open(LOG_PATH, "r", encoding="utf-8", errors="replace") as f:
            content = f.read().splitlines()
    except OSError:
        return "（没有日志文件）"
    return "\n".join(content[-lines:]) or "（日志为空）"


def launch(mode):
    stop_preview()
    prepare_data(mode)

    log = open(LOG_PATH, "w", encoding="utf-8")
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd=ROOT,
        stdout=log,
        stderr=subprocess.STDOUT,
        env=env,
        creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
    )
    with open(PID_PATH, "w", encoding="utf-8") as f:
        f.write(str(proc.pid))
    say(f"已启动：python main.py（PID {proc.pid}），日志在 data/preview.log")

    # 最多等 12 秒，看窗口是否出现
    title = ""
    for _ in range(48):
        if proc.poll() is not None:
            say("启动失败：进程已经自行退出。日志如下：")
            say(tail_log())
            return 1
        title = main_window_title(proc.pid)
        if title:
            break
        time.sleep(0.25)

    if title:
        say(f"窗口已出现：{title}")
        say("关闭方式：点窗口右上角的关闭按钮，或运行 "
            "python .claude/skills/run-app/launch.py --stop")
        return 0

    say("进程活着，但 12 秒内没检测到窗口。日志尾部（可帮你判断是不是报错）：")
    say(tail_log())
    return 2


def main():
    mode = "copy"
    args = sys.argv[1:]
    if "--stop" in args:
        stop_preview()
        return 0
    if "--empty" in args:
        mode = "empty"
    elif "--keep" in args:
        mode = "keep"
    say(f"项目目录：{ROOT}")
    return launch(mode)


if __name__ == "__main__":
    sys.exit(main())
