#!/usr/bin/env python3
"""
Quick manual test for KakaoTalk functionality
"""
import sys
import os

# Add the src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.services.kakao_sender.kakao_sender_service import KakoSenderService

# Quick test configurations
CHATROOMS = ["김지희 (Jihee Kim)"]  # Change this to your actual chatroom name

def quick_text_test():
    """Send a quick test text message"""
    message = "🧪 Quick test from KakaoBot - Text functionality working!"
    
    try:
        print("Sending quick text test...")
        success = KakoSenderService.send_kakao_message(message, CHATROOMS)
        print(f"Result: {'SUCCESS' if success else 'FAILED'}")
        return success
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def quick_image_test():
    """Send a quick test image"""
    # Just use the image name - let KakaoTalk search for it
    image_name = "Screenshot 2025-11-02 110503.png"
    
    try:
        print(f"Searching for image: {image_name}")
        print("Note: Make sure this image exists somewhere on your system")
        print("Sending quick image test...")
        
        # Pass just the image name - KakaoTalk will search for it
        success = KakoSenderService.send_kakao_image(image_name, CHATROOMS)
        print(f"Result: {'SUCCESS' if success else 'FAILED'}")
        return success
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Quick KakaoTalk Test")
    print("=" * 30)
    
    if len(sys.argv) > 1:
        test_type = sys.argv[1].lower()
        if test_type == "text":
            quick_text_test()
        elif test_type == "image":
            quick_image_test()
        else:
            print("Usage: python test_quick.py [text|image]")
    else:
        print("Running both tests...")
        print("\n1. Text test:")
        quick_text_test()
        print("\n2. Image test:")
        quick_image_test()