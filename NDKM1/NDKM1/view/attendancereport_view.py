import tkinter as tk
from tkinter import ttk

class AttendanceReportView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.config(padx=20, pady=20)

        # === Tiêu đề ===
        title_label = tk.Label(self, text="BÁO CÁO ĐIỂM DANH", font=("Arial", 18, "bold"), fg="blue")
        title_label.grid(row=0, column=0, columnspan=2, pady=10)

        # === Khung lọc thông tin ===
        filter_frame = tk.LabelFrame(self, text="Lọc dữ liệu", padx=10, pady=10)
        filter_frame.grid(row=1, column=0, sticky="ew", pady=5, padx=(0, 10))
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(3, weight=1)

        # Lọc theo lớp
        tk.Label(filter_frame, text="Lớp:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.lop_var = tk.StringVar()
        self.lop_combobox = ttk.Combobox(filter_frame, textvariable=self.lop_var, state="readonly", width=30)
        self.lop_combobox.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.lop_combobox.bind("<<ComboboxSelected>>", self.on_lop_selected)

        # Lọc theo môn học
        tk.Label(filter_frame, text="Môn học:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.monhoc_var = tk.StringVar()
        self.monhoc_combobox = ttk.Combobox(filter_frame, textvariable=self.monhoc_var, state="readonly", width=30)
        self.monhoc_combobox.grid(row=0, column=3, sticky="ew", padx=5, pady=5)
        self.monhoc_combobox.bind("<<ComboboxSelected>>", self.on_monhoc_selected)

        # === Khung tìm kiếm ID buổi học ===
        search_frame = tk.LabelFrame(self, text="Tìm theo ID buổi học", padx=10, pady=10)
        search_frame.grid(row=2, column=0, sticky="ew", pady=5, padx=(0, 10))
        search_frame.columnconfigure(1, weight=1)

        tk.Label(search_frame, text="Nhập ID buổi học:").grid(row=0, column=0, sticky="w", padx=(0,5))
        self.id_search_var = tk.StringVar()
        self.id_search_entry = ttk.Entry(search_frame, textvariable=self.id_search_var, width=10)
        self.id_search_entry.grid(row=0, column=1, sticky="w", padx=5)

        search_btn = ttk.Button(search_frame, text="Tìm kiếm", command=self.search_by_id)
        search_btn.grid(row=0, column=2, sticky="w", padx=5)

        # === Danh sách buổi học ===
        buoi_frame = tk.LabelFrame(self, text="Danh sách buổi học", padx=10, pady=10)
        buoi_frame.grid(row=3, column=0, sticky="ew", pady=5, padx=(0, 10))

        self.buoi_listbox = tk.Listbox(buoi_frame, height=6)
        self.buoi_listbox.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        self.buoi_listbox.bind("<<ListboxSelect>>", self.on_buoi_selected)

        # === Treeview báo cáo ===
        tree_frame = tk.LabelFrame(self, text="Chi tiết điểm danh", padx=10, pady=10)
        tree_frame.grid(row=1, column=1, rowspan=3, sticky="nswe", pady=5)
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        columns = ("MSSV", "Tên Sinh Viên", "Giảng Viên", "Môn Học", "Lớp Tín Chỉ", "Trạng Thái", "Tên Lớp")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER, width=120)
        self.tree.grid(row=0, column=0, sticky="nswe")

        # Scrollbar Treeview
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        tree_scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=tree_scrollbar.set)

        # === Thống kê trạng thái ===
        self.status_frame = tk.LabelFrame(self, text="Thống kê", padx=10, pady=10)
        self.status_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)

        self.present_count = self.create_status_box(self.status_frame, "P (Có mặt)", "green")
        self.late_count = self.create_status_box(self.status_frame, "L (Muộn)", "orange")
        self.absent_count = self.create_status_box(self.status_frame, "A (Vắng)", "red")

        # Nút xuất báo cáo
        self.export_button = tk.Button(self, text="📤 Xuất báo cáo", command=self.controller.export_report_to_excel)
        self.export_button.grid(row=5, column=1, sticky="e", pady=5, padx=(0,10))

        # Cấu hình co giãn hàng cột cho frame chính
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=0)
        self.grid_rowconfigure(4, weight=0)
        self.grid_rowconfigure(5, weight=0)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        # Gán view cho controller
        self.controller.set_view(self)

    def create_status_box(self, parent, text, fg_color):
        frame = tk.Frame(parent, bd=1, relief=tk.SOLID, padx=10, pady=10)
        frame.pack(side=tk.LEFT, expand=True, fill="both", padx=5)
        label = tk.Label(frame, text=text, font=("Arial", 12, "bold"))
        label.pack()
        count_label = tk.Label(frame, text="0", font=("Arial", 16), fg=fg_color)
        count_label.pack()
        return count_label

    def set_buoi_list(self, buoi_list):
        self.all_buoi = buoi_list
        self.filtered_buoi = list(buoi_list)
        self.update_listbox()

        if self.filtered_buoi:
            self.buoi_listbox.selection_clear(0, tk.END)
            self.buoi_listbox.selection_set(0)
            self.load_selected_buoi()
        else:
            self.clear_report()

    def update_listbox(self):
        self.buoi_listbox.delete(0, tk.END)
        for b in self.filtered_buoi:
            self.buoi_listbox.insert(tk.END, f"{b[1]} (ID: {b[0]})")

    def apply_filters(self):
        lop = self.lop_var.get().strip()
        if lop == "-- Tất cả --":
            lop = None

        monhoc = self.monhoc_var.get().strip()
        if monhoc == "-- Tất cả --":
            monhoc = None

        id_text = self.id_search_var.get().strip()
        buoi_id = int(id_text) if id_text.isdigit() else None

        if self.controller:
            self.controller.apply_filters(lop_name=lop, monhoc_name=monhoc, buoi_id=buoi_id)

    def search_by_id(self):
        self.apply_filters()

    def on_lop_selected(self, event):
        self.apply_filters()

    def on_monhoc_selected(self, event):
        self.apply_filters()

    def on_buoi_selected(self, event):
        self.load_selected_buoi()

    def load_selected_buoi(self):
        selection = self.buoi_listbox.curselection()
        if not selection:
            self.clear_report()
            return
        index = selection[0]
        buoi_id = self.filtered_buoi[index][0]
        self.controller.load_report(buoi_id)

    def show_report(self, data, summary=None):
        self.tree.delete(*self.tree.get_children())
        for row in data:
            self.tree.insert("", "end", values=row)

        if summary is None:
            summary = {"P": 0, "L": 0, "A": 0}
            for row in data:
                status = row[4].strip().upper()
                if status in summary:
                    summary[status] += 1

        self.present_count.config(text=str(summary.get("P", 0)))
        self.late_count.config(text=str(summary.get("L", 0)))
        self.absent_count.config(text=str(summary.get("A", 0)))

    def load_lop_options(self, lop_list):
        class_names = ["-- Tất cả --"] + [lop[1] for lop in lop_list]
        self.lop_combobox["values"] = class_names
        self.lop_combobox.current(0)

    def load_monhoc_options(self, monhoc_list):
        monhoc_names = ["-- Tất cả --"] + [mh[1] for mh in monhoc_list]
        self.monhoc_combobox["values"] = monhoc_names
        self.monhoc_combobox.current(0)

    def clear_report(self):
        self.tree.delete(*self.tree.get_children())
        self.present_count.config(text="0")
        self.late_count.config(text="0")
        self.absent_count.config(text="0")
