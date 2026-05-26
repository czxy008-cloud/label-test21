import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, Any

from habit_tracker.db import Database
from habit_tracker.theme import ThemeManager
from habit_tracker.scheduler import ReminderScheduler
from habit_tracker.ui.habit_list_panel import HabitListPanel
from habit_tracker.ui.calendar_view import CalendarView
from habit_tracker.ui.stats_panel import StatsPanel
from habit_tracker.ui.habit_dialog import HabitDialog


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.theme_mgr = ThemeManager()
        theme_name = self.db.get_setting("theme", "light")
        self.theme_mgr.set_theme(theme_name)

        self._configure_window()
        self._build_ui()

        self.scheduler = ReminderScheduler(self.db, self._on_reminder)
        self.scheduler.start()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _configure_window(self):
        self.title("习惯养成追踪器")
        self.geometry("1100x700")
        self.minsize(900, 600)
        theme = self.theme_mgr.current()
        self.configure(bg=theme["bg"])

    def _build_ui(self):
        self._build_title_bar()
        self._build_main_area()

    def _build_title_bar(self):
        theme = self.theme_mgr.current()
        bar = tk.Frame(self, bg=theme["bg_secondary"], height=52)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        inner = tk.Frame(bar, bg=theme["bg_secondary"])
        inner.pack(fill="both", expand=True, padx=20)

        title = tk.Label(inner, text="  习惯养成追踪器",
                         bg=theme["bg_secondary"],
                         fg=theme["text"],
                         font=("Microsoft YaHei", 14, "bold"))
        title.pack(side="left")

        self.theme_btn = tk.Button(inner, text="🌙  深色模式",
                                   command=self._toggle_theme,
                                   bg=theme["bg_tertiary"],
                                   fg=theme["text_secondary"],
                                   relief="flat", font=("Microsoft YaHei", 9),
                                   padx=14, pady=6, cursor="hand2",
                                   activebackground=theme["border"],
                                   activeforeground=theme["text"])
        self.theme_btn.pack(side="right")
        self._update_theme_btn_text()

    def _build_main_area(self):
        theme = self.theme_mgr.current()

        main = tk.Frame(self, bg=theme["bg"])
        main.pack(fill="both", expand=True, padx=0, pady=0)

        left_panel = tk.Frame(main, bg=theme["bg_secondary"], width=280)
        left_panel.pack(side="left", fill="y")
        left_panel.pack_propagate(False)

        self.habit_list = HabitListPanel(
            left_panel, theme, self.db,
            on_add=self._add_habit,
            on_edit=self._edit_habit,
            on_delete=self._delete_habit,
            on_select=self._on_habit_select,
        )
        self.habit_list.pack(fill="both", expand=True, padx=8, pady=8)

        right_container = tk.Frame(main, bg=theme["bg"])
        right_container.pack(side="left", fill="both", expand=True)

        self.notebook = ttk.Notebook(right_container)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook",
                        background=theme["bg"],
                        borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=theme["bg_secondary"],
                        foreground=theme["text_secondary"],
                        padding=[20, 10],
                        font=("Microsoft YaHei", 10))
        style.map("TNotebook.Tab",
                  background=[("selected", theme["bg_card"])],
                  foreground=[("selected", theme["text"])])

        cal_tab = tk.Frame(self.notebook, bg=theme["bg"])
        self.notebook.add(cal_tab, text="日历打卡")

        self.calendar = CalendarView(cal_tab, theme, self.db,
                                     on_checkin_change=self._on_checkin_change)
        self.calendar.pack(fill="both", expand=True, padx=12, pady=12)

        stats_tab = tk.Frame(self.notebook, bg=theme["bg"])
        self.notebook.add(stats_tab, text="统计 & 导出")

        self.stats = StatsPanel(stats_tab, theme, self.db)
        self.stats.pack(fill="both", expand=True, padx=12, pady=12)

        self.habit_list.refresh()

    def _toggle_theme(self):
        self.theme_mgr.toggle()
        self.db.set_setting("theme", self.theme_mgr.name)
        self._apply_theme()

    def _update_theme_btn_text(self):
        if self.theme_mgr.name == "dark":
            self.theme_btn.config(text="☀️  浅色模式")
        else:
            self.theme_btn.config(text="🌙  深色模式")

    def _apply_theme(self):
        theme = self.theme_mgr.current()
        self.configure(bg=theme["bg"])

        for widget in self.winfo_children():
            try:
                widget.destroy()
            except Exception:
                pass

        self._build_ui()

    def _add_habit(self):
        HabitDialog(self, self.theme_mgr.current(),
                    on_save=self._save_habit,
                    all_habits=self.db.get_all_habits())

    def _edit_habit(self, habit: Dict[str, Any]):
        HabitDialog(self, self.theme_mgr.current(),
                    on_save=self._save_habit, habit=habit,
                    all_habits=self.db.get_all_habits())

    def _save_habit(self, data: Dict[str, Any]):
        if data["id"] is None:
            self.db.add_habit(
                name=data["name"],
                frequency=data["frequency"],
                reminder_time=data["reminder_time"],
                reminder_enabled=data["reminder_enabled"],
                color=data["color"],
                anchor_habit_id=data.get("anchor_habit_id"),
            )
        else:
            self.db.update_habit(
                habit_id=data["id"],
                name=data["name"],
                frequency=data["frequency"],
                reminder_time=data["reminder_time"],
                reminder_enabled=data["reminder_enabled"],
                color=data["color"],
                anchor_habit_id=data.get("anchor_habit_id"),
            )
        self.habit_list.refresh()
        self.stats.refresh()

    def _delete_habit(self, habit_id: int):
        self.db.delete_habit(habit_id)
        self.habit_list.refresh()
        self.calendar.set_habit(None)
        self.stats.refresh()

    def _on_habit_select(self, habit_id: int):
        self.calendar.set_habit(habit_id)
        self.notebook.select(0)

    def _on_checkin_change(self):
        self.habit_list.refresh()
        self.stats.refresh()

    def _on_reminder(self, habit: Dict[str, Any]):
        self.after(0, lambda: self._show_reminder_popup(habit))

    def _show_reminder_popup(self, habit: Dict[str, Any]):
        popup = tk.Toplevel(self)
        popup.title("习惯提醒")
        popup.geometry("320x180")
        popup.configure(bg=self.theme_mgr.current()["bg_card"])
        popup.attributes("-topmost", True)
        popup.resizable(False, False)

        self.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 320) // 2
        y = self.winfo_y() + (self.winfo_height() - 180) // 2
        popup.geometry(f"320x180+{x}+{y}")

        theme = self.theme_mgr.current()

        tk.Label(popup, text="⏰  习惯提醒", bg=theme["bg_card"],
                 fg=theme["accent"],
                 font=("Microsoft YaHei", 14, "bold")).pack(pady=(16, 8))

        tk.Label(popup, text=f'是时候进行 "{habit["name"]}" 了！',
                 bg=theme["bg_card"], fg=theme["text"],
                 font=("Microsoft YaHei", 11)).pack(pady=4)

        freq = "每日" if habit["frequency"] == "daily" else "每周"
        tk.Label(popup, text=f"频率: {freq}",
                 bg=theme["bg_card"], fg=theme["text_secondary"],
                 font=("Microsoft YaHei", 9)).pack(pady=(0, 12))

        tk.Button(popup, text="知道了", command=popup.destroy,
                  bg=theme["accent"], fg="#FFFFFF",
                  relief="flat", font=("Microsoft YaHei", 10),
                  padx=24, pady=6, cursor="hand2",
                  activebackground=theme["accent_hover"],
                  activeforeground="#FFFFFF").pack(pady=8)

        popup.after(10000, popup.destroy)

    def _on_close(self):
        self.scheduler.stop()
        self.db.close()
        self.destroy()