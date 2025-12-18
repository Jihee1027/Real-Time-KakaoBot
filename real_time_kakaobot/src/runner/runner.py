import time
from src.utils.appwide_logger import get_logger
from src.services.data_fetcher.data_fetch_service import DataFetchService
from src.exceptions.exception import AppException
from src.services.data_transformer.data_transformer_service import DataTransformerService
from src.task.nnd_b1_task import NndB1Task
from src.task.unloader_task import UnloaderTask
from src.runner.sequence import Sequence
from src.services.file_handler.flask_file_server import FlaskFileServer
from src.services.kakao_sender.kakao_sender_service import KakaoHelper

class Runner:
    def __init__(self):
        self.logger = get_logger(__name__)
        self.flask_server = None
        self.unloader_task = None
        self.kakao_helper = KakaoHelper()
        
    def run(self):            
        try:
            self.logger.info("************ App Starting **********")
            
            # Initialize sequence and get all tasks
            sequence = Sequence()
            sequence.init_tasks()
            tasks = sequence.get_tasks()
            
            # Extract UnloaderTask for Flask callback
            self.unloader_task = None
            for task in tasks:
                if isinstance(task, UnloaderTask):
                    self.unloader_task = task
                    break
            
            # Start Flask server with UnloaderTask callback
            self.start_flask_server()
            
            # Execute each task in the sequence
            # If a task fails, log the error and continue with the next task
            for task in tasks:
                try:
                    self.logger.info(f"Starting Task: {task}")
                    task.execute_sequence()
                    self.logger.info(f"Ending Task: {task}")
                except Exception as e:
                    self.logger.error(f"Skipping task {task} due to\n-> {e}")
                finally:
                    # Close all KakaoTalk windows after each task to prevent interference
                    try:
                        self.logger.info(f"Closing all KakaoTalk windows after {task}")
                        self.kakao_helper.close_all_kakao_windows()
                        time.sleep(2)  # Give time for windows to close
                    except Exception as cleanup_error:
                        self.logger.warning(f"Error closing KakaoTalk windows after {task}: {cleanup_error}")
            
        except AppException as e:
            self.logger.error(f"AppException occurred \n-> {e}")
        finally:
            self.logger.info("*********** App Finished **********")
    
    def start_flask_server(self):
        """Start Flask server with UnloaderTask callback"""
        try:
            if self.unloader_task:
                self.flask_server = FlaskFileServer(
                    host="100.72.68.126",
                    port=5000,
                    send_photo_callback=self.unloader_task.on_send_photo
                )
                self.flask_server.start()
            else:
                self.logger.warning("UnloaderTask not found - Flask server not started")
        except Exception as e:
            self.logger.error(f"Error starting Flask server: {e}")
    
    def stop_flask_server(self):
        """Stop Flask server"""
        if self.flask_server:
            self.flask_server.stop()
    
    def cleanup(self):
        """Clean up all resources"""
        try:
            # Stop Flask server
            self.stop_flask_server()
            
            # Close all KakaoTalk windows at end of cycle
            try:
                self.logger.info("Final cleanup: closing all KakaoTalk windows")
                self.kakao_helper.close_all_kakao_windows()
            except Exception as kakao_error:
                self.logger.warning(f"Error closing KakaoTalk windows during cleanup: {kakao_error}")
            
            # Clear references
            self.flask_server = None
            self.unloader_task = None
            self.kakao_helper = None
            
            self.logger.debug("Runner cleanup completed")
        except Exception as e:
            self.logger.error(f"Error during Runner cleanup: {e}")
    
if __name__ == "__main__":
    runner = Runner()
    runner.run()