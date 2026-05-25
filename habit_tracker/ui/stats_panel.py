import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from typing import Callable, Dict, Any, List, Optional
import csv
import os


class StatsPanel(tk.Frame):
    def __init__(self, parent, theme: dict, db):
        super().__init__(parent, bg=theme["bg"])
        self.theme = theme
        self.db = db
        self._build_ui()

    def _build_ui(self):
        title = tk.Label(self, text="统计概览", bg=self.theme["bg"],
                         fg=self.theme["text"],
                         font=("Microsoft YaHei", 14, "bold"))
        title.pack(anchor="w", pady=(16, 12))

        self.stats_frame = tk.Frame(self, bg=self.theme["bg"])
        self.stats_frame.pack(fill="x", pady=(0, 16))

        export_btn = tk.Button(self, text="导出全部打卡记录 (CSV)",
                               command=self._export_csv,
                               bg=self.theme["info"], fg="#FFFFFF",
                               relief="flat", font=("Microsoft YaHei", 10),
                               padx=20, pady=10, cursor="hand2",
                               activebackground=self.theme["accent_hover"],
                               activeforeground="#FFFFFF")
        export_btn.pack(pady=(8, 0))

        self.refresh()

    def refresh(self):
        for w in self.stats_frame.winfo_children():
            w.destroy()

        habits = self.db.get_all_habits()
        if not habits:
            empty = tk.Label(self.stats_frame,
                             text="还没有创建习惯，点击 [添加习惯] 开始吧！",
                             bg=self.theme["bg"], fg=self.theme["text_hint"],
                             font=("Microsoft YaHei", 10))
            empty.pack(pady=20)
            return

        for i, habit in enumerate(habits):
            card = tk.Frame(self.stats_frame, bg=self.theme["bg_card"],
                            relief="flat", bd=0,
                            highlightthickness=1,
                            highlightbackground=self.theme["border"])
            card.pack(fill="x", pady=6, padx=4)

            header = tk.Frame(card, bg=self.theme["bg_card"])
            header.pack(fill="x", padx=12, pady=(10, 4))

            color_box = tk.Frame(header, bg=habit.get("color", "#4CAF50"),
                                 width=12, height=12)
            color_box.pack(side="left", padx=(0, 8))

            name_lbl = tk.Label(header, text=habit["name"],
                                bg=self.theme["bg_card"],
                                fg=self.theme["text"],
                                font=("Microsoft YaHei", 11, "bold"))
            name_lbl.pack(side="left")

            freq_text = "每日" if habit["frequency"] == "daily" else "每周"
            freq_lbl = tk.Label(header, text=f"· {freq_text}",
                                bg=self.theme["bg_card"],
                                fg=self.theme["text_secondary"],
                                font=("Microsoft YaHei", 9))
            freq_lbl.pack(side="left", padx=(4, 0))

            stats_row = tk.Frame(card, bg=self.theme["bg_card"])
            stats_row.pack(fill="x", padx=12, pady=(0, 10))

            current_streak = self.db.calculate_current_streak(habit["id"])
            max_streak = self.db.calculate_max_streak(habit["id"])
            total_checkins = len(self.db.get_checkins_for_habit(habit["id"]))

            stat_items = [
                ("当前连续", current_streak, "天", self.theme["accent"]),
                ("历史最高", max_streak, "天", self.theme["warning"]),
                ("累计打卡", total_checkins, "次", self.theme["info"]),
            ]

            for label, value, unit, color in stat_items:
                item = tk.Frame(stats_row, bg=self.theme["bg_card"])
                item.pack(side="left", expand=True, fill="x")

                val_lbl = tk.Label(item, text=f"{value}",
                                   bg=self.theme["bg_card"], fg=color,
                                   font=("Microsoft YaHei", 18, "bold"))
                val_lbl.pack()

                unit_lbl = tk.Label(item, text=f"{label} ({unit})",
                                    bg=self.theme["bg_card"],
                                    fg=self.theme["text_secondary"],
                                    font=("Microsoft YaHei", 8))
                unit_lbl.pack()

    def _export_csv(self):
        habits = self.db.get_all_habits()
        if not habits:
            messagebox.showinfo("提示", "暂无数据可导出")
            return

        default_name = f"habit_checkins_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv")],
            initialfile=default_name,
            title="导出打卡记录"
        )
        if not filepath:
            return

        records = self.db.get_all_checkins_flat()

        try:
            with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["习惯名称", "频率", "打卡日期", "备注", "创建时间"])
                for r in records:
                    freq = "每日" if r["frequency"] == "daily" else "每周"
                    writer.writerow([
                        r["habit_name"],
                        freq,
                        r["checkin_date"],
                        r.get("note", ""),
                        r.get("created_at", ""),
                    ])
            messagebox.showinfo("成功",
                                f"已导出 {len(records)} 条记录到:\n{filepath}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")