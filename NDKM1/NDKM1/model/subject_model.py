from db import Database

class SubjectModel:
    def __init__(self):
        self.db = Database()

    def get_all_subjects(self):
        query = "SELECT ID_MonHoc, TenMonHoc, LopTinChi FROM MonHoc"
        rows, columns = self.db.fetch_all(query)

        if not rows or not columns:
            return []

        subjects = [dict(zip(columns, tuple(row))) for row in rows]

        print("DEBUG - Dữ liệu MonHoc:", subjects)
        return subjects

    def add_subject(self, data):
        query = "INSERT INTO MonHoc (TenMonHoc, LopTinChi) VALUES (?, ?)"
        self.db.execute(query, (data["TenMonHoc"], data["LopTinChi"]))

    def update_subject(self, subject_id, data):
        query = "UPDATE MonHoc SET TenMonHoc = ?, LopTinChi = ? WHERE ID_MonHoc = ?"
        self.db.execute(query, (data["TenMonHoc"], data["LopTinChi"], subject_id))

    def delete_subject(self, subject_id):
        query = "DELETE FROM MonHoc WHERE ID_MonHoc = ?"
        self.db.execute(query, (subject_id,))

    def get_subjects_by_giangvien(self, id_gv):
        query = """
        SELECT mh.ID_MonHoc, mh.TenMonHoc, mh.LopTinChi, gv.TenGiangVien
        FROM MonHoc mh
        JOIN MonHoc_GiangVien mhgv ON mh.ID_MonHoc = mhgv.ID_MonHoc
        JOIN GiangVien gv ON gv.ID_GiangVien = mhgv.ID_GiangVien
        WHERE mhgv.ID_GiangVien = ?
        """
        rows, columns = self.db.fetch_all(query, (id_gv,))
        if not rows or not columns:
            return []

        return [dict(zip(columns, row)) for row in rows]

    def assign_subject_to_giangvien(self, id_gv, id_monhoc):
        query = "INSERT INTO MonHoc_GiangVien (ID_GiangVien, ID_MonHoc) VALUES (?, ?)"
        self.db.execute(query, (id_gv, id_monhoc))

    def get_subjects_by_sinhvien(self, id_sv):
        query = """
        SELECT mh.ID_MonHoc, mh.TenMonHoc, mh.LopTinChi
        FROM MonHoc mh
        JOIN MonHoc_SinhVien mhsv ON mh.ID_MonHoc = mhsv.ID_MonHoc
        WHERE mhsv.ID_SinhVien = ?
        """
        rows, description = self.db.fetch_all(query, (id_sv,))
        if not rows or not description:
            return []

        columns = [col[0] for col in description]
        return [dict(zip(columns, row)) for row in rows]

    def assign_subject_to_sinhvien(self, id_sv, id_monhoc):
        query = "INSERT INTO MonHoc_SinhVien (ID_SinhVien, ID_MonHoc) VALUES (?, ?)"
        self.db.execute(query, (id_sv, id_monhoc))
