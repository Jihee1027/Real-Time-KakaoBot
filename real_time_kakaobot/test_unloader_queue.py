"""Unit-ish test for UnloaderTask queue behavior.

This test does NOT touch KakaoTalk. It patches the internal processing method and verifies
that the worker never runs two device batches at the same time.

Run:
  python -m unittest test_unloader_queue.py
"""

import sys
import time
import threading
import unittest
from pathlib import Path

# Ensure project root is on sys.path (matches other tests in this repo)
sys.path.insert(0, str(Path(__file__).parent))

from src.task.unloader_task import UnloaderTask


class TestUnloaderTaskQueue(unittest.TestCase):
    def test_sequential_processing_no_overlap(self):
        task = UnloaderTask()

        # Minimal config needed for _is_valid_image if it ever gets called
        task.config = {
            "chatroom_list": [],
            "image_extensions": [".jpg", ".jpeg", ".png"],
        }

        active_lock = threading.Lock()
        state = {
            "active": False,
            "overlap": False,
            "processed": [],
        }

        def fake_process_device_batch(device: str, file_paths: list[str]):
            # Detect overlap: if worker enters while already active, queue is broken
            with active_lock:
                if state["active"]:
                    state["overlap"] = True
                state["active"] = True

            state["processed"].append(device)

            # Simulate some work time so overlap would be observable
            time.sleep(0.05)

            with active_lock:
                state["active"] = False

        # Patch the internal worker processing function to avoid file I/O and Kakao sending
        task._process_device_batch = fake_process_device_batch  # type: ignore[method-assign]

        # Fire two events concurrently (simulates unloader3 + unloader4 arriving at same time)
        file_unloader3 = r"C:\Pictures\Unloader_Pic\unloader3\img1.jpg"
        file_unloader4 = r"C:\Pictures\Unloader_Pic\unloader4\img1.jpg"

        t1 = threading.Thread(target=task.on_send_photo, args=([file_unloader3],))
        t2 = threading.Thread(target=task.on_send_photo, args=([file_unloader4],))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        # Wait until queue is fully drained
        task._work_queue.join()  # type: ignore[attr-defined]

        # Stop worker thread
        task.stop()

        self.assertFalse(state["overlap"], "Detected overlapping processing; expected serialized queue")
        self.assertEqual(set(state["processed"]), {"unloader3", "unloader4"})
        self.assertEqual(len(state["processed"]), 2)


if __name__ == "__main__":
    unittest.main()
