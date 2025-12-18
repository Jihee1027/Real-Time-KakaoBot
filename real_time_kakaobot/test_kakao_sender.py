#!/usr/bin/env python3
"""
Test script for KakaoTalk sender functionality
"""
import os
import sys

# Add the src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.services.kakao_sender.kakao_sender_service import KakoSenderService

def test_text_message():
    """Test sending a text message"""
    print("=" * 50)
    print("Testing Text Message Sending")
    print("=" * 50)
    
    try:
        # Test message      
        test_message = "🤖 Test message from KakaoBot\nTime: 2025-11-02 11:05:03\n\nThis is a test message to verify functionality."
        
        # Target chatroom (adjust this to your actual chatroom name)
        chatrooms = ["김지희 (Jihee Kim)"]
        
        print(f"Sending test message to: {chatrooms}")
        print(f"Message: {test_message[:50]}...")
        
        # Send the message
        success = KakoSenderService.send_kakao_message(test_message, chatrooms)
        
        if success:
            print("✅ Text message test PASSED")
        else:
            print("❌ Text message test FAILED")
            
        return success
        
    except Exception as e:
        print(f"❌ Text message test FAILED with exception: {e}")
        return False

def test_image_message():
    """Test sending an image"""
    print("=" * 50)
    print("Testing Image Message Sending")
    print("=" * 50)
    
    try:
        # Use the screenshot image from your attachment
        # image_path = os.path.join(os.path.dirname(__file__), "image", "Unloader_Pic")
        
        # Also try alternative paths
        # alternative_paths = [
        #     os.path.join(os.path.dirname(__file__), "Screenshot 2025-11-02 110503.png"),
        #     os.path.join(os.path.dirname(__file__), "real_time.png"),
        #     "C:\\Users\\webal\\OneDrive\\Documents\\LGESMI\\real_time_kakaobot 1\\image\\Screenshot 2025-11-02 110503.png"
        # ]
        
        # Try to find the image file
        found_path = r"C:\Users\CMIA41AS0001\Pictures\Unloader1"
        # if os.path.exists(image_path):
        #     found_path = image_path
        # else:
        #     for alt_path in alternative_paths:
        #         if os.path.exists(alt_path):
        #             found_path = alt_path
        #             break
        
        if not found_path:
            print(f"❌ Test image not found. Tried:")
            # print(f"  - {image_path}")
            # for alt_path in alternative_paths:
            #     print(f"  - {alt_path}")
            # print("Please place 'Screenshot 2025-11-02 110503.png' in the 'image' folder")
            return False
        
        print(f"Using test image: {found_path}")
        
        # Target chatroom (adjust this to your actual chatroom name)
        chatrooms = ["김지희 (Jihee Kim)"]
        
        print(f"Sending test image to: {chatrooms}")
        
        # Send the image
        success = KakoSenderService.send_kakao_image(found_path, chatrooms)
        
        if success:
            print("✅ Image message test PASSED")
        else:
            print("❌ Image message test FAILED")
            
        return success
        
    except Exception as e:
        print(f"❌ Image message test FAILED with exception: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 KakaoTalk Sender Test Suite")
    print("Make sure KakaoTalk is running and logged in!")
    print("Also ensure the target chatroom exists and is accessible.")
    print()
    
    # Ask user which test to run
    while True:
        print("Choose test to run:")
        print("1. Test Text Message")
        print("2. Test Image Message")  
        print("3. Test Both")
        print("4. Exit")
        
        choice = input("Enter your choice (1-4): ").strip()
        
        if choice == "1":
            test_text_message()
            break
        elif choice == "2":
            test_image_message()
            break
        elif choice == "3":
            print("Running both tests...\n")
            text_result = test_text_message()
            print()
            image_result = test_image_message()
            
            print("\n" + "=" * 50)
            print("FINAL TEST RESULTS:")
            print(f"Text Message: {'✅ PASSED' if text_result else '❌ FAILED'}")
            print(f"Image Message: {'✅ PASSED' if image_result else '❌ FAILED'}")
            print("=" * 50)
            break
        elif choice == "4":
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please try again.\n")

if __name__ == "__main__":
    main()