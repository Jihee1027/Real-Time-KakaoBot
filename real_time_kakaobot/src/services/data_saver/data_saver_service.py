from src.services.data_saver.source.report_data_saver import ReportDataSaver
from src.exceptions.exception import DataSaverServiceException

class DataSaverService:
    def __init__(self, file_path: str = None):
        self.file_path = file_path

    def save_json_data(self, data: dict) -> None:
        # Logic to save data to the specified destination
        try:
            ReportDataSaver.save_report_data(report_data=data, save_path=self.file_path)
        except Exception as e:
            raise DataSaverServiceException("DataSaverService Error : Error saving JSON data", e)
    
    def load_json_data(self) -> dict:
        # Logic to load data from the specified file_path
        try:
            return ReportDataSaver.load_report_data(file_path=self.file_path)
        except Exception as e:
            raise DataSaverServiceException("DataSaverService Error : Error loading JSON data", e)