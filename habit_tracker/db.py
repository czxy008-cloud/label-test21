import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "habit_tracker.db")


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn = None
        self._connect()
        self._create_tables()

    def _connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                frequency TEXT NOT NULL DEFAULT 'daily',
                reminder_time TEXT,
                reminder_enabled INTEGER DEFAULT 1,
                created_at TEXT DEFAULT (datetime('now','localtime')),
                color TEXT DEFAULT '#4CAF50'
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                checkin_date TEXT NOT NULL,
                note TEXT DEFAULT '',
                created_at TEXT DEFAULT (datetime('now','localtime')),
                FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE,
                UNIQUE(habit_id, checkin_date)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminder_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                reminder_time TEXT NOT NULL,
                triggered_at TEXT DEFAULT (datetime('now','localtime')),
                FOREIGN KEY (habit_id) REFERENCES habits(id) ON DELETE CASCADE
            )
        """)
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()

    def get_setting(self, key: str, default: str = None) -> Optional[str]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        self.conn.commit()

    def add_habit(self, name: str, frequency: str, reminder_time: Optional[str],
                  reminder_enabled: int = 1, color: str = "#4CAF50") -> int:
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO habits (name, frequency, reminder_time, reminder_enabled, color)
               VALUES (?, ?, ?, ?, ?)""",
            (name, frequency, reminder_time, reminder_enabled, color)
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_habit(self, habit_id: int, name: str, frequency: str,
                     reminder_time: Optional[str], reminder_enabled: int, color: str):
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE habits SET name=?, frequency=?, reminder_time=?,
               reminder_enabled=?, color=? WHERE id=?""",
            (name, frequency, reminder_time, reminder_enabled, color, habit_id)
        )
        self.conn.commit()

    def delete_habit(self, habit_id: int):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
        self.conn.commit()

    def get_all_habits(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM habits ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]

    def get_habit(self, habit_id: int) -> Optional[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM habits WHERE id = ?", (habit_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def add_checkin(self, habit_id: int, checkin_date: str, note: str = ""):
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT OR REPLACE INTO checkins (habit_id, checkin_date, note)
               VALUES (?, ?, ?)""",
            (habit_id, checkin_date, note)
        )
        self.conn.commit()

    def delete_checkin(self, habit_id: int, checkin_date: str):
        cursor = self.conn.cursor()
        cursor.execute(
            "DELETE FROM checkins WHERE habit_id = ? AND checkin_date = ?",
            (habit_id, checkin_date)
        )
        self.conn.commit()

    def get_checkins_for_habit(self, habit_id: int) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM checkins WHERE habit_id = ? ORDER BY checkin_date DESC",
            (habit_id,)
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_checkins_for_habit_in_range(self, habit_id: int, start_date: str,
                                         end_date: str) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT * FROM checkins WHERE habit_id = ?
               AND checkin_date BETWEEN ? AND ? ORDER BY checkin_date""",
            (habit_id, start_date, end_date)
        )
        return [dict(row) for row in cursor.fetchall()]

    def is_checked_in(self, habit_id: int, checkin_date: str) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id FROM checkins WHERE habit_id = ? AND checkin_date = ?",
            (habit_id, checkin_date)
        )
        return cursor.fetchone() is not None

    def calculate_current_streak(self, habit_id: int) -> int:
        habit = self.get_habit(habit_id)
        if not habit:
            return 0

        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT checkin_date FROM checkins WHERE habit_id = ? ORDER BY checkin_date DESC",
            (habit_id,)
        )
        dates = [row["checkin_date"] for row in cursor.fetchall()]

        if not dates:
            return 0

        today = datetime.now().strftime("%Y-%m-%d")
        freq = habit["frequency"]

        if freq == "daily":
            streak = 0
            current = datetime.now()
            while current.strftime("%Y-%m-%d") in dates:
                streak += 1
                current -= timedelta(days=1)
            return streak
        elif freq == "weekly":
            today_week = datetime.now().isocalendar()[:2]
            current_week = today_week
            streak = 0
            for d_str in sorted(dates, reverse=True):
                d = datetime.strptime(d_str, "%Y-%m-%d")
                d_week = d.isocalendar()[:2]
                if d_week == current_week:
                    streak += 1
                    current_week = (current_week[0], current_week[1] - 1) if current_week[1] > 1 else (current_week[0] - 1, 52)
                elif d_week < current_week:
                    break
            return streak
        return 0

    def calculate_max_streak(self, habit_id: int) -> int:
        habit = self.get_habit(habit_id)
        if not habit:
            return 0

        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT DISTINCT checkin_date FROM checkins WHERE habit_id = ? ORDER BY checkin_date",
            (habit_id,)
        )
        dates = sorted([row["checkin_date"] for row in cursor.fetchall()])

        if not dates:
            return 0

        freq = habit["frequency"]
        if freq == "daily":
            max_streak = 1
            current_streak = 1
            for i in range(1, len(dates)):
                prev = datetime.strptime(dates[i - 1], "%Y-%m-%d")
                curr = datetime.strptime(dates[i], "%Y-%m-%d")
                if (curr - prev).days == 1:
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 1
            return max_streak
        elif freq == "weekly":
            weeks = set()
            for d_str in dates:
                d = datetime.strptime(d_str, "%Y-%m-%d")
                weeks.add(d.isocalendar()[:2])
            sorted_weeks = sorted(weeks)
            max_streak = 1
            current_streak = 1
            for i in range(1, len(sorted_weeks)):
                prev_yr, prev_wk = sorted_weeks[i - 1]
                curr_yr, curr_wk = sorted_weeks[i]
                if (prev_yr == curr_yr and curr_wk - prev_wk == 1) or \
                   (curr_yr - prev_yr == 1 and prev_wk == 52 and curr_wk == 1):
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 1
            return max_streak
        return 0

    def get_habits_with_reminders(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM habits WHERE reminder_enabled = 1 AND reminder_time IS NOT NULL"
        )
        return [dict(row) for row in cursor.fetchall()]

    def log_reminder(self, habit_id: int, reminder_time: str):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO reminder_log (habit_id, reminder_time) VALUES (?, ?)",
            (habit_id, reminder_time)
        )
        self.conn.commit()

    def has_reminder_been_triggered_today(self, habit_id: int, reminder_time: str) -> bool:
        today = datetime.now().strftime("%Y-%m-%d")
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT id FROM reminder_log WHERE habit_id = ?
               AND reminder_time = ? AND DATE(triggered_at) = ?""",
            (habit_id, reminder_time, today)
        )
        return cursor.fetchone() is not None

    def get_all_checkins_flat(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT h.name as habit_name, h.frequency, c.checkin_date, c.note, c.created_at
               FROM checkins c JOIN habits h ON c.habit_id = h.id
               ORDER BY c.checkin_date DESC, h.name"""
        )
        return [dict(row) for row in cursor.fetchall()]