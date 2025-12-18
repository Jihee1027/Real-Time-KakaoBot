import re
import os
import json
import datetime
from typing import Optional, Dict, List
from src.utils.appwide_logger import get_logger
from src.services.data_formatter.text_generator.report.helper.report_target_calculator import ReportTargetCalculator


class RollpressReportFormatter:
    """Formatter for Rollpress (RP) data - JF2 project focus"""
    
    def __init__(self, current_data: dict, prev_data: dict = None, 
                 previous_rollpress_file: str = "previous_rollpress_values.json",
                 total_target: int = 181600):
        self.logger = get_logger(__name__)
        self.current_data = current_data
        self.prev_data = prev_data or {}
        self.previous_rollpress_file = previous_rollpress_file
        self.total_target = total_target
    
    def format_rollpress_line(self, entry: Dict, section_char: str, prev_entry: Optional[Dict] = None, target: Optional[int] = None) -> str:
        """Format a single Rollpress equipment line"""
        eq = entry.get("equipment", "")
        match = re.search(r"#(\d+)", eq)
        rp_num = match.group(1) if match else ""
        
        qty = int(entry.get("quantity", 0) or 0)
        tgt = int(target if target is not None else 0)
        
        diff = qty - tgt
        prev_qty = int(prev_entry.get("quantity", 0) if prev_entry else 0)
        delta = qty - prev_qty
        
        # Format delta with proper + or - sign
        delta_sign = "+" if delta >= 0 else ""
        
        formatted = (
            f"𝗥𝗣 ({section_char})#{rp_num}  "
            f"{qty} ({tgt}, {diff:+d})\n"
            f"↑{delta_sign}{delta} since last hour\n"
        )
        return formatted
    
    def load_previous_rollpress_values(self) -> Dict:
        """Load previous rollpress values from file"""
        try:
            if os.path.exists(self.previous_rollpress_file):
                with open(self.previous_rollpress_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.error(f"Error loading previous rollpress values: {e}")
        return {}

    def save_rollpress_values(self, cathode_total: int, anode_total: int):
        """Save current rollpress values for next run"""
        try:
            data = {
                'cathode_total': cathode_total,
                'anode_total': anode_total,
                'timestamp': datetime.datetime.now().isoformat()
            }
            with open(self.previous_rollpress_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving rollpress values: {e}")

    def _build_prev_map(self) -> Dict[str, Dict]:
        """Build a map of previous equipment data"""
        prev_map = {}
        for entry in self.prev_data.get("data", []):
            equipment = entry.get("equipment", "")
            prev_map[equipment] = entry
        return prev_map
        
    def format_report(self) -> Dict[str, str]:
        """
        Format Rollpress report showing JF2 project with individual lines
        Returns: Dictionary with formatted report
        """
        try:
            prev_map = self._build_prev_map()
            
            # Get data - filter for JF2 project only
            data = self.current_data.get("data", [])
            jf2_data = [item for item in data if item.get("project_name") == "JF2"]
            
            cathode_items = [item for item in jf2_data if "ROL(C)" in item.get("equipment", "")]
            anode_items = [item for item in jf2_data if "ROL(A)" in item.get("equipment", "")]
            
            # Daily targets (split between cathode and anode)
            cathode_daily_target = self.total_target // 2
            anode_daily_target = self.total_target // 2
            
            # Calculate per-line targets using ReportTargetCalculator
            current_time = datetime.datetime.strptime(self.current_data["email_timestamp"], "%Y-%m-%d %H:%M:%S")
            
            cathode_target = ReportTargetCalculator.calculate_target(
                total_target=cathode_daily_target,
                num_of_equipment=len(cathode_items), 
                current_time=current_time
            )
            anode_target = ReportTargetCalculator.calculate_target(
                total_target=anode_daily_target,
                num_of_equipment=len(anode_items), 
                current_time=current_time
            )
            
            # Build formatted reports
            cathode_report = self._format_cathode_section(cathode_items, prev_map, cathode_target, cathode_daily_target)
            anode_report = self._format_anode_section(anode_items, prev_map, anode_target, anode_daily_target)
            total_report = self._format_total_section(cathode_items, anode_items, cathode_target, anode_target)
            
            return {
                "cathode": cathode_report,
                "anode": anode_report,
                "total": total_report
            }
            
        except Exception as e:
            self.logger.error(f"Error formatting Rollpress report: {e}")
            error_msg = f"Error formatting report: {e}"
            return {
                "cathode": error_msg,
                "anode": error_msg,
                "total": error_msg
            }

    def _format_cathode_section(self, cathode_items: List[Dict], prev_map: Dict, target: int, daily_target: int) -> str:
        """Format cathode section report"""
        lines = ["🔄𝗠𝗜𝟮 𝗥𝗣\n", "Cathode"]
        
        # Format each cathode equipment line
        for entry in cathode_items:
            equipment = entry.get("equipment", "")
            prev_entry = prev_map.get(equipment)
            line = self.format_rollpress_line(entry, "𝗖", prev_entry, target)
            lines.append(line)
        
        # Calculate totals
        total_cathode = sum(entry.get("quantity", 0) for entry in cathode_items)
        section_target = target * len(cathode_items)
        
        lines.append(f"Total Cathode: {total_cathode} (target: {section_target})")
        lines.append(f"Cathode daily Target: {daily_target}")
        
        return "\n".join(lines)

    def _format_anode_section(self, anode_items: List[Dict], prev_map: Dict, target: int, daily_target: int) -> str:
        """Format anode section report"""
        lines = ["🔄𝗠𝗜𝟮 𝗥𝗣\n", "Anode"]
        
        # Format each anode equipment line
        for entry in anode_items:
            equipment = entry.get("equipment", "")
            prev_entry = prev_map.get(equipment)
            line = self.format_rollpress_line(entry, "𝗔", prev_entry, target)
            lines.append(line)
        
        # Calculate totals
        total_anode = sum(entry.get("quantity", 0) for entry in anode_items)
        section_target = target * len(anode_items)  # Hourly target for all anode equipment
        
        lines.append(f"Total Anode: {total_anode} (target: {section_target})")
        lines.append(f"Anode daily Target: {daily_target}")
        
        return "\n".join(lines)

    def _format_total_section(self, cathode_items: List[Dict], anode_items: List[Dict], cathode_target: int, anode_target: int) -> str:
        """Format total section report - combines cathode and anode sections"""
        prev_map = self._build_prev_map()
        
        # Calculate daily targets
        cathode_daily_target = self.total_target // 2
        anode_daily_target = self.total_target // 2
        
        # Get cathode and anode sections
        cathode_section = self._format_cathode_section(cathode_items, prev_map, cathode_target, cathode_daily_target)
        anode_section = self._format_anode_section(anode_items, prev_map, anode_target, anode_daily_target)
        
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
    with open(r"C:\Users\jihol\Desktop\Development\Python\Work\real_time_kakaobot\src\previous_json\rollpress_data.json", 'r') as f:
        current_dict = json.load(f) 
    RollpressReportFormatter(current_data=current_dict).format_report()
