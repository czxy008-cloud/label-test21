import threading
import time
from datetime import datetime
from typing import Callable, Optional


class ReminderScheduler:
    def __init__(self, db, reminder_callback: Callable):
        self.db = db
        self.reminder_callback = reminder_callback
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._check_interval = 30

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _run(self):
        while self._running:
            try:
                self._check_reminders()
            except Exception as e:
                print(f"[ReminderScheduler] check_reminders error: {e}")
            for _ in range(self._check_interval * 10):
                if not self._running:
                    break
                time.sleep(0.1)

    def _check_reminders(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        habits = self.db.get_habits_with_reminders()

        for habit in habits:
            reminder = habit.get("reminder_time")
            if not reminder:
                continue
            reminder = reminder[:5]
            if reminder == current_time:
                if not self.db.has_reminder_been_triggered_today(
                    habit["id"], reminder
                ):
                    self.db.log_reminder(habit["id"], reminder)
                    try:
                        self.reminder_callback(habit)
                    except Exception as e:
                        print(f"[ReminderScheduler] callback error: {e}")