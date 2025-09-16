import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont


class SubjectCommonView(tk.Frame):
    """Quản lý môn học chung."""
    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager

        self.default_font = tkFont.Font(family="Arial", size=11)

        self.create_widgets()

    def create_widgets(self):
        # Form
        form_frame = tk.LabelFrame(self, text="Thông tin Môn Học", font=self.default_font, padx=10, pady=10)
        form_frame.pack(padx=10, pady=10, fill="x")

        form_frame.columnconfigure(1, weight=1)

        tk.Label(form_frame, text="Tên Môn Học:", font=self.default_font).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_name = tk.Entry(form_frame, font=self.default_font)
        self.entry_name.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Lớp Tín Chỉ:", font=self.default_font).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entry_credits = tk.Entry(form_frame, font=self.default_font)
        self.entry_credits.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(padx=10, pady=(0,10), fill="x")

        self.btn_add = tk.Button(btn_frame, text="Thêm", font=self.default_font, width=12, command=self.controller.add_subject)
        self.btn_add.pack(side="left", padx=5)

        self.btn_update = tk.Button(btn_frame, text="Sửa", font=self.default_font, width=12, command=self.controller.update_subject)
        self.btn_update.pack(side="left", padx=5)

        self.btn_delete = tk.Button(btn_frame, text="Xóa", font=self.default_font, width=12, command=self.confirm_delete)
        self.btn_delete.pack(side="left", padx=5)

        self.btn_clear = tk.Button(btn_frame, text="Làm mới form", font=self.default_font, width=15, command=self.clear_form)
        self.btn_clear.pack(side="left", padx=5)

        # Treeview + Scrollbar
        tree_frame = tk.Frame(self)
        tree_frame.pack(padx=10, pady=(0,10), fill="both", expand=True)

        columns = ("ID", "TenMonHoc", "LopTinChi")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        style = ttk.Style()
        style.configure("Treeview.Heading", font=self.default_font)
        style.configure("Treeview", font=self.default_font)

        self.tree.heading("ID", text="ID")
        self.tree.heading("TenMonHoc", text="Tên Môn Học")
        self.tree.heading("LopTinChi", text="Lớp Tín Chỉ")

        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("TenMonHoc", width=200)
        self.tree.column("LopTinChi", width=120, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def display_subjects(self, subjects):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for subject in subjects:
            self.tree.insert("", "end", values=(subject["ID_MonHoc"], subject["TenMonHoc"], subject["LopTinChi"]))

    def get_form_data(self):
        return {
            "TenMonHoc": self.entry_name.get().strip(),
            "LopTinChi": self.entry_credits.get().strip(),
        }

    def clear_form(self):
        self.entry_name.delete(0, tk.END)
        self.entry_credits.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def get_selected_subject_id(self):
        selected = self.tree.selection()
        if not selected:
            return None
        return self.tree.item(selected[0])["values"][0]

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)

    def confirm_delete(self):
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa môn học này?"):
            self.controller.delete_subject()

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item["values"]
            self.entry_name.delete(0, tk.END)
            self.entry_name.insert(0, values[1])
            self.entry_credits.delete(0, tk.END)
            self.entry_credits.insert(0, values[2])

class SubjectGVView(tk.Frame):
    """Môn học giảng viên."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Danh sách môn học của Giảng viên").pack(pady=5)

        # Form nhập ID GV và ID môn học
        form_frame = tk.Frame(self)
        form_frame.pack(pady=5)

        tk.Label(form_frame, text="ID Giảng viên:").grid(row=0, column=0)
        self.entry_gv_id = tk.Entry(form_frame, width=10)
        self.entry_gv_id.grid(row=0, column=1, padx=5)

        tk.Label(form_frame, text="ID Môn học:").grid(row=0, column=2)
        self.entry_subject_id = tk.Entry(form_frame, width=10)
        self.entry_subject_id.grid(row=0, column=3, padx=5)

        # Nút chức năng
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="Gán Môn Học", command=self.assign_subject).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Hiển Thị Môn Học", command=self.show_subjects_by_gv).pack(side="left", padx=5)

        # Bảng danh sách môn học
        # Bảng danh sách môn học
        self.tree = ttk.Treeview(self, columns=("ID", "TenMonHoc", "LopTinChi", "TenGiangVien"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("TenMonHoc", text="Tên Môn Học")
        self.tree.heading("LopTinChi", text="Lớp Tín Chỉ")
        self.tree.heading("TenGiangVien", text="Giảng Viên")
        self.tree.pack(fill="both", expand=True)

    def display_subjects(self, subjects):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for subject in subjects:
            self.tree.insert("", "end", values=(
                subject["ID_MonHoc"],
                subject["TenMonHoc"],
                subject["LopTinChi"],
                subject.get("TenGiangVien", "")  # tránh lỗi nếu không có
            ))

    def show_message(self, msg):
        messagebox.showinfo("Thông báo", msg)

    def assign_subject(self):
        try:
            id_gv = int(self.entry_gv_id.get())
            id_monhoc = int(self.entry_subject_id.get())
            self.controller.assign_subject_to_giangvien(id_gv, id_monhoc)
        except ValueError:
            self.show_message("Vui lòng nhập số hợp lệ cho ID.")

    def show_subjects_by_gv(self):
        try:
            id_gv = int(self.entry_gv_id.get())
            self.controller.load_subjects_by_giangvien(id_gv)
        except ValueError:
            self.show_message("Vui lòng nhập số hợp lệ cho ID.")



class SubjectSVView(tk.Frame):
    """Môn học sinh viên."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.create_widgets()

    def create_widgets(self):
        self.label = tk.Label(self, text="Danh sách môn học của Sinh viên")
        self.label.pack()

        self.tree = ttk.Treeview(self, columns=("ID", "TenMonHoc", "LopTinChi"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("TenMonHoc", text="Tên Môn Học")
        self.tree.heading("LopTinChi", text="Lớp Tín Chỉ")
        self.tree.pack(fill="both", expand=True)

    def display_subjects(self, subjects):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for subject in subjects:
            self.tree.insert("", "end", values=(subject["ID_MonHoc"], subject["TenMonHoc"], subject["LopTinChi"]))


class SubjectView(tk.Frame):
    """View chính tổng hợp cả 3 phần."""

    def __init__(self, parent, controller, view_manager):
        super().__init__(parent)
        self.controller = controller
        self.view_manager = view_manager

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        # Tạo 3 tab
        self.tab_common = SubjectCommonView(self.notebook, controller, view_manager)
        self.tab_gv = SubjectGVView(self.notebook, controller)
        self.tab_sv = SubjectSVView(self.notebook, controller)

        self.notebook.add(self.tab_common, text="Môn Học Chung")
        self.notebook.add(self.tab_gv, text="Môn Học Giảng Viên")
        self.notebook.add(self.tab_sv, text="Môn Học Sinh Viên")

    # Wrapper để gọi hàm hiển thị dữ liệu phù hợp
    def display_common_subjects(self, subjects):
        self.tab_common.display_subjects(subjects)

    def display_gv_subjects(self, subjects):
        self.tab_gv.display_subjects(subjects)

    def display_sv_subjects(self, subjects):
        self.tab_sv.display_subjects(subjects)
