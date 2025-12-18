import os
import threading
from flask import Flask, request
from src.utils.appwide_logger import get_logger

class FlaskFileServer:
    """Flask server for file uploads and batch processing"""
    
    SAVE_ROOT = r"C:\Users\CMIA41AS0001\Pictures\Unloader_Pic"
    
    def __init__(self, host: str = "100.72.68.126", port: int = 5000, send_photo_callback=None):
        self.logger = get_logger(__name__)
        self.host = host
        self.port = port
        self.app = Flask(__name__)
        self.server_thread = None
        self.is_running = False
        self.send_photo_callback = send_photo_callback  # Callback for /send_photo batch processing
        
        # Create save root directory
        os.makedirs(self.SAVE_ROOT, exist_ok=True)
        
        # Setup Flask routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup Flask routes"""
        @self.app.route("/upload/<device>", methods=["POST"])
        def upload_file(device):
            """Save file - no callback"""
            os.makedirs(os.path.join(self.SAVE_ROOT, device), exist_ok=True)
            
            file = request.files.get("file")
            if not file:
                return "No file received", 400
            
            save_path = os.path.join(self.SAVE_ROOT, device, file.filename)
            file.save(save_path)
            self.logger.info(f"[{device}] Saved {file.filename}")
            
            return "OK", 200
        
        @self.app.route("/send_photo", methods=["POST"])
        def send_photo():
            """Trigger batch processing"""
            data = request.get_json(silent=True)
            if not data:
                data = request.form.to_dict()
            if not data:
                data = request.args.to_dict()
            
            file_paths = data.get("file_paths") if data else None

            # file_path is expected to be a list of file path (str)
            # join them with self.saveroot to get the actual path
            if not file_paths:
                return "Missing file_paths", 400
            
            # Convert to list if string
            if isinstance(file_paths, str):
                file_paths = [file_paths]

            for f_path in file_paths:
                print(self.SAVE_ROOT + f_path)
            
            # Join with SAVE_ROOT
            file_paths = [self.SAVE_ROOT + f_path for f_path in file_paths]
            print(f"file paths : {file_paths}")

            if self.send_photo_callback:
                callback_thread = threading.Thread(
                    target=self.send_photo_callback,
                    args=(file_paths,),
                    daemon=True
                )
                callback_thread.start()
            
            return "OK", 200
        
        @self.app.route("/health", methods=["GET"])
        def health():
            return "Server OK", 200
    
    def start(self):
        """Start Flask server in background thread"""
        if self.is_running:
            self.logger.warning("Flask server already running")
            return
        
        self.is_running = True
        self.server_thread = threading.Thread(
            target=self._run_server,
            daemon=True
        )
        self.server_thread.start()
        self.logger.info(f"Flask server started in background thread on {self.host}:{self.port}")
    
    def _run_server(self):
        """Run Flask app (blocks in thread)"""
        try:
            # Disable Flask's default logger and use our own
            import logging
            log = logging.getLogger('werkzeug')
            log.setLevel(logging.ERROR)
            
            self.app.run(
                host=self.host,
                port=self.port,
                debug=False,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            self.logger.error(f"Error running Flask server: {e}")
    
    def stop(self):
        """Stop Flask server"""
        self.is_running = False
        if self.server_thread:
            self.server_thread.join(timeout=5)
        self.logger.info("Flask server stopped")
