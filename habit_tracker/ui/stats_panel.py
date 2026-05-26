import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from typing import Dict, Any, List, Optional
import csv
import math


class HeatmapCanvas(tk.Canvas):
    def __init__(self, parent, theme: dict, width=560, height=160):
        super().__init__(parent, bg=theme["bg_card"], highlightthickness=0,
                         width=width, height=height)
        self.theme = theme
        self._data = {"weeks": [], "labels": [], "year": 0}

    def set_data(self, data: Dict[str, Any]):
        self._data = data
        self._draw()

    def _draw(self):
        self.delete("all")
        weeks = self._data.get("weeks", [])
        if not weeks:
            self.create_text(280, 80, text="暂无热力图数据",
                             fill=self.theme["text_hint"],
                             font=("Microsoft YaHei", 10))
            return

        cell_size = 10
        gap = 2
        margin_left = 60
        margin_top = 30
        weekdays = ["一", "二", "三", "四", "五", "六", "日"]

        for i, wd in enumerate(weekdays):
            self.create_text(margin_left - 10, margin_top + i * (cell_size + gap) + cell_size / 2,
                             text=wd, fill=self.theme["text_secondary"],
                             font=("Microsoft YaHei", 7), anchor="e")

        month_labels = self._data.get("labels", [])
        month_positions = {}
        for wi, week in enumerate(weeks):
            month_idx = min(11, wi // (52 // 12) if 52 // 12 > 0 else 0)
            if month_idx not in month_positions:
                month_positions[month_idx] = wi
        for mi, label in enumerate(month_labels):
            if mi in month_positions:
                x = margin_left + month_positions[mi] * (cell_size + gap)
                self.create_text(x, margin_top - 14, text=label,
                                 fill=self.theme["text_secondary"],
                                 font=("Microsoft YaHei", 7))

        for wi, week in enumerate(weeks):
            for di, val in enumerate(week):
                x = margin_left + wi * (cell_size + gap)
                y = margin_top + di * (cell_size + gap)
                if val is None:
                    color = self.theme["bg_tertiary"]
                elif val == 1:
                    color = self.theme["accent"]
                else:
                    color = self.theme["border"]
                self.create_rectangle(x, y, x + cell_size, y + cell_size,
                                      fill=color, outline="")


class LineChartCanvas(tk.Canvas):
    def __init__(self, parent, theme: dict, width=560, height=200):
        super().__init__(parent, bg=theme["bg_card"], highlightthickness=0,
                         width=width, height=height)
        self.theme = theme
        self._data: List[Dict[str, Any]] = []

    def set_data(self, data: List[Dict[str, Any]]):
        self._data = data
        self._draw()

    def _draw(self):
        self.delete("all")
        if not self._data:
            self.create_text(280, 100, text="暂无趋势数据",
                             fill=self.theme["text_hint"],
                             font=("Microsoft YaHei", 10))
            return

        margin_left = 50
        margin_right = 20
        margin_top = 30
        margin_bottom = 40
        w = int(self["width"])
        h = int(self["height"])
        plot_w = w - margin_left - margin_right
        plot_h = h - margin_top - margin_bottom

        self.create_line(margin_left, margin_top, margin_left, h - margin_bottom,
                         fill=self.theme["border"])
        self.create_line(margin_left, h - margin_bottom, w - margin_right, h - margin_bottom,
                         fill=self.theme["border"])

        max_val = 1.0
        for i in range(5):
            y_val = 1.0 - i * 0.25
            y = margin_top + plot_h * (1.0 - y_val / max_val)
            self.create_text(margin_left - 6, y, text=f"{int(y_val * 100)}%",
                             fill=self.theme["text_secondary"],
                             font=("Microsoft YaHei", 7), anchor="e")
            self.create_line(margin_left, y, w - margin_right, y,
                             fill=self.theme["border"], dash=(2, 2))

        n = len(self._data)
        points = []
        for i, item in enumerate(self._data):
            x = margin_left + (plot_w * i / max(n - 1, 1))
            y = margin_top + plot_h * (1.0 - item["rate"])
            points.append((x, y))

            bar_w = plot_w / n * 0.6
            bar_x = x - bar_w / 2
            bar_y = margin_top + plot_h * (1.0 - item["rate"])
            self.create_rectangle(bar_x, bar_y, bar_x + bar_w, h - margin_bottom,
                                  fill=self.theme["accent_light"], outline="")

        if len(points) >= 2:
            for i in range(len(points) - 1):
                x1, y1 = points[i]
                x2, y2 = points[i + 1]
                self.create_line(x1, y1, x2, y2, fill=self.theme["accent"],
                                 width=2)

        for x, y in points:
            self.create_oval(x - 4, y - 4, x + 4, y + 4,
                             fill=self.theme["accent"], outline="#FFFFFF", width=1)

        for i, item in enumerate(self._data):
            x = margin_left + (plot_w * i / max(n - 1, 1))
            label = item["label"]
            if len(label) > 6:
                label = label[-4:]
            self.create_text(x, h - margin_bottom + 14, text=label,
                             fill=self.theme["text_secondary"],
                             font=("Microsoft YaHei", 7), angle=0)


class BarChartCanvas(tk.Canvas):
    def __init__(self, parent, theme: dict, width=560, height=180):
        super().__init__(parent, bg=theme["bg_card"], highlightthickness=0,
                         width=width, height=height)
        self.theme = theme
        self._data: List[Dict[str, Any]] = []

    def set_data(self, data: List[Dict[str, Any]]):
        self._data = data
        self._draw()

    def _draw(self):
        self.delete("all")
        if not self._data or all(d["count"] == 0 for d in self._data):
            self.create_text(280, 90, text="暂无时段分布数据",
                             fill=self.theme["text_hint"],
                             font=("Microsoft YaHei", 10))
            return

        margin_left = 40
        margin_right = 10
        margin_top = 20
        margin_bottom = 30
        w = int(self["width"])
        h = int(self["height"])
        plot_w = w - margin_left - margin_right
        plot_h = h - margin_top - margin_bottom

        max_count = max(d["count"] for d in self._data)
        if max_count == 0:
            max_count = 1

        n = len(self._data)
        bar_w = plot_w / n * 0.7
        bar_gap = plot_w / n * 0.3

        self.create_line(margin_left, margin_top, margin_left, h - margin_bottom,
                         fill=self.theme["border"])
        self.create_line(margin_left, h - margin_bottom, w - margin_right, h - margin_bottom,
                         fill=self.theme["border"])

        for i in range(5):
            y_val = max_count * i / 4
            y = margin_top + plot_h * (1.0 - y_val / max_count)
            self.create_text(margin_left - 4, y, text=f"{int(y_val)}",
                             fill=self.theme["text_secondary"],
                             font=("Microsoft YaHei", 7), anchor="e")
            self.create_line(margin_left, y, w - margin_right, y,
                             fill=self.theme["border"], dash=(2, 2))

        for i, item in enumerate(self._data):
            x = margin_left + i * (bar_w + bar_gap) + bar_gap / 2
            bar_h = plot_h * (item["count"] / max_count)
            y = h - margin_bottom - bar_h
            if item["count"] > 0:
                self.create_rectangle(x, y, x + bar_w, h - margin_bottom,
                                      fill=self.theme["info"], outline="")
            self.create_text(x + bar_w / 2, h - margin_bottom + 12,
                             text=str(item["hour"]),
                             fill=self.theme["text_secondary"],
                             font=("Microsoft YaHei", 7))


class StreakBreakList(tk.Frame):
    def __init__(self, parent, theme: dict):
        super().__init__(parent, bg=theme["bg_card"])
        self.theme = theme

    def set_data(self, breaks: List[Dict[str, Any]], habit_name: str = ""):
        for w in self.winfo_children():
            w.destroy()

        header = tk.Label(self, text="🔍 断签高发节点",
                           bg=self.theme["bg_card"], fg=self.theme["text"],
                           font=("Microsoft YaHei", 10, "bold"))
        header.pack(anchor="w", padx=10, pady=(8, 4))

        if not breaks:
            empty = tk.Label(self, text="暂无断签记录，继续保持！",
                             bg=self.theme["bg_card"], fg=self.theme["text_hint"],
                             font=("Microsoft YaHei", 9))
            empty.pack(pady=8, padx=10)
            return

        container = tk.Frame(self, bg=self.theme["bg_card"])
        container.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        for b in breaks[-10:]:
            item = tk.Frame(container, bg=self.theme["bg_tertiary"])
            item.pack(fill="x", pady=2)

            date_lbl = tk.Label(item, text=b["break_date"],
                                bg=self.theme["bg_tertiary"], fg=self.theme["danger"],
                                font=("Microsoft YaHei", 9, "bold"))
            date_lbl.pack(side="left", padx=6, pady=4)

            gap_text = f"断签 {b['gap_days']} 天"
            gap_lbl = tk.Label(item, text=gap_text,
                               bg=self.theme["bg_tertiary"], fg=self.theme["text_secondary"],
                               font=("Microsoft YaHei", 8))
            gap_lbl.pack(side="left", padx=(0, 6))

            info = f"{b['before']} → {b['after']}"
            info_lbl = tk.Label(item, text=info,
                                bg=self.theme["bg_tertiary"], fg=self.theme["text_hint"],
                                font=("Microsoft YaHei", 8))
            info_lbl.pack(side="right", padx=6)


class StatsPanel(tk.Frame):
    def __init__(self, parent, theme: dict, db):
        super().__init__(parent, bg=theme["bg"])
        self.theme = theme
        self.db = db
        self._current_view = "overview"
        self._build_ui()

    def _build_ui(self):
        tab_bar = tk.Frame(self, bg=self.theme["bg_secondary"])
        tab_bar.pack(fill="x")

        self.btn_overview = tk.Button(tab_bar, text="📊 统计概览",
                                       command=lambda: self._switch_view("overview"),
                                       bg=self.theme["accent_light"], fg=self.theme["accent"],
                                       relief="flat", font=("Microsoft YaHei", 9),
                                       padx=16, pady=8, cursor="hand2",
                                       activebackground=self.theme["bg_tertiary"],
                                       activeforeground=self.theme["text"])
        self.btn_overview.pack(side="left", padx=(12, 4), pady=6)

        self.btn_dashboard = tk.Button(tab_bar, text="📈 数据看板",
                                        command=lambda: self._switch_view("dashboard"),
                                        bg=self.theme["bg_tertiary"], fg=self.theme["text_secondary"],
                                        relief="flat", font=("Microsoft YaHei", 9),
                                        padx=16, pady=8, cursor="hand2",
                                        activebackground=self.theme["bg_tertiary"],
                                        activeforeground=self.theme["text"])
        self.btn_dashboard.pack(side="left", padx=(0, 4), pady=6)

        self.overview_frame = tk.Frame(self, bg=self.theme["bg"])
        self.dashboard_frame = tk.Frame(self, bg=self.theme["bg"])

        self._build_overview()
        self._build_dashboard()

        self.overview_frame.pack(fill="both", expand=True)

    def _build_overview(self):
        title = tk.Label(self.overview_frame, text="统计概览", bg=self.theme["bg"],
                         fg=self.theme["text"],
                         font=("Microsoft YaHei", 14, "bold"))
        title.pack(anchor="w", pady=(16, 12))

        self.stats_frame = tk.Frame(self.overview_frame, bg=self.theme["bg"])
        self.stats_frame.pack(fill="x", pady=(0, 16))

        export_btn = tk.Button(self.overview_frame, text="导出全部打卡记录 (CSV)",
                               command=self._export_csv,
                               bg=self.theme["info"], fg="#FFFFFF",
                               relief="flat", font=("Microsoft YaHei", 10),
                               padx=20, pady=10, cursor="hand2",
                               activebackground=self.theme["accent_hover"],
                               activeforeground="#FFFFFF")
        export_btn.pack(pady=(8, 0))

    def _build_dashboard(self):
        toolbar = tk.Frame(self.dashboard_frame, bg=self.theme["bg"])
        toolbar.pack(fill="x", pady=(12, 8))

        tk.Label(toolbar, text="选择习惯:", bg=self.theme["bg"],
                 fg=self.theme["text_secondary"],
                 font=("Microsoft YaHei", 9)).pack(side="left", padx=(8, 6))

        self.habit_var = tk.StringVar(value="全部习惯")
        habits = self.db.get_all_habits()
        options = ["全部习惯"] + [h["name"] for h in habits]
        self.habit_combo = ttk.Combobox(toolbar, textvariable=self.habit_var,
                                        values=options, state="readonly",
                                        font=("Microsoft YaHei", 9), width=16)
        self.habit_combo.pack(side="left")
        self.habit_combo.bind("<<ComboboxSelected>>", lambda e: self._refresh_dashboard())

        self.canvas_heatmap = HeatmapCanvas(self.dashboard_frame, self.theme)
        self.canvas_heatmap.pack(fill="x", padx=8, pady=(8, 4))

        self.canvas_line = LineChartCanvas(self.dashboard_frame, self.theme)
        self.canvas_line.pack(fill="x", padx=8, pady=4)

        self.canvas_bar = BarChartCanvas(self.dashboard_frame, self.theme)
        self.canvas_bar.pack(fill="x", padx=8, pady=4)

        self.streak_breaks = StreakBreakList(self.dashboard_frame, self.theme)
        self.streak_breaks.pack(fill="x", padx=8, pady=(4, 8))

    def _switch_view(self, view: str):
        self._current_view = view
        if view == "overview":
            self.btn_overview.config(bg=self.theme["accent_light"], fg=self.theme["accent"])
            self.btn_dashboard.config(bg=self.theme["bg_tertiary"], fg=self.theme["text_secondary"])
            self.dashboard_frame.pack_forget()
            self.overview_frame.pack(fill="both", expand=True)
            self._refresh_overview()
        else:
            self.btn_dashboard.config(bg=self.theme["accent_light"], fg=self.theme["accent"])
            self.btn_overview.config(bg=self.theme["bg_tertiary"], fg=self.theme["text_secondary"])
            self.overview_frame.pack_forget()
            self.dashboard_frame.pack(fill="both", expand=True)
            self._refresh_dashboard()

    def _refresh_dashboard(self):
        habit_name = self.habit_var.get()
        habits = self.db.get_all_habits()

        if habit_name == "全部习惯":
            overall = self.db.get_overall_monthly_stats()
            self.canvas_line.set_data(overall)
            self.canvas_heatmap.set_data({"weeks": [], "labels": [], "year": 0})
            self.canvas_bar.set_data([])
            self.streak_breaks.set_data([], "全部习惯")
        else:
            target = None
            for h in habits:
                if h["name"] == habit_name:
                    target = h
                    break
            if target:
                heatmap = self.db.get_completion_heatmap(target["id"])
                self.canvas_heatmap.set_data(heatmap)

                monthly = self.db.get_monthly_completion_rates(target["id"])
                self.canvas_line.set_data(monthly)

                time_dist = self.db.get_time_distribution(target["id"])
                self.canvas_bar.set_data(time_dist)

                breaks = self.db.get_streak_breaks(target["id"])
                self.streak_breaks.set_data(breaks, target["name"])

    def _refresh_overview(self):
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

            anchor_id = habit.get("anchor_habit_id")
            if anchor_id:
                anchor = self.db.get_anchor_habit(habit["id"])
                if anchor:
                    anchor_lbl = tk.Label(header, text=f"· 🔗 {anchor['name']}",
                                          bg=self.theme["bg_card"],
                                          fg=self.theme["info"],
                                          font=("Microsoft YaHei", 9))
                    anchor_lbl.pack(side="left", padx=(4, 0))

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

    def refresh(self):
        if self._current_view == "overview":
            self._refresh_overview()
        else:
            habits = self.db.get_all_habits()
            options = ["全部习惯"] + [h["name"] for h in habits]
            self.habit_combo.config(values=options)
            self._refresh_dashboard()