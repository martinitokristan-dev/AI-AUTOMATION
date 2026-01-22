import pyautogui
import time
import json
import os
import random
import string
from PIL import ImageGrab

RECORD_FILE = "recorded_actions.json"
stop_replay = False  # Global flag to stop replay

def wait_for_element_ready(x, y, timeout=10, check_interval=0.5):
    """Wait for element at coordinates to be ready (screen stops changing)"""
    start_time = time.time()
    last_pixel_color = None
    stable_count = 0
    
    print(f" [Waiting for element at ({x},{y}) to be ready...]", end="")
    
    while time.time() - start_time < timeout:
        try:
            # Get pixel color at coordinates
            screenshot = ImageGrab.grab(bbox=(x-2, y-2, x+2, y+2))
            current_color = screenshot.getpixel((2, 2))
            
            # Check if pixel color is stable (screen loaded)
            if current_color == last_pixel_color:
                stable_count += 1
                if stable_count >= 2:  # Stable for 2 checks = ready
                    print(f" Ready! ", end="")
                    return True
            else:
                stable_count = 0
            
            last_pixel_color = current_color
            time.sleep(check_interval)
        except:
            time.sleep(check_interval)
    
    print(f" Timeout! ", end="")
    return False  # Timeout, proceed anyway

def generate_random_name():
    """Generate random name: 5 letters + 4 numbers"""
    letters = ''.join(random.choices(string.ascii_lowercase, k=5))
    nums = ''.join(random.choices(string.digits, k=4))
    return letters + nums

def replay_actions(actions, current_email, random_name, smart_wait=True):
    """Replay recorded actions with substitutions"""
    global stop_replay
    print(f"\nReplaying {len(actions)} actions...")
    if smart_wait:
        print("Smart Wait: ENABLED (will wait for elements to load)")
    
    typing_buffer = ""  # Track typed text
    skip_until_index = -1  # Skip typing actions that are part of a detected pattern
    chars_already_typed = 0  # Track how many chars from current sequence are on screen
    
    for i, action in enumerate(actions):
        # Check if stop was requested
        if stop_replay:
            print("\n\n⛔ REPLAY STOPPED BY USER")
            stop_replay = False  # Reset for next replay
            return False
        
        # Skip if we're in a detected pattern
        if i < skip_until_index:
            continue
            
        print(f"Action {i+1}/{len(actions)}: {action['type']}", end="")
        
        # Wait before action
        if action.get('wait', 0) > 0:
            time.sleep(action['wait'])
        
        action_type = action['type']
        
        if action_type == "click":
            x, y = action['x'], action['y']
            button = action.get('button', 'left')
            print(f" at ({x}, {y})", end="")
            typing_buffer = ""  # Reset buffer on click
            chars_already_typed = 0  # Reset counter
            
            # Smart wait: Wait for element to be ready before clicking
            if smart_wait and action.get('wait', 0) > 1:  # Only for clicks with delays
                wait_for_element_ready(x, y, timeout=15)
            
            print("")  # New line after wait
            pyautogui.moveTo(x, y, duration=0.3)
            
            if button == 'left':
                pyautogui.click()
            elif button == 'right':
                pyautogui.rightClick()
        
        elif action_type == "double_click":
            x, y = action['x'], action['y']
            print(f" at ({x}, {y})", end="")
            typing_buffer = ""  # Reset buffer on click
            chars_already_typed = 0  # Reset counter
            
            # Smart wait for double-clicks too
            if smart_wait and action.get('wait', 0) > 1:
                wait_for_element_ready(x, y, timeout=15)
            
            print("")  # New line
            pyautogui.moveTo(x, y, duration=0.3)
            pyautogui.doubleClick()
        
        elif action_type == "hotkey":
            keys = action['keys']
            hotkey_action = action.get('action', '')
            print(f" {keys} ({hotkey_action})")
            typing_buffer = ""  # Reset buffer
            chars_already_typed = 0  # Reset counter
            
            # Execute the hotkey
            key_parts = keys.split('+')
            pyautogui.hotkey(*key_parts)
            time.sleep(0.1)
            
        elif action_type == "type":
            char = action['key']
            
            # Look ahead to detect patterns BEFORE typing
            lookahead_buffer = char
            lookahead_indices = [i]  # Track which action indices we're checking
            
            # Collect next typing actions (skip over backspaces to see the final text)
            for j in range(i + 1, min(i + 50, len(actions))):
                next_action = actions[j]
                if next_action['type'] == 'type':
                    lookahead_buffer += next_action['key']
                    lookahead_indices.append(j)
                    # Stop early if we have enough characters to check patterns
                    if len(lookahead_buffer) >= 30:
                        break
                elif next_action['type'] == 'key':
                    # Handle backspaces in the lookahead
                    if next_action.get('key') == 'backspace':
                        if lookahead_buffer:
                            lookahead_buffer = lookahead_buffer[:-1]
                        # Continue looking ahead after backspace
                    elif next_action.get('key') in ['shift', 'shift_r', 'shift_l']:
                        # Ignore shift keys, continue
                        pass
                    elif next_action.get('key') in ['enter', 'tab']:
                        # Stop at enter/tab
                        break
                elif next_action['type'] in ['click', 'double_click', 'hotkey']:
                    # Stop on click/hotkey
                    break
            
            # Check if lookahead buffer is a name (5 letters + 4 numbers) - PRIORITIZE THIS
            is_name_pattern = False
            if len(lookahead_buffer) >= 9:
                first_9 = lookahead_buffer[:9]
                if first_9[:5].isalpha() and first_9[5:9].isdigit():
                    is_name_pattern = True
                    print(f" [NAME DETECTED: '{first_9}' -> replacing with '{random_name}']")
                    
                    # Backspace any characters already typed from this sequence
                    if chars_already_typed > 0:
                        for _ in range(chars_already_typed):
                            pyautogui.press('backspace')
                        time.sleep(0.05)
                    
                    pyautogui.typewrite(random_name, interval=0.05)
                    # Skip all the typing actions that made up the name
                    skip_until_index = lookahead_indices[8] + 1  # Skip first 9 typing actions
                    typing_buffer = ""
                    chars_already_typed = 0
            
            # Check if lookahead buffer is an email
            if not is_name_pattern and '@' in lookahead_buffer and 'gmail.com' in lookahead_buffer:
                print(f" [EMAIL DETECTED: '{lookahead_buffer}' -> replacing with '{current_email}']")
                
                # Backspace any characters already typed from this sequence
                if chars_already_typed > 0:
                    for _ in range(chars_already_typed):
                        pyautogui.press('backspace')
                    time.sleep(0.05)
                
                pyautogui.typewrite(current_email, interval=0.05)
                skip_until_index = lookahead_indices[-1] + 1  # Skip all typing actions
                typing_buffer = ""
                chars_already_typed = 0
            
            # Normal typing - only if we didn't detect a pattern
            elif not is_name_pattern:
                print(f" '{char}'")
                pyautogui.write(char)
                chars_already_typed += 1  # Track that we typed this character
        
        elif action_type == "key":
            key_name = action['key']
            print(f" {key_name}")
            typing_buffer = ""  # Reset buffer
            chars_already_typed = 0  # Reset counter
            
            # Handle special keys
            if key_name == "space":
                pyautogui.press('space')
            elif key_name == "enter":
                pyautogui.press('enter')
            elif key_name == "backspace":
                pyautogui.press('backspace')
            elif key_name == "tab":
                pyautogui.press('tab')
            else:
                # Try to press the key
                try:
                    pyautogui.press(key_name.lower())
                except:
                    print(f" (Couldn't press {key_name})")
        
        time.sleep(0.1)  # Small delay between actions

