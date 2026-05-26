import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
from typing import Optional, Callable, Dict, Any, List


class HabitDialog(tk.Toplevel):
    def __init__(self, parent, theme: dict, on_save: Callable,
                 habit: Optional[Dict[str, Any]] = None,
                 all_habits: Optional[List[Dict[str, Any]]] = None):
        super().__init__(parent)
        self.theme = theme
        self.on_save = on_save
        self.habit = habit
        self.all_habits = all_habits or []
        self._selected_color = habit.get("color", "#4CAF50") if habit else "#4CAF50"
        self._configure_window(parent)
        self._build_ui()
        if habit:
            self._populate()

    def _configure_window(self, parent):
        self.title("编辑习惯" if self.habit else "新建习惯")
        self.geometry("440x540")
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
        w, h = 440, 540
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        pad = {"padx": 20, "pady": 6}

        tk.Label(self, text="习惯名称", bg=self.theme["bg"],
                 fg=self.theme["text"], font=("Microsoft YaHei", 10)).pack(
            anchor="w", **pad)

        self.name_var = tk.StringVar()
        name_entry = tk.Entry(self, textvariable=self.name_var,
                              bg=self.theme["bg_input"], fg=self.theme["text"],
                              insertbackground=self.theme["text"],
                              relief="flat", font=("Microsoft YaHei", 11))
        name_entry.pack(fill="x", padx=20, pady=(0, 6))
        self._style_entry(name_entry)

        tk.Label(self, text="目标频率", bg=self.theme["bg"],
                 fg=self.theme["text"], font=("Microsoft YaHei", 10)).pack(
            anchor="w", **pad)

        freq_frame = tk.Frame(self, bg=self.theme["bg"])
        freq_frame.pack(fill="x", padx=20, pady=(0, 6))
        self.freq_var = tk.StringVar(value="daily")
        for text, val in [("每日", "daily"), ("每周", "weekly")]:
            rb = tk.Radiobutton(freq_frame, text=text, value=val,
                                variable=self.freq_var, bg=self.theme["bg"],
                                fg=self.theme["text"],
                                activebackground=self.theme["bg"],
                                activeforeground=self.theme["accent"],
                                selectcolor=self.theme["bg_tertiary"],
                                font=("Microsoft YaHei", 10))
            rb.pack(side="left", padx=(0, 20))

        tk.Label(self, text="提醒时间", bg=self.theme["bg"],
                 fg=self.theme["text"], font=("Microsoft YaHei", 10)).pack(
            anchor="w", **pad)

        time_frame = tk.Frame(self, bg=self.theme["bg"])
        time_frame.pack(fill="x", padx=20, pady=(0, 6))

        self.reminder_enabled_var = tk.IntVar(value=1)
        reminder_cb = tk.Checkbutton(time_frame, text="启用提醒",
                                     variable=self.reminder_enabled_var,
                                     bg=self.theme["bg"], fg=self.theme["text"],
                                     activebackground=self.theme["bg"],
                                     selectcolor=self.theme["bg_tertiary"],
                                     font=("Microsoft YaHei", 10))
        reminder_cb.pack(side="left")

        self.time_var = tk.StringVar(value="08:00")
        time_entry = tk.Entry(time_frame, textvariable=self.time_var,
                              bg=self.theme["bg_input"], fg=self.theme["text"],
                              insertbackground=self.theme["text"],
                              relief="flat", width=8,
                              font=("Microsoft YaHei", 11))
        time_entry.pack(side="left", padx=(10, 0))
        self._style_entry(time_entry)

        tk.Label(self, text="习惯颜色", bg=self.theme["bg"],
                 fg=self.theme["text"], font=("Microsoft YaHei", 10)).pack(
            anchor="w", **pad)

        color_frame = tk.Frame(self, bg=self.theme["bg"])
        color_frame.pack(fill="x", padx=20, pady=(0, 6))

        self.color_preview = tk.Label(color_frame, text="  ",
                                      bg=self._selected_color, width=4,
                                      relief="flat")
        self.color_preview.pack(side="left", padx=(0, 10))

        color_btn = tk.Button(color_frame, text="选择颜色", command=self._choose_color,
                              bg=self.theme["bg_tertiary"], fg=self.theme["text"],
                              relief="flat", font=("Microsoft YaHei", 9),
                              padx=12, pady=4, cursor="hand2",
                              activebackground=self.theme["border"],
                              activeforeground=self.theme["text"])
        color_btn.pack(side="left")

        tk.Label(self, text="锚点习惯 (依赖前置)", bg=self.theme["bg"],
                 fg=self.theme["text"], font=("Microsoft YaHei", 10)).pack(
            anchor="w", **pad)

        anchor_frame = tk.Frame(self, bg=self.theme["bg"])
        anchor_frame.pack(fill="x", padx=20, pady=(0, 6))

        self.anchor_var = tk.StringVar(value="无")
        anchor_options = ["无"]
        anchor_ids = {None: "无"}
        for h in self.all_habits:
            if self.habit and h["id"] == self.habit["id"]:
                continue
            label = f"{h['name']}"
            anchor_options.append(label)
            anchor_ids[h["id"]] = label

        anchor_combo = ttk.Combobox(anchor_frame, textvariable=self.anchor_var,
                                     values=anchor_options,
                                     state="readonly",
                                     font=("Microsoft YaHei", 10))
        anchor_combo.pack(fill="x")

        hint_lbl = tk.Label(self, text="此习惯需在锚点习惯完成打卡后才能打卡",
                             bg=self.theme["bg"], fg=self.theme["text_hint"],
                             font=("Microsoft YaHei", 8))
        hint_lbl.pack(anchor="w", padx=20, pady=(0, 6))

        btn_frame = tk.Frame(self, bg=self.theme["bg"])
        btn_frame.pack(fill="x", padx=20, pady=24)

        cancel_btn = tk.Button(btn_frame, text="取消", command=self.destroy,
                               bg=self.theme["bg_tertiary"], fg=self.theme["text"],
                               relief="flat", font=("Microsoft YaHei", 10),
                               padx=20, pady=8, cursor="hand2",
                               activebackground=self.theme["border"],
                               activeforeground=self.theme["text"])
        cancel_btn.pack(side="right", padx=(8, 0))

        save_btn = tk.Button(btn_frame, text="保存", command=self._on_save,
                             bg=self.theme["accent"], fg="#FFFFFF",
                             relief="flat", font=("Microsoft YaHei", 10),
                             padx=20, pady=8, cursor="hand2",
                             activebackground=self.theme["accent_hover"],
                             activeforeground="#FFFFFF")
        save_btn.pack(side="right")

    def _style_entry(self, entry):
        entry.config(highlightthickness=1, highlightcolor=self.theme["border_focus"],
                     highlightbackground=self.theme["border"])

    def _choose_color(self):
        color = colorchooser.askcolor(color=self._selected_color, parent=self)
        if color and color[1]:
            self._selected_color = color[1]
            self.color_preview.config(bg=self._selected_color)

    def _populate(self):
        self.name_var.set(self.habit["name"])
        self.freq_var.set(self.habit["frequency"])
        self.reminder_enabled_var.set(self.habit.get("reminder_enabled", 1))
        if self.habit.get("reminder_time"):
            self.time_var.set(self.habit["reminder_time"][:5])
        self._selected_color = self.habit.get("color", "#4CAF50")
        self.color_preview.config(bg=self._selected_color)
        anchor_id = self.habit.get("anchor_habit_id")
        if anchor_id:
            for h in self.all_habits:
                if h["id"] == anchor_id:
                    self.anchor_var.set(h["name"])
                    break

    def _on_save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("提示", "请输入习惯名称", parent=self)
            return
        freq = self.freq_var.get()
        reminder_enabled = self.reminder_enabled_var.get()
        reminder_time = self.time_var.get().strip() if reminder_enabled else None
        if reminder_time:
            try:
                parts = reminder_time.split(":")
                h, m = int(parts[0]), int(parts[1])
                if not (0 <= h <= 23 and 0 <= m <= 59):
                    raise ValueError
            except (ValueError, IndexError):
                messagebox.showwarning("提示", "请输入有效的时间格式 (HH:MM)", parent=self)
                return

        anchor_name = self.anchor_var.get()
        anchor_habit_id = None
        if anchor_name != "无":
            for h in self.all_habits:
                if h["name"] == anchor_name:
                    anchor_habit_id = h["id"]
                    break

        self.on_save({
            "id": self.habit["id"] if self.habit else None,
            "name": name,
            "frequency": freq,
            "reminder_time": reminder_time,
            "reminder_enabled": reminder_enabled,
            "color": self._selected_color,
            "anchor_habit_id": anchor_habit_id,
        })
        self.destroy()