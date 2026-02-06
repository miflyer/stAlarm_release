import time
from datetime import datetime, date
import models.notice
from models import notice


class Alarm:
    def __init__(self, hours=0, minutes=0, text='', alarm_type="one", parent=None):
        self.hours = int(hours)
        self.minutes = int(minutes)
        self.text = text
        self.type = alarm_type
        self.triggered = False
        self.parent = parent
    
    def getInfo(self):
        return f"{self.hours:02d}:{self.minutes:02d} — {self.text} ({self.type})"
    
    def check(self):
        now = time.localtime()
        if now.tm_hour == self.hours and now.tm_min == self.minutes:
            notice.Notice(self.text, parent=self.parent)


class OneTimeAlarm(Alarm):
    def __init__(self, h, m, text, parent=None):
        super().__init__(h, m, text, alarm_type="one", parent=parent)
        self.triggered = False

    def check(self):
        now = time.localtime()
        if (not self.triggered and
            now.tm_hour == self.hours and
            now.tm_min == self.minutes):
            self.triggered = True
            notice.Notice(self.text, parent=self.parent)


class DailyAlarm(Alarm):
    def __init__(self, h, m, text, parent=None):
        super().__init__(h, m, text, alarm_type="daily", parent=parent)


class WeeklyAlarm(Alarm):
    def __init__(self, h, m, text, weekdays, parent=None):
        super().__init__(h, m, text, alarm_type="weekly", parent=parent)
        self.weekdays = weekdays

    def getInfo(self):
        days = ",".join(str(d) for d in self.weekdays)
        return f"{self.hours:02d}:{self.minutes:02d} — {self.text} (weekly {days})"

    def check(self):
        now = time.localtime()
        if (now.tm_wday in self.weekdays and
            now.tm_hour == self.hours and
            now.tm_min == self.minutes):
            notice.Notice(self.text, parent=self.parent)


class DateAlarm(Alarm):
    def __init__(self, h, m, text, year, month, day, parent=None):
        super().__init__(h, m, text, alarm_type="date", parent=parent)
        self.date = date(year, month, day)
        self.triggered = False

    def getInfo(self):
        return f"{self.hours:02d}:{self.minutes:02d} — {self.text} ({self.date.isoformat()})"

    def check(self):
        now = datetime.now()
        if (not self.triggered and
            now.year == self.date.year and
            now.month == self.date.month and
            now.day == self.date.day and
            now.hour == self.hours and
            now.minute == self.minutes):
            notice.Notice(self.text, parent=self.parent)
            self.triggered = True

