import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from models.bodymetric import BodyMetric
from controllers.data_manager import DataManager
from views.date_entry import create_date_entry
from views.theme import BG
import config

class BodyMetricDialog(tk.Toplevel):
    def __init__(self, master, username):
        super().__init__(master, bg=BG)
        self.title("Chỉ số cơ thể (BMI)")
        self.geometry("350x300")
        self.resizable(False, False)
        self.transient(master)
        self.username = username
        self.db = DataManager(config.BODY_METRICS_FILE)

        self.columnconfigure(1, weight=1)
        pad = {"padx": 10, "pady": 10}

        ttk.Label(self, text="Ngày đo:", background=BG).grid(row=0, column=0, sticky="w", **pad)
        today_str = datetime.now().strftime("%d/%m/%Y")
        tk.Label(self, text=today_str, background=BG, font=("Segoe UI", 10, "bold")).grid(row=0, column=1, sticky="w", **pad)

        ttk.Label(self, text="Cân nặng (kg):", background=BG).grid(row=1, column=0, sticky="w", **pad)
        self.var_weight = tk.StringVar()
        ttk.Entry(self, textvariable=self.var_weight, width=15).grid(row=1, column=1, sticky="w", **pad)

        ttk.Label(self, text="Chiều cao (cm):", background=BG).grid(row=2, column=0, sticky="w", **pad)
        self.var_height = tk.StringVar()
        ttk.Entry(self, textvariable=self.var_height, width=15).grid(row=2, column=1, sticky="w", **pad)

        # Khu vực hiển thị kết quả
        self.lbl_result = tk.Label(self, text="", bg=BG, font=("Segoe UI", 11, "bold"), fg="#2f5fd0")
        self.lbl_result.grid(row=3, column=0, columnspan=2, pady=15)

        btns = ttk.Frame(self)
        btns.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="Tính BMI & Lưu", command=self.save_metric).grid(row=0, column=0, padx=5)
        ttk.Button(btns, text="Đóng", command=self.destroy).grid(row=0, column=1, padx=5)

    def save_metric(self):
        weight_str = self.var_weight.get().strip()
        height_str = self.var_height.get().strip()

        
        if not weight_str or not height_str:
            messagebox.showwarning("Lỗi nhập liệu", "Không được để trống cân nặng hoặc chiều cao!", parent=self)
            return

       
        try:
            w = float(weight_str)
            h = float(height_str)
        except ValueError:
            messagebox.showwarning("Sai dữ liệu", "Cân nặng và chiều cao phải là số!", parent=self)
            return

      
        try:
            date_str  = datetime.now().strftime("%d/%m/%Y")
            metric = BodyMetric(
                metric_id=f"M{int(datetime.now().timestamp())}",
                user_id=self.username,
                date=date_str,
                weight_kg=w,
                height_cm=h
            )
            
            if self.db.create(metric.to_dict()):
                category = metric.get_bmi_category()
                self.lbl_result.config(text=f"BMI: {metric.bmi} - {category}")
                messagebox.showinfo("Thành công", "Đã lưu chỉ số cơ thể!", parent=self)
            else:
                messagebox.showerror("Lỗi", "Không thể lưu dữ liệu.", parent=self)

        except ValueError as e:
            messagebox.showwarning("Sai dữ liệu", str(e), parent=self)