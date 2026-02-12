#!/usr/bin/env python3
"""
AutoClicker - Desktop Auto-Clicking Application
A simple GUI-based autoclicker that clicks at specified intervals.
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
from pynput.mouse import Controller, Button
from pynput.keyboard import Listener, Key


class AutoClickerApp:
    """Main AutoClicker application class."""
    
    def __init__(self, root):
        """
        Initialize the AutoClicker application.
        
        Args:
            root: The tkinter root window
        """
        self.root = root
        self.root.title("AutoClicker")
        self.root.geometry("400x520")
        self.root.resizable(False, False)
        
        # Application state variables
        self.is_clicking = False
        self.click_thread = None
        self.keyboard_listener = None
        self.mouse_controller = Controller()
        
        # Configuration variables
        self.click_interval = tk.IntVar(value=100)  # Default 100ms
        self.click_button = tk.StringVar(value="left")  # Default left click
        self.active_click_interval_ms = 100
        self.active_click_button = Button.left
        
        # Build the GUI
        self.setup_gui()
        
        # Start keyboard listener
        self.start_keyboard_listener()
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_gui(self):
        """Create and configure all GUI elements."""
        
        # Title
        title_label = tk.Label(
            self.root,
            text="AutoClicker",
            font=("Helvetica", 20, "bold")
        )
        title_label.pack(pady=15)
        
        # Status indicator
        self.status_label = tk.Label(
            self.root,
            text="Status: STOPPED",
            font=("Helvetica", 12),
            fg="red"
        )
        self.status_label.pack(pady=10)
        
        # Click interval frame
        interval_frame = ttk.LabelFrame(self.root, text="Click Interval", padding=10)
        interval_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(interval_frame, text="Interval (ms):").pack(side="left", padx=5)
        
        interval_spinbox = tk.Spinbox(
            interval_frame,
            from_=1,
            to=10000,
            textvariable=self.click_interval,
            width=10,
            font=("Helvetica", 11)
        )
        interval_spinbox.pack(side="left", padx=5)
        
        # Mouse button selection frame
        button_frame = ttk.LabelFrame(self.root, text="Mouse Button", padding=10)
        button_frame.pack(fill="x", padx=20, pady=10)
        
        left_radio = ttk.Radiobutton(
            button_frame,
            text="Left Click",
            variable=self.click_button,
            value="left"
        )
        left_radio.pack(anchor="w", pady=5)
        
        right_radio = ttk.Radiobutton(
            button_frame,
            text="Right Click",
            variable=self.click_button,
            value="right"
        )
        right_radio.pack(anchor="w", pady=5)
        
        # Control buttons frame
        button_container = tk.Frame(self.root)
        button_container.pack(pady=15)
        
        self.start_button = tk.Button(
            button_container,
            text="Start",
            command=self.start_clicking,
            width=12,
            bg="#51cf66",
            fg="black",
            activeforeground="black",
            font=("Helvetica", 11, "bold")
        )
        self.start_button.pack(side="left", padx=5)
        
        self.stop_button = tk.Button(
            button_container,
            text="Stop",
            command=self.stop_clicking,
            width=12,
            bg="#ff6b6b",
            fg="black",
            activeforeground="black",
            font=("Helvetica", 11, "bold")
        )
        self.stop_button.pack(side="left", padx=5)
        
        # Instructions frame
        info_frame = ttk.LabelFrame(self.root, text="Instructions", padding=10)
        info_frame.pack(fill="both", padx=20, pady=10)
        
        info_text = tk.Label(
            info_frame,
            text="• Press SPACE BAR to toggle clicking\n• Or use Start/Stop buttons\n• Adjust interval and button type above",
            font=("Helvetica", 9),
            justify="left"
        )
        info_text.pack(anchor="w")
    
    def start_keyboard_listener(self):
        """Start listening for space bar key presses."""
        try:
            self.keyboard_listener = Listener(on_press=self.on_key_press)
            self.keyboard_listener.start()
        except Exception as e:
            print(f"Error starting keyboard listener: {e}")
    
    def on_key_press(self, key):
        """
        Handle keyboard key press events.
        
        Args:
            key: The key that was pressed
        """
        try:
            if key == Key.space:
                # Tkinter updates must run on the main thread
                self.root.after(0, self._toggle_clicking_from_hotkey)
        except AttributeError:
            pass

    def _toggle_clicking_from_hotkey(self):
        """Toggle clicking state from keyboard hotkey on the Tk main thread."""
        if self.is_clicking:
            self.stop_clicking()
        else:
            self.start_clicking()
    
    def start_clicking(self):
        """Start the autoclicker."""
        if self.is_clicking:
            return

        # Snapshot GUI values on main thread before starting worker thread
        self.active_click_interval_ms = max(1, int(self.click_interval.get()))
        self.active_click_button = (
            Button.right if self.click_button.get() == "right" else Button.left
        )
        
        self.is_clicking = True
        self.update_status()
        
        # Start clicking in a separate thread to keep UI responsive
        self.click_thread = threading.Thread(target=self.clicking_loop, daemon=True)
        self.click_thread.start()
    
    def stop_clicking(self):
        """Stop the autoclicker."""
        self.is_clicking = False
        self.update_status()
    
    def clicking_loop(self):
        """
        Main loop that performs the clicks.
        Runs in a separate thread to prevent UI freezing.
        """
        while self.is_clicking:
            try:
                # Use snapped values from main thread (thread-safe)
                self.mouse_controller.click(self.active_click_button, 1)
                time.sleep(self.active_click_interval_ms / 1000.0)
            except Exception as e:
                print(f"Error during clicking: {e}")
                self.is_clicking = False
                # UI updates must run on main thread
                self.root.after(0, self.update_status)
                break
    
    def update_status(self):
        """Update only the status label; keep both buttons visible and enabled."""
        if self.is_clicking:
            self.status_label.config(text="Status: CLICKING", fg="green")
        else:
            self.status_label.config(text="Status: STOPPED", fg="red")
    
    def on_closing(self):
        """Handle window closing event."""
        # Stop clicking and keyboard listener
        self.is_clicking = False
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        self.root.destroy()


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = AutoClickerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
