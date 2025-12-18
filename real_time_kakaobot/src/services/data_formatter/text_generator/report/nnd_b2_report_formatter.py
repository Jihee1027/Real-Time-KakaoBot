import re
import datetime
from typing import Optional, Dict, List
from src.utils.appwide_logger import get_logger
from src.services.data_formatter.text_generator.report.helper.report_target_calculator import ReportTargetCalculator

class NNDB2ReportFormatter:
    SHIFT_START_HOUR = 6  # 06:00 shift start
    
    def __init__(self, current_data: dict, prev_data: dict, total_target: int = 69100, 
                 disabled_lines: List[str] = None):
        self.logger = get_logger(__name__)
        self.total_target = total_target
        self.current_data = current_data
        self.prev_data = prev_data
        # Lines to disable (e.g., ["01", "02"] to disable #01 and #02)
        self.disabled_lines = disabled_lines or []
    
    def format_nnd_line(self, entry: Dict, section_char: str, prev_entry: Optional[Dict] = None, target: Optional[int] = None) -> str:
        """Format a single NND equipment line"""
        eq = entry.get("equipment", "")
        match = re.search(r"#(\d+)", eq)
        nnd_num = match.group(1) if match else ""
        
        qty = int(entry.get("quantity", 0) or 0)
        tgt = int(target if target is not None else 0)
        
        diff = qty - tgt
        prev_qty = int(prev_entry.get("quantity", 0) if prev_entry else 0)
        delta = qty - prev_qty
        
        # Format delta with proper + or - sign
        delta_sign = "+" if delta >= 0 else ""
        
        formatted = (
            f"𝗡𝗡𝗗 ({section_char})#{nnd_num}  "
            f"{qty} ({tgt}, {diff:+d})\n"
            f"↑{delta_sign}{delta} since last hour\n"
        )
        return formatted

    def _get_current_hour(self) -> Optional[int]:
        """Get current hour from email timestamp"""
        try:
            email_timestamp = self.current_data.get("email_timestamp")
            if email_timestamp:
                dt = datetime.datetime.strptime(email_timestamp, "%Y-%m-%d %H:%M:%S")
                return dt.hour
            return datetime.datetime.now().hour
        except Exception:
            return datetime.datetime.now().hour



    def _is_line_enabled(self, equipment: str) -> bool:
        """Check if equipment line should be included (not disabled)"""
        match = re.search(r"#(\d+)", equipment)
        if match:
            line_num = match.group(1)
            return line_num not in self.disabled_lines
        return True

    def _get_entries_by_type(self, data: List[Dict], equipment_type: str) -> List[Dict]:
        """Get equipment entries by type (C or A), filtering out disabled lines"""
        entries = [e for e in data if f"({equipment_type})" in e.get("equipment", "")]
        # Filter out disabled lines
        return [e for e in entries if self._is_line_enabled(e.get("equipment", ""))]

    def _build_prev_map(self) -> Dict[str, Dict]:
        """Build a map of previous equipment data"""
        prev_map = {}
        for entry in self.prev_data.get("data", []):
            equipment = entry.get("equipment", "")
            prev_map[equipment] = entry
        
        self.logger.debug(f"Previous data map keys: {list(prev_map.keys())}")
        self.logger.debug(f"Current data entries: {[e.get('equipment') for e in self.current_data.get('data', [])]}")
        
        return prev_map
        
    def format_report(self) -> Dict[str, str]:
        """
        Format NND B2 report - simplified version based on NNDFormatter pattern
        Returns: Dictionary with formatted report sections
        """
        try:
            current_hour = self._get_current_hour()
            prev_map = self._build_prev_map()
            
            # Get current data
            data = self.current_data.get("data", [])
            cathodes = self._get_entries_by_type(data, "C")
            anodes = self._get_entries_by_type(data, "A")
            
            # Daily targets (split between cathode and anode)
            cathode_daily_target = self.total_target // 2
            anode_daily_target = self.total_target // 2
            
            # Calculate per-line targets using ReportTargetCalculator
            current_time = datetime.datetime.strptime(self.current_data["email_timestamp"], "%Y-%m-%d %H:%M:%S")
            
            cathode_target = ReportTargetCalculator.calculate_target(
                total_target=cathode_daily_target,
                num_of_equipment=len(cathodes), 
                current_time=current_time
            )
            anode_target = ReportTargetCalculator.calculate_target(
                total_target=anode_daily_target,
                num_of_equipment=len(anodes), 
                current_time=current_time
            )
            
            # Build formatted reports
            cathode_report = self._format_cathode_section(cathodes, prev_map, cathode_target, cathode_daily_target)
            anode_report = self._format_anode_section(anodes, prev_map, anode_target, anode_daily_target)
            total_report = self._format_total_section(cathodes, anodes, cathode_target, anode_target)
            
            return {
                "cathode": cathode_report,
                "anode": anode_report,
                "total": total_report
            }
            
        except Exception as e:
            self.logger.error(f"Error formatting NND B2 report: {e}")
            error_msg = f"Error formatting report: {e}"
            return {
                "cathode": error_msg,
                "anode": error_msg,
                "total": error_msg
            }



    def _format_cathode_section(self, cathodes: List[Dict], prev_map: Dict, target: int, daily_target: int) -> str:
        """Format cathode section report"""
        # timestamp = self.current_data.get("email_timestamp", "")
        
        lines = [f"📊𝗠𝗜𝟮 𝗡𝗡𝗗\n", "Cathode"]
        
        # Format each cathode equipment line
        for entry in cathodes:
            equipment = entry.get("equipment", "")
            prev_entry = prev_map.get(equipment)
            line = self.format_nnd_line(entry, "𝗖", prev_entry, target)
            lines.append(line)
        
        # Calculate totals
        total_cathode = sum(entry.get("quantity", 0) for entry in cathodes)
        section_target = target * len(cathodes)
        
        lines.append(f"Total Cathode: {total_cathode} (target: {section_target})")
        lines.append(f"Cathode daily Target: {daily_target}")
        
        return "\n".join(lines)

    def _format_anode_section(self, anodes: List[Dict], prev_map: Dict, target: int, daily_target: int) -> str:
        """Format anode section report"""
        # timestamp = self.current_data.get("email_timestamp", "")
        
        lines = [f"📊𝗠𝗜𝟮 𝗡𝗡𝗗\n", "Anode"]
        
        # Format each anode equipment line
        for entry in anodes:
            equipment = entry.get("equipment", "")
            prev_entry = prev_map.get(equipment)
            line = self.format_nnd_line(entry, "𝗔", prev_entry, target)
            lines.append(line)
        
        # Calculate totals
        total_anode = sum(entry.get("quantity", 0) for entry in anodes)
        section_target = target * len(anodes)  # Hourly target for all anode equipment
        
        lines.append(f"Total Anode: {total_anode} (target: {section_target})")
        lines.append(f"Anode daily Target: {daily_target}")
        
        return "\n".join(lines)

    def _format_total_section(self, cathodes: List[Dict], anodes: List[Dict], cathode_target: int, anode_target: int) -> str:
        """Format total section report - combines cathode and anode sections"""
        prev_map = self._build_prev_map()
        
        # Calculate daily targets
        cathode_daily_target = self.total_target // 2
        anode_daily_target = self.total_target // 2
        
        # Get cathode and anode sections
        cathode_section = self._format_cathode_section(cathodes, prev_map, cathode_target, cathode_daily_target)
        anode_section = self._format_anode_section(anodes, prev_map, anode_target, anode_daily_target)
        
        # Remove the timestamp and header from anode section (keep only content after header)
        anode_lines = anode_section.split('\n')
        # Find where "Anode" starts and take everything from there
        anode_start_idx = next((i for i, line in enumerate(anode_lines) if line.strip() == "Anode"), 0)
        anode_content = '\n'.join(anode_lines[anode_start_idx:])
        
        # Combine cathode + anode
        return f"{cathode_section}\n\n{anode_content}"
    
    
if __name__ == "__main__":
    # load json to dict
    import json
    with open(r"C:\Users\jihol\Desktop\Development\Python\Work\real_time_kakaobot\src\previous_json\nnd_b2_data.json", 'r') as f:
        prev_dict = json.load(f) 
    NNDB2ReportFormatter(prev_data=prev_dict, current_data=prev_dict).format_report()
