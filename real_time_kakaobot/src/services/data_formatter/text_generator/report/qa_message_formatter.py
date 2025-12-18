"""
QA Task Message Formatter
Formats QA inspection data into KakaoTalk messages with styling
"""
from typing import List, Dict


class QAMessageFormatter:
    """Format QA data into readable KakaoTalk messages"""
    
    @staticmethod
    def format_cathode_message(cathode_items: List[Dict]) -> str:
        """Format cathode QA items"""
        if not cathode_items:
            return ""
        
        lines = ["𝗖𝗵𝗲𝗰𝗸 𝗤𝗔 𝗦𝗮𝗺𝗽𝗹𝗲 𝗟𝗼𝘁𝘀‼️", ""]
        
        for item in cathode_items:
            equipment = item.get("equipment_name", "Unknown")
            lot_id = item.get("lot_id", "N/A")
            wip_date = item.get("wip_date", "N/A")
            
            # Format: • 𝗡𝗡𝗗 (𝗖) #number : Lot ID (wip_date)
            if "#" in equipment:
                eq_num = equipment.split("#")[-1].strip()
                lines.append(f"• 𝗡𝗡𝗗 (𝗖) #{eq_num} : {lot_id} ({wip_date})")
            else:
                lines.append(f"• 𝗡𝗡𝗗 (𝗖) {equipment} : {lot_id} ({wip_date})")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_anode_message(anode_items: List[Dict]) -> str:
        """Format anode QA items"""
        if not anode_items:
            return ""
        
        lines = ["𝗖𝗵𝗲𝗰𝗸 𝗤𝗔 𝗦𝗮𝗺𝗽𝗹𝗲 𝗟𝗼𝘁𝘀‼️", ""]
        
        for item in anode_items:
            equipment = item.get("equipment_name", "Unknown")
            lot_id = item.get("lot_id", "N/A")
            wip_date = item.get("wip_date", "N/A")
            
            # Format: • 𝗡𝗡𝗗 (𝗔) #number : Lot ID (wip_date)
            # Extract just the number part if equipment is like "NND (A) #7"
            if "#" in equipment:
                eq_num = equipment.split("#")[-1].strip()
                lines.append(f"• 𝗡𝗡𝗗 (𝗔) #{eq_num} : {lot_id} ({wip_date})")
            else:
                lines.append(f"• 𝗡𝗡𝗗 (𝗔) {equipment} : {lot_id} ({wip_date})")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_combined_message(qa_items: Dict) -> tuple:
        """
        Format both cathode and anode messages
        Returns: (cathode_message, anode_message)
        """
        cathode_msg = QAMessageFormatter.format_cathode_message(
            qa_items.get("cathode", [])
        )
        anode_msg = QAMessageFormatter.format_anode_message(
            qa_items.get("anode", [])
        )
        
        return (cathode_msg, anode_msg)


# Test/Sample
if __name__ == "__main__":
    sample_qa_items = {
        "cathode": [
            {
                "equipment_name": "NND (C) #8",
                "lot_id": "8ELF52NC06",
                "line_name": "S8)Assy #05",
                "prod_id": "ANPCA2783A",
                "wip_date": "2025-12-15 14:14"
            },
            {
                "equipment_name": "NND (C) #7",
                "lot_id": "8ELF51NC10",
                "line_name": "S8)Assy #05",
                "prod_id": "ANPCA2783A",
                "wip_date": "2025-12-15 14:13"
            }
        ],
        "anode": [
            {
                "equipment_name": "NND (A) #7",
                "lot_id": "8ELF54NA09",
                "line_name": "S8)Assy #05",
                "prod_id": "ANPAN2761A",
                "wip_date": "2025-12-15 14:45"
            },
            {
                "equipment_name": "NND (A) #8",
                "lot_id": "8ELF55NA09",
                "line_name": "S8)Assy #05",
                "prod_id": "ANPAN2761A",
                "wip_date": "2025-12-15 14:37"
            }
        ],
        "timestamp": "2025-12-16T10:30:00",
        "total": 4
    }
    
    formatter = QAMessageFormatter()
    
    print("=== Simple Format ===\n")
    cathode_msg, anode_msg = formatter.format_combined_message(sample_qa_items)
    print(cathode_msg)
    print(anode_msg)
    
    print("\n=== Detailed Format ===\n")
    detailed = formatter.format_detailed_message(sample_qa_items)
    print(detailed)
