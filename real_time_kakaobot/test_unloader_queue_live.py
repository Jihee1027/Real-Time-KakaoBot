"""Live (KakaoTalk) integration test for UnloaderTask queue.

Goal:
- Simulate two devices (e.g., unloader3 & unloader4) receiving photos at the same time.
- Verify (visually) that KakaoTalk sending happens sequentially (one completes, then the other).

IMPORTANT:
- This will control your keyboard/mouse (pyautogui).
- Keep KakaoTalk open and do not touch keyboard/mouse while it runs.
- Move mouse to a corner to trigger pyautogui FAILSAFE if needed.

Run (on this PC use py launcher):
  py test_unloader_queue_live.py

What it does:
1) Copies a sample image (real_time.png) into:
   ./Unloader_Pic/unloader3/
   ./Unloader_Pic/unloader4/
2) Fires two on_send_photo events concurrently.
3) Waits for queue to drain.

Notes:
- UnloaderTask will delete the original files after successful send (it backs them up).
  This script creates fresh copies, so it's safe.
"""

import os
import sys
import time
import shutil
import threading
from pathlib import Path

# Add project root to sys.path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from src.task.unloader_task import UnloaderTask


def _prepare_test_images() -> tuple[str, str]:
    sample = ROOT / "real_time.png"
    if not sample.exists():
        raise FileNotFoundError(f"Sample image not found: {sample}")

    base = ROOT / "Unloader_Pic"
    u3_dir = base / "unloader3"
    u4_dir = base / "unloader4"
    u3_dir.mkdir(parents=True, exist_ok=True)
    u4_dir.mkdir(parents=True, exist_ok=True)

    # Make unique filenames so Windows search and backup won't collide
    ts = time.strftime("%Y%m%d_%H%M%S")
    u3_file = u3_dir / f"u3_{ts}.png"
    u4_file = u4_dir / f"u4_{ts}.png"

    shutil.copy2(sample, u3_file)
    shutil.copy2(sample, u4_file)

    return str(u3_file), str(u4_file)


def main():
    print("[LIVE TEST] Preparing images...")
    u3_path, u4_path = _prepare_test_images()
    print(f"[LIVE TEST] Created: {u3_path}")
    print(f"[LIVE TEST] Created: {u4_path}")

    task = UnloaderTask()
    task.execute_sequence()

    # Fire two events concurrently
    t1 = threading.Thread(target=task.on_send_photo, args=([u3_path],), name="Trigger-U3")
    t2 = threading.Thread(target=task.on_send_photo, args=([u4_path],), name="Trigger-U4")

    print("[LIVE TEST] Triggering unloader3 & unloader4 simultaneously...")
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    print("[LIVE TEST] Waiting for queue to drain...")
    task._work_queue.join()  # type: ignore[attr-defined]

    print("[LIVE TEST] Done. Stopping task...")
    task.stop()


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
