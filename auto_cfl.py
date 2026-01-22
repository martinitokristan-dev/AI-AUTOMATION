import pyautogui
import time
import json
import os
import sys

import random
import string
import ctypes

# Fix for high-DPI screens (Windows scaling issue)
# For gaming laptops with high DPI displays
# DISABLED - coordinates were recorded without DPI awareness
# try:
#     # Try newer DPI awareness method first (Windows 10 1703+)
#     ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
# except:
#     try:
#         # Fallback to older method
#         ctypes.windll.user32.SetProcessDPIAware()
#     except:
#         pass

CONFIG_FILE = "steps_config.json"

# Scaling factor for high-DPI displays
# If clicks are "close but not exact", adjust this value
# Common values: 1.0 (no scaling), 1.25, 1.5, 2.0
COORDINATE_SCALE = 1.0

# Fine-tune offset adjustments (in pixels)
# Positive X = shift RIGHT, Negative X = shift LEFT
# Positive Y = shift DOWN, Negative Y = shift UP
X_OFFSET = 300
Y_OFFSET = 200

def check_screen_info():
    """Display screen information for debugging"""
    screen_width, screen_height = pyautogui.size()
    print(f"Screen Resolution: {screen_width}x{screen_height}")
    return screen_width, screen_height

def generate_random_name():
    # 5 letters + 4 numbers
    letters = ''.join(random.choices(string.ascii_lowercase, k=5))
    nums = ''.join(random.choices(string.digits, k=4))
    return letters + nums

def main():
    print("="*60)
    print("  AUTOMATION RUNNER")
    print("="*60)
    
    # Check screen info
    check_screen_info()
    
    # 1. Load Configuration
    if not os.path.exists(CONFIG_FILE):
        print(f"Error: {CONFIG_FILE} not found!")
        print("Please run 'get_coords.py' first to record your steps.")
        return

    with open(CONFIG_FILE, 'r') as f:
        steps = json.load(f)
    
    # Sort steps by step_id to ensure correct order (1 to 55)
    steps = sorted(steps, key=lambda x: x['step_id'])
    print(f"Loaded {len(steps)} steps (sorted from step 1 to {steps[-1]['step_id']}).")
    
    # TEST MODE - Verify coordinates
    test_mode = input("\nRun TEST MODE first? (y/n) [y]: ").strip().lower()
    if test_mode != 'n':
        test_all = input("Test ALL 55 steps quickly? (y/n) [n]: ").strip().lower()
        num_steps = len(steps) if test_all == 'y' else 5
        
        print("\n" + "="*60)
        print(f"  TEST MODE - Verifying {'ALL ' + str(num_steps) if test_all == 'y' else 'first 5'} steps")
        print("="*60)
        print(f"Current offsets: X={X_OFFSET}, Y={Y_OFFSET}")
        print("Watch your mouse cursor move to each position...")
        time.sleep(3)
        
        for i, step in enumerate(steps[:num_steps]):
            # Apply scaling factor and offsets
            scaled_x = int(step['x'] * COORDINATE_SCALE) + X_OFFSET
            scaled_y = int(step['y'] * COORDINATE_SCALE) + Y_OFFSET
            
            print(f"\nStep {step['step_id']}: {step['name']}")
            print(f"  Original: ({step['x']}, {step['y']})")
            print(f"  Adjusted: ({scaled_x}, {scaled_y}) [Scale:{COORDINATE_SCALE}, Offset:+{X_OFFSET},+{Y_OFFSET}]")
            print(f"  Moving...")
            pyautogui.moveTo(scaled_x, scaled_y, duration=1.5)  # Slow movement
            time.sleep(2)
        
        print("\n" + "="*60)
        confirm = input("Were ALL positions correct? (y/n): ").strip().lower()
        if confirm != 'y':
            print("\nPositions are OFF. Adjust the offset values in auto_cfl.py:")
            print("- Cursor needs to go RIGHT? Increase X_OFFSET (try +50, +100, etc.)")
            print("- Cursor needs to go LEFT? Decrease X_OFFSET (try -50, -100, etc.)")
            print("- Cursor needs to go DOWN? Increase Y_OFFSET (try +50, +100, etc.)")
            print("- Cursor needs to go UP? Decrease Y_OFFSET (try -50, -100, etc.)")
            print(f"\nEdit auto_cfl.py lines ~23-24:")
            print(f"X_OFFSET = {X_OFFSET}  # Change this")
            print(f"Y_OFFSET = {Y_OFFSET}  # Change this")
            return
        print("Test passed! Starting full automation...\n")

    # 2. Get Email Details
    # Defaulting to user request: gamindos8+9@gmail.com
    default_email = "gamindos8@gmail.com"
    default_start = "21"
    
    base_email = input(f"Enter your base email [{default_email}]: ").strip() or default_email
    if "@" not in base_email:
        print("Invalid email.")
        return
        
    start_count_input = input(f"Start count at [{default_start}]: ").strip() or default_start
    current_count = int(start_count_input)
    
    # Split email for incrementing
    email_name, email_domain = base_email.split("@")
    
    print("\nStarting in 5 seconds... SWITCH TO YOUR GAME WINDOW NOW!")
    time.sleep(5)
    
    try:
        while True:
            # Stop at +230 as requested
            if current_count > 230:
                print("Reached limit +230. Stopping.")
                break

            print(f"\n--- LOOP: Account +{current_count} ---")
            
            # Construct the email with alias
            current_email = f"{email_name}+{current_count}@{email_domain}"
            print(f"Current Email: {current_email}")

            for step in steps:
                print(f"Executing Step {step['step_id']}: {step['name']}")
                
                # Apply scaling factor and offsets to coordinates
                scaled_x = int(step['x'] * COORDINATE_SCALE) + X_OFFSET
                scaled_y = int(step['y'] * COORDINATE_SCALE) + Y_OFFSET
                
                # Move to position
                pyautogui.moveTo(scaled_x, scaled_y, duration=0.5)
                
                action = step.get('action', 'click')
                data = step.get('data', '')
                
                # SPECIAL RULE: If step 18, override with random name
                if step['step_id'] == 18: 
                    action = 'type_text'
                    data = generate_random_name()
                    print(f"  -> Generated Random Name: {data}")

                if action == 'type_email':
                    pyautogui.click()
                    time.sleep(0.5)
                    pyautogui.hotkey('ctrl', 'a')
                    pyautogui.press('backspace') 
                    time.sleep(0.1)
                    pyautogui.typewrite(current_email, interval=0.05)
                    
                elif action == 'type_text':
                    pyautogui.click()
                    time.sleep(0.5)
                    pyautogui.typewrite(data, interval=0.05)

                    
                elif action == 'copy':
                    # Click to focus/select then Copy
                    pyautogui.click() 
                    time.sleep(0.2)
                    pyautogui.hotkey('ctrl', 'c')
                    
                elif action == 'paste':
                    pyautogui.click()
                    time.sleep(0.5)
                    pyautogui.hotkey('ctrl', 'v')
                    
                elif action == 'double_click':
                    pyautogui.doubleClick()
                    
                else: # Default click
                    pyautogui.click()
                
                # Wait for loading
                wait_time = step.get('wait', 1.0)
                if wait_time > 0:
                    print(f"  Waiting {wait_time}s...")
                    time.sleep(wait_time)
            
            current_count += 1
            print("Loop finished. Restarting for next account...")
            
    except KeyboardInterrupt:
        print("\nStopped by user.")

if __name__ == "__main__":
    main()
