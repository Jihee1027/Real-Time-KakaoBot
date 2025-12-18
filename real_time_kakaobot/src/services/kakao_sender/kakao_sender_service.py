import os
import time
import win32con 
import win32api
import win32gui
import pyautogui
import pyperclip
from datetime import datetime
from src.utils.appwide_logger import get_logger
from src.services.kakao_sender.kakao_send_queue import kakao_send_queue

# Configure pyautogui for safer operation
pyautogui.FAILSAFE = True  # Allow fail-safe by moving mouse to corner
pyautogui.PAUSE = 0.1  # Add small pause between pyautogui actions

class KakaoHelper:
    """Simplified helper for KakaoTalk automation"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        
    def SendReturn(self, hwnd):
        """Send Enter key to window"""
        win32api.PostMessage(hwnd, win32con.WM_KEYDOWN, win32con.VK_RETURN, 0)
        time.sleep(0.01)
        win32api.PostMessage(hwnd, win32con.WM_KEYUP, win32con.VK_RETURN, 0)
    
    def open_chatroom(self, chatroom_name: str):
        """Open a chatroom by searching for it"""
        hwndkakao = win32gui.FindWindow(None, "KakaoTalk")
        hwndkakao_edit1 = win32gui.FindWindowEx(hwndkakao, None, "EVA_ChildWindow", None)
        hwndkakao_edit2_1 = win32gui.FindWindowEx(hwndkakao_edit1, None, "EVA_Window", None)
        hwndkakao_edit2_2 = win32gui.FindWindowEx(hwndkakao_edit1, hwndkakao_edit2_1, "EVA_Window", None)
        hwndkakao_edit3 = win32gui.FindWindowEx(hwndkakao_edit2_2, None, "Edit", None)

        # Search for chatroom
        win32api.SendMessage(hwndkakao_edit3, win32con.WM_SETTEXT, 0, chatroom_name)
        time.sleep(1.5) 
        self.SendReturn(hwndkakao_edit3)

        # Clear the search box
        time.sleep(1.5)
        win32api.SendMessage(hwndkakao_edit3, win32con.WM_SETTEXT, 0, "")
        time.sleep(1)

        hwndMain = win32gui.FindWindow(None, chatroom_name)
        return hwndMain
    
    def kakao_sendtext_and_close(self, chatroom_name, text):
        """Send a message to a specific chatroom with robust error handling"""
        code = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        hwnd_main = 0
        actual_title = ""
        searchedroom_name = ""
        new_hwnd = 0

        try:
            hwnd_main = self._open_chatroom_safe(chatroom_name, text, code)
            if hwnd_main == 0:
                return False

            actual_title = self._get_window_title_safe(hwnd_main, chatroom_name, text, code)
            if not actual_title:
                return False

            if not self._validate_chatroom(actual_title, chatroom_name, text, code, hwnd_main):
                return False

            if not self._send_message_safe(chatroom_name, actual_title, text, code, hwnd_main):
                return False

            new_hwnd, searchedroom_name = self._confirm_message_safe(code, hwnd_main, chatroom_name, text, actual_title)
            return self._validate_delivery(chatroom_name, actual_title, text, code, searchedroom_name, new_hwnd)

        except Exception as e:
            self._handle_unexpected_error(e, chatroom_name, actual_title, text, code, searchedroom_name)
            return False

        finally:
            self._cleanup(hwnd_main, new_hwnd)

    # Helper methods for kakao_sendtext_and_close
    def _open_chatroom_safe(self, chatroom_name, text, code):
        hwnd = self.open_chatroom(chatroom_name)
        if hwnd == 0:
            self.logger.error(f"Chatroom not found: {chatroom_name}")
        return hwnd

    def _get_window_title_safe(self, hwnd, chatroom_name, text, code):
        try:
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            return win32gui.GetWindowText(hwnd)
        except Exception as e:
            self.logger.error(f"Failed to get window info for {chatroom_name}: {e}")
            self._safe_close_window(hwnd)
            return None

    def _validate_chatroom(self, actual_title, chatroom_name, text, code, hwnd):
        if chatroom_name not in actual_title:
            self.logger.error(f"Opened wrong chatroom. Expected: {chatroom_name}, Got: {actual_title}")
            self._safe_close_window(hwnd)
            return False
        return True

    def _send_message_safe(self, chatroom_name, actual_title, text, code, hwnd):
        try:
            pyperclip.copy(f"{code}\n\n{text}")
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(1)
            return True
        except Exception as e:
            self.logger.error(f"Failed to send message to {chatroom_name}: {e}")
            self._safe_close_window(hwnd)
            return False

    def _confirm_message_safe(self, code, hwnd, chatroom_name, text, actual_title):
        try:
            return self.unique_code_confirm(code, hwnd)
        except Exception as e:
            self.logger.error(f"Failed to confirm message for {chatroom_name}: {e}")
            self._safe_close_window(hwnd)
            return 0, ""

    def _validate_delivery(self, chatroom_name, actual_title, text, code, searchedroom_name, new_hwnd):
        try:
            if searchedroom_name == chatroom_name:
                self.logger.info(f"Message sent to desired chatroom: {chatroom_name}")
                return True
            elif searchedroom_name == "Integrated Search":
                new_hwnd, searchedroom_name = self.retry_confirmation(chatroom_name, code, max_attempts=3)
                if searchedroom_name == chatroom_name:
                    self.logger.info(f"Message verified after retry: {chatroom_name}")
                    return True
                else:
                    self.logger.error(f"Retry failed. Expected: {chatroom_name}, Got: {searchedroom_name}")
                    return False
            else:
                self.logger.error(f"Message sent to wrong chatroom. Expected: {chatroom_name}, Got: {searchedroom_name}")
                return False
        except Exception as e:
            self.logger.error(f"Failed to validate message delivery for {chatroom_name}: {e}")
            return False

    def _handle_unexpected_error(self, e, chatroom_name, actual_title, text, code, searchedroom_name):
        self.logger.error(f"Unexpected error in kakao_sendtext_and_close for {chatroom_name}: {e}")

    def _cleanup(self, hwnd_main, new_hwnd):
        try:
            if new_hwnd and new_hwnd != 0:
                hwnd_main = new_hwnd
            self._safe_close_window(hwnd_main)
            time.sleep(1)

            try:
                integrated_hwnd = win32gui.GetForegroundWindow()
                if "Integrated Search" in win32gui.GetWindowText(integrated_hwnd):
                    self._safe_close_window(integrated_hwnd)
            except Exception as e:
                print(f"[WARNING] Failed to close integrated search window: {e}")
        except Exception as e:
            print(f"[WARNING] Cleanup failed: {e}")
    
    def _safe_close_window(self, hwnd):
        """Safely close the window"""
        try:
            if hwnd and hwnd != 0:
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                time.sleep(0.2)
        except Exception as e:
            print(f"[WARNING] Failed to close window {hwnd}: {e}")
    
    def send_message(self, chatroom_name: str, message: str, max_attempts: int = 1) -> bool:
        """Send a message to a specific chatroom - wrapper for kakao_sendtext_and_close"""
        return self.kakao_sendtext_and_close(chatroom_name, message)
    
    def unique_code_confirm(self, code, hwndMain):
        """Confirm unique code and find the correct chatroom"""
        pyautogui.keyDown('ctrl')
        pyautogui.press('f')
        time.sleep(0.5)
        pyperclip.copy(code)
        pyautogui.hotkey('ctrl', 'v')
        pyautogui.press('tab')   
        pyautogui.press('space')
        time.sleep(0.5)    
        win32gui.PostMessage(hwndMain, win32con.WM_CLOSE, 0, 0)
        time.sleep(6)
        pyautogui.press('down')
        time.sleep(2.5)
        pyautogui.press('enter')
        time.sleep(2.5)
        new_hwnd = win32gui.GetForegroundWindow()   
        searchedroom_name = win32gui.GetWindowText(new_hwnd)
        time.sleep(1)

        return new_hwnd, searchedroom_name
    
    def retry_confirmation(self, chatroom_name: str, code: str, max_attempts: int = 3):
        """Retry confirmation with multiple attempts"""
        for attempt in range(max_attempts):
            hwnd_main = None
            try:
                self.logger.debug(f"Retry attempt {attempt + 1}/{max_attempts}")
                hwnd_main = self.open_chatroom(chatroom_name)
                if hwnd_main == 0:
                    self.logger.warning(f"Failed to open chatroom '{chatroom_name}' on retry attempt {attempt + 1}")
                    if attempt == max_attempts - 1:
                        return 0, ""
                    continue
                
                time.sleep(1)

                # Call unique_code_confirm and handle its tuple return
                confirmed_hwnd, confirmed_room_name = self.unique_code_confirm(code, hwnd_main)

                # Success if room name matches chatroom_name
                if confirmed_room_name and chatroom_name in confirmed_room_name:
                    return confirmed_hwnd, confirmed_room_name

                # If we got some room (even if names differ), return it for final validation
                if confirmed_room_name:
                    return confirmed_hwnd, confirmed_room_name

            except KeyboardInterrupt:
                raise
            except Exception as e:
                self.logger.debug(f"Exception during retry attempt {attempt + 1}: {e}")
                if attempt == max_attempts - 1:
                    return 0, ""

            finally:
                # Clean up: close the opened chatroom window if it exists
                try:
                    if hwnd_main and hwnd_main != 0:
                        self._safe_close_window(hwnd_main)
                except Exception:
                    pass

            # Pause between attempts
            time.sleep(1)

        return 0, ""
    
    
    def safe_close_window(self, hwnd):
        """Safely close a window handle with validation"""
        try:
            if hwnd and hwnd != 0:
                # Validate window handle before attempting to close
                if not win32gui.IsWindow(hwnd):
                    self.logger.debug(f"Window {hwnd} is not valid, skipping close")
                    return
                
                # Check if window is still visible
                if not win32gui.IsWindowVisible(hwnd):
                    self.logger.debug(f"Window {hwnd} is not visible, skipping close")
                    return
                
                # Try to close the window
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                time.sleep(0.2)
        except Exception as e:
            # Only log as debug since this is expected for stale handles
            self.logger.debug(f"Could not close window {hwnd}: {e}")
    
    def send_image(self, chatroom_name: str, image_path: str, max_attempts: int = 3) -> bool:
        """Send an image to a specific chatroom with verification"""
        
        three_dot_image_path = r'C:\Users\CMIA41AS0001\LGVISION\Jihee\real_time_kakaobot 1\image\three_dot.png'
        
        for attempt in range(1, max_attempts + 1):
            hwnd = None
            try:
                print(f"[SEND IMAGE] Attempt {attempt}/{max_attempts}")
                
                # Open chatroom
                hwnd = self.open_chatroom(chatroom_name)
                if hwnd == 0:
                    print(f"[SEND IMAGE] Failed to open chatroom")
                    continue
                
                # Set window to foreground
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.5)
                
                # Generate unique code for verification
                image_name = os.path.basename(image_path)
                code = datetime.now().strftime('%Y-%m-%d %H:%M:%S') + " " + image_name
                
                # Open file dialog and search for image
                print(f"[SEND IMAGE] Sending {image_name}...")
                pyautogui.hotkey('ctrl', 't')
                time.sleep(1.5)
                
                # Search for image
                pyautogui.hotkey('ctrl', 'f')
                time.sleep(1)
                pyperclip.copy(image_name)
                pyautogui.hotkey('ctrl', 'v')
                pyautogui.press('down')
                time.sleep(1)
                
                # Select image
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('enter')
                time.sleep(1)

                # Click three-dot menu to add description
                pyautogui.click(three_dot_image_path)
                time.sleep(1)
                pyautogui.press('down')
                pyautogui.press('enter')
                time.sleep(1)
                
                # Add code as description
                pyautogui.press('tab')
                time.sleep(1)
                pyperclip.copy(code)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(1)
                pyautogui.press('enter')
                pyautogui.press('enter')

                time.sleep(70)  # Wait for sending to complete
                
                # Verify the image was sent using the code
                if self.verify_message_sent(code, hwnd, chatroom_name):
                    print(f"✓ Image verified and sent to '{chatroom_name}'")
                    return True
                else:
                    print(f"[SEND IMAGE] Attempt {attempt}: Verification failed")
                    time.sleep(1)
                
            except Exception as e:
                print(f"[SEND IMAGE] Attempt {attempt}: {e}")
                time.sleep(1)
            finally:
                # Close dialogs and chatroom
                try:
                    pyautogui.press('escape')
                    time.sleep(0.3)
                except Exception:
                    pass
                
                try:
                    self.close_all_kakao_windows()
                except Exception:
                    pass
        
        print(f"✗ Failed to send image to '{chatroom_name}'")
        return False
    
    def close_all_kakao_windows(self):
        """Close all KakaoTalk windows with improved error handling"""
        try:
            self.logger.info("Closing KakaoTalk windows")
            
            def enum_windows_callback(hwnd, windows):
                """Find all visible KakaoTalk windows"""
                try:
                    # Validate window handle first
                    if not win32gui.IsWindow(hwnd):
                        return True
                    
                    if not win32gui.IsWindowVisible(hwnd):
                        return True
                    
                    title = win32gui.GetWindowText(hwnd)
                    class_name = win32gui.GetClassName(hwnd)
                    
                    # Close if it's a KakaoTalk window (check class name)
                    # Exclude main KakaoTalk window to avoid closing the app
                    if "EVA_Window" in class_name and title != "KakaoTalk":
                        windows.append((hwnd, title))
                except Exception:
                    # Ignore errors during enumeration
                    pass
                
                return True
            
            windows_to_close = []
            try:
                win32gui.EnumWindows(enum_windows_callback, windows_to_close)
            except Exception as enum_error:
                self.logger.warning(f"Error enumerating windows: {enum_error}")
                return
            
            # Close all found windows
            closed_count = 0
            for hwnd, title in windows_to_close:
                try:
                    # Double-check window is still valid before closing
                    if win32gui.IsWindow(hwnd):
                        self.safe_close_window(hwnd)
                        self.logger.debug(f"Closed: {title}")
                        closed_count += 1
                except Exception as e:
                    self.logger.debug(f"Could not close '{title}': {e}")
            
            if closed_count > 0:
                self.logger.info(f"Closed {closed_count} windows")
            
        except Exception as e:
            self.logger.error(f"Cleanup error: {e}")

class KakoSenderService:
    """Service for sending messages to KakaoTalk chatrooms"""
    
    def __init__(self):
        self.helper = KakaoHelper()
        self.logger = get_logger(__name__)
    
    def send_multiple_messages(self, messages_and_chatrooms: list[tuple[str, list[str]]]) -> bool:
        """
        Send multiple messages to their respective chatrooms without closing KakaoTalk between sends.
        Only cleanup after ALL messages are sent.
        
        Args:
            messages_and_chatrooms: List of tuples (message, chatroom_list)
        
        Returns:
            bool: True if at least one message was sent successfully
        """
        # Enqueue as one batch job to preserve ordering (no interleaving with other tasks)
        return kakao_send_queue.submit("text_batch", messages_and_chatrooms)
    
    @staticmethod
    def send_kakao_message(message: str, chatroom_list: list[str]) -> bool:
        """Send one text message to multiple chatrooms via the global FIFO queue."""
        return kakao_send_queue.submit("text_batch", [(message, chatroom_list)])
    
    @staticmethod
    def send_kakao_image(image_path: str, chatroom_list: list[str]) -> bool:
        """Send one image to multiple chatrooms via the global FIFO queue."""
        return kakao_send_queue.submit("image_batch", (image_path, chatroom_list))