import tkinter as tk
from tkinter import messagebox


class HelpWindow:
    """
    A simple help/instruction window.
    Displays textual information about alarm types and available features.
    """

    def __init__(self, parent=None):
        """
        Initialize the help window.
        """
        self.parent = parent

        # Create top-level window (modal if parent exists)
        self.window = tk.Toplevel(self.parent) if self.parent else tk.Toplevel()
        self.window.title("Help")
        self.window.geometry("600x250")
        self.window.resizable(False, False)
        self.window.configure(bg="#1e1f29")

        # Make the window modal
        if self.parent:
            try:
                self.window.transient(self.parent)
                self.window.grab_set()
            except:
                pass

        # Core help text describing alarm types and features
        info = (
            "This program allows you to create 4 types of an alarm:\n"
            "\"one\" - one-time alarm based on time only\n"
            "\"daily\" - triggers every day at the same time\n"
            "\"weekly\" - triggers on specific weekdays\n"
            "\"date\" - one-time alarm for a specific calendar date\n"
            "\nYou can choose your own sound for the notification message.\n"
            "Several default sounds already exist inside the \"sounds\" folder."
        )

        # Use a grid layout for cleaner alignment
        self.window.columnconfigure(0, weight=1)

        tk.Label(
            self.window,
            text=info,
            fg="white",
            bg="#1e1f29",
            font=("Arial", 12),
            justify="center"
        ).grid(row=0, column=0, padx=10, pady=10, sticky="n")

        # Close button
        tk.Button(
            self.window,
            text="Close",
            font=("Arial", 12),
            bg="#5c4b8a",
            fg="white",
            width=12,
            command=self._on_close
        ).grid(row=1, column=0, pady=5)

    def _on_close(self):
        """
        Release modal grab (if any) and destroy the window.
        """
        try:
            if self.parent:
                self.window.grab_release()
        except:
            pass
        self.window.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    HelpWindow(root)
    root.mainloop()
