class AttendanceReportModel:
    def __init__(self, db):
        self.db = db

    # === TÍNH NĂNG MỚI: LỌC THEO LỚP, MÔN HỌC, TRẠNG THÁI ===
    def get_filtered_attendance(self, id_lop=None, id_monhoc=None, trang_thai=None):
        """
        Lấy danh sách điểm danh được lọc theo lớp, môn học và trạng thái (nếu có).
        Trả về danh sách: (MSSV, TênSinhVien, TênGiảngViên, TênMônHoc, TrạngThái)
        """
        query = """
        SELECT sv.MSSV, sv.TenSinhVien, gv.TenGiangVien, mh.TenMonHoc,
               COALESCE(dd.TrangThai, 'A') AS TrangThai
        FROM SinhVien sv
        JOIN LopHoc lop ON sv.LopHoc = lop.TenLop
        JOIN DiemDanh dd ON sv.ID_SinhVien = dd.ID_SinhVien
        JOIN LichHoc lh ON dd.ID_BuoiHoc = lh.ID_BuoiHoc
        JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
        JOIN GiangVien gv ON lh.ID_GiangVien = gv.ID_GiangVien
        WHERE 1=1
        """
        params = []

        if id_lop:
            query += " AND lh.ID_Lop = ?"
            params.append(id_lop)

        if id_monhoc:
            query += " AND lh.ID_MonHoc = ?"
            params.append(id_monhoc)

        if trang_thai:
            query += " AND dd.TrangThai = ?"
            params.append(trang_thai)

        query += " ORDER BY sv.TenSinhVien"
        rows, _ = self.db.fetch_all(query, params)
        return rows

    def get_all_lops(self):
        """
        Trả về danh sách tất cả lớp học: (ID_Lop, TenLop)
        """
        rows, _ = self.db.fetch_all("SELECT ID_Lop, TenLop FROM LopHoc")
        return rows

    def get_all_monhocs(self):
        """
        Trả về danh sách tất cả môn học: (ID_MonHoc, TenMonHoc)
        """
        rows, _ = self.db.fetch_all("SELECT ID_MonHoc, TenMonHoc FROM MonHoc")
        return rows

    # === CÁC HÀM CŨ GIỮ NGUYÊN ===
    def get_attendance_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT sv.ID_SinhVien, sv.TenSinhVien, 
                COALESCE(dd.TrangThai, 'A') AS TrangThai
        FROM SinhVien sv
        LEFT JOIN DiemDanh dd ON sv.ID_SinhVien = dd.ID_SinhVien AND dd.ID_BuoiHoc = ?
        WHERE dd.ID_SinhVien IS NOT NULL
        ORDER BY sv.TenSinhVien
        """
        rows, _ = self.db.fetch_all(query, (id_buoihoc,))
        return rows

    def get_attendance_summary_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT dd.TrangThai, COUNT(*) as SoLuong
        FROM DiemDanh dd
        WHERE dd.ID_BuoiHoc = ?
        GROUP BY dd.TrangThai
        """
        rows, _ = self.db.fetch_all(query, (id_buoihoc,))
        summary = {row[0]: row[1] for row in rows}
        return summary

    def get_attendance_by_monhoc(self, id_monhoc):
        query = """
        SELECT sv.ID_SinhVien, sv.TenSinhVien, 
               COALESCE(dd.TrangThai, 'Vắng mặt') AS TrangThai, 
               lh.ID_BuoiHoc, lh.Ngay
        FROM SinhVien sv
        LEFT JOIN DiemDanh dd ON sv.ID_SinhVien = dd.ID_SinhVien
        LEFT JOIN LichHoc lh ON dd.ID_BuoiHoc = lh.ID_BuoiHoc
        WHERE lh.ID_MonHoc = ?
        ORDER BY lh.Ngay, sv.TenSinhVien
        """
        rows, _ = self.db.fetch_all(query, (id_monhoc,))
        return rows

    def get_attendance_summary_by_lophoc(self, id_lop):
        query = """
        SELECT dd.TrangThai, COUNT(*) as SoLuong
        FROM DiemDanh dd
        JOIN LichHoc lh ON dd.ID_BuoiHoc = lh.ID_BuoiHoc
        JOIN SinhVien sv ON dd.ID_SinhVien = sv.ID_SinhVien
        JOIN LopHoc lop ON sv.LopHoc = lop.TenLop
        WHERE lh.ID_Lop = ? AND lop.ID_Lop = ?
        GROUP BY dd.TrangThai
        """
        rows, _ = self.db.fetch_all(query, (id_lop, id_lop))
        summary = {row[0]: row[1] for row in rows}
        return summary

    def get_late_count_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT COUNT(*)
        FROM DiemDanh
        WHERE ID_BuoiHoc = ? AND TrangThai = 'muon'
        """
        row, _ = self.db.fetch_one(query, (id_buoihoc,))
        return row[0] if row else 0

    def get_absent_count_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT COUNT(*)
        FROM DiemDanh
        WHERE ID_BuoiHoc = ? AND TrangThai IN ('vang', 'vang mat')
        """
        row, _ = self.db.fetch_one(query, (id_buoihoc,))
        return row[0] if row else 0

    def get_present_count_by_buoihoc(self, id_buoihoc):
        query = """
        SELECT COUNT(*)
        FROM DiemDanh
        WHERE ID_BuoiHoc = ? AND TrangThai = 'co mat'
        """
        row, _ = self.db.fetch_one(query, (id_buoihoc,))
        return row[0] if row else 0

    def get_buoi_hoc_list(self):
        query = """
        SELECT ID_BuoiHoc, CONVERT(varchar, Ngay, 23) + ' ' + GioBatDau + '-' + GioKetThuc AS TenBuoiHoc
        FROM LichHoc
        ORDER BY Ngay DESC
        """
        rows, _ = self.db.fetch_all(query)
        return rows
