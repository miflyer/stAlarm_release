from tkinter import *
import pygame
import threading
import os
from models.database import *
import sys

class Notice:
    """
    Alarm notification that works both in normal mode and in tray mode.
    """
    
    def __init__(self, text='', parent=None):
        self.parent = parent
        self.text = text
        
        # Check if we're in tray mode
        self.in_tray_mode = parent is None or (isinstance(parent, Tk) and parent.state() == 'withdrawn')

        if self.in_tray_mode:
            # Tray mode - show system notification and play sound
            self.show_tray_notification()
        else:
            # Normal mode - show Toplevel window
            self.show_window()
    
    def show_window(self):
        """Show tkinter window for notification"""
        self.window = Toplevel(self.parent)
        
        # ------ Window settings ------
        self.window.geometry('500x250')
        self.window.title('Alarm notice')
        self.window.configure(bg="#1e1f29")
        self.window.resizable(False, False)
        
        # Bring to front
        self.window.attributes("-topmost", True)
        self.window.focus_force()
        
        # ------ UI ------
        label = Label(
            self.window,
            text=self.text,
            font=('Arial', 26, 'bold'),
            fg='white',
            bg="#1e1f29"
        )
        label.pack(pady=50)
        
        btn = Button(
            self.window,
            text="Close",
            command=self.close_notice,
            font=("Arial", 14),
            bg="#5c4b8a",
            fg="white",
            activebackground="#7a63b8",
            activeforeground="white",
            width=12
        )
        btn.pack(pady=20)
        
        # Load alarm sound
        db = AlarmDatabase()
        self.sound_path = db.loadSoundPath()
        
        if self.sound_path and os.path.isfile(self.sound_path):
            threading.Thread(target=self.play_sound, daemon=True).start()
        
        # Modality
        self.window.transient(self.parent)
        self.window.grab_set()
    
    def show_tray_notification(self):
        """Show system notification when in tray mode"""
        try:
            # Try to use Windows toast notification
            if sys.platform == 'win32':
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(
                    "Alarm Clock",
                    self.text,
                    duration=5,
                    threaded=True
                )
            else:
                # For Linux/Mac or fallback
                print(f"ALARM: {self.text}")
        except ImportError:
            print(f"ALARM: {self.text}")
        
        # Play sound
        db = AlarmDatabase()
        self.sound_path = db.loadSoundPath()
        
        if self.sound_path and os.path.isfile(self.sound_path):
            threading.Thread(target=self.play_sound, daemon=True).start()
    
    def play_sound(self):
        """Play alarm sound"""
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(self.sound_path)
            pygame.mixer.music.play()
            
            # Keep playing for a while or loop
            time.sleep(30)  # Play for 30 seconds
            pygame.mixer.music.stop()
        except Exception as e:
            print("Sound error:", e)
    
    def close_notice(self):
        """Close the notification window"""
        try:
            pygame.mixer.music.stop()
        except:
            pass
        
        if hasattr(self, 'window'):
            try:
                self.window.grab_release()
                self.window.destroy()
            except:
                pass