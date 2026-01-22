import tkinter as tk
import json
import os

CONFIG_FILE = "steps_config.json"

class DraggableOverlay:
    def __init__(self, root, steps):
        self.root = root
        self.steps = steps
        self.canvas = tk.Canvas(root, bg='white', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.circles = []
        self.labels = []
        self.dragging = None
        self.drag_data = {"x": 0, "y": 0}
        
        self.create_overlay()
        self.bind_events()
    
    def create_overlay(self):
        """Create all circles and labels"""
        for i, step in enumerate(self.steps):
            x, y = step['x'], step['y']
            name = step['name']
            action = step.get('action', 'click')
            
            # Color code: Blue=Type, Red=Click, Green=Copy/Paste
            color = "red"
            if "type" in action: color = "blue"
            elif action in ["copy", "paste"]: color = "green"
            
            # Draw Circle
            r = 10
            circle = self.canvas.create_oval(x-r, y-r, x+r, y+r, outline=color, width=3, tags=f"circle_{i}")
            
            # Draw Label
            label = self.canvas.create_text(x + 15, y, text=f"{step['step_id']}. {name}", 
                                           anchor="w", fill="green", font=("Arial", 12, "bold"),
                                           tags=f"label_{i}")
            
            self.circles.append((circle, i))
            self.labels.append((label, i))
    
    def bind_events(self):
        """Bind mouse events for dragging"""
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
    
    def on_press(self, event):
        """Handle mouse press - check if clicking on a circle"""
        x, y = event.x, event.y
        items = self.canvas.find_overlapping(x-2, y-2, x+2, y+2)
        
        for item in items:
            tags = self.canvas.gettags(item)
            for tag in tags:
                if tag.startswith("circle_"):
                    step_index = int(tag.split("_")[1])
                    self.dragging = step_index
                    self.drag_data["x"] = x
                    self.drag_data["y"] = y
                    return
    
    def on_drag(self, event):
        """Handle mouse drag - move the circle and label"""
        if self.dragging is not None:
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]
            
            # Move circle and label
            self.canvas.move(f"circle_{self.dragging}", dx, dy)
            self.canvas.move(f"label_{self.dragging}", dx, dy)
            
            # Update drag data
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y
    
    def on_release(self, event):
        """Handle mouse release - update config file with new position"""
        if self.dragging is not None:
            # Get new position from canvas
            circle_coords = self.canvas.coords(f"circle_{self.dragging}")
            new_x = int((circle_coords[0] + circle_coords[2]) / 2)
            new_y = int((circle_coords[1] + circle_coords[3]) / 2)
            
            # Update the step configuration
            self.steps[self.dragging]['x'] = new_x
            self.steps[self.dragging]['y'] = new_y
            
            # Save to file
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.steps, f, indent=4)
            
            print(f"Updated {self.steps[self.dragging]['name']} position to ({new_x}, {new_y})")
            
            self.dragging = None

def main():
    if not os.path.exists(CONFIG_FILE):
        print(f"Error: {CONFIG_FILE} not found!")
        print("Run 'get_coords.py' first.")
        return

    with open(CONFIG_FILE, 'r') as f:
        steps = json.load(f)

    print("Opening overlay...")
    print("Instructions:")
    print("- Red Circle = Click Position")
    print("- Blue Circle = Type Action")
    print("- Green Circle = Copy/Paste Action")
    print("- Click and drag any circle to adjust its position")
    print("- Position changes are automatically saved to steps_config.json")
    print("- Close the window to exit.")
    print()

    root = tk.Tk()
    root.attributes('-alpha', 0.5)  # Transparency
    root.attributes('-topmost', True) # Always on top
    root.attributes('-fullscreen', True)
    root.config(bg='white')
    root.attributes("-transparentcolor", "white") # Make white invisible

    overlay = DraggableOverlay(root, steps)

    root.mainloop()

if __name__ == "__main__":
    main()
