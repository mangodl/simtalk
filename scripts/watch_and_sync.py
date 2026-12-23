"""
watch_and_sync.py (Windows Only)
监听 simtalk_src/ 与 data/ 目录的文件保存事件，自动通过 COM 接口调用
Plant Simulation 中的 Tool_ImportAll，实现 IDE 按 Ctrl+S 即热更新模型。

依赖安装:
    pip install watchdog pywin32

运行方式:
    python scripts/watch_and_sync.py
"""

import time
from pathlib import Path

try:
    import win32com.client
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError as exc:
    raise SystemExit(
        f"缺少依赖: {exc}\n请先在 Windows 环境下运行: pip install watchdog pywin32"
    )

REPO_ROOT = Path(__file__).resolve().parent.parent
WATCH_DIRS = [REPO_ROOT / "simtalk_src", REPO_ROOT / "data"]
SYNC_METHOD_PATH = ".Models.Frame_Main.Tool_Sync.Tool_ImportAll"
DEBOUNCE_SEC = 0.6


class SimTalkSyncHandler(FileSystemEventHandler):
    def __init__(self):
        self._last_sync = 0.0

    def on_modified(self, event):
        if event.is_directory:
            return
        if not event.src_path.endswith((".simtalk", ".csv")):
            return

        now = time.time()
        if now - self._last_sync < DEBOUNCE_SEC:
            return
        self._last_sync = now

        print(f"[CHANGE] {Path(event.src_path).name} -> 正在同步到 Plant Simulation...")
        try:
            ps = win32com.client.GetActiveObject("Tecnomatix.PlantSimulation.RemoteControl")
            ps.ExecuteSimTalk(SYNC_METHOD_PATH)
            print("[OK] 模型脚本已热更新！")
        except Exception as e:
            print(f"[ERROR] 同步失败（请确认 Plant Simulation 已打开且模型路径正确）: {e}")


def main():
    handler = SimTalkSyncHandler()
    observer = Observer()
    for d in WATCH_DIRS:
        if d.exists():
            observer.schedule(handler, str(d), recursive=True)
            print(f"[WATCH] 监听目录: {d}")

    observer.start()
    print("热更新监听已启动，按 Ctrl+C 退出...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
