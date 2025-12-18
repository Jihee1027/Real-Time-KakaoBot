import queue
import threading
from dataclasses import dataclass
from typing import Literal, Optional

from src.utils.appwide_logger import get_logger


JobType = Literal["text_batch", "image_batch"]


@dataclass
class KakaoSendJob:
    job_type: JobType
    payload: object
    done: threading.Event
    ok: Optional[bool] = None
    error: Optional[Exception] = None


class KakaoSendQueue:
    """Single-worker FIFO queue for KakaoTalk automation.

    This ensures *in-process* ordering across all tasks: enqueue -> process -> pop.
    """

    def __init__(self):
        self.logger = get_logger(__name__)
        self._queue: queue.Queue[KakaoSendJob] = queue.Queue()
        self._stop_event = threading.Event()
        self._worker: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._worker and self._worker.is_alive():
            return
        self._stop_event.clear()
        self._worker = threading.Thread(target=self._loop, name="KakaoSendQueueWorker", daemon=True)
        self._worker.start()
        self.logger.info("KakaoSendQueue worker started")

    def stop(self) -> None:
        self._stop_event.set()
        if self._worker and self._worker.is_alive():
            self._worker.join(timeout=2)

    def submit(self, job_type: JobType, payload: object, timeout: float | None = None) -> bool:
        """Submit a job and block until completion.

        Returns:
            bool: True on success, False on failure.
        """
        self.start()
        done = threading.Event()
        job = KakaoSendJob(job_type=job_type, payload=payload, done=done)
        self._queue.put(job)

        finished = done.wait(timeout=timeout)
        if not finished:
            self.logger.error(f"KakaoSendQueue job timed out: {job_type}")
            return False

        if job.error is not None:
            self.logger.error(f"KakaoSendQueue job failed ({job_type}): {job.error}")
            return False

        return bool(job.ok)

    def _loop(self) -> None:
        # Import here to avoid circular imports
        from src.services.kakao_sender.kakao_sender_service import KakaoHelper

        helper = KakaoHelper()

        while not self._stop_event.is_set():
            try:
                job = self._queue.get(timeout=0.5)
            except queue.Empty:
                continue

            try:
                if job.job_type == "text_batch":
                    job.ok = self._run_text_batch(helper, job.payload)
                elif job.job_type == "image_batch":
                    job.ok = self._run_image_batch(helper, job.payload)
                else:
                    raise ValueError(f"Unknown job_type: {job.job_type}")
            except Exception as e:
                job.ok = False
                job.error = e
            finally:
                job.done.set()
                self._queue.task_done()

    def _run_text_batch(self, helper, payload: object) -> bool:
        """payload: list[tuple[str, list[str]]] => [(message, [chatrooms...]), ...]"""
        items = payload  # type: ignore[assignment]
        total_success = 0
        total_targets = 0

        for message, chatrooms in items:
            for chatroom in chatrooms:
                total_targets += 1
                try:
                    if helper.send_message(chatroom, message):
                        total_success += 1
                    # small pacing to avoid UI glitches
                    # (keep minimal: existing helper already sleeps)
                except Exception as e:
                    self.logger.error(f"Text send failed to {chatroom}: {e}")

        self.logger.info(f"Text batch done: {total_success}/{total_targets} successful")
        if total_success > 0:
            try:
                helper.close_all_kakao_windows()
            except Exception:
                pass
        return total_success > 0

    def _run_image_batch(self, helper, payload: object) -> bool:
        """payload: tuple[str, list[str]] => (image_path, [chatrooms...])"""
        image_path, chatrooms = payload  # type: ignore[misc]
        success = 0

        for chatroom in chatrooms:
            try:
                if helper.send_image(chatroom, image_path):
                    success += 1
            except Exception as e:
                self.logger.error(f"Image send failed to {chatroom}: {e}")

        self.logger.info(f"Image batch done: {success}/{len(chatrooms)} successful")
        if success > 0:
            try:
                helper.close_all_kakao_windows()
            except Exception:
                pass
        return success > 0


# Process-wide singleton
kakao_send_queue = KakaoSendQueue()
