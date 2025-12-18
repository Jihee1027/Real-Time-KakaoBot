"""
KakaoTalk Three-Dot Menu Automation
"""
import pyautogui
import time

print("timesleep started")
time.sleep(5)
print("timesleep ended")

# Hardcoded image path
image_path = r'C:\Users\CMIA41AS0001\LGVISION\Jihee\real_time_kakaobot 1\image\three_dot.png'

three_dot_image = pyautogui.locateOnScreen(image_path)
if three_dot_image:
    pyautogui.click(three_dot_image)
    print("✅ Clicked three-dot menu")
else:
    print("❌ Three-dot menu not found")
