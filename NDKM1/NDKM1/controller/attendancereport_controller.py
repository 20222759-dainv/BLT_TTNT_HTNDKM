import tkinter as tk
import openpyxl
from openpyxl.styles import Font
from tkinter import filedialog, messagebox

class AttendanceReportController:
    def __init__(self, db):
        self.db = db
        self.view = None

        self.buoi_list = []       # [(id, name), ...]
        self.lop_list = []        # [(id, name), ...]
        self.monhoc_list = []     # [(id, name), ...]
        self.detail_data = {}     # {buoi_id: [(mssv, ten_sv, gv, monhoc, lop_tinchi, trangthai, ten_lop), ...]}

        self.current_lop = None
        self.current_monhoc = None
        self.current_buoi_id = None
        self.current_status = None

    def set_view(self, view):
        self.view = view

    def load_data(self):
        if self.view:
            self.view.load_lop_options(self.lop_list)
            self.view.load_monhoc_options(self.monhoc_list)
            self.view.set_buoi_list(self.buoi_list)

    def load_data_from_db(self):
        cursor = self.db.conn.cursor()

        # Lớp
        cursor.execute("SELECT ID_Lop, TenLop FROM LopHoc")
        self.lop_list = cursor.fetchall()

        # Môn học
        cursor.execute("SELECT ID_MonHoc, TenMonHoc FROM MonHoc")
        self.monhoc_list = cursor.fetchall()

        # Buổi học
        cursor.execute("SELECT ID_BuoiHoc, Ngay FROM LichHoc")
        self.buoi_list = cursor.fetchall()

        # Chi tiết điểm danh - lấy tất cả SV trong lớp, kể cả chưa điểm danh
        cursor.execute("""
            SELECT 
                sv.MSSV, sv.TenSinhVien, gv.TenGiangVien,
                mh.TenMonHoc, mh.LopTinChi, 
                ISNULL(dd.TrangThai, 'A') AS TrangThai,
                lh.TenLop, bh.ID_BuoiHoc
            FROM LichHoc bh
            JOIN LopHoc lh ON bh.ID_Lop = lh.ID_Lop
            JOIN MonHoc mh ON bh.ID_MonHoc = mh.ID_MonHoc
            JOIN GiangVien gv ON bh.ID_GiangVien = gv.ID_GiangVien
            JOIN SinhVien sv ON sv.ID_Lop = lh.ID_Lop
            LEFT JOIN DiemDanh dd ON dd.MSSV = sv.MSSV AND dd.ID_BuoiHoc = bh.ID_BuoiHoc
        """)
        rows = cursor.fetchall()
        self.detail_data.clear()

        for row in rows:
            mssv = row[0]
            ten_sv = row[1]
            ten_gv = row[2]
            ten_monhoc = row[3]
            lop_tinchi = row[4]
            trang_thai = row[5] or 'A'
            ten_lop = row[6]
            buoi_id = row[7]

            detail_row = (mssv, ten_sv, ten_gv, ten_monhoc, lop_tinchi, trang_thai, ten_lop)
            self.detail_data.setdefault(buoi_id, []).append(detail_row)

    def apply_filters(self, lop_name=None, monhoc_name=None, buoi_id=None, status=None):
        if lop_name == "" or lop_name == "-- Tất cả --":
            lop_name = None
        if monhoc_name == "" or monhoc_name == "-- Tất cả --":
            monhoc_name = None

        self.current_lop = lop_name
        self.current_monhoc = monhoc_name
        self.current_buoi_id = buoi_id
        self.current_status = status

        filtered_buoi = self.buoi_list

        if buoi_id is not None:
            filtered_buoi = [b for b in filtered_buoi if b[0] == buoi_id]
        else:
            def buoi_thoa_man(buoi):
                buoi_id = buoi[0]
                ds_diemdanh = self.detail_data.get(buoi_id, [])
                for sv in ds_diemdanh:
                    lop_sv = sv[6]  # Tên lớp
                    monhoc_sv = sv[3]
                    trangthai_sv = sv[5].strip().upper()

                    if lop_name and lop_sv != lop_name:
                        continue
                    if monhoc_name and monhoc_sv != monhoc_name:
                        continue
                    if status and trangthai_sv != status:
                        continue
                    return True
                return False

            if lop_name or monhoc_name or status:
                filtered_buoi = [b for b in filtered_buoi if buoi_thoa_man(b)]

        if self.view:
            self.view.filtered_buoi = filtered_buoi
            self.view.update_listbox()
            if filtered_buoi:
                self.view.buoi_listbox.selection_clear(0, tk.END)
                self.view.buoi_listbox.selection_set(0)
                self.load_report(filtered_buoi[0][0])
            else:
                self.view.clear_report()

    def load_report(self, buoi_id=None):
        if buoi_id is None:
            if self.buoi_list:
                buoi_id = self.buoi_list[0][0]
            else:
                if self.view:
                    self.view.clear_report()
                return

        self.current_buoi_id = buoi_id
        cursor = self.db.conn.cursor()

        # Lấy thông tin lớp, môn học từ buổi học
        cursor.execute("""
            SELECT mh.TenMonHoc, mh.LopTinChi, lh.TenLop, lh.ID_Lop
            FROM LichHoc bh
            JOIN MonHoc mh ON bh.ID_MonHoc = mh.ID_MonHoc
            JOIN LopHoc lh ON bh.ID_Lop = lh.ID_Lop
            WHERE bh.ID_BuoiHoc = ?
        """, buoi_id)
        row = cursor.fetchone()
        if not row:
            if self.view:
                self.view.clear_report()
            return

        monhoc, lop_tinchi, ten_lop, id_lop = row

        # Lấy danh sách sinh viên trong lớp
        cursor.execute("SELECT MSSV, TenSinhVien FROM SinhVien WHERE ID_Lop = ?", id_lop)
        all_students = cursor.fetchall()
        student_map = {sv[0]: sv[1] for sv in all_students}

        # Lấy dữ liệu điểm danh
        cursor.execute("""
            SELECT MSSV, TrangThai FROM DiemDanh WHERE ID_BuoiHoc = ?
        """, buoi_id)
        diemdanh_map = dict(cursor.fetchall())

        # Lấy tên giảng viên
        cursor.execute("""
            SELECT gv.TenGiangVien
            FROM LichHoc bh
            JOIN GiangVien gv ON bh.ID_GiangVien = gv.ID_GiangVien
            WHERE bh.ID_BuoiHoc = ?
        """, buoi_id)
        gv_row = cursor.fetchone()
        ten_gv = gv_row[0] if gv_row else "?"

        filtered_data = []
        summary = {"P": 0, "L": 0, "A": 0}

        for mssv, ten_sv in student_map.items():
            status = diemdanh_map.get(mssv, "A").strip().upper()

            if self.current_lop and ten_lop != self.current_lop:
                continue
            if self.current_monhoc and monhoc != self.current_monhoc:
                continue
            if self.current_status and status != self.current_status:
                continue

            summary[status] = summary.get(status, 0) + 1
            filtered_data.append((mssv, ten_sv, ten_gv, monhoc, lop_tinchi, status, ten_lop))

        if self.view:
            self.view.show_report(filtered_data, summary)

    def load_initial_filters(self):
        if self.view:
            self.view.load_lop_options(self.lop_list)
            self.view.load_monhoc_options(self.monhoc_list)
            self.apply_filters()

    def export_report_to_excel(self):
        if self.current_buoi_id is None:
            messagebox.showwarning("Cảnh báo", "Chưa chọn buổi học để xuất báo cáo.")
            return

        data = self.detail_data.get(self.current_buoi_id, [])
        if not data:
            messagebox.showinfo("Thông báo", "Không có dữ liệu điểm danh để xuất.")
            return

        filtered_data = []
        for row in data:
            mssv, ten_sv, gv, monhoc, lop_tinchi, trangthai, lop = row

            if self.current_lop and lop != self.current_lop:
                continue
            if self.current_monhoc and monhoc != self.current_monhoc:
                continue
            if self.current_status and trangthai.strip().upper() != self.current_status:
                continue

            filtered_data.append((mssv, ten_sv, gv, monhoc, lop_tinchi, trangthai, lop))

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Lưu báo cáo thành..."
        )

        if not filepath:
            return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Báo cáo điểm danh"

            # Tiêu đề cột
            headers = ["MSSV", "Họ tên", "Giảng viên", "Môn học", "Lớp tín chỉ", "Trạng thái", "Lớp"]
            ws.append(headers)

            for col in range(1, len(headers) + 1):
                ws.cell(row=1, column=col).font = Font(bold=True)

            for row in filtered_data:
                ws.append(row)

            wb.save(filepath)
            messagebox.showinfo("Thành công", f"Xuất báo cáo thành công:\n{filepath}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Xuất báo cáo thất bại:\n{str(e)}")