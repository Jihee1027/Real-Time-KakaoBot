from src.services.data_fetcher.sources.email_fetcher import EmailFetcher
from src.services.data_fetcher.sources.firebase_fetcher import FirebaseFetcher
from src.utils.appwide_logger import get_logger
from src.exceptions.exception import DataFetchServiceException

class DataFetchService:
    def __init__(self):
        self.logger = get_logger(__name__)
        
    def fetch_email_data(self, subject, sender : str = None) -> dict:
        try:
            emailFetcher = EmailFetcher()
            return emailFetcher.get_email_by_subject(subject, sender)
        except Exception as e:
            raise DataFetchServiceException(f"DataFetchService Error : Failed to fetch email data", e)

    def fetch_fireabase_data(self, query: str | None = None) -> dict:
        # Implement data fetching logic here
        try:
            firebase_fetcher = FirebaseFetcher()
            raise NotImplementedError("Firebase fetching not implemented yet.")
        except Exception as e:
            raise DataFetchServiceException(f"Failed to fetch firebase data", e)
    

if __name__ == "__main__":
    # Example usage
    try:
        logger = get_logger(__name__)
        data_service = DataFetchService()
        email_data = data_service.fetch_email_data(subject="Notching Summary", sender="jihol@lgensol.com")
        logger.info(f"Fetched Email Data: {email_data}")
    except Exception as e:
        print(f"Error in DataFetchService: \n{e}")