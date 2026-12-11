"""Nguon thu vien: tkcalendar - https://github.com/j4321/tkcalendar
Cai dat: pip install tkcalendar
"""
import tkinter as tk
from tkinter import messagebox

from tkcalendar import DateEntry

from views.theme import DATE_FMT, apply_style


def create_date_entry(master, **kwargs):
   
    entry = DateEntry(master, date_pattern="dd/mm/yyyy", showweeknumbers=False, **kwargs)
    return entry

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Demo DateEntry")
    apply_style(root)
    cal = create_date_entry(root)
    cal.pack(padx=10, pady=10)
    tk.Button(root, text="Lấy ngày",
              command=lambda: messagebox.showinfo("Thông báo", f"Ngày được chọn: {cal.get()}")
              ).pack(pady=5)
    root.mainloop()