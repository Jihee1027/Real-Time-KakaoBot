import time
import gc
from src.utils.appwide_logger import get_logger
from src.runner.runner import Runner

if __name__ == "__main__":
    logger = get_logger(__name__)
    runner = None
    
    try:
        logger.info("Starting main application with 1-minute intervals...")
        logger.info("Flask server and UnloaderTask will process file uploads in real-time")
        
        while True:
            runner = None
            try:
                logger.info("=" * 60)
                logger.info("Running task cycle at: " + time.strftime("%Y-%m-%d %H:%M:%S"))
                
                runner = Runner()
                runner.run()
                
            except Exception as e:
                logger.error(f"Error during task cycle: {e}")
            finally:
                # Clean up runner resources
                if runner:
                    try:
                        runner.cleanup()
                    except Exception as cleanup_error:
                        logger.warning(f"Error during cleanup: {cleanup_error}")
                    runner = None
                
                # Force garbage collection to free memory
                gc.collect()
                
                # Wait 1 minute before next cycle
                logger.info("Waiting 60 seconds before next cycle...")
                time.sleep(60)
                
    except KeyboardInterrupt:
        logger.info("Application stopped by user (Ctrl+C)")
        if runner:
            runner.stop_flask_server()
    except Exception as e:
        logger.error(f"Fatal error: {e}")