import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os
import subprocess
import threading
import time

class AutomationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Automation System")
        self.root.geometry("1400x750")
        self.root.configure(bg='#2b2b2b')
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        
        # Title
        title = tk.Label(root, text="🤖 AI Automation System", 
                        font=("Arial", 20, "bold"), 
                        bg='#2b2b2b', fg='#00ff00')
        title.pack(pady=15)
        
        # Main container for two columns
        main_container = tk.Frame(root, bg='#2b2b2b')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left column - Controls (40% width)
        left_frame = tk.Frame(main_container, bg='#2b2b2b', width=500)
        left_frame.pack(side='left', fill='both', padx=(10, 5))
        left_frame.pack_propagate(False)
        
        # Right column - Execution Output (60% width)
        right_frame = tk.Frame(main_container, bg='#1a1a1a')
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 10))
        
        # Notebook for tabs in left column
        self.notebook = ttk.Notebook(left_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.create_record_tab()
        self.create_replay_tab()
        
        # Output section in right column
        output_title = tk.Label(right_frame, text="📊 EXECUTION OUTPUT", 
                               font=("Arial", 16, "bold"), 
                               bg='#1a1a1a', fg='#00ff00')
        output_title.pack(pady=10)
        
        # Single large output text area
        self.main_output = scrolledtext.ScrolledText(right_frame, 
                                                     height=35, 
                                                     bg='#0a0a0a', 
                                                     fg='#00ff00',
                                                     font=("Courier New", 10),
                                                     wrap='word')
        self.main_output.pack(pady=10, padx=15, fill='both', expand=True)
        
        # Status bar
        self.status_label = tk.Label(root, text="Ready", 
                                     bg='#1a1a1a', fg='#00ff00', 
                                     font=("Arial", 10), 
                                     anchor='w', padx=10)
        self.status_label.pack(side='bottom', fill='x')
        
        # Bind ESC key to stop replay
        root.bind('<Escape>', lambda e: self.stop_replay())
    
    def create_record_tab(self):
        """Create the recording tab"""
        record_frame = tk.Frame(self.notebook, bg='#2b2b2b')
        self.notebook.add(record_frame, text="📹 Record")
        
        # Instructions
        instructions = tk.Label(record_frame, 
                               text="Record your workflow",
                               font=("Arial", 11, "bold"), 
                               bg='#2b2b2b', fg='#ffffff')
        instructions.pack(pady=15)
        
        # Filename input
        filename_frame = tk.Frame(record_frame, bg='#2b2b2b')
        filename_frame.pack(pady=10)
        
        tk.Label(filename_frame, text="Recording Name:", 
                bg='#2b2b2b', fg='#ffffff', 
                font=("Arial", 10)).pack(anchor='w', padx=5)
        
        self.record_filename = tk.Entry(filename_frame, width=35, 
                                        font=("Arial", 10))
        self.record_filename.insert(0, "my_recording")
        self.record_filename.pack(pady=5, padx=5)
        
        tk.Label(filename_frame, text="(will save as .json)", 
                bg='#2b2b2b', fg='#888888', 
                font=("Arial", 8)).pack()
        
        # Controls info
        controls_text = """🎮 CONTROLS:
        
• Press F9  - Start Recording
  (5 second countdown)
  
• Press F10 - Stop & Save

📝 Records:
• Mouse clicks (single/double)
• Keyboard typing
• Copy/Paste (Ctrl+C/V)
• Mouse positions"""
        
        controls = tk.Label(record_frame, text=controls_text,
                           font=("Arial", 9), 
                           bg='#1a1a1a', fg='#00ff00',
                           justify='left', padx=15, pady=10)
        controls.pack(pady=15, padx=15, fill='x')
        
        # Start recording button
        self.record_btn = tk.Button(record_frame, 
                                    text="🔴 START RECORDING",
                                    font=("Arial", 12, "bold"),
                                    bg='#ff3333', fg='white',
                                    width=25, height=2,
                                    command=self.start_recording)
        self.record_btn.pack(pady=20)
    
    def create_replay_tab(self):
        """Create the replay tab"""
        replay_frame = tk.Frame(self.notebook, bg='#2b2b2b')
        self.notebook.add(replay_frame, text="▶️ Replay")
        
        # Recording selection
        tk.Label(replay_frame, text="Select Recording:", 
                bg='#2b2b2b', fg='#ffffff', 
                font=("Arial", 11, "bold")).pack(anchor='w', padx=15, pady=(15,5))
        
        self.recording_listbox = tk.Listbox(replay_frame, 
                                           height=5, 
                                           width=45,
                                           bg='#1a1a1a', 
                                           fg='#00ff00',
                                           font=("Courier", 9))
        self.recording_listbox.pack(pady=5, padx=15, fill='x')
        
        tk.Button(replay_frame, text="🔄 Refresh List", 
                 command=self.refresh_recordings,
                 bg='#444444', fg='#ffffff',
                 font=("Arial", 9)).pack(pady=5)
        
        # Configuration
        config_frame = tk.LabelFrame(replay_frame, 
                                    text="⚙️ Configuration", 
                                    bg='#2b2b2b', fg='#ffffff',
                                    font=("Arial", 10, "bold"))
        config_frame.pack(pady=15, padx=15, fill='x')
        
        # Email settings
        tk.Label(config_frame, text="Base Email:", 
                bg='#2b2b2b', fg='#ffffff',
                font=("Arial", 9)).pack(anchor='w', padx=10, pady=(10,2))
        self.email_entry = tk.Entry(config_frame, width=35, font=("Arial", 9))
        self.email_entry.insert(0, "gamindos8@gmail.com")
        self.email_entry.pack(padx=10, pady=(0,10))
        
        # Count settings in horizontal layout
        count_frame = tk.Frame(config_frame, bg='#2b2b2b')
        count_frame.pack(pady=5, padx=10, fill='x')
        
        tk.Label(count_frame, text="Start:", 
                bg='#2b2b2b', fg='#ffffff',
                font=("Arial", 9)).grid(row=0, column=0, sticky='e', padx=5)
        self.start_count = tk.Entry(count_frame, width=8, font=("Arial", 9))
        self.start_count.insert(0, "1")
        self.start_count.grid(row=0, column=1, padx=5)
        
        tk.Label(count_frame, text="End:", 
                bg='#2b2b2b', fg='#ffffff',
                font=("Arial", 9)).grid(row=0, column=2, sticky='e', padx=5)
        self.end_count = tk.Entry(count_frame, width=8, font=("Arial", 9))
        self.end_count.insert(0, "10")
        self.end_count.grid(row=0, column=3, padx=5)
        
        # Smart wait checkbox
        self.smart_wait_var = tk.BooleanVar(value=True)
        tk.Checkbutton(config_frame, 
                      text="✓ Enable Smart Wait",
                      variable=self.smart_wait_var,
                      bg='#2b2b2b', fg='#ffffff',
                      selectcolor='#1a1a1a',
                      font=("Arial", 9)).pack(pady=10)
        
        # Replay buttons
        self.replay_btn = tk.Button(replay_frame, 
                 text="▶️ START REPLAY",
                 font=("Arial", 12, "bold"),
                 bg='#00cc00', fg='white',
                 width=25, height=2,
                 command=self.start_replay)
        self.replay_btn.pack(pady=10)
        
        self.stop_btn = tk.Button(replay_frame, 
                 text="⛔ STOP REPLAY",
                 font=("Arial", 10, "bold"),
                 bg='#ff3333', fg='white',
                 width=25,
                 command=self.stop_replay)
        self.stop_btn.pack(pady=5)
        
        tk.Label(replay_frame, text="💡 Press ESC to stop anytime",
                bg='#2b2b2b', fg='#ffaa00',
                font=("Arial", 8)).pack(pady=10)
        
        # Load recordings on start
        self.refresh_recordings()
    
    def refresh_recordings(self):
        """Refresh the list of available recordings"""
        self.recording_listbox.delete(0, tk.END)
        
        try:
            all_json_files = [f for f in os.listdir('.') if f.endswith('.json')]
            exclude_files = ['steps_config.json', 'package.json', 'tsconfig.json']
            
            found_recordings = []
            for filename in sorted(all_json_files):
                if filename not in exclude_files:
                    try:
                        with open(filename, 'r') as f:
                            data = json.load(f)
                            if isinstance(data, list) and len(data) > 0:
                                # Check if it looks like a recording (has type, x, y, or keys)
                                first_item = data[0]
                                if isinstance(first_item, dict) and 'type' in first_item:
                                    action_count = len(data)
                                    display_text = f"{filename} ({action_count} actions)"
                                    self.recording_listbox.insert(tk.END, display_text)
                                    found_recordings.append(filename)
                    except:
                        pass
            
            if len(found_recordings) == 0:
                self.recording_listbox.insert(tk.END, "No recordings found - record one first!")
                
        except Exception as e:
            self.recording_listbox.insert(tk.END, f"Error: {str(e)}")
    
    def start_recording(self):
        """Start the recording process"""
        filename = self.record_filename.get().strip()
        if not filename:
            messagebox.showerror("Error", "Please enter a recording name")
            return
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        self.main_output.delete(1.0, tk.END)
        self.main_output.insert(tk.END, "="*70 + "\n")
        self.main_output.insert(tk.END, "📹 RECORDING MODE\n")
        self.main_output.insert(tk.END, "="*70 + "\n\n")
        self.main_output.insert(tk.END, f"Will save to: {filename}\n\n")
        self.main_output.insert(tk.END, "[*] CONTROLS:\n")
        self.main_output.insert(tk.END, "   Press F9  - Start Recording (5 sec countdown)\n")
        self.main_output.insert(tk.END, "   Press F10 - Stop & Save\n\n")
        self.main_output.insert(tk.END, "="*70 + "\n")
        self.main_output.insert(tk.END, "[READY] Switch to your app and press F9...\n")
        self.main_output.insert(tk.END, "="*70 + "\n\n")
        self.status_label.config(text=f"🔴 Ready to record {filename}")
        self.record_btn.config(text="⏸️ RECORDING...")
        
        # Run recording in background
        def run_recording():
            try:
                import sys
                # Create a new Python process with unbuffered output
                if sys.platform == 'win32':
                    # Windows-specific: use CREATE_NO_WINDOW to hide console
                    creationflags = subprocess.CREATE_NO_WINDOW
                else:
                    creationflags = 0
                
                # Pass filename as command-line argument instead of stdin
                process = subprocess.Popen(
                    [sys.executable, 'record_actions.py', filename],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True,
                    creationflags=creationflags
                )
                
                # Read output with timeout to keep GUI responsive
                while True:
                    line = process.stdout.readline()
                    if not line:
                        if process.poll() is not None:
                            break
                        time.sleep(0.1)
                        continue
                    
                    self.main_output.insert(tk.END, line)
                    self.main_output.see(tk.END)
                    self.root.update_idletasks()
                
                process.wait()
                
                # Check if file was created
                if os.path.exists(filename):
                    self.status_label.config(text=f"✅ Saved to {filename}!")
                    self.main_output.insert(tk.END, f"\n" + "="*70 + "\n")
                    self.main_output.insert(tk.END, f"✅ SUCCESS! Recording saved: {filename}\n")
                    self.main_output.insert(tk.END, "="*70 + "\n")
                    self.main_output.see(tk.END)
                    messagebox.showinfo("Success", f"Recording saved to {filename}")
                    self.refresh_recordings()
                else:
                    self.status_label.config(text="⚠️ File not found")
                    self.main_output.insert(tk.END, f"\n⚠️ Warning: {filename} not found\n")
                
                self.record_btn.config(text="🔴 START RECORDING")
                
            except Exception as e:
                import traceback
                error_msg = traceback.format_exc()
                self.main_output.insert(tk.END, f"\n❌ Error: {str(e)}\n{error_msg}\n")
                self.status_label.config(text="❌ Recording failed")
                self.record_btn.config(text="🔴 START RECORDING")
        
        thread = threading.Thread(target=run_recording, daemon=True)
        thread.start()
    
    def start_replay(self):
        """Start the replay process"""
        selection = self.recording_listbox.curselection()
        if not selection:
            messagebox.showerror("Error", "Please select a recording to replay")
            return
        
        # Extract filename from selection
        selected_text = self.recording_listbox.get(selection[0])
        if "No recordings" in selected_text:
            messagebox.showerror("Error", "No recordings available")
            return
        
        filename = selected_text.split(' (')[0]
        
        # Get configuration
        email = self.email_entry.get().strip()
        start = self.start_count.get().strip()
        end = self.end_count.get().strip()
        smart_wait = self.smart_wait_var.get()
        
        # Validation
        if not email or '@' not in email:
            messagebox.showerror("Error", "Please enter a valid email")
            return
        
        try:
            start_num = int(start)
            end_num = int(end)
            if start_num > end_num:
                messagebox.showerror("Error", "Start count must be <= End count")
                return
        except ValueError:
            messagebox.showerror("Error", "Start and End counts must be numbers")
            return
        
        # Confirm
        count = end_num - start_num + 1
        if not messagebox.askyesno("Confirm", 
                                   f"This will create {count} accounts\n"
                                   f"From +{start_num} to +{end_num}\n"
                                   f"Using: {filename}\n\n"
                                   f"Continue?"):
            return
        
        self.main_output.delete(1.0, tk.END)
        self.main_output.insert(tk.END, "="*70 + "\n")
        self.main_output.insert(tk.END, "▶️ REPLAY MODE\n")
        self.main_output.insert(tk.END, "="*70 + "\n\n")
        self.main_output.insert(tk.END, f"Recording: {filename}\n")
        self.main_output.insert(tk.END, f"Email Base: {email}\n")
        self.main_output.insert(tk.END, f"Range: +{start} to +{end} ({count} accounts)\n")
        self.main_output.insert(tk.END, f"Smart Wait: {'ENABLED' if smart_wait else 'DISABLED'}\n")
        self.main_output.insert(tk.END, "="*70 + "\n\n")
        self.status_label.config(text=f"▶️ Replaying {count} iterations...")
        
        # Disable button during replay
        self.replay_btn.config(state='disabled', text="⏸️ RUNNING...")
        
        # Run replay in background
        def run_replay():
            try:
                # Use auto_replay.py directly with Python API
                import sys
                sys.path.insert(0, os.getcwd())
                
                # Temporarily modify RECORD_FILE in auto_replay
                import auto_replay
                auto_replay.RECORD_FILE = filename
                auto_replay.stop_replay = False  # Reset stop flag
                
                # Load actions
                with open(filename, 'r') as f:
                    import json
                    actions = json.load(f)
                
                self.main_output.insert(tk.END, f"Loaded {len(actions)} actions from recording\n\n")
                self.main_output.see(tk.END)
                
                # Split email
                email_name, email_domain = email.split('@')
                
                # Run replay loop
                for current_count in range(start_num, end_num + 1):
                    # Check if stop was requested
                    if auto_replay.stop_replay:
                        self.main_output.insert(tk.END, f"\n\n{'='*70}\n")
                        self.main_output.insert(tk.END, f"⛔ STOPPED at account +{current_count}\n")
                        self.main_output.insert(tk.END, f"✓ Completed {current_count - start_num} of {count} accounts\n")
                        self.main_output.insert(tk.END, f"{'='*70}\n")
                        self.main_output.see(tk.END)
                        self.status_label.config(text=f"⛔ Stopped at +{current_count}")
                        break
                    
                    self.main_output.insert(tk.END, f"\n{'='*70}\n")
                    self.main_output.insert(tk.END, f"  ACCOUNT #{current_count - start_num + 1} of {count} (Email +{current_count})\n")
                    self.main_output.insert(tk.END, f"{'='*70}\n")
                    self.main_output.see(tk.END)
                    self.root.update()
                    
                    current_email = f"{email_name}+{current_count}@{email_domain}"
                    random_name = auto_replay.generate_random_name()
                    
                    self.main_output.insert(tk.END, f"Email: {current_email}\n")
                    self.main_output.insert(tk.END, f"Name: {random_name}\n\n")
                    self.main_output.see(tk.END)
                    
                    # Replay actions
                    result = auto_replay.replay_actions(actions, current_email, random_name, smart_wait)
                    
                    # Check if stopped during replay
                    if result == False or auto_replay.stop_replay:
                        self.main_output.insert(tk.END, f"\n\n{'='*70}\n")
                        self.main_output.insert(tk.END, f"⛔ STOPPED at account +{current_count}\n")
                        self.main_output.insert(tk.END, f"✓ Completed {current_count - start_num} of {count} accounts\n")
                        self.main_output.insert(tk.END, f"{'='*70}\n")
                        self.main_output.see(tk.END)
                        self.status_label.config(text=f"⛔ Stopped at +{current_count}")
                        break
                    
                    self.main_output.insert(tk.END, f"\n✓ Account +{current_count} completed!\n")
                    self.main_output.see(tk.END)
                    self.root.update()
                    
                    time.sleep(2)
                else:
                    # Completed all accounts (no break)
                    self.main_output.insert(tk.END, f"\n{'='*70}\n")
                    self.main_output.insert(tk.END, f"✓ ALL DONE! Successfully created {count} accounts\n")
                    self.main_output.insert(tk.END, f"{'='*70}\n")
                    self.main_output.see(tk.END)
                    self.status_label.config(text=f"✅ Completed {count} iterations!")
                    messagebox.showinfo("Complete", f"Successfully completed {count} accounts!")
                
                # Reset buttons after completion or stop
                self.replay_btn.config(state='normal', text="▶️ START REPLAY")
                
            except Exception as e:
                import traceback
                error_msg = traceback.format_exc()
                self.main_output.insert(tk.END, f"\n❌ Error: {str(e)}\n{error_msg}\n")
                self.main_output.see(tk.END)
                self.status_label.config(text="❌ Replay failed")
                self.replay_btn.config(state='normal', text="▶️ START REPLAY")
        
        thread = threading.Thread(target=run_replay, daemon=True)
        thread.start()
    
    def stop_replay(self):
        """Stop the current replay"""
        import auto_replay
        auto_replay.stop_replay = True
        self.main_output.insert(tk.END, "\n\n⛔ Stopping replay...\n")
        self.status_label.config(text="⛔ Stopping...")

if __name__ == "__main__":
    root = tk.Tk()
    app = AutomationGUI(root)
    root.mainloop()
