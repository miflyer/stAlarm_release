import sqlite3
from models.alarm import *


class AlarmDatabase:
    """
    A simple SQLite-based storage system for alarms and sound settings.
    Handles creation of tables, saving/loading alarms,
    and storing a single global sound file path.
    """

    def __init__(self, dbName="alarms.db"):
        """
        Initialize the database connection and ensure required tables exist.
        """
        self.dbName = dbName
        self.conn = sqlite3.connect(self.dbName)
        self.cursor = self.conn.cursor()

        # Create core tables
        self.createTable()
        self.createSoundTable()

    # ----------------------------------------------------------------------
    # Table creation
    # ----------------------------------------------------------------------

    def createTable(self):
        """
        Create the 'alarms' table if it does not already exist.
        Stores one-time, daily, weekly, and date-specific alarms.
        """
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS alarms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hours INTEGER,
                minutes INTEGER,
                text TEXT,
                type TEXT,
                weekdays TEXT,
                year INTEGER,
                month INTEGER,
                day INTEGER
            )
        """)
        self.conn.commit()

    def createSoundTable(self):
        """
        Create the 'sound' table used to store a single global alarm sound path.
        Ensures exactly one row (id=1) exists.
        """
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS sound (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                path TEXT
            )
        """)
        self.conn.commit()

        # Ensure default row exists
        self.cursor.execute("SELECT id FROM sound WHERE id = 1")
        if not self.cursor.fetchone():
            self.cursor.execute("INSERT INTO sound (id, path) VALUES (1, NULL)")
            self.conn.commit()

    # ----------------------------------------------------------------------
    # Sound path operations
    # ----------------------------------------------------------------------

    def saveSoundPath(self, path):
        """
        Save or update the stored global alarm sound file path.
        """
        self.cursor.execute("UPDATE sound SET path = ? WHERE id = 1", (path,))
        self.conn.commit()

    def loadSoundPath(self):
        """
        Retrieve the saved sound file path.
        """
        self.cursor.execute("SELECT path FROM sound WHERE id = 1")
        row = self.cursor.fetchone()
        return row[0] if row else None

    # ----------------------------------------------------------------------
    # Alarm CRUD operations
    # ----------------------------------------------------------------------

    def addAlarm(self, alarm):
        """
        Insert a new alarm into the database.
        """
        self.cursor.execute(
            """INSERT INTO alarms 
               (hours, minutes, text, type, weekdays, year, month, day)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                alarm.hours,
                alarm.minutes,
                alarm.text,
                alarm.type,
                ",".join(str(d) for d in getattr(alarm, "weekdays", []))
                    if alarm.type == "weekly" else None,
                getattr(alarm, "date", None).year if alarm.type == "date" else None,
                getattr(alarm, "date", None).month if alarm.type == "date" else None,
                getattr(alarm, "date", None).day if alarm.type == "date" else None
            )
        )
        self.conn.commit()

    def loadAlarms(self):
        """
        Load all alarms from the database and reconstruct alarm objects.
        """
        from models.alarm import OneTimeAlarm, DailyAlarm, WeeklyAlarm, DateAlarm

        self.cursor.execute(
            "SELECT hours, minutes, text, type, weekdays, year, month, day FROM alarms"
        )
        rows = self.cursor.fetchall()

        alarms = []
        for h, m, text, t, wd, y, mo, d in rows:
            if t == "one":
                alarms.append(OneTimeAlarm(h, m, text))
            elif t == "daily":
                alarms.append(DailyAlarm(h, m, text))
            elif t == "weekly":
                days = [int(x) for x in wd.split(",")] if wd else []
                alarms.append(WeeklyAlarm(h, m, text, days))
            elif t == "date":
                alarms.append(DateAlarm(h, m, text, y, mo, d))

        return alarms

    def deleteAlarm(self, alarm):
        """
        Delete a specific alarm by matching its basic fields.
        """
        self.cursor.execute(
            "DELETE FROM alarms WHERE hours=? AND minutes=? AND text=? AND type=?",
            (alarm.hours, alarm.minutes, alarm.text, alarm.type)
        )
        self.conn.commit()
