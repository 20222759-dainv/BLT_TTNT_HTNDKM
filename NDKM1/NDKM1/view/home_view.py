import tkinter as tk
from tkinter import messagebox

class HomeView(tk.Frame):
    def __init__(self, parent, controller, user_info):
        super().__init__(parent)
        self.controller = controller
        self.user_info = user_info
        self.configure(padx=30, pady=30, bg="#f9f9f9")

        self.create_widgets()

    def create_widgets(self):
        role = self.user_info.get("Role", "")
        username = self.user_info.get("Username", "")

        # Tiêu đề chào mừng
        welcome_label = tk.Label(
            self,
            text=f"Chào mừng, {username} ({role})",
            font=("Segoe UI", 18, "bold"),
            bg="#f9f9f9",
            fg="#333"
        )
        welcome_label.pack(pady=(0, 25))

        # Frame chứa các nút chức năng
        button_frame = tk.Frame(self, bg="#f9f9f9")
        button_frame.pack(expand=True)

        functions = self.get_functions_by_role(role)

        # Hiển thị các nút theo lưới 2 cột
        for i, label in enumerate(functions):
            btn = tk.Button(
                button_frame,
                text=label,
                width=28,
                height=2,
                font=("Segoe UI", 11),
                relief="raised",
                bd=2,
                bg="#4caf50",
                fg="white",
                activebackground="#45a049",
                activeforeground="white",
                cursor="hand2",
                command=lambda l=label: self.controller.handle_function(l)
            )
            btn.grid(row=i // 2, column=i % 2, padx=15, pady=15, sticky="ew")

        # Nút Đăng xuất ở dưới cùng
        logout_btn = tk.Button(
            self,
            text="Đăng xuất",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg="#d32f2f",
            activebackground="#b71c1c",
            cursor="hand2",
            relief="raised",
            bd=2,
            command=self.controller.logout
        )
        logout_btn.pack(pady=(30, 0), ipadx=10, ipady=6)

    def get_functions_by_role(self, role):
        role = role.lower()
        if role == "admin":
            return [
                "Quản lý sinh viên",
                "Quản lý giảng viên",
                "Quản lý môn học",
                "Quản lý buổi học",
                "Thống kê",
                "Quản lý tài khoản",
                "Quản lý lớp học",
                "Đăng ký khuôn mặt",
                "Điểm danh",
            ]
        elif role == "giangvien":
            return [
                "Quản lý sinh viên",
                "Quản lý môn học",
                "Quản lý buổi học",
                "Thống kê",
                "Quản lý lớp học",
                "Quản lý buổi học",
            ]
        elif role == "sinhvien":
            return [
                "Điểm danh",
                "Xem lịch sử điểm danh",
                "Thông tin sinh viên",
            ]
        else:
            return []

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)
