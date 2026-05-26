import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from typing import Callable, Dict, Any, List, Optional
import calendar


WEEKDAY_NAMES = ["一", "二", "三", "四", "五", "六", "日"]


class CalendarView(tk.Frame):
    def __init__(self, parent, theme: dict, db, on_checkin_change: Callable):
        super().__init__(parent, bg=theme["bg"])
        self.theme = theme
        self.db = db
        self.on_checkin_change = on_checkin_change
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        self.selected_habit_id: Optional[int] = None
        self.selected_date: Optional[str] = None
        self.day_widgets: Dict[str, tk.Frame] = {}
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=self.theme["bg"])
        header.pack(fill="x", pady=(0, 12))

        prev_btn = tk.Button(header, text="◀", command=self._prev_month,
                             bg=self.theme["bg_tertiary"], fg=self.theme["text"],
                             relief="flat", font=("Microsoft YaHei", 10),
                             padx=12, pady=6, cursor="hand2",
                             activebackground=self.theme["border"],
                             activeforeground=self.theme["text"])
        prev_btn.pack(side="left", padx=(0, 8))

        self.month_label = tk.Label(header, text="", bg=self.theme["bg"],
                                    fg=self.theme["text"],
                                    font=("Microsoft YaHei", 14, "bold"))
        self.month_label.pack(side="left", expand=True)

        next_btn = tk.Button(header, text="▶", command=self._next_month,
                             bg=self.theme["bg_tertiary"], fg=self.theme["text"],
                             relief="flat", font=("Microsoft YaHei", 10),
                             padx=12, pady=6, cursor="hand2",
                             activebackground=self.theme["border"],
                             activeforeground=self.theme["text"])
        next_btn.pack(side="right", padx=(8, 0))

        today_btn = tk.Button(header, text="今天", command=self._goto_today,
                              bg=self.theme["accent"], fg="#FFFFFF",
                              relief="flat", font=("Microsoft YaHei", 9),
                              padx=10, pady=4, cursor="hand2",
                              activebackground=self.theme["accent_hover"],
                              activeforeground="#FFFFFF")
        today_btn.pack(side="right")

        cal_frame = tk.Frame(self, bg=self.theme["bg"])
        cal_frame.pack(fill="both", expand=True)

        weekday_bar = tk.Frame(cal_frame, bg=self.theme["bg"])
        weekday_bar.pack(fill="x", pady=(0, 4))
        for i, name in enumerate(WEEKDAY_NAMES):
            fg = self.theme["danger"] if i >= 5 else self.theme["text_secondary"]
            lbl = tk.Label(weekday_bar, text=name, bg=self.theme["bg"],
                           fg=fg, font=("Microsoft YaHei", 9))
            lbl.grid(row=0, column=i, sticky="nsew", padx=2)
        for i in range(7):
            weekday_bar.grid_columnconfigure(i, weight=1)

        self.grid_frame = tk.Frame(cal_frame, bg=self.theme["bg"])
        self.grid_frame.pack(fill="both", expand=True)
        for i in range(7):
            self.grid_frame.grid_columnconfigure(i, weight=1)
        for i in range(6):
            self.grid_frame.grid_rowconfigure(i, weight=1)

        self._build_day_cells()

    def _build_day_cells(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        self.day_widgets.clear()

        today = datetime.now().strftime("%Y-%m-%d")
        cal = calendar.Calendar(firstweekday=0)
        weeks = cal.monthdayscalendar(self.current_year, self.current_month)

        for row_idx, week in enumerate(weeks):
            for col_idx, day in enumerate(week):
                frame = tk.Frame(self.grid_frame, bg=self.theme["bg_card"],
                                 relief="flat", bd=0,
                                 highlightthickness=1,
                                 highlightbackground=self.theme["border"])
                frame.grid(row=row_idx, column=col_idx, sticky="nsew",
                           padx=3, pady=3)

                if day == 0:
                    frame.config(bg=self.theme["bg"], highlightthickness=0)
                    continue

                date_str = f"{self.current_year:04d}-{self.current_month:02d}-{day:02d}"
                self.day_widgets[date_str] = frame

                is_today = date_str == today
                is_weekend = col_idx >= 5
                is_future = date_str > today

                day_num = tk.Label(frame, text=str(day),
                                   font=("Microsoft YaHei", 11),
                                   bg=self.theme["bg_card"])
                day_num.pack(pady=(6, 0))

                status_lbl = tk.Label(frame, text="",
                                      bg=self.theme["bg_card"],
                                      font=("Segoe UI Emoji", 10))
                status_lbl.pack(expand=True, fill="both", pady=2)

                note_lbl = tk.Label(frame, text="",
                                    bg=self.theme["bg_card"],
                                    fg=self.theme["text_hint"],
                                    font=("Microsoft YaHei", 7),
                                    wraplength=60)
                note_lbl.pack(pady=(0, 4))

                frame.bind("<Button-1>", lambda e, d=date_str: self._on_day_click(d))
                day_num.bind("<Button-1>", lambda e, d=date_str: self._on_day_click(d))
                status_lbl.bind("<Button-1>", lambda e, d=date_str: self._on_day_click(d))
                note_lbl.bind("<Button-1>", lambda e, d=date_str: self._on_day_click(d))

                if is_today:
                    self._apply_style(frame, day_num, status_lbl, note_lbl,
                                      bg=self.theme["calendar_today"],
                                      text_fg="#000000")
                elif is_weekend:
                    self._apply_style(frame, day_num, status_lbl, note_lbl,
                                      bg=self.theme["calendar_weekend"],
                                      text_fg=self.theme["text_secondary"])
                elif is_future:
                    self._apply_style(frame, day_num, status_lbl, note_lbl,
                                      bg=self.theme["calendar_future"],
                                      text_fg=self.theme["text_hint"])
                else:
                    self._apply_style(frame, day_num, status_lbl, note_lbl,
                                      bg=self.theme["bg_card"],
                                      text_fg=self.theme["text"])

    def _apply_style(self, frame, day_num, status_lbl, note_lbl, bg, text_fg):
        frame.config(bg=bg)
        day_num.config(bg=bg, fg=text_fg)
        status_lbl.config(bg=bg)
        note_lbl.config(bg=bg)

    def _prev_month(self):
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.refresh()

    def _next_month(self):
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.refresh()

    def _goto_today(self):
        now = datetime.now()
        self.current_year = now.year
        self.current_month = now.month
        self.refresh()

    def set_habit(self, habit_id: Optional[int]):
        self.selected_habit_id = habit_id
        self.refresh()

    def _on_day_click(self, date_str: str):
        if not self.selected_habit_id:
            messagebox.showinfo("提示", "请先在左侧选择一个习惯")
            return
        self.selected_date = date_str
        CheckinDialog(self, self.theme, self.db, self.selected_habit_id,
                      date_str, self._after_checkin)

    def _after_checkin(self):
        self.refresh()
        if self.on_checkin_change:
            self.on_checkin_change()

    def refresh(self):
        month_names = ["一月", "二月", "三月", "四月", "五月", "六月",
                       "七月", "八月", "九月", "十月", "十一月", "十二月"]
        self.month_label.config(
            text=f"{self.current_year}年 {month_names[self.current_month - 1]}"
        )
        self._build_day_cells()

        if self.selected_habit_id:
            checkins = self.db.get_checkins_for_habit(self.selected_habit_id)
            checkin_map = {c["checkin_date"]: c for c in checkins}

            for date_str, frame in self.day_widgets.items():
                widgets = frame.winfo_children()
                if not widgets:
                    continue
                day_num = widgets[0]
                status_lbl = widgets[1]
                note_lbl = widgets[2]

                if date_str in checkin_map:
                    checkin = checkin_map[date_str]
                    bg = self.theme["calendar_checked"]
                    fg = self.theme["calendar_checked_text"]
                    frame.config(bg=bg)
                    day_num.config(bg=bg, fg=fg)
                    status_lbl.config(bg=bg, fg=fg, text="✓")
                    if checkin.get("note"):
                        note_lbl.config(bg=bg, fg=fg, text=checkin["note"][:20])
                    else:
                        note_lbl.config(bg=bg, text="")


class CheckinDialog(tk.Toplevel):
    def __init__(self, parent, theme: dict, db, habit_id: int,
                 date_str: str, on_done: Callable):
        super().__init__(parent)
        self.theme = theme
        self.db = db
        self.habit_id = habit_id
        self.date_str = date_str
        self.on_done = on_done
        self._configure(parent)
        self._build_ui()

    def _configure(self, parent):
        self.title(f"打卡 - {self.date_str}")
        self.geometry("360x300")
        self.resizable(False, False)
        self.configure(bg=self.theme["bg"])
        self.transient(parent)
        self.grab_set()
        self._center(parent)

    def _center(self, parent):
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_x()
        py = parent.winfo_y()
        w, h = 360, 300
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        existing = None
        checkins = self.db.get_checkins_for_habit(self.habit_id)
        for c in checkins:
            if c["checkin_date"] == self.date_str:
                existing = c
                break

        tk.Label(self, text=f"日期: {self.date_str}",
                 bg=self.theme["bg"], fg=self.theme["text"],
                 font=("Microsoft YaHei", 11, "bold")).pack(pady=(20, 12))

        tk.Label(self, text="备注 (可选)",
                 bg=self.theme["bg"], fg=self.theme["text_secondary"],
                 font=("Microsoft YaHei", 9)).pack(anchor="w", padx=24)

        self.note_var = tk.StringVar(value=existing["note"] if existing else "")
        note_entry = tk.Entry(self, textvariable=self.note_var,
                              bg=self.theme["bg_input"], fg=self.theme["text"],
                              insertbackground=self.theme["text"],
                              relief="flat", font=("Microsoft YaHei", 10))
        note_entry.pack(fill="x", padx=24, pady=(4, 20))
        note_entry.config(highlightthickness=1,
                          highlightcolor=self.theme["border_focus"],
                          highlightbackground=self.theme["border"])

        btn_frame = tk.Frame(self, bg=self.theme["bg"])
        btn_frame.pack(fill="x", padx=24, pady=10)

        if existing:
            delete_btn = tk.Button(btn_frame, text="取消打卡", command=self._delete,
                                   bg=self.theme["danger"], fg="#FFFFFF",
                                   relief="flat", font=("Microsoft YaHei", 10),
                                   padx=16, pady=8, cursor="hand2",
                                   activebackground=self.theme["danger_light"],
                                   activeforeground=self.theme["danger"])
            delete_btn.pack(side="left")

        cancel_btn = tk.Button(btn_frame, text="关闭", command=self.destroy,
                               bg=self.theme["bg_tertiary"], fg=self.theme["text"],
                               relief="flat", font=("Microsoft YaHei", 10),
                               padx=16, pady=8, cursor="hand2",
                               activebackground=self.theme["border"],
                               activeforeground=self.theme["text"])
        cancel_btn.pack(side="right")

        save_btn = tk.Button(btn_frame, text="保存打卡", command=self._save,
                             bg=self.theme["accent"], fg="#FFFFFF",
                             relief="flat", font=("Microsoft YaHei", 10),
                             padx=16, pady=8, cursor="hand2",
                             activebackground=self.theme["accent_hover"],
                             activeforeground="#FFFFFF")
        save_btn.pack(side="right", padx=(0, 8))

    def _save(self):
        completed, anchor_name = self.db.check_anchor_completed(
            self.habit_id, self.date_str
        )
        if not completed:
            messagebox.showwarning(
                "需要先完成锚点习惯",
                f'请先完成 "{anchor_name}" 的打卡后，'
                f'才能为此习惯打卡。\n\n'
                f'这是习惯绑定机制，帮助你在完成一个习惯后'
                f'自然触发下一个习惯。',
                parent=self
            )
            return
        note = self.note_var.get().strip()
        self.db.add_checkin(self.habit_id, self.date_str, note)
        self.on_done()
        self.destroy()

    def _delete(self):
        if messagebox.askyesno("确认", "确定要取消这一天的打卡吗？", parent=self):
            self.db.delete_checkin(self.habit_id, self.date_str)
            self.on_done()
            self.destroy()