def main():
    print("="*60)
    print("  AUTOMATIC REPLAY SYSTEM")
    print("="*60)
    
    # Find all recording files
    all_json_files = [f for f in os.listdir('.') if f.endswith('.json')]
    
    # Filter out config files, only keep recording files
    exclude_files = ['steps_config.json', 'package.json', 'tsconfig.json']
    recording_files = []
    
    for f in all_json_files:
        if f not in exclude_files:
            try:
                # Check if it's a valid recording file (has actions array)
                with open(f, 'r') as file:
                    data = json.load(file)
                    if isinstance(data, list):  # Recording files are arrays of actions
                        recording_files.append(f)
            except:
                pass  # Skip invalid JSON files
    
    if not recording_files:
        print("\nError: No recording files found!")
        print("Please run 'python record_actions.py' first to record your workflow.")
        return
    
    # Let user choose which recording to use
    print("\nAvailable recordings:")
    for i, filename in enumerate(recording_files, 1):
        file_size = os.path.getsize(filename)
        with open(filename, 'r') as f:
            action_count = len(json.load(f))
        print(f"  {i}. {filename} ({action_count} actions)")
    
    if len(recording_files) == 1:
        choice = 1
        print(f"\nUsing: {recording_files[0]}")
    else:
        choice_input = input(f"\nChoose recording [1-{len(recording_files)}] or press Enter for default: ").strip()
        if choice_input:
            choice = int(choice_input)
        else:
            choice = 1
    
    selected_file = recording_files[choice - 1]
    print(f"Loading: {selected_file}")
    
    with open(selected_file, 'r') as f:
        actions = json.load(f)
    
    print(f"Loaded {len(actions)} recorded actions.")
    print(f"Loaded {len(actions)} recorded actions.")
    
    # Ask about smart wait feature
    smart_wait_input = input("\nEnable Smart Wait? (waits for buttons to load) [Y/n]: ").strip().lower()
    smart_wait = smart_wait_input != 'n'
    
    # Get email settings
    default_email = "gamindos8@gmail.com"
    default_start = "21"
    
    base_email = input(f"\nEnter your base email [{default_email}]: ").strip() or default_email
    if "@" not in base_email:
        print("Invalid email.")
        return
    
    start_count_input = input(f"Start count at [{default_start}]: ").strip() or default_start
    current_count = int(start_count_input)
    
    end_count = int(input("End at count [230]: ").strip() or "230")
    
    # Split email for incrementing
    email_name, email_domain = base_email.split("@")
    
    print(f"\nWill create accounts from +{current_count} to +{end_count}")
    print("\nStarting in 5 seconds... SWITCH TO YOUR APPLICATION NOW!")
    time.sleep(5)
    
    try:
        while current_count <= end_count:
            print(f"\n{'='*60}")
            print(f"  ACCOUNT +{current_count}")
            print(f"{'='*60}")
            
            # Generate email and random name for this iteration
            current_email = f"{email_name}+{current_count}@{email_domain}"
            random_name = generate_random_name()
            
            print(f"Email: {current_email}")
            print(f"Random Name: {random_name}")
            
            # Replay all recorded actions
            replay_actions(actions, current_email, random_name, smart_wait)
            
            current_count += 1
            print(f"\n✓ Account +{current_count-1} completed!")
            time.sleep(2)  # Brief pause between accounts
            
        print(f"\n{'='*60}")
        print(f"✓ ALL DONE! Created {end_count - int(start_count_input) + 1} accounts.")
        print(f"{'='*60}")
        
    except KeyboardInterrupt:
        print("\n\nStopped by user.")

if __name__ == "__main__":
    main()
