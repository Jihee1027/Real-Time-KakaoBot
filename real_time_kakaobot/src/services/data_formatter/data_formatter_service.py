from src.exceptions.exception import DataFormatterServiceException
from src.services.data_formatter.text_generator.report.nnd_b1_report_formatter import NNDB1ReportFormatter
from src.services.data_formatter.text_generator.report.nnd_b2_report_formatter import NNDB2ReportFormatter
from src.services.data_formatter.text_generator.report.rollpress_formatter import RollpressReportFormatter
from src.services.data_formatter.text_generator.report.bobbin_formatter import BobbinReportFormatter
from src.services.data_formatter.text_generator.report.coater_b1_formatter import CoaterB1ReportFormatter
from src.services.data_formatter.text_generator.report.coater_b2_formatter import CoaterB2ReportFormatter
from src.utils.appwide_logger import get_logger        

class DataFormatterService:
    @staticmethod
    def format_nnd_b1_report(current_data: dict, prev_data: dict, num_of_equipment: int = 6, total_target: int = 69100) -> dict:
        '''
        Returns formatted report as dict with keys 'cathode', 'anode', and 'total'
        '''
        try:
            logger = get_logger(__name__)
            # Note: num_of_equipment is ignored since the new formatter auto-detects equipment
            formatter = NNDB1ReportFormatter(current_data=current_data, prev_data=prev_data, total_target=total_target)
            report = formatter.format_report()
            return report
        except Exception as e:
            raise DataFormatterServiceException("Error formatting NND B1 report", e)
    
    @staticmethod
    def format_nnd_b2_report(current_data: dict, prev_data: dict, num_of_equipment: int = 6, total_target: int = 69100) -> dict:
        '''
        Returns formatted report as dict with keys 'cathode', 'anode', and 'total'
        '''
        try:
            logger = get_logger(__name__)
            formatter = NNDB2ReportFormatter(current_data=current_data, prev_data=prev_data, total_target=total_target)
            report = formatter.format_report()
            return report
        except Exception as e:
            raise DataFormatterServiceException("Error formatting NND B2 report", e)
    
    @staticmethod
    def format_rollpress_report(current_data: dict, prev_data: dict, total_target: int = 69100) -> dict:
        '''
        Returns formatted report as dict with key 'total'
        '''
        try:
            logger = get_logger(__name__)
            formatter = RollpressReportFormatter(current_data=current_data, prev_data=prev_data, total_target=total_target)
            report = formatter.format_report()
            return report
        except Exception as e:
            raise DataFormatterServiceException("Error formatting Rollpress report", e)
    
    @staticmethod
    def format_bobbin_report(current_data: dict, prev_data: dict) -> dict:
        '''
        Returns formatted report as dict with key 'total'
        '''
        try:
            logger = get_logger(__name__)
            formatter = BobbinReportFormatter(current_data=current_data, prev_data=prev_data)
            report = formatter.format_report()
            return report
        except Exception as e:
            raise DataFormatterServiceException("Error formatting Bobbin report", e)
    
    @staticmethod
    def format_coater_b1_report(current_data: dict, prev_data: dict, total_target: int = 26500) -> dict:
        '''
        Returns formatted report as dict with keys 'cathode', 'anode', and 'total'
        '''
        try:
            logger = get_logger(__name__)
            formatter = CoaterB1ReportFormatter(current_data=current_data, prev_data=prev_data, total_target=total_target)
            report = formatter.format_report()
            return report
        except Exception as e:
            raise DataFormatterServiceException("Error formatting Coater B1 report", e)
    
    @staticmethod
    def format_coater_b2_report(current_data: dict, prev_data: dict, total_target: int = 26500) -> dict:
        '''
        Returns formatted report as dict with keys 'cathode', 'anode', and 'total'
        '''
        try:
            logger = get_logger(__name__)
            formatter = CoaterB2ReportFormatter(current_data=current_data, prev_data=prev_data, total_target=total_target)
            report = formatter.format_report()
            return report
        except Exception as e:
            raise DataFormatterServiceException("Error formatting Coater B2 report", e)