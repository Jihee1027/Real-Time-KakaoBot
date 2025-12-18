from src.services.file_handler.json_file_handler import JsonFileHandler
from src.exceptions.exception import DataSaverServiceException

class ReportDataSaver:
    @staticmethod
    def save_report_data(report_data: dict, save_path: str):
        """
        Save report data as a JSON file.
        """
        file_handler = JsonFileHandler
        file_handler.save(json_data = report_data, log_path = save_path)
    
    @staticmethod
    def load_report_data(file_path:str):
        """
        Load report data from a JSON file.
        """
        file_handler = JsonFileHandler
        return file_handler.load(log_path = file_path)
    
if __name__ == "__main__":
    # Example usage
    saver = ReportDataSaver(save_path="report_data.json")
    sample_data = {"report": "This is a sample report."}
    saver.save_report_data(report_data=sample_data, filename="report_data.json")