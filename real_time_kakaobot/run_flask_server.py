"""
Run Flask server standalone for debugging
Usage: python run_flask_server.py
Connect to main.py for batch processing callbacks
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.services.file_handler.flask_file_server import FlaskFileServer
from src.task.unloader_task import UnloaderTask

if __name__ == "__main__":
    print("🚀 Starting Flask Server on 100.72.68.126:5000...")
    print("   POST  /upload/<device>   - Upload file")
    print("   POST  /send_photo        - Trigger batch processing")
    print("   GET   /health            - Health check")
    print("\nConnected to UnloaderTask for batch callback")
    print("Ctrl+C to stop\n")
    
    # Create UnloaderTask callback
    unloader = UnloaderTask()
    unloader.load_config()
    
    # Start Flask with callback
    server = FlaskFileServer(
        host="100.72.68.126",
        port=5000,
        send_photo_callback=unloader.on_send_photo
    )
    server.start()
    
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⛔ Stopping Flask Server...")
        server.stop()
        print("✅ Flask Server stopped")
