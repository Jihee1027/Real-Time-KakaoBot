import re
import datetime
from typing import Optional, Dict, List
from src.utils.appwide_logger import get_logger


class BobbinReportFormatter:
    """Formatter for Bobbin Count data"""
    
    def __init__(self, current_data: dict, prev_data: dict = None):
        self.logger = get_logger(__name__)
        self.current_data = current_data
        self.prev_data = prev_data or {}

    def _build_prev_map(self) -> Dict[str, Dict]:
        """Build a map of previous equipment data"""
        prev_map = {}
        for entry in self.prev_data.get("data", []):
            equipment = entry.get("equipment", "")
            prev_map[equipment] = entry
        return prev_map
        
    def format_report(self) -> Dict[str, str]:
        """
        Format Bobbin Count report with separate cathode and anode reports
        Returns: Dictionary with formatted reports for 'cathode' and 'anode'
        """
        try:
            # Get data
            data = self.current_data.get("data", [])
            
            # Separate cathode and anode data
            cathode_data = []
            anode_data = []
            
            for item in data:
                line_name = item.get('Line') or item.get('line', '')
                if 'Cathode' in line_name:
                    cathode_data.append(item)
                elif 'Anode' in line_name:
                    anode_data.append(item)
            
            # Build formatted reports
            cathode_report = self._format_bobbin_section(cathode_data, "Cathode")
            anode_report = self._format_bobbin_section(anode_data, "Anode")
            
            return {
                "cathode": cathode_report,
                "anode": anode_report
            }
            
        except Exception as e:
            self.logger.error(f"Error formatting Bobbin report: {e}")
            return {
                "cathode": f"Error formatting report: {e}",
                "anode": f"Error formatting report: {e}"
            }

    def _format_bobbin_section(self, data: List[Dict], section_type: str = None) -> str:
        """Format bobbin section with counts and loading rates"""
        lines = []
        
        if section_type == "Cathode":
            lines.extend(["🧵 𝗡𝗡𝗗 𝗕𝗢𝗕𝗕𝗜𝗡 𝗖𝗔𝗧𝗛𝗢𝗗𝗘", ""])
        elif section_type == "Anode":
            lines.extend(["🧵 𝗡𝗡𝗗 𝗕𝗢𝗕𝗕𝗜𝗡 𝗔𝗡𝗢𝗗𝗘", ""])
        else:
            lines.extend(["🧵 𝗡𝗡𝗗 𝗕𝗢𝗕𝗕𝗜𝗡 𝗖𝗢𝗨𝗡𝗧", ""])
        
        for item in data:
            # Handle both "Line" and "line" field names (inconsistent casing)
            line_name = item.get('Line') or item.get('line', '')
            empty_count = item.get('Empty', 0)
            loading_rate = item.get('Loading Rate', 0)
            
            if section_type == "Cathode":
                lines.append(f"Cathode Bobbin Qty: {empty_count}")
                lines.append(f"Loading Rate: {loading_rate} %")
                lines.append("")
            elif section_type == "Anode":
                lines.append(f"Anode Bobbin Qty: {empty_count}")
                lines.append(f"Loading Rate: {loading_rate} %")
                lines.append("")
        
        # Remove the last empty line if it exists
        if lines and lines[-1] == "":
            lines.pop()
        
        return "\n".join(lines)


if __name__ == "__main__":
    # load json to dict
    import json
    with open(r"C:\Users\jihol\Desktop\Development\Python\Work\real_time_kakaobot\src\previous_json\bobbin_data.json", 'r') as f:
        current_dict = json.load(f) 
    BobbinReportFormatter(current_data=current_dict).format_report()
