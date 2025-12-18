"""
Test UnloaderTask - Send images from a folder directly
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.services.kakao_sender.kakao_sender_service import KakoSenderService


def test_send_images_from_folder(folder_path: str, chatroom_name: str = "test"):
    """
    Test sending folder to a chatroom
    
    Usage:
        python test_unloader_task.py "C:\\Unloader2" "ChatroomName"
    """
    # Send the folder name directly (KakaoTalk will search for it)
    print(f"\n🚀 Sending folder: {folder_path}")
    print(f"� Chatroom: {chatroom_name}\n")
    
    service = KakoSenderService()
    
    try:
        if service.helper.send_image(chatroom_name, folder_path):
            print(f"✓ Sent: {folder_path}")
            return True
        else:
            print(f"✗ Failed to send: {folder_path}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


if __name__ == "__main__":
    # ⬇️  HARDCODE YOUR SETTINGS HERE ⬇️
    folder_path = r"C:\Users\CMIA41AS0001\Pictures\Unloader_Pic\Unloader2"
    chatroom_name = "김지희 (Jihee Kim)"
    # ⬆️  HARDCODE YOUR SETTINGS HERE ⬆️
    
    # Optional: override with command line args if provided
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    if len(sys.argv) > 2:
        chatroom_name = sys.argv[2]
    
    test_send_images_from_folder(folder_path, chatroom_name)
