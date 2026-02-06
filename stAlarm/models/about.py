import os
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk


class AboutWindow:
    def __init__(self, parent=None):
        """
        Initialize the About window.
        """
        self.parent = parent

        # Create a top-level window (modal if parent is provided)
        self.window = tk.Toplevel(self.parent) if self.parent else tk.Toplevel()
        self.window.title("About the Program")
        self.window.geometry("700x400")
        self.window.resizable(False, False)
        self.window.configure(bg="#1e1f29")

        # Enable modal behavior when a parent exists
        if self.parent:
            try:
                self.window.transient(self.parent)   # Keep on top of parent
                self.window.grab_set()               # Block interactions with parent
            except:
                pass

        # --- MAIN LAYOUT (HORIZONTAL) ---
        main_frame = tk.Frame(self.window, bg="#1e1f29")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Left block — image container
        left_frame = tk.Frame(main_frame, bg="#1e1f29")
        left_frame.pack(side="left", fill="y", padx=(0, 20))

        # Right block — text container
        right_frame = tk.Frame(main_frame, bg="#1e1f29")
        right_frame.pack(side="left", fill="both", expand=True)

        # Resolve path to image resource
        module_dir = os.path.dirname(os.path.abspath(__file__))
        img_path = os.path.join(module_dir, "scheme_pic.jpg")

        self.photo = None  # Required to keep reference to the image
        if os.path.exists(img_path):
            # Attempt to load and display the image
            try:
                img = Image.open(img_path)
                img = img.resize((200, 256), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(img)

                tk.Label(left_frame, image=self.photo, bg="#1e1f29").pack()

            except Exception as e:
                # Show fallback message and error dialog
                tk.Label(left_frame, text="Failed to load image",
                         fg="white", bg="#1e1f29").pack()
                messagebox.showerror("Error", f"Unable to open scheme_pic.jpg:\n{e}")

        else:
            # File not found — show user instructions
            tk.Label(left_frame, text="Image not found",
                     fg="white", bg="#1e1f29").pack(pady=10)
            tk.Label(
                left_frame,
                text=f"Place file here:\n{module_dir}",
                fg="#87cefa",
                bg="#1e1f29",
                justify="left"
            ).pack()

        # Right-side information text (program description)
        info = (
            "Студенческий будильник\n"
            "This program allows you to:\n"
            "1. Create an alarm note of several types\n"
            "2. Manage your alarms\n"
            "3. Choose mp3 file for playing when your alarm triggers\n"
            "\n\n\nVersion: ver. 1.0.0.2025\n"
        )

        tk.Label(
            right_frame,
            text=info,
            fg="white",
            bg="#1e1f29",
            font=("Arial", 14),
            justify="left",
            anchor="nw"
        ).pack(anchor="nw")

        # Bottom close button
        tk.Button(
            self.window,
            text="Close",
            font=("Arial", 12),
            bg="#5c4b8a",
            fg="white",
            width=12,
            command=self._on_close
        ).pack(pady=10)

    def _on_close(self):
        """
        Close the About window.

        Releases modal grab if active.
        """
        try:
            if self.parent:
                self.window.grab_release()
        except:
            pass

        self.window.destroy()


if __name__ == "__main__":
    # Standalone run for debugging this window
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    AboutWindow(root)
    root.mainloop()
