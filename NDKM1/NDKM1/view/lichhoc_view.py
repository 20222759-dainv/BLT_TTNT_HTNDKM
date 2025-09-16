import tkinter as tk
from tkinter import ttk, messagebox

class LichHocView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.controller = None  # Controller sẽ được gán sau

        # Form nhập liệu
        tk.Label(self, text="Ngày:").grid(row=0, column=0)
        self.entry_ngay = tk.Entry(self)
        self.entry_ngay.grid(row=0, column=1)

        tk.Label(self, text="Giờ Bắt Đầu:").grid(row=1, column=0)
        self.entry_gio_bd = tk.Entry(self)
        self.entry_gio_bd.grid(row=1, column=1)

        tk.Label(self, text="Giờ Kết Thúc:").grid(row=2, column=0)
        self.entry_gio_kt = tk.Entry(self)
        self.entry_gio_kt.grid(row=2, column=1)

        tk.Label(self, text="Lớp:").grid(row=3, column=0, sticky="w")
        self.lb_lop = tk.Listbox(self, height=5, exportselection=False)
        self.lb_lop.grid(row=3, column=1)

        tk.Label(self, text="Môn học:").grid(row=4, column=0, sticky="w")
        self.lb_mon = tk.Listbox(self, height=5, exportselection=False)
        self.lb_mon.grid(row=4, column=1)

        tk.Label(self, text="Giảng viên:").grid(row=5, column=0, sticky="w")
        self.lb_gv = tk.Listbox(self, height=5, exportselection=False)
        self.lb_gv.grid(row=5, column=1)

        # Bảng dữ liệu
        self.tree = ttk.Treeview(self, columns=("ID", "Ngày", "Bắt đầu", "Kết thúc", "Lớp", "Môn", "GV"), show="headings")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
        self.tree.grid(row=7, column=0, columnspan=4)

    def set_controller(self, controller):
        self.controller = controller
        # Nút thao tác
        tk.Button(self, text="Thêm", command=self.controller.add_buoi_hoc).grid(row=8, column=0)
        tk.Button(self, text="Sửa", command=self.controller.update_buoi_hoc).grid(row=8, column=1)
        tk.Button(self, text="Xóa", command=self.controller.delete_buoi_hoc).grid(row=8, column=2)

    def load_listbox_data(self, lops, monhoc, giangvien):
        self.lb_lop.delete(0, tk.END)
        self.lb_mon.delete(0, tk.END)
        self.lb_gv.delete(0, tk.END)

        self.lop_data = lops
        self.monhoc_data = monhoc
        self.gv_data = giangvien

        for row in lops:
            self.lb_lop.insert(tk.END, f"{row[0]} - {row[1]}")
        for row in monhoc:
            self.lb_mon.insert(tk.END, f"{row[0]} - {row[1]}")
        for row in giangvien:
            self.lb_gv.insert(tk.END, f"{row[0]} - {row[1]}")

    def display_buoi_hoc(self, data):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in data:
            # row: (ID_BuoiHoc, Ngay, GioBatDau, GioKetThuc, TenLop, TenMonHoc, TenGiangVien)
            # Chuyển đổi datetime thành chuỗi
            formatted_row = (
                row[0],  # ID
                row[1].strftime("%Y-%m-%d") if row[1] else "",  # Ngày
                row[2].strftime("%H:%M") if row[2] else "",  # Bắt đầu
                row[3].strftime("%H:%M") if row[3] else "",  # Kết thúc
                row[4],  # Lớp
                row[5],  # Môn
                row[6]  # GV
            )
            self.tree.insert("", "end", values=formatted_row)

    def get_form_data(self):
        try:
            idx_lop = self.lb_lop.curselection()
            idx_mon = self.lb_mon.curselection()
            idx_gv = self.lb_gv.curselection()

            if not (idx_lop and idx_mon and idx_gv):
                self.show_message("Vui lòng chọn đầy đủ Lớp, Môn học và Giảng viên!")
                return None

            id_lop = self.lop_data[idx_lop[0]][0]
            id_monhoc = self.monhoc_data[idx_mon[0]][0]
            id_gv = self.gv_data[idx_gv[0]][0]

        except Exception as e:
            self.show_message(f"Lỗi khi lấy dữ liệu form: {str(e)}")
            return None

        return {
            "Ngay": self.entry_ngay.get(),
            "GioBatDau": self.entry_gio_bd.get(),
            "GioKetThuc": self.entry_gio_kt.get(),
            "ID_Lop": id_lop,
            "ID_MonHoc": id_monhoc,
            "ID_GiangVien": id_gv
        }

    def get_selected_buoi_id(self):
        selected = self.tree.selection()
        if selected:
            return self.tree.item(selected[0])["values"][0]
        return None

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)
