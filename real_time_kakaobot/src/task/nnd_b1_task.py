import sys
from pathlib import Path

# Add parent directory to path for imports to work when running script directly
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.task.interface import ITask
from src.exceptions.exception import TaskException

from src.services.data_fetcher.data_fetch_service import DataFetchService
from src.services.data_transformer.data_transformer_service import DataTransformerService
from src.services.data_saver.data_saver_service import DataSaverService
from src.services.data_validator.data_validator_service import DataValidatorService
from src.services.data_formatter.data_formatter_service import DataFormatterService
from src.services.kakao_sender.kakao_sender_service import KakoSenderService

from src.utils.appwide_logger import get_logger
from src.services.file_handler.json_file_handler import JsonFileHandler
from src.services.file_handler.processed_email_handler import ProcessedEmailHandler

class NndB1Task(ITask):
    def __init__(self):
        self.logger = get_logger(__name__)
        self._config = {}
    
    def load_config(self):
        # Load task-specific configuration here
        try:
            self.config = JsonFileHandler.load(log_path="src/config/task_config/nnd_b1_task_config.json")
        except Exception as e:
            raise TaskException("Error loading configuration", e)
        
    def __str__(self):
        return "NND B1 Task"
    
    def _sequence(self):
        self.load_config()
        
        # Initialize services
        data_fetch_service = DataFetchService()
        data_transformer_service = DataTransformerService()
        data_saver_service = DataSaverService(file_path=self.config.get("file_path","src/previous_json/nnd_b1_data.json"))
        processed_email_handler = ProcessedEmailHandler()
        
        # Data Fetching Section. Used to fetch email data
        # Get email data  
        email_data = data_fetch_service.fetch_email_data(subject=self.config.get("email_subject","NND B1 production report"))
        self.logger.debug(f"Fetched Email Data: {email_data['subject']}")
        self.logger.info(f"1. Email fetched with timestamp: {email_data['email_timestamp']}")
        
        # Check if this email has already been processed
        if processed_email_handler.is_email_processed("nnd_b1", email_data['email_timestamp']):
            self.logger.info(f"Email already processed. Skipping to avoid duplicates.")
            return
        
        # Data Transformation Section. Used to transform email data to JSON
        # Transform email data to JSON
        try:
            json_data = data_transformer_service.transform_email_data(email_data=email_data)
            self.logger.debug(f"Transformed JSON Data: {json_data['email_timestamp']}")
            self.logger.info(f"2. JSON data transformed with timestamp: {json_data['email_timestamp']}")
        except Exception as e:
            # If transformation fails (no JSON attachment), use existing data
            self.logger.warning(f"Failed to transform new email data: {e}. Using existing data instead.")
            existing_data = data_saver_service.load_json_data()
            if not existing_data:
                raise TaskException("Cannot transform email data and no existing data found")
            json_data = existing_data
            self.logger.info(f"2. Using existing JSON data with timestamp: {json_data.get('email_timestamp')}")
        
        # Data Saving Section. Used to save and load previous JSON data for comparison
        # Load existing data from file
        existing_data = data_saver_service.load_json_data()
        if not existing_data:
            raise TaskException("No existing data found in nnd_b1_data.json")
        self.logger.debug(f"Loaded Existing Data: {existing_data.get('email_timestamp')}")
        self.logger.info(f"3. Existing JSON data loaded with timestamp: {existing_data.get('email_timestamp')}")
        
        # Data Verification Section. 
        # Used to compare new JSON data with existing JSON data and decide whether to send or not
        data_validator_service = DataValidatorService()
        is_valid = data_validator_service.is_report_valid(new_data=json_data, existing_data=existing_data)
        self.logger.debug(f"Is New Data Valid? : {is_valid}")
        self.logger.info(f"4. Data validation result: {'Valid new data found' if is_valid else 'No valid new data'}")
        
        # To be implemented:
        # if not is_valid:
        #     self.logger.warning("No valid new data to process. Exiting task sequence.") 
        #     return
        
        # Data Formatting and Report Generation Section.
        data_formatter_service = DataFormatterService
        report = data_formatter_service.format_nnd_b1_report(current_data=json_data, prev_data=existing_data, num_of_equipment=self.config.get("num_of_equipment",6), total_target=self.config.get("total_target",69100))
        self.logger.debug(f"Generated Report: {report}")
        self.logger.info("5. Report formatted successfully.")
        
        # Now save the new JSON data for next comparison
        data_saver_service.save_json_data(data=json_data)
        self.logger.debug("Saved new JSON data for future comparisons.")
        self.logger.info("6. New JSON data saved successfully.")
        
        # Kakao Message Sending Section.
        # Used to send Kakao message if new data is valid
        kakao_sender_service = KakoSenderService
        
        # Cathode
        if "cathode_chatroom_list" not in self.config:
            raise TaskException("Cathode chatroom list not found in configuration")
        kakao_sender_service.send_kakao_message(message=report["cathode"], chatroom_list=self.config["cathode_chatroom_list"])
        # Anode
        if "anode_chatroom_list" not in self.config:
            raise TaskException("Anode chatroom list not found in configuration")
        kakao_sender_service.send_kakao_message(message=report["anode"], chatroom_list=self.config["anode_chatroom_list"])
        
        # Total
        if "total_chatroom_list" not in self.config:
            raise TaskException("Total chatroom list not found in configuration")
        kakao_sender_service.send_kakao_message(message=report["total"], chatroom_list=self.config["total_chatroom_list"])
        
        self.logger.info("7. Kakao messages sent successfully.")
        
        # Mark this email as processed to avoid duplicates in future runs
        processed_email_handler.mark_email_as_processed(
            task_name="nnd_b1",
            email_subject=email_data['subject'],
            email_timestamp=email_data['email_timestamp']
        )
        self.logger.info("8. Email marked as processed.")
        
        
    def execute_sequence(self):
        try:
            self.logger.info("Executing NNDB1 Task Sequence")
            self._sequence()
            self.logger.info("Exiting NNDB1 Task Sequence")
        except Exception as e:
            raise TaskException("NNDB1Task Error : Error during execute_sequence", e)
        
    
if __name__ == "__main__":
    import os
    # Change working directory to project root
    os.chdir(Path(__file__).parent.parent.parent)
    task = NndB1Task()
    task.execute_sequence()
    