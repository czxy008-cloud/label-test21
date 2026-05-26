import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Dict, Any, List, Optional


class HabitListPanel(tk.Frame):
    def __init__(self, parent, theme: dict, db,
                 on_add: Callable, on_edit: Callable, on_delete: Callable,
                 on_select: Callable):
        super().__init__(parent, bg=theme["bg"])
        self.theme = theme
        self.db = db
        self.on_add = on_add
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_select = on_select
        self.selected_id: Optional[int] = None
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=self.theme["bg"])
        header.pack(fill="x", pady=(16, 8))

        tk.Label(header, text="我的习惯", bg=self.theme["bg"],
                 fg=self.theme["text"],
                 font=("Microsoft YaHei", 14, "bold")).pack(side="left")

        add_btn = tk.Button(header, text="  +  添加  ", command=self.on_add,
                            bg=self.theme["accent"], fg="#FFFFFF",
                            relief="flat", font=("Microsoft YaHei", 9),
                            padx=10, pady=5, cursor="hand2",
                            activebackground=self.theme["accent_hover"],
                            activeforeground="#FFFFFF")
        add_btn.pack(side="right")

        container = tk.Frame(self, bg=self.theme["bg"])
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, bg=self.theme["bg"],
                                highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical",
                                  command=self.canvas.yview)
        self.list_frame = tk.Frame(self.canvas, bg=self.theme["bg"])

        self.list_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.canvas.bind("<Enter>", self._on_enter)
        self.canvas.bind("<Leave>", self._on_leave)

    def _on_enter(self, e):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_leave(self, e):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def refresh(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        habits = self.db.get_all_habits()
        if not habits:
            empty = tk.Label(self.list_frame,
                             text="还没有创建习惯\n点击 [添加习惯] 开始吧！",
                             bg=self.theme["bg"], fg=self.theme["text_hint"],
                             font=("Microsoft YaHei", 10),
                             justify="center")
            empty.pack(pady=40, padx=20)
            return

        for habit in habits:
            self._create_habit_card(habit)

    def _create_habit_card(self, habit: Dict[str, Any]):
        is_selected = (habit["id"] == self.selected_id)
        card_bg = self.theme["accent_light"] if is_selected else self.theme["bg_card"]
        border_color = self.theme["accent"] if is_selected else self.theme["border"]

        card = tk.Frame(self.list_frame, bg=card_bg,
                        relief="flat", bd=0,
                        highlightthickness=1,
                        highlightbackground=border_color)
        card.pack(fill="x", pady=4, padx=4)

        main_row = tk.Frame(card, bg=card_bg)
        main_row.pack(fill="x", padx=10, pady=(8, 2))

        color_box = tk.Frame(main_row, bg=habit.get("color", "#4CAF50"),
                             width=10, height=10)
        color_box.pack(side="left", padx=(0, 8))

        name_lbl = tk.Label(main_row, text=habit["name"],
                            bg=card_bg, fg=self.theme["text"],
                            font=("Microsoft YaHei", 10, "bold"))
        name_lbl.pack(side="left")

        streak = self.db.calculate_current_streak(habit["id"])
        if streak > 0:
            streak_txt = f"🔥{streak}"
            streak_lbl = tk.Label(main_row, text=streak_txt,
                                  bg=card_bg, fg=self.theme["warning"],
                                  font=("Microsoft YaHei", 9, "bold"))
            streak_lbl.pack(side="right")

        info_row = tk.Frame(card, bg=card_bg)
        info_row.pack(fill="x", padx=10, pady=(0, 4))

        freq = "每日" if habit["frequency"] == "daily" else "每周"
        info_parts = [freq]
        if habit.get("reminder_enabled") and habit.get("reminder_time"):
            info_parts.append(f"⏰ {habit['reminder_time'][:5]}")

        anchor_id = habit.get("anchor_habit_id")
        if anchor_id:
            anchor = self.db.get_anchor_habit(habit["id"])
            if anchor:
                info_parts.append(f"🔗 {anchor['name']}")

        info_text = " · ".join(info_parts)
        info_lbl = tk.Label(info_row, text=info_text,
                            bg=card_bg, fg=self.theme["text_secondary"],
                            font=("Microsoft YaHei", 8))
        info_lbl.pack(side="left")

        btn_row = tk.Frame(card, bg=card_bg)
        btn_row.pack(fill="x", padx=10, pady=(0, 6))

        edit_btn = tk.Button(btn_row, text="编辑",
                             command=lambda h=habit: self.on_edit(h),
                             bg=self.theme["bg_tertiary"],
                             fg=self.theme["text_secondary"],
                             relief="flat", font=("Microsoft YaHei", 8),
                             padx=10, pady=2, cursor="hand2",
                             activebackground=self.theme["border"],
                             activeforeground=self.theme["text"])
        edit_btn.pack(side="right", padx=(4, 0))

        del_btn = tk.Button(btn_row, text="删除",
                            command=lambda hid=habit["id"], nm=habit["name"]:
                            self._confirm_delete(hid, nm),
                            bg=self.theme["bg_tertiary"],
                            fg=self.theme["danger"],
                            relief="flat", font=("Microsoft YaHei", 8),
                            padx=10, pady=2, cursor="hand2",
                            activebackground=self.theme["danger_light"],
                            activeforeground=self.theme["danger"])
        del_btn.pack(side="right")

        select_btn = tk.Button(btn_row, text="打卡 →",
                               command=lambda hid=habit["id"]:
                               self._select_habit(hid),
                               bg=self.theme["accent"],
                               fg="#FFFFFF",
                               relief="flat", font=("Microsoft YaHei", 8),
                               padx=10, pady=2, cursor="hand2",
                               activebackground=self.theme["accent_hover"],
                               activeforeground="#FFFFFF")
        select_btn.pack(side="right", padx=(0, 4))

        for w in [card, main_row, color_box, name_lbl, info_row, info_lbl,
                  btn_row, card_bg]:
            pass

        for widget in [card, main_row, info_row, btn_row]:
            widget.bind("<Button-1>", lambda e, hid=habit["id"]:
                        self._select_habit(hid))
        name_lbl.bind("<Button-1>", lambda e, hid=habit["id"]:
                      self._select_habit(hid))
        info_lbl.bind("<Button-1>", lambda e, hid=habit["id"]:
                      self._select_habit(hid))

    def _confirm_delete(self, habit_id: int, name: str):
        if messagebox.askyesno("确认删除",
                               f'确定要删除习惯 "{name}" 吗？\n所有打卡记录将一并删除。',
                               parent=self):
            self.on_delete(habit_id)
            if self.selected_id == habit_id:
                self.selected_id = None

    def _select_habit(self, habit_id: int):
        self.selected_id = habit_id
        self.refresh()
        if self.on_select:
            self.on_select(habit_id)

    def clear_selection(self):
        self.selected_id = None
        self.refresh()