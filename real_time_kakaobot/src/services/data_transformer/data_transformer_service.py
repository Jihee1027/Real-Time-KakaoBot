from src.exceptions.exception import DataTransformerException
from src.utils.appwide_logger import get_logger
import json
import re

class DataTransformerService:
    # Should be removed later after making all email formats consistent with JSON attachments
    @staticmethod
    def _text_to_json(email_data) -> dict:
        """
        Parse text-based NND B2 email format into JSON structure.
        Expects format like:
        NND (C) #01  12229 (target: 5278)
        NND (A) #01  8691 (target: 3959)
        """
        text_content = email_data.get("text", "")
        if not text_content:
            raise DataTransformerException("No text content found in email")
        
        # Initialize the result structure
        result = {
            "type": "NND-B2",
            "timestamp": email_data.get("email_timestamp", ""),
            "cathode_current_target": 0,
            "anode_current_target": 0,
            "cathode_daily_target": 69100,
            "anode_daily_target": 69100,
            "data": []
        }
        
        # Parse equipment lines using regex
        # Pattern matches: NND (C) #01  12229 (target: 5278)
        equipment_pattern = r'NND\s*\(([A-Z])\)\s*#(\d+)\s+(\d+)\s*\(target:\s*(\d+)\)'
        
        matches = re.finditer(equipment_pattern, text_content)
        found_matches = list(matches)
        
        for match in found_matches:
            section_type = match.group(1)  # 'C' or 'A'
            equipment_num = match.group(2)  # equipment number
            quantity = int(match.group(3))  # actual quantity
            target = int(match.group(4))  # target
            
            # Build equipment name
            equipment_name = f"NND ({section_type}) #{equipment_num}"
            
            # Add to data array
            result["data"].append({
                "equipment": equipment_name,
                "quantity": quantity,
                "target": target,
                "project_name": None
            })
            
            # Sum up targets by type
            if section_type == 'C':
                result["cathode_current_target"] += target
            elif section_type == 'A':
                result["anode_current_target"] += target
        
        if not found_matches:
            raise DataTransformerException(
                f"Failed to parse equipment data from email text with subject: {email_data.get('subject', 'Unknown')}\n"
                f"Email text preview: {text_content[:500]}"
            )
        
        return result
        
        
    @staticmethod
    def transform_email_data(email_data) -> dict:
        """
        Transform email data to extract JSON content and add email timestamp.
        """
        try:
            # Check if json data is null or not
            json_data = email_data.get("attachment", None)

            # Ensure json_data is serialized to a string before loading
            if isinstance(json_data, dict):
                json_data = json.dumps(json_data)

            # Check if json data is null or not
            if json_data:
                # get_logger(__name__).debug(f"json_data : {json_data}")
                # check if empty json
                if json.loads(json_data) == {}:
                    raise DataTransformerException("Empty JSON attachment found in email data")
                else:
                    transformed_data = json.loads(json_data)
            
            # If json is empty it will extract from text content
            else:
                # Try to parse text content, but provide a helpful error message
                text_content = email_data.get("text", "")
                if not text_content:
                    raise DataTransformerException(
                        f"No JSON attachment or text content found in email with subject: {email_data.get('subject', 'Unknown')}"
                    )
                transformed_data = DataTransformerService._text_to_json(email_data)
            
            # Add email timestamp to the JSON data before returning
            email_timestamp = email_data.get("email_timestamp")
            if email_timestamp:
                transformed_data["email_timestamp"] = email_timestamp
                
            return transformed_data
            
        except Exception as e:
            raise DataTransformerException("Failed to transform email data", e)





