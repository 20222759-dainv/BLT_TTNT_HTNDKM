import tkinter as tk
from tkinter import messagebox

class LoginView(tk.Frame):
    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager
        self.configure(padx=40, pady=40, bg="#f0f0f5")

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(
            self,
            text="ĐĂNG NHẬP",
            font=("Segoe UI", 22, "bold"),
            fg="#333",
            bg="#f0f0f5"
        )
        title.pack(pady=(0, 30))

        form_frame = tk.Frame(self, bg="#f0f0f5")
        form_frame.pack(pady=10)

        # Username
        tk.Label(
            form_frame,
            text="Tên đăng nhập:",
            font=("Segoe UI", 12),
            bg="#f0f0f5"
        ).grid(row=0, column=0, sticky="w", pady=8, padx=5)

        username_entry = tk.Entry(
            form_frame,
            textvariable=self.username_var,
            font=("Segoe UI", 12),
            width=30,
            relief="solid",
            bd=1
        )
        username_entry.grid(row=0, column=1, pady=8, padx=5)
        username_entry.focus()

        # Password
        tk.Label(
            form_frame,
            text="Mật khẩu:",
            font=("Segoe UI", 12),
            bg="#f0f0f5"
        ).grid(row=1, column=0, sticky="w", pady=8, padx=5)

        password_entry = tk.Entry(
            form_frame,
            textvariable=self.password_var,
            font=("Segoe UI", 12),
            width=30,
            show="*",
            relief="solid",
            bd=1
        )
        password_entry.grid(row=1, column=1, pady=8, padx=5)

        # Login Button
        login_btn = tk.Button(
            self,
            text="Đăng nhập",
            font=("Segoe UI", 14, "bold"),
            width=22,
            bg="#1976d2",
            fg="white",
            activebackground="#1565c0",
            activeforeground="white",
            relief="raised",
            bd=2,
            cursor="hand2",
            command=self.controller.handle_login
        )
        login_btn.pack(pady=25)

        # Register link styled as a button
        register_btn = tk.Button(
            self,
            text="Chưa có tài khoản? Đăng ký",
            font=("Segoe UI", 11, "underline"),
            fg="#1976d2",
            bg="#f0f0f5",
            bd=0,
            cursor="hand2",
            command=self.view_manager.show_register_view
        )
        register_btn.pack()

    def get_login_data(self):
        return self.username_var.get().strip(), self.password_var.get()

    def show_message(self, message):
        messagebox.showinfo("Thông báo", message)
