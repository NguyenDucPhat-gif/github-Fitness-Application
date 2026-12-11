"""Custom Widget (ke thua tk.Canvas):
- CircularProgress: vong tron hien thi % hoan thanh
- BarChart: bieu do cot ve bang Canvas (tu ve lai khi doi kich thuoc)
"""
import math
import tkinter as tk

from views.theme import (ACCENT, BORDER, COLOR_HIGH, COLOR_LOW, COLOR_MID, FONT, FONT_BOLD, FONT_SMALL)

def progress_color(pct):
    if pct < 40:
        return COLOR_LOW
    if pct < 80:
        return COLOR_MID
    return COLOR_HIGH

import tkinter as tk

class CircularProgress(tk.Canvas):
    def __init__(self, master, size=100, bg="white", **kwargs):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, **kwargs)
        self.size = size
        pad = size * 0.1
        self.create_oval(pad, pad, size - pad, size - pad, outline="#e0e0e0", width=10)
        self.text_id = self.create_text(size / 2, size / 2, text="0%", font=("Arial", int(size/6), "bold"), fill="black")
        self.arc_id = None

    def set(self, percent, label=""):
        display_percent = min(100, percent)
        self.itemconfig(self.text_id, text=f"{display_percent:.0f}%")
        
        if self.arc_id:
            self.delete(self.arc_id)
            self.arc_id = None

        if display_percent <= 0:
            return

        pad = self.size * 0.1
        color = progress_color(display_percent) 

        if display_percent >= 100:
            # Dùng OVAL cho 100% để không bị lỗi Tkinter
            self.arc_id = self.create_oval(pad, pad, self.size - pad, self.size - pad, outline=color, width=10)
        else:
            # Dùng ARC cho < 100%
            extent = -(display_percent / 100) * 360
            self.arc_id = self.create_arc(pad, pad, self.size - pad, self.size - pad, start=90, extent=extent, style=tk.ARC, outline=color, width=10)
def _nice_max(v):
    """Lam tron tran truc Y de chia duoc 4 khoang deu."""
    raw = max(v, 4) / 4.0                    # toi thieu 4 de nhan truc Y la so nguyen
    p = 10 ** math.floor(math.log10(raw))
    for m in (1, 1.5, 2, 2.5, 3, 4, 5, 8, 10):
        if m * p >= raw:
            return m * p * 4
    return 10 * p * 4

class BarChart(tk.Canvas):
    """Bieu do cot. Dung: chart.set_data(["01/10", ...], [30, 45, ...], "Tieu de")."""
    def __init__(self, master, bg="white", **kw):
        super().__init__(master, bg=bg, highlightthickness=1, highlightbackground=BORDER, **kw)
        self.labels, self.values, self.title = [], [], ""
        self.bind("<Configure>", lambda e: self.redraw())

    def set_data(self, labels, values, title=""):
        self.labels, self.values, self.title = list(labels), list(values), title
        self.redraw()

    def redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 140 or h < 110:
            return
        left, right, top, bottom = 48, 16, 32, 28
        if self.title:
            self.create_text(w / 2, 16, text=self.title, font=FONT_BOLD, fill=ACCENT)
        if not self.values or max(self.values) <= 0:
            self.create_text(w / 2, h / 2, text="Chưa có dữ liệu", font=FONT, fill="#888")
            return
        vmax = _nice_max(max(self.values))
        plot_w, plot_h = w - left - right, h - top - bottom
        for i in range(5):                                  # luoi ngang + nhan truc Y
            y = top + plot_h - plot_h * i / 4
            self.create_line(left, y, w - right, y, fill="#e6e9f0")
            self.create_text(left - 6, y, text=f"{vmax * i / 4:g}", anchor="e",
                             font=FONT_SMALL, fill="#666")
        slot = plot_w / len(self.values)
        bar_w = slot * 0.6
        for i, (lab, val) in enumerate(zip(self.labels, self.values)):
            cx = left + slot * (i + 0.5)
            bh = plot_h * val / vmax
            self.create_rectangle(cx - bar_w / 2, top + plot_h - bh,
                                  cx + bar_w / 2, top + plot_h, fill=ACCENT, outline="")
            if val > 0:
                self.create_text(cx, top + plot_h - bh - 8, text=f"{val:g}",
                                 font=FONT_SMALL, fill="#333")
            self.create_text(cx, top + plot_h + 12, text=lab, font=FONT_SMALL, fill="#444")


if __name__ == "__main__":
    from tkinter import ttk
    from views.theme import apply_style
    root = tk.Tk()
    root.title("Demo custom widgets")
    apply_style(root)
    root.columnconfigure(1, weight=1)
    root.rowconfigure(0, weight=1)
    cp = CircularProgress(root)
    cp.grid(row=0, column=0, padx=10, pady=10)
    cp.set(72, "Kế hoạch demo")
    chart = BarChart(root, height=200)
    chart.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
    chart.set_data(["T2", "T3", "T4", "T5", "T6"], [30, 0, 45, 60, 20], "Phút tập")
    root.mainloop()