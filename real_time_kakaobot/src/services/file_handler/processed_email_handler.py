import json
from pathlib import Path
from src.utils.appwide_logger import get_logger

class ProcessedEmailHandler:
    """Handle tracking of processed emails to avoid duplicates"""
    
    # All task names that should be tracked
    ALL_TASKS = ["bobbin", "coater_b1", "coater_b2", "nnd_b1", "nnd_b2", "rollpress"]
    
    def __init__(self, file_path: str = "src/previous_json/processed_email.json"):
        self.file_path = file_path
        self.logger = get_logger(__name__)
    
    def load_processed_emails(self) -> dict:
        """Load processed emails from file"""
        try:
            path = Path(self.file_path)
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {"processed_emails": []}
        except Exception as e:
            self.logger.error(f"Error loading processed emails: {e}")
            return {"processed_emails": []}
    
    def is_email_processed(self, task_name: str, email_timestamp: str) -> bool:
        """Check if email with given timestamp has been processed for this task"""
        data = self.load_processed_emails()
        processed_list = data.get("processed_emails", [])
        
        for entry in processed_list:
            if entry.get("task") == task_name and entry.get("email_timestamp") == email_timestamp:
                self.logger.info(f"Email already processed for {task_name}: {email_timestamp}")
                return True
        
        return False
    
    def mark_email_as_processed(self, task_name: str, email_subject: str, email_timestamp: str) -> None:
        """Mark email as processed and check if all tasks are done"""
        from datetime import datetime
        
        data = self.load_processed_emails()
        processed_list = data.get("processed_emails", [])
        
        # Check if already exists
        for entry in processed_list:
            if entry.get("task") == task_name and entry.get("email_timestamp") == email_timestamp:
                self.logger.debug(f"Email already marked as processed: {task_name} - {email_timestamp}")
                return
        
        # Add new entry
        new_entry = {
            "task": task_name,
            "email_subject": email_subject,
            "email_timestamp": email_timestamp,
            "processed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        processed_list.append(new_entry)
        data["processed_emails"] = processed_list
        
        # Save to file
        try:
            path = Path(self.file_path)
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            self.logger.info(f"Email marked as processed: {task_name} - {email_timestamp}")
            
            # Check if all tasks have processed this email timestamp
            self._check_and_cleanup_if_all_processed(email_timestamp, processed_list)
        except Exception as e:
            self.logger.error(f"Error saving processed email: {e}")
    
    def _check_and_cleanup_if_all_processed(self, email_timestamp: str, processed_list: list) -> None:
        """Check if all tasks have processed the same email timestamp, and cleanup old entries if so"""
        # Get all entries for this specific email timestamp
        entries_for_timestamp = [e for e in processed_list if e.get("email_timestamp") == email_timestamp]
        tasks_for_timestamp = {e.get("task") for e in entries_for_timestamp}
        
        # Check if all tasks have processed this timestamp
        if tasks_for_timestamp == set(self.ALL_TASKS):
            self.logger.info(f"All tasks have processed email timestamp {email_timestamp}. Keeping only newest entry per task.")
            
            # Keep only the newest entry for each task by comparing processed_at timestamp
            task_latest = {}
            for entry in processed_list:
                task = entry.get("task")
                # Keep the entry with the LATEST (most recent) processed_at time
                if task not in task_latest:
                    task_latest[task] = entry
                else:
                    # Compare processed_at timestamps, keep the newer one
                    current_time = entry.get("processed_at", "")
                    latest_time = task_latest[task].get("processed_at", "")
                    if current_time > latest_time:  # Lexicographic comparison works for ISO format timestamps
                        task_latest[task] = entry
            
            # Create new list with only the latest entries (one per task)
            new_list = list(task_latest.values())
            
            # Save the cleaned up list
            try:
                data = {"processed_emails": new_list}
                path = Path(self.file_path)
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                self.logger.info(f"Cleaned up processed emails. Keeping {len(new_list)} newest entries (one per task, based on processed_at timestamp).")
            except Exception as e:
                self.logger.error(f"Error cleaning up processed emails: {e}")
    
    def get_processed_emails_for_task(self, task_name: str) -> list:
        """Get all processed emails for a specific task"""
        data = self.load_processed_emails()
        processed_list = data.get("processed_emails", [])
        
        return [entry for entry in processed_list if entry.get("task") == task_name]

