import tkinter as tk
import threading
import pyautogui
import json
import os
import time
import ctypes

# Fix for high-DPI screens (Windows scaling issue)
# MUST match auto_cfl.py DPI settings
try:
    # Try newer DPI awareness method first (Windows 10 1703+)
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
except:
    try:
        # Fallback to older method
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass

CONFIG_FILE = "steps_config.json"
steps = []

class OverlayApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Recorder Overlay")
        self.root.attributes('-alpha', 0.6)  # Transparency
        self.root.attributes('-topmost', True)
        self.root.attributes('-fullscreen', True)
        self.root.config(bg='white')
        self.root.attributes("-transparentcolor", "white") # White becomes click-through transparent

        self.canvas = tk.Canvas(self.root, bg='white', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Start input thread
        self.input_thread = threading.Thread(target=self.record_logic)
        self.input_thread.daemon = True
        self.input_thread.start()

    def draw_point(self, x, y, label, color="red"):
        r = 8
        self.canvas.create_oval(x-r, y-r, x+r, y+r, outline=color, width=3)
        self.canvas.create_text(x + 15, y, text=label, anchor="w", fill="red", font=("Arial", 12, "bold"))

    def record_logic(self):
        print("="*60)
        print("  LIVE RECORDER")
        print("="*60)
        print("Switch to your Game/Browser window.")
        print("Hover your mouse, then look at this terminal to type.")
        print("="*60)
        
        step_count = 1
        try:
            while True:
                print(f"\n--- STEP {step_count} ---")
                name = input("Enter Step Name (or 'done' to finish): ").strip()
                if name.lower() == 'done':
                    break
                
                print(f" > Move mouse to '{name}' and press ENTER... (Don't click, just hover)")
                input() # Wait for Enter
                
                x, y = pyautogui.position()
                print(f"Captured: {x}, {y}")
                
                # Visual Feedback immediately
                self.root.after(0, self.draw_point, x, y, f"{step_count}. {name}", "red")

                print("Select Action Type:")
                print("1. Click (default)")
                print("2. Type Email")
                print("3. Type Text")
                print("4. Copy")
                print("5. Paste")
                print("6. Double Click")
                
                choice = input("Choice (1-6): ").strip()
                action_type = "click"
                extra_data = ""
                
                if choice == '2': action_type = "type_email"
                elif choice == '3': 
                    action_type = "type_text"
                    extra_data = input("Text to type: ").strip()
                elif choice == '4': action_type = "copy"
                elif choice == '5': action_type = "paste"
                elif choice == '6': action_type = "double_click"

                wait_time = input("Seconds to wait (default 1.0): ").strip()
                try:
                    wait = float(wait_time) if wait_time else 1.0
                except:
                    wait = 1.0
                
                steps.append({
                    "step_id": step_count,
                    "name": name,
                    "x": x,
                    "y": y,
                    "wait": wait,
                    "action": action_type,
                    "data": extra_data
                })
                step_count += 1
                
            print("\nRecording finished.")
            with open(CONFIG_FILE, 'w') as f:
                json.dump(steps, f, indent=4)
            print(f"Saved to {os.path.abspath(CONFIG_FILE)}")
            print("You can close the window now.")
            time.sleep(2)
            self.root.quit()
            
        except KeyboardInterrupt:
            print("\nCancelled.")
            self.root.quit()

def main():
    root = tk.Tk()
    app = OverlayApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
