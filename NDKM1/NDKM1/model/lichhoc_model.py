from db import Database

class LichHocModel:
    def __init__(self, conn):
        self.db = Database()
        self.conn = conn

    def get_all_buoi_hoc(self):
        query = """
        SELECT lh.ID_BuoiHoc, lh.Ngay, lh.GioBatDau, lh.GioKetThuc,
               lop.TenLop, mh.TenMonHoc, gv.TenGiangVien
        FROM LichHoc lh
        JOIN LopHoc lop ON lh.ID_Lop = lop.ID_Lop
        JOIN MonHoc mh ON lh.ID_MonHoc = mh.ID_MonHoc
        JOIN GiangVien gv ON lh.ID_GiangVien = gv.ID_GiangVien
        ORDER BY lh.Ngay, lh.GioBatDau
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            print(f"[DEBUG] get_all_buoi_hoc: fetched {len(rows)} rows")
            return rows
        except Exception as e:
            print("[DB ERROR] get_all_buoi_hoc:", e)
            return []

    def get_all_lop(self):
        rows, _ = self.db.fetch_all("SELECT ID_Lop, TenLop FROM LopHoc")
        return rows

    def get_all_monhoc(self):
        rows, _ = self.db.fetch_all("SELECT ID_MonHoc, TenMonHoc FROM MonHoc")
        return rows

    def get_all_giangvien(self):
        rows, _ = self.db.fetch_all("SELECT ID_GiangVien, TenGiangVien, Email, SDT FROM GiangVien")
        return rows

    def add_buoi_hoc(self, data):
        query = """
            INSERT INTO LichHoc (Ngay, GioBatDau, GioKetThuc, ID_Lop, ID_MonHoc, ID_GiangVien)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        return self.db.execute(query, (
            data["Ngay"], data["GioBatDau"], data["GioKetThuc"],
            data["ID_Lop"], data["ID_MonHoc"], data["ID_GiangVien"]
        ))

    def update_buoi_hoc(self, id_buoi, data):
        query = """
            UPDATE LichHoc SET Ngay=?, GioBatDau=?, GioKetThuc=?, 
            ID_Lop=?, ID_MonHoc=?, ID_GiangVien=? WHERE ID_BuoiHoc=?
        """
        return self.db.execute(query, (
            data["Ngay"], data["GioBatDau"], data["GioKetThuc"],
            data["ID_Lop"], data["ID_MonHoc"], data["ID_GiangVien"], id_buoi
        ))

    def delete_buoi_hoc(self, id_buoi):
        return self.db.execute("DELETE FROM LichHoc WHERE ID_BuoiHoc=?", (id_buoi,))
