from tkinter import *
from models.alarm import *
from models.database import *
from models.about import AboutWindow
from models.help import HelpWindow
from tkinter import filedialog, messagebox
from pystray import Menu as trayMenu, Icon, MenuItem
from PIL import Image, ImageDraw
from datetime import datetime
import pygame
import threading
import os
import time
import pygame

pygame.mixer.init()

DB_NAME = "alarms.db"

class MainMenu:
    """
    Main application window for the student's alarm clock.
    Handles UI, alarm creation, alarm scheduling, and sound selection.
    """

    def __init__(self):
        self.root = Tk()
        self.root.title("Student's alarm")
        self.root.geometry('800x600')
        self.root.configure(bg="#1e1f29")
        self.root.resizable(False, False)

        self.menuBar = Menu(self.root)
        self.root.config(menu=self.menuBar)

        self.menuBar.add_command(label="About", command=lambda: AboutWindow(self.root))
        self.menuBar.add_command(label="Help", command=lambda: HelpWindow(self.root))

        self.font_large = ("Arial", 16)
        self.font_medium = ("Arial", 14)
        self.font_small = ("Arial", 12)
        self.font_time = ("Arial", 25, "bold")

        self.hours = 0
        self.minutes = 0

        self.runningInTray = False
        self.checkThread = None

        self.alarmArray = []

        self.db = AlarmDatabase()
        self.alarms = self.db.loadAlarms()

        self.hoursLabel = Label(self.root, text='00', justify='right', fg="white", bg="#1e1f29", font=self.font_time)
        self.hoursLabel.place(x=349, y=158)

        self.minutesLabel = Label(self.root, text='00', justify='left', fg="white", bg="#1e1f29", font=self.font_time)
        self.minutesLabel.place(x=418, y=158)

        self.textEntry = Entry(self.root, justify='left', width=25, font=self.font_medium)
        self.textEntry.place(x=265, y=250)

        self.typeVar = StringVar()
        self.typeVar.set("one")

        self.typeMenu = OptionMenu(self.root, self.typeVar, "one", "daily", "weekly", "date", command=self.updateTypeWidgets)
        self.typeMenu.config(font=self.font_medium, bg="#3b3e4d", fg="white", width=10)
        self.typeMenu.place(x=325, y=10)

        weeknames = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        self.weekdayVars = [IntVar() for _ in range(7)]
        self.weekdayChecks = []

        for i, name in enumerate(weeknames):
            cb = Checkbutton(self.root, text=name, variable=self.weekdayVars[i], bg="#1e1f29", fg="white", font=self.font_small,
                             activebackground="#1e1f29", activeforeground="white", selectcolor="#3b3e4d")
            self.weekdayChecks.append(cb)

        self.yearLabel = Label(self.root, text="Year", bg="#1e1f29", fg="white", font=self.font_small)
        self.monthLabel = Label(self.root, text="Month", bg="#1e1f29", fg="white", font=self.font_small)
        self.dayLabel = Label(self.root, text="Day", bg="#1e1f29", fg="white", font=self.font_small)

        self.yearEntry = Entry(self.root, width=6, font=self.font_small)
        self.monthEntry = Entry(self.root, width=4, font=self.font_small)
        self.dayEntry = Entry(self.root, width=4, font=self.font_small)

        btn_style = {"font": self.font_large, "bg": "#3b3e4d", "fg": "white", "activebackground": "#4b4f63", "activeforeground": "white"}

        self.UpHour = Button(text="▲", command=self.incrementHours, **btn_style)
        self.UpHour.place(x=350, y=120)

        self.DownHour = Button(text="▼", command=self.decrementHours, **btn_style)
        self.DownHour.place(x=350, y=200)

        self.UpMinute = Button(text="▲", command=self.incrementMinutes, **btn_style)
        self.UpMinute.place(x=420, y=120)

        self.DownMinute = Button(text="▼", command=self.decrementMinutes, **btn_style)
        self.DownMinute.place(x=420, y=200)

        Button(self.root, text="Set alarm", width=15, font=self.font_medium, bg="#5c4b8a", fg="white", command=self.addAlarm).place(x=315, y=290)

        Button(self.root, text="Choose sound", width=15, font=self.font_medium, bg="#5c4b8a", fg="white", command=self.chooseSound).place(x=30, y=20)

        Button(self.root, text="Exit", width=15, font=self.font_medium, bg="#8a3b3b", fg="white", command=self.root.destroy).place(x=600, y=20)

        self.sound_path = self.db.loadSoundPath()

        self.soundLabel = Label(self.root, text=self.getFileName(self.sound_path), fg="#87cefa", bg="#1e1f29", font=self.font_small)
        self.soundLabel.place(x=30, y=60)

        label_style = {"bg": "#1e1f29", "fg": "white", "font": self.font_large}
        Label(self.root, text="Alarms list:", **label_style).place(x=70, y=310)

        self.listbox = Listbox(self.root, width=60, height=12, font=self.font_small, bg="#2a2d3a", fg="white", selectbackground="#5c4b8a")
        self.listbox.place(x=70, y=350)

        self.upSelectBtn = Button(self.root, text="▲", width=3, command=self.moveSelectionUp, **btn_style)
        self.upSelectBtn.place(x=620, y=415)

        self.downSelectBtn = Button(self.root, text="▼", width=3, command=self.moveSelectionDown, **btn_style)
        self.downSelectBtn.place(x=620, y=465)

        self.deleteBtn = Button(self.root, text="Delete", width=10, font=self.font_medium, bg="#8a3b3b", fg="white", command=self.deleteSelectedAlarm)
        self.deleteBtn.place(x=630, y=545)

        self.trayBtn = Button(self.root, text="Move to Tray", width=15, font=self.font_medium, bg="#5c4b8a", fg="white", command=self.withdrawWindow)
        self.trayBtn.place(x=600, y=60)

        for a in self.alarms:
            self.alarmArray.append(a)
            self.listbox.insert(END, a.getInfo())

        self.selectedIndex = 0 if self.alarmArray else None
        if self.selectedIndex is not None:
            self.updateSelection()

        self.scheduleFirstCheck()
        self.root.mainloop()

    # ------------------------- TIME -------------------------

    def incrementHours(self):
        self.hours = (self.hours + 1) % 24
        self.hoursLabel.config(text=f"{self.hours:02}")

    def decrementHours(self):
        self.hours = (self.hours - 1) % 24
        self.hoursLabel.config(text=f"{self.hours:02}")

    def incrementMinutes(self):
        self.minutes = (self.minutes + 1) % 60
        self.minutesLabel.config(text=f"{self.minutes:02}")

    def decrementMinutes(self):
        self.minutes = (self.minutes - 1) % 60
        self.minutesLabel.config(text=f"{self.minutes:02}")

    # ------------------------- ADD ALARM -------------------------

    def addAlarm(self):
        text = self.textEntry.get().strip() or "No Text"
        t = self.typeVar.get()

        if t == "one":
            alarm = OneTimeAlarm(self.hours, self.minutes, text)

        elif t == "daily":
            alarm = DailyAlarm(self.hours, self.minutes, text)

        elif t == "weekly":
            days = [i for i, v in enumerate(self.weekdayVars) if v.get() == 1]
            alarm = WeeklyAlarm(self.hours, self.minutes, text, days)

        elif t == "date":
            try:
                y = int(self.yearEntry.get())
                mo = int(self.monthEntry.get())
                d = int(self.dayEntry.get())

                #checking date
                from datetime import datetime
                datetime(y, mo, d)

                alarm = DateAlarm(self.hours, self.minutes, text, y, mo, d)

            except ValueError:
                messagebox.showerror("Date Error", "Input correct date (year, month, day).")
                return

        was_empty = len(self.alarmArray) == 0

        self.alarmArray.append(alarm)
        self.listbox.insert(END, alarm.getInfo())
        self.db.addAlarm(alarm)

        if was_empty:
            self.selectedIndex = 0
            self.updateSelection()

    # ------------------------- DELETE -------------------------

    def deleteSelectedAlarm(self):
        if self.selectedIndex is not None and self.alarmArray:
            alarm = self.alarmArray[self.selectedIndex]
            self.db.deleteAlarm(alarm)

            del self.alarmArray[self.selectedIndex]

            if not self.alarmArray:
                self.selectedIndex = None
                self.listbox.delete(0, END)
            else:
                self.selectedIndex %= len(self.alarmArray)
                self.updateSelection()

    # ------------------------- SELECTION -------------------------

    def updateSelection(self):
        self.listbox.delete(0, END)
        for i, alarm in enumerate(self.alarmArray):
            text = alarm.getInfo()
            if i == self.selectedIndex:
                text = f"[> {text} <]"
            self.listbox.insert(END, text)

    def moveSelectionUp(self):
        if self.selectedIndex is not None and self.alarmArray:
            self.selectedIndex = (self.selectedIndex - 1) % len(self.alarmArray)
            self.updateSelection()

    def moveSelectionDown(self):
        if self.selectedIndex is not None and self.alarmArray:
            self.selectedIndex = (self.selectedIndex + 1) % len(self.alarmArray)
            self.updateSelection()

    # ------------------------- SOUND -------------------------

    def chooseSound(self):
        path = filedialog.askopenfilename(title="Choose MP3 file", filetypes=[("MP3 files", "*.mp3")])
        if path:
            self.sound_path = path
            self.db.saveSoundPath(path)
            self.soundLabel.config(text=self.getFileName(path))

    def getFileName(self, path):
        if not path:
            return "There's no chosen file"
        return os.path.basename(path)

    # ------------------------- CHECK ALARMS -------------------------

    def checkAlarms(self):
        try:
            for alarm in self.alarmArray:

                alarm.parent = self.root
                alarm.check()
                
        except Exception as e:
            print(f"Error checking alarms: {e}")

    def scheduleFirstCheck(self):
        now = datetime.now()
        delay = 60000 - (now.second * 1000 + now.microsecond // 1000)
        self.root.after(delay, self.startMinuteCycle)

    def startMinuteCycle(self):
        self.checkAlarms()
        self.root.after(60000, self.startMinuteCycle)

    def checkAlarmsInTray(self):
        while self.runningInTray:
            try:
                now = datetime.now()
                time_to_wait = 60 - now.second
                time.sleep(max(1, time_to_wait))

                if not self.runningInTray:
                    break

                for alarm in self.alarmArray:
                    alarm.parent = None  
                    alarm.check()

            except Exception as e:
                print(f"Error in tray alarm check: {e}")
                time.sleep(60)
    
    # ------------------------- TRAY -------------------------

    def createImage(self):
        width = 64
        height = 64
        image = Image.new("RGB", (width, height), (255, 255, 255))
        dc = ImageDraw.Draw(image)
        dc.rectangle((width // 2, 0, width, height // 2), fill = "blue")
        dc.rectangle((0, height // 2, width // 2, height), fill = "red")
        return image

    def showWindow(self, icon):
        self.runningInTray = False
        if self.checkThread:
            self.checkThread.join(timeout=1)

        if icon:    
            icon.stop()
        self.root.after(0, self.root.deiconify)

    def onQuit(self, icon):
        self.runningInTray = False
        if self.checkThread:
            self.checkThread.join(timeout=1)
            
        icon.stop()
        self.root.quit()

    def withdrawWindow(self):
        self.root.withdraw()
        image = self.createImage()
        menu = trayMenu(MenuItem("Show", self.showWindow), 
                        MenuItem("Quit", self.onQuit))
        
        self.runningInTray = True
        self.checkThread = threading.Thread(target=self.checkAlarmsInTray, daemon=True)
        self.checkThread.start()

        icon = Icon("stAlarm", image, "stAlarm", menu)
        icon.run()

    # ------------------------- TYPE WIDGETS -------------------------

    def updateTypeWidgets(self, t):
        for cb in self.weekdayChecks:
            cb.place_forget()

        self.yearEntry.place_forget()
        self.monthEntry.place_forget()
        self.dayEntry.place_forget()
        self.yearLabel.place_forget()
        self.monthLabel.place_forget()
        self.dayLabel.place_forget()

        if t == "weekly":
            for i, cb in enumerate(self.weekdayChecks):
                cb.place(x=205 + i * 57, y=50)

        if t == "date":
            self.yearLabel.place(x=250, y=80)
            self.yearEntry.place(x=290, y=80)

            self.monthLabel.place(x=370, y=80)
            self.monthEntry.place(x=430, y=80)

            self.dayLabel.place(x=500, y=80)
            self.dayEntry.place(x=540, y=80)

