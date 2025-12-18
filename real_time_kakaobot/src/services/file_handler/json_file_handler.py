from src.exceptions.exception import FileHandlerException
from pathlib import Path
import json

class JsonFileHandler:
    @staticmethod
    def _resolve_path(log_path: str) -> Path:
        """
        Convert relative path to absolute path based on project root.
        If path is already absolute, return as-is.
        """
        path = Path(log_path)
        if path.is_absolute():
            return path
        
        # Calculate project root from this module's location
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent.parent  # Go up from src/services/file_handler/
        return project_root / log_path
    
    @staticmethod    
    def load(log_path) -> dict:
        '''
        Load JSON data from the log file.'''
        try:
            resolved_path = JsonFileHandler._resolve_path(log_path)
            with open(resolved_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileHandlerException(f"Log file not found: {log_path}")
        except Exception as e:
            raise FileHandlerException(f"Error loading log file: {e}")
    
    @staticmethod    
    def save(json_data: dict, log_path: str):
        try:
            resolved_path = JsonFileHandler._resolve_path(log_path)
            # Create parent directories if they don't exist
            resolved_path.parent.mkdir(parents=True, exist_ok=True)
            # Overwrite the file with new data
            with open(resolved_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            raise FileHandlerException(f"Error writing to log file: {e}")
            