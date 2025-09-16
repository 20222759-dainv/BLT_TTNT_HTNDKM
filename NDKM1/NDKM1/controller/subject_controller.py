from model.subject_model import SubjectModel

class SubjectController:
    def __init__(self, view):
        self.view = view
        self.model = SubjectModel()

        # Giả định id giảng viên và sinh viên để load dữ liệu ví dụ
        self.id_giangvien = 1
        self.id_sinhvien = 1

        # Load dữ liệu ban đầu
        self.load_all()

    def load_all(self):
        """Load tất cả dữ liệu ban đầu"""
        self.load_common_subjects()
        self.load_subjects_by_giangvien(self.id_giangvien)
        self.load_subjects_by_sinhvien(self.id_sinhvien)

    # --- Môn học chung ---
    def load_common_subjects(self):
        subjects = self.model.get_all_subjects()
        print("DEBUG: Dữ liệu môn học chung =>", subjects)  # Thêm dòng này
        print("DEBUG: Kiểu phần tử đầu:", type(subjects[0]) if subjects else None)

        if self.view and hasattr(self.view, "display_common_subjects"):
            self.view.display_common_subjects(subjects)

    def add_subject(self):
        if not self.view:
            return

        data = self.view.tab_common.get_form_data()
        if not data.get("TenMonHoc"):
            self.view.tab_common.show_message("Vui lòng nhập tên môn học.")
            return

        self.model.add_subject(data)
        self.view.tab_common.show_message("Thêm môn học thành công!")
        self.load_common_subjects()
        self.view.tab_common.clear_form()

    def update_subject(self):
        if not self.view:
            return

        subject_id = self.view.tab_common.get_selected_subject_id()
        if not subject_id:
            self.view.tab_common.show_message("Vui lòng chọn môn học để sửa.")
            return

        data = self.view.tab_common.get_form_data()
        self.model.update_subject(subject_id, data)
        self.view.tab_common.show_message("Cập nhật môn học thành công.")
        self.load_common_subjects()

    def delete_subject(self):
        if not self.view:
            return

        subject_id = self.view.tab_common.get_selected_subject_id()
        if not subject_id:
            self.view.tab_common.show_message("Vui lòng chọn môn học để xoá.")
            return

        self.model.delete_subject(subject_id)
        self.view.tab_common.show_message("Xoá môn học thành công.")
        self.load_common_subjects()
        self.view.tab_common.clear_form()

    # --- Môn học giảng viên ---
    def load_subjects_by_giangvien(self, id_gv):
        subjects = self.model.get_subjects_by_giangvien(id_gv)
        if self.view and hasattr(self.view, "display_gv_subjects"):
            self.view.display_gv_subjects(subjects)

    def assign_subject_to_giangvien(self, id_gv, id_monhoc):
        self.model.assign_subject_to_giangvien(id_gv, id_monhoc)
        if self.view and hasattr(self.view, 'tab_gv'):
            self.view.tab_gv.show_message("Gán môn học cho giảng viên thành công!")
        self.load_subjects_by_giangvien(id_gv)

    # --- Môn học sinh viên ---
    def load_subjects_by_sinhvien(self, id_sv):
        subjects = self.model.get_subjects_by_sinhvien(id_sv)
        if self.view and hasattr(self.view, "display_sv_subjects"):
            self.view.display_sv_subjects(subjects)

    def assign_subject_to_sinhvien(self, id_sv, id_monhoc):
        self.model.assign_subject_to_sinhvien(id_sv, id_monhoc)
        if self.view and hasattr(self.view, 'tab_sv'):
            self.view.tab_sv.show_message("Gán môn học cho sinh viên thành công!")
        self.load_subjects_by_sinhvien(id_sv)

    def load_subjects(self):
        """Gọi từ ViewManager để load tất cả dữ liệu"""
        self.load_all()
