from imap_tools import MailBox, AND
from src.services.file_handler.json_file_handler import JsonFileHandler
from src.exceptions.exception import EmailException

from src.utils.appwide_logger import get_logger


import json

from datetime import datetime, timezone
from zoneinfo import ZoneInfo



class EmailFetcher:
    def __init__(self):
        self.config = None
        self.logger = get_logger(__name__)
        
    def _load_config(self):
        # Load task-specific configuration here
        try:
            appwide_config = JsonFileHandler.load(log_path="src/config/appwide_config.json")
            self.config = appwide_config["email_fetcher_config"]
            self.logger.debug(f"EmailFetcher configuration loaded: {self.config}")
        except Exception as e:
            raise EmailException("Failed to load email fetcher configuration", e)
            
    def get_email_by_subject(self, subject, sender : str = None) -> dict:
        """
        Get the latest email from inbox by subject.\n
        Return type is : {"subject": msg.subject, "text": msg.text, "attachment": attachment, "email_timestamp": email_timestamp}
        """
        try:
            self._load_config()
            with MailBox(self.config["server"]).login(self.config["email"], self.config["password"]) as mailbox:
                criteria = AND(from_=sender if not sender else sender, subject=subject)
                messages = mailbox.fetch(criteria, limit=1, reverse=True)
                
                for msg in messages:
                    # Returns dict with subject, text, and attachments
                    # Put subject, text first and then see if there are any JSON attachments.
                    # There should only be one JSON attachment.
                    attachment = None
                    for att in msg.attachments:
                        if att.filename.endswith('.json'):
                            try:
                                payload = att.payload.decode('utf-8', errors='ignore')
                                attachment = json.loads(payload)
                            except:
                                raise EmailException("Failed to decode JSON attachment")
                    
                    # Convert email date to ISO format string
                    # eastern = timezone('US/Eastern')
                    get_logger(__name__).debug(f"msg.date : {msg.date.astimezone(tz=ZoneInfo('US/Eastern')).strftime('%Y-%m-%d %H:%M:%S')}")
                    email_timestamp = msg.date.astimezone(tz=ZoneInfo('US/Eastern')).strftime('%Y-%m-%d %H:%M:%S') if msg.date else None
                    
                    self.logger.debug(f"Email fetched with subject: {msg.subject}")
                    return {
                        "subject": msg.subject, 
                        "text": msg.text, 
                        "attachment": attachment,
                        "email_timestamp": email_timestamp
                    }
                    
            raise EmailException("No email found with the specified subject")
        except Exception as e:
            raise EmailException(f"EmailFetcher : Error getting email", e)
        
        
if __name__ == "__main__":
    # Example usage
    pass

