from src.services.data_validator.source.report_validator import ReportComparsionValidator

class DataValidatorService:
    def __init__(self):
        pass

    def is_report_valid(self, new_data: dict, existing_data: dict) -> bool:
        # Use ReportComparsionValidator to check if the new report data is valid
        return ReportComparsionValidator.is_timestamp_valid(previous_data=existing_data, json_data=new_data)