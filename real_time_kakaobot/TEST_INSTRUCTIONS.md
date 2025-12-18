# KakaoTalk Sender Testing Instructions

## Pre-requisites
1. **KakaoTalk must be running and logged in**
2. **Place your test image** in one of these locations:
   - `image/Screenshot 2025-11-02 110503.png` (preferred)
   - `Screenshot 2025-11-02 110503.png` (project root)
   - Or any other image file (update the test scripts)

3. **Update chatroom name** in test scripts if needed:
   - Current: `"김지희 (Jihee Kim)"`
   - Change in both `test_quick.py` and `test_kakao_sender.py`

## How to Test

### Option 1: Quick Test (Recommended)
```bash
# Test text message only
python test_quick.py text

# Test image message only  
python test_quick.py image

# Test both
python test_quick.py
```

### Option 2: Interactive Test Suite
```bash
python test_kakao_sender.py
```
Then follow the menu prompts.

### Option 3: Manual Test via Main Application
```bash
# Run your main NND B1 task (includes text messages)
python main.py
```

## What Each Test Does

### Text Message Test:
1. Opens the specified chatroom
2. Sends a test message with unique timestamp
3. Verifies the message was sent correctly
4. Cleans up windows

### Image Test:
1. Opens the specified chatroom
2. Uses Ctrl+T to open file dialog
3. Navigates to your image file
4. Sends the image
5. Cleans up windows

## Expected Output

### Success:
```
✅ Text message test PASSED
✅ Image message test PASSED
```

### Common Issues:
- **Chatroom not found**: Update chatroom name in test scripts
- **KakaoTalk not running**: Start KakaoTalk and log in
- **Image not found**: Place image in `image/` folder
- **Permission errors**: Run as administrator if needed

## Troubleshooting

1. **If chatroom name is wrong:**
   - Open KakaoTalk manually
   - Check exact chatroom name (including spaces, parentheses)
   - Update `CHATROOMS` variable in test files

2. **If image path is wrong:**
   - Check the exact filename (case-sensitive)
   - Make sure file extension matches (.png, .jpg, etc.)

3. **If automation fails:**
   - Make sure KakaoTalk window is visible (not minimized)
   - Try running with administrator privileges
   - Check if any antivirus is blocking automation

## Test Files Created:
- `test_quick.py` - Quick command-line tests
- `test_kakao_sender.py` - Interactive test suite  
- `image/` - Directory for test images