import sys
import os
import time
import shutil
import queue
import threading
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.task.interface import ITask
from src.exceptions.exception import TaskException
from src.utils.appwide_logger import get_logger
from src.services.kakao_sender.kakao_sender_service import KakoSenderService
from src.services.file_handler.json_file_handler import JsonFileHandler


class UnloaderTask(ITask):
    """Task to handle uploaded photos"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self._config = {}
        self.backup_root = r"C:\Users\CMIA41AS0001\Documents\BK_photos_Unloader"

        # Serialize processing across devices (e.g., unloader3 + unloader4 at same time)
        self._work_queue: queue.Queue[tuple[str, list[str]]] = queue.Queue()
        self._stop_event = threading.Event()
        self._worker_thread: threading.Thread | None = None
    
    def load_config(self):
        """Load task-specific configuration"""
        try:
            self.config = JsonFileHandler.load(log_path="src/config/task_config/unloader_task_config.json")
        except Exception as e:
            self.logger.warning(f"Config file not found, using defaults: {e}")
            self.config = {
                "chatroom_list": ["김지희 (Jihee Kim)"],
                "image_extensions": [".jpg", ".jpeg", ".png", ".bmp", ".gif"]
            }
    
    def __str__(self):
        return "Unloader Task"
    
    def on_send_photo(self, file_paths: list):
        """Batch callback - enqueue photos for sequential processing."""
        if not file_paths:
            self.logger.warning("No files provided")
            return

        self._ensure_worker_started()

        # Group by device (folder name). This handles mixed-device batches safely.
        grouped: dict[str, list[str]] = {}
        for file_path in file_paths:
            try:
                device = os.path.basename(os.path.dirname(file_path))
                grouped.setdefault(device, []).append(file_path)
            except Exception as e:
                self.logger.error(f"Error grouping file path '{file_path}': {e}")

        for device, device_files in grouped.items():
            self._work_queue.put((device, device_files))

        self.logger.info(
            f"Queued {len(file_paths)} photos across {len(grouped)} device(s). Queue size={self._work_queue.qsize()}"
        )

    def _ensure_worker_started(self):
        if self._worker_thread and self._worker_thread.is_alive():
            return

        self._stop_event.clear()
        self._worker_thread = threading.Thread(
            target=self._worker_loop,
            name="UnloaderTaskWorker",
            daemon=True,
        )
        self._worker_thread.start()
        self.logger.info("UnloaderTask worker started")

    def _worker_loop(self):
        while not self._stop_event.is_set():
            try:
                device, file_paths = self._work_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            try:
                self._process_device_batch(device, file_paths)
            except Exception as e:
                self.logger.error(f"Worker failed processing device '{device}': {e}")
            finally:
                self._work_queue.task_done()

    def _process_device_batch(self, device: str, file_paths: list[str]):
        """Actual processing logic for one device batch (runs in worker thread)."""
        if not file_paths:
            return

        self.logger.info(f"Processing device '{device}' batch: {len(file_paths)} photos")
        time.sleep(3)

        successful = 0
        failed = 0
        valid_files: list[str] = []

        # Validate all files first
        for file_path in file_paths:
            try:
                if not os.path.exists(file_path):
                    self.logger.warning(f"File not found: {file_path}")
                    failed += 1
                    continue

                if not self._is_valid_image(file_path):
                    self.logger.warning(f"Invalid image: {file_path}")
                    failed += 1
                    continue

                valid_files.append(file_path)

            except Exception as e:
                self.logger.error(f"Error validating {file_path}: {e}")
                failed += 1

        # Send all valid files at once
        if valid_files:
            try:
                # Get list of files before sending (to detect new files)
                files_before = set(self._get_device_files(device))

                self.logger.info("📤 Sending to KakaoTalk...")
                kakao_sender = KakoSenderService()
                send_result = kakao_sender.send_kakao_image(
                    image_path=device,
                    chatroom_list=self.config.get("chatroom_list", []),
                )

                # Only backup if sending was SUCCESSFUL
                if not send_result:
                    self.logger.error("❌ KakaoTalk send failed - files NOT backed up (will retry next batch)")
                    failed += len(valid_files)
                    return

                # Check for new files added during sending
                files_after = set(self._get_device_files(device))
                new_files = files_after - files_before

                if new_files:
                    self.logger.warning(
                        f"⚠️  {len(new_files)} new files received during sending - will be picked up by next batch"
                    )

                # Backup all sent files (only after successful send)
                for file_path in valid_files:
                    self._backup_file(device, file_path)
                    self.logger.info(f"✅ Backed up: {os.path.basename(file_path)}")

                successful = len(valid_files)
                self.logger.info(f"✅ Sent {len(valid_files)} photos to KakaoTalk")

            except Exception as e:
                self.logger.error(f"Error sending photos: {e}")
                failed += len(valid_files)

        self.logger.info(f"Batch complete ({device}): {successful} sent, {failed} failed")
    
    def _get_device_files(self, device: str) -> list:
        """Get all image files in device folder"""
        device_dir = Path(__file__).parent.parent.parent / "Unloader_Pic" / device
        if not device_dir.exists():
            return []
        
        image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.gif'}
        return [
            str(f) for f in device_dir.iterdir() 
            if f.suffix.lower() in image_extensions
        ]
    
    def _is_valid_image(self, file_path: str) -> bool:
        """Check if file is valid image"""
        valid_extensions = self.config.get("image_extensions", [".jpg", ".jpeg", ".png", ".bmp", ".gif"])
        _, ext = os.path.splitext(file_path)
        return ext.lower() in valid_extensions
    
    def _backup_file(self, device: str, file_path: str):
        """Backup file with date structure and delete original"""
        try:
            now = datetime.now()
            backup_dir = os.path.join(self.backup_root, device, now.strftime("%Y-%m"), now.strftime("%d"))
            os.makedirs(backup_dir, exist_ok=True)
            
            filename = os.path.basename(file_path)
            
            # Add timestamp to filename to keep all copies in backup
            name, ext = os.path.splitext(filename)
            timestamp = now.strftime("%H%M%S")
            backup_filename = f"{name}_{timestamp}{ext}"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # Copy file to backup
            shutil.copy2(file_path, backup_path)
            self.logger.info(f"✅ Backup saved: {backup_path}")
            
            # Delete original from Unloader_Pic
            os.remove(file_path)
            self.logger.info(f"🗑️  Deleted original: {file_path}")
            
        except Exception as e:
            self.logger.error(f"Error backing up file: {e}")
    
    def execute_sequence(self):
        """Initialize the task"""
        try:
            self.logger.info("Unloader Task ready")
            self.load_config()
            self._ensure_worker_started()
        except Exception as e:
            raise TaskException("UnloaderTask Error", e)
    
    def stop(self):
        """Stop the task"""
        try:
            self._stop_event.set()
            if self._worker_thread and self._worker_thread.is_alive():
                self._worker_thread.join(timeout=2)
        except Exception as e:
            self.logger.warning(f"Error stopping worker: {e}")
        self.logger.info("Unloader Task stopped")


if __name__ == "__main__":
    os.chdir(Path(__file__).parent.parent.parent)
    task = UnloaderTask()
    task.execute_sequence()

