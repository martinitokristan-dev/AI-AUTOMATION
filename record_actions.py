# -*- coding: utf-8 -*-
import json
import time
import sys
import threading
from pynput import mouse, keyboard
from pynput.keyboard import Key, Controller as KeyboardController
import pyautogui

# Force UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')

# Configuration
RECORD_FILE = "recorded_actions.json"
actions = []
recording = False
start_time = None

# Controllers
kb_controller = KeyboardController()

# Track clicks for double-click detection
last_click_time = 0
last_click_pos = None
DOUBLE_CLICK_THRESHOLD = 0.5  # seconds

# Track modifier keys
ctrl_pressed = False

print("="*60, flush=True)
print("  AUTOMATIC ACTION RECORDER", flush=True)
print("="*60, flush=True)

# Check if filename provided as command-line argument
if len(sys.argv) > 1:
    filename_input = sys.argv[1].strip()
    if filename_input:
        if not filename_input.endswith('.json'):
            filename_input += '.json'
        RECORD_FILE = filename_input
        print(f"\nWill save to: {RECORD_FILE}", flush=True)
else:
    # Ask for custom filename
    print("\nSave recording as:", flush=True)
    filename_input = input("Enter filename (or press Enter for 'recorded_actions.json'): ").strip()
    if filename_input:
        if not filename_input.endswith('.json'):
            filename_input += '.json'
        RECORD_FILE = filename_input
        print(f"Will save to: {RECORD_FILE}", flush=True)
    else:
        print(f"Will save to: {RECORD_FILE} (default)", flush=True)

print("\nThis will record EVERYTHING you do:", flush=True)
print("  - Mouse clicks (left, right, double)", flush=True)
print("  - Keyboard typing", flush=True)
print("  - Ctrl+C (copy) and Ctrl+V (paste)", flush=True)
print("  - Position of each action", flush=True)
print(flush=True)
print("Press F9 to START recording", flush=True)
print("Press F10 to STOP recording and save", flush=True)
print("="*60, flush=True)

def get_timestamp():
    """Get time elapsed since recording started"""
    if start_time:
        return round(time.time() - start_time, 2)
    return 0

def on_click(x, y, button, pressed):
    """Capture mouse clicks"""
    global recording, last_click_time, last_click_pos
    if not recording or not pressed:
        return
    
    current_time = get_timestamp()
    is_double_click = False
    
    # Check if this is a double-click
    if last_click_pos and last_click_pos == (x, y):
        time_diff = current_time - last_click_time
        if time_diff < DOUBLE_CLICK_THRESHOLD:
            is_double_click = True
    
    action = {
        "type": "double_click" if is_double_click else "click",
        "x": x,
        "y": y,
        "button": str(button).replace("Button.", ""),
        "timestamp": current_time
    }
    actions.append(action)
    
    action_name = "Double-Click" if is_double_click else "Click"
    print(f"[{current_time}s] {action_name} {button} at ({x}, {y})")
    
    last_click_time = current_time
    last_click_pos = (x, y)

def on_press(key):
    """Capture keyboard presses"""
    global recording, start_time, ctrl_pressed
    
    # F9 to start
    if key == keyboard.Key.f9 and not recording:
        print("\n[*] Starting in 5 seconds... Switch to your application!", flush=True)
        for i in range(5, 0, -1):
            print(f"   {i}...", flush=True)
            time.sleep(1)
        
        recording = True
        start_time = time.time()
        print("\n[RECORDING] Recording started! Do your task now...", flush=True)
        print("Press F10 when finished.\n", flush=True)
        
        # Start timer thread
        import threading
        def show_timer():
            while recording:
                elapsed = int(time.time() - start_time)
                mins = elapsed // 60
                secs = elapsed % 60
                print(f"\r[TIME] Recording time: {mins:02d}:{secs:02d}", end="", flush=True)
                time.sleep(1)
        
        timer_thread = threading.Thread(target=show_timer, daemon=True)
        timer_thread.start()
        return
    
    # F10 to stop
    if key == keyboard.Key.f10 and recording:
        recording = False
        print("\n\n[STOP] Recording stopped!", flush=True)
        save_recording()
        return False  # Stop listener
    
    if not recording:
        return
    
    # Track Ctrl key state
    if key == Key.ctrl_l or key == Key.ctrl_r:
        ctrl_pressed = True
        return
    
    # Capture typing
    try:
        char = key.char
        
        # Detect Ctrl+C (copy) as \u0003 and Ctrl+V (paste) as \u0016
        if char == '\u0003':  # Ctrl+C
            action = {
                "type": "hotkey",
                "keys": "ctrl+c",
                "action": "copy",
                "timestamp": get_timestamp()
            }
            actions.append(action)
            print(f"[{get_timestamp()}s] Hotkey: Ctrl+C (copy)")
        elif char == '\u0016':  # Ctrl+V
            action = {
                "type": "hotkey",
                "keys": "ctrl+v",
                "action": "paste",
                "timestamp": get_timestamp()
            }
            actions.append(action)
            print(f"[{get_timestamp()}s] Hotkey: Ctrl+V (paste)")
        # Detect Ctrl+C (copy) and Ctrl+V (paste) when ctrl_pressed is tracked
        elif ctrl_pressed and char in ['c', 'v']:
            action_type = "copy" if char == 'c' else "paste"
            action = {
                "type": "hotkey",
                "keys": f"ctrl+{char}",
                "action": action_type,
                "timestamp": get_timestamp()
            }
            actions.append(action)
            print(f"[{get_timestamp()}s] Hotkey: Ctrl+{char.upper()} ({action_type})")
        else:
            action = {
                "type": "type",
                "key": char,
                "timestamp": get_timestamp()
            }
            actions.append(action)
            print(f"[{get_timestamp()}s] Type: {char}")
    except AttributeError:
        # Special keys
        key_name = str(key).replace("Key.", "")
        
        action = {
            "type": "key",
            "key": key_name,
            "timestamp": get_timestamp()
        }
        actions.append(action)
        print(f"[{get_timestamp()}s] Key: {key_name}")

def on_release(key):
    """Track when Ctrl is released"""
    global ctrl_pressed
    if key == Key.ctrl_l or key == Key.ctrl_r:
        ctrl_pressed = False

def save_recording():
    """Save recorded actions to file"""
    if not actions:
        print("No actions recorded!", flush=True)
        return
    
    # Group actions and calculate wait times
    processed = []
    for i, action in enumerate(actions):
        if i > 0:
            wait_time = round(action['timestamp'] - actions[i-1]['timestamp'], 2)
        else:
            wait_time = 0
        
        action['wait'] = wait_time
        processed.append(action)
    
    with open(RECORD_FILE, 'w') as f:
        json.dump(processed, f, indent=4)
    
    print(f"\n[SUCCESS] Saved {len(processed)} actions to {RECORD_FILE}", flush=True)
    print("You can now run: python auto_replay.py", flush=True)

# Start listeners
print("\nListeners ready. Press F9 to start recording your workflow...", flush=True)

with mouse.Listener(on_click=on_click) as m_listener:
    with keyboard.Listener(on_press=on_press, on_release=on_release) as k_listener:
        k_listener.join()
        m_listener.stop()

print("\nRecording session ended.", flush=True)
