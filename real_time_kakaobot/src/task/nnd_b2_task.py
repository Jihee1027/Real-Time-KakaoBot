import sys
from pathlib import Path

# Add parent directory to path for imports to work when running script directly
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.task.interface import ITask
from src.exceptions.exception import TaskException

from src.services.data_fetcher.data_fetch_service import DataFetchService
from src.services.data_transformer.data_transformer_service import DataTransformerService
from src.services.data_saver.data_saver_service import DataSaverService
from src.services.data_formatter.data_formatter_service import DataFormatterService
from src.services.kakao_sender.kakao_sender_service import KakoSenderService

from src.utils.appwide_logger import get_logger
from src.services.file_handler.json_file_handler import JsonFileHandler
from src.services.file_handler.processed_email_handler import ProcessedEmailHandler

class NndB2Task(ITask):
    def __init__(self):
        self.logger = get_logger(__name__)
        self._config = {}
    
    def load_config(self):
        # Load task-specific configuration here
        try:
            self.config = JsonFileHandler.load(log_path="src/config/task_config/nnd_b2_task_config.json")
        except Exception as e:
            raise TaskException("Error loading configuration", e)
        
    def __str__(self):
        return "NND B2 Task"
    
    def _sequence(self):
        self.load_config()
        
        # Initialize services
        data_fetch_service = DataFetchService()
        data_transformer_service = DataTransformerService()
        data_saver_service = DataSaverService(file_path=self.config.get("file_path","src/previous_json/nnd_b2_data.json"))
        processed_email_handler = ProcessedEmailHandler()
        
        # Data Fetching Section. Used to fetch email data
        # Get email data  
        email_data = data_fetch_service.fetch_email_data(subject=self.config.get("email_subject","[Auto] Notching Summary"))
        self.logger.debug(f"Fetched Email Data: {email_data['subject']}")
        self.logger.info(f"1. Email fetched with timestamp: {email_data['email_timestamp']}")
        
        # Check if this email has already been processed
        if processed_email_handler.is_email_processed("nnd_b2", email_data['email_timestamp']):
            self.logger.info(f"Email already processed. Skipping to avoid duplicates.")
            return
        
        # Data Transformation Section. Used to transform email data to JSON
        # Check if email has JSON attachment or text format
        has_json_attachment = email_data.get("attachment") is not None
        
        json_data = None
        transformation_success = False
        try:
            json_data = data_transformer_service.transform_email_data(email_data=email_data)
            self.logger.debug(f"Transformed JSON Data: {json_data['email_timestamp']}")
            
            # Log which format was processed
            if has_json_attachment:
                self.logger.info(f"2. JSON attachment found and transformed with timestamp: {json_data['email_timestamp']}")
            else:
                self.logger.info(f"2. Text content parsed and transformed to JSON with timestamp: {json_data['email_timestamp']}")
            
            transformation_success = True
        except Exception as e:
            # If transformation fails, do not proceed with sending messages
            self.logger.error(f"Failed to transform email data to JSON: {e}")
            raise TaskException(f"Cannot transform email data to JSON. Not sending messages. Error: {e}")
        
        # Validate that we have json_data
        if not json_data:
            raise TaskException("No JSON data available after transformation attempt")
        
        # Load existing data for comparison with last saved data
        prev_data = data_saver_service.load_json_data()
        if not prev_data:
            self.logger.warning("No existing data found to compare with. Using current data as baseline.")
            prev_data = json_data
        
        # Data Formatting and Report Generation Section.
        # Compare current email data with the last saved data (not the email's internal previous data)
        data_formatter_service = DataFormatterService
        report = data_formatter_service.format_nnd_b2_report(current_data=json_data, prev_data=prev_data, num_of_equipment=self.config.get("num_of_equipment",14), total_target=self.config.get("total_target",69100))
        self.logger.debug(f"Generated Report: {report}")
        self.logger.info("3. Report formatted successfully.")
        
        # Save the new data for next comparison
        data_saver_service.save_json_data(data=json_data)
        self.logger.info("4. New JSON data saved for next comparison.")
        
        # Kakao Message Sending Section.
        # Used to send Kakao message
        kakao_sender_service = KakoSenderService()
        
        # Send all messages without cleanup between them
        # Cathode
        if "cathode_chatroom_list" not in self.config:
            raise TaskException("Cathode chatroom list not found in configuration")
        kakao_sender_service.send_multiple_messages([
            (report["cathode"], self.config["cathode_chatroom_list"]),
            (report["anode"], self.config["anode_chatroom_list"]),
            (report["total"], self.config["total_chatroom_list"])
        ])
        
        self.logger.info("5. Kakao messages sent successfully.")
        
        # Mark this email as processed to avoid duplicates in future runs
        processed_email_handler.mark_email_as_processed(
            task_name="nnd_b2",
            email_subject=email_data['subject'],
            email_timestamp=email_data['email_timestamp']
        )
        self.logger.info("6. Email marked as processed.")
        
        
    def execute_sequence(self):
        try:
            self.logger.info("Executing NNDB2 Task Sequence")
            self._sequence()
            self.logger.info("Exiting NNDB2 Task Sequence")
        except Exception as e:
            raise TaskException("NNDB2Task Error : Error during execute_sequence", e)
        
    
if __name__ == "__main__":
    import os
    # Change working directory to project root
    os.chdir(Path(__file__).parent.parent.parent)
    task = NndB2Task()
    task.execute_sequence()
