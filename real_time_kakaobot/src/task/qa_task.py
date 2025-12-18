import sys
from pathlib import Path

"""
QA Task - Filter email JSON and prepare QA messages
- Filters for first_flag == "Y" and prod_name contains "Notched"
- Extracts line_name and all_lot_id
- Creates JSON for sending to NND B2 (Cathode/Anode)
"""
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import json
from pathlib import Path
from datetime import datetime

from src.task.interface import ITask
from src.exceptions.exception import TaskException
from src.utils.appwide_logger import get_logger
from src.services.kakao_sender.kakao_sender_service import KakoSenderService
from src.services.data_formatter.text_generator.report.qa_message_formatter import QAMessageFormatter
from src.services.file_handler.json_file_handler import JsonFileHandler
from src.services.file_handler.processed_email_handler import ProcessedEmailHandler
from src.services.data_fetcher.data_fetch_service import DataFetchService
from src.services.data_transformer.data_transformer_service import DataTransformerService


class QATask(ITask):
    """QA Task to monitor and send inspection results"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.processed_lots = set()  # Track processed lot IDs
        self._config = {}
    
    def __str__(self):
        return "QA Task"
    
    def load_config(self):
        """Load QA task configuration"""
        try:
            self._config = JsonFileHandler.load(log_path="src/config/task_config/qa_task_config.json")
            self.logger.info(f"✅ QA Task config loaded")
        except Exception as e:
            raise TaskException("Error loading QA configuration", e)
    
    def process_email_data(self, email_json_data: dict) -> dict:
        """
        Filter email JSON for QA items
        
        Criteria:
        - first_flag == "Y"
        - prod_name contains "Notched"
        
        Returns: dict with cathode and anode items
        """
        qa_items = {
            "cathode": [],
            "anode": [],
            "timestamp": datetime.now().isoformat(),
            "total": 0
        }
        
        try:
            content = email_json_data.get("content", [])
            self.logger.debug(f"Processing {len(content)} items from email data")
            
            for idx, item in enumerate(content):
                # Debug first few items
                if idx < 3:
                    self.logger.debug(f"Item {idx}: first_flag={item.get('first_flag')}, prod_name={item.get('prod_name')}, line_name={item.get('line_name')}")
                
                # Check first_flag == "Y"
                if item.get("first_flag") != "Y":
                    continue
                
                # Check if product name contains "Notched"
                prod_name = item.get("prod_name", "").lower()
                if "notched" not in prod_name:
                    continue
                
                # Extract required fields
                lot_id = item.get("all_lot_id")
                line_name = item.get("line_name")
                equipment_name = item.get("equipment_name", "")
                
                if not lot_id:
                    continue
                
                # Skip if already processed
                if lot_id in self.processed_lots:
                    self.logger.debug(f"Skipping already processed lot: {lot_id}")
                    continue
                
                # Create QA item
                qa_item = {
                    "lot_id": lot_id,
                    "line_name": line_name,
                    "equipment_name": equipment_name,
                    "prod_name": item.get("prod_name"),
                    "prod_id": item.get("prod_id"),
                    "model_id": item.get("model_id"),
                    "wip_date": item.get("wip_date"),
                    "shop_name": item.get("shop_name"),
                    "plant_name": item.get("plant_name")
                }
                
                # Categorize by equipment type (Cathode or Anode)
                # Equipment name: NND (A) = Anode, NND (C) = Cathode
                if "(C)" in equipment_name:
                    qa_items["cathode"].append(qa_item)
                    self.logger.info(f"✅ Cathode QA item: {lot_id}")
                elif "(A)" in equipment_name:
                    qa_items["anode"].append(qa_item)
                    self.logger.info(f"✅ Anode QA item: {lot_id}")
                else:
                    self.logger.warning(f"Unknown equipment type: {equipment_name} - skipping {lot_id}")
                
                self.processed_lots.add(lot_id)
                qa_items["total"] += 1
            
            if qa_items["total"] == 0:
                self.logger.info("No QA items found matching criteria")
            
            return qa_items
            
        except Exception as e:
            self.logger.error(f"Error processing email data: {e}")
            return qa_items
    
    def save_qa_data(self, qa_items: dict, output_path: str = None) -> str:
        """Save QA data to JSON file"""
        try:
            if output_path is None:
                # Default output path
                output_dir = Path(__file__).parent.parent.parent / "previous_json"
                output_dir.mkdir(exist_ok=True)
                output_path = output_dir / f"qa_items_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            else:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(qa_items, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ QA data saved: {output_path}")
            print(f"✅ QA data saved: {output_path}")
            
            return str(output_path)
            
        except Exception as e:
            self.logger.error(f"Error saving QA data: {e}")
            return None
    
    def send_qa_messages(self, qa_items: dict, chatroom_list: list = None):
        """
        Send QA items to respective chatrooms
        - Cathode → NND B2 Cathode chatroom
        - Anode → NND B2 Anode chatroom
        """
        try:
            service = KakoSenderService()
            formatter = QAMessageFormatter()
            
            # Get messages using formatter
            cathode_msg, anode_msg = formatter.format_combined_message(qa_items)
            
            # Prepare messages to send
            messages_to_send = []
            
            # Add Cathode items if any
            if cathode_msg and qa_items.get("cathode"):
                self.logger.info(f"📤 Sending {len(qa_items['cathode'])} Cathode QA items")
                print(f"\n{cathode_msg}")
                cathode_chatroom_list = self._config.get("cathode_chatroom_list", ["NND (B2) Cathode"])
                messages_to_send.append((cathode_msg, cathode_chatroom_list))
            
            # Add Anode items if any
            if anode_msg and qa_items.get("anode"):
                self.logger.info(f"📤 Sending {len(qa_items['anode'])} Anode QA items")
                print(f"\n{anode_msg}")
                anode_chatroom_list = self._config.get("anode_chatroom_list", ["NND (B2) Anode"])
                messages_to_send.append((anode_msg, anode_chatroom_list))
            
            # Send all messages and cleanup at the end
            if messages_to_send:
                service.send_multiple_messages(messages_to_send)
            
        except Exception as e:
            self.logger.error(f"Error sending QA messages: {e}")
    
    def _sequence(self):
        """Main sequence for QA task execution"""
        self.load_config()
        
        # Initialize services
        data_fetch_service = DataFetchService()
        data_transformer_service = DataTransformerService()
        processed_email_handler = ProcessedEmailHandler()
        
        # 1. Fetch email data
        email_subject = self._config.get("email_subject", "QA Sample Lot")
        self.logger.info(f"Looking for email with subject: {email_subject}")
        email_data = data_fetch_service.fetch_email_data(subject=email_subject)
        self.logger.info(f"1. Email fetched with timestamp: {email_data['email_timestamp']}")
        
        # 2. Check if this email has already been processed
        if processed_email_handler.is_email_processed("qa", email_data['email_timestamp']):
            self.logger.info(f"Email already processed. Skipping to avoid duplicates.")
            return
        
        # 3. Transform email to JSON
        json_data = data_transformer_service.transform_email_data(email_data=email_data)
        self.logger.info(f"2. Email transformed to JSON")
        self.logger.debug(f"Content length: {len(json_data.get('content', []))}")
        
        # 4. Process QA items (filter and categorize)
        qa_items = self.process_email_data(json_data)
        self.logger.info(f"3. Processed {qa_items['total']} QA items (Cathode: {len(qa_items['cathode'])}, Anode: {len(qa_items['anode'])})")
        
        # 5. Save QA data
        output_path = self.save_qa_data(qa_items)
        self.logger.info(f"4. QA data saved to {output_path}")
        
        # 6. Send messages to KakaoTalk (only if there are items)
        if qa_items['total'] > 0:
            self.send_qa_messages(qa_items)
            self.logger.info("5. Kakao messages sent successfully.")
        else:
            self.logger.info("5. No QA items to send, skipping Kakao messages.")
        
        # 7. Mark email as processed
        processed_email_handler.mark_email_as_processed(
            task_name="qa",
            email_subject=email_data['subject'],
            email_timestamp=email_data['email_timestamp']
        )
        self.logger.info("6. Email marked as processed.")
    
    def execute_sequence(self):
        """Execute QA task sequence"""
        try:
            self.logger.info("Executing QA Task Sequence")
            self._sequence()
            self.logger.info("Exiting QA Task Sequence")
        except Exception as e:
            raise TaskException("QA Task Error: Error during execute_sequence", e)


if __name__ == "__main__":
    import os
    # Change working directory to project root
    os.chdir(Path(__file__).parent.parent.parent)
    task = QATask()
    task.execute_sequence()
