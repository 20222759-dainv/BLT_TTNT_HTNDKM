from model.lichhoc_model import LichHocModel

class LichHocController:
    def __init__(self, view, conn):
        self.view = view
        self.model = LichHocModel(conn)

    def load_buoi_hoc(self):
        data = self.model.get_all_buoi_hoc()
        print("[DEBUG] Dữ liệu buổi học:", data)  # Debug dữ liệu buổi học
        self.view.display_buoi_hoc(data)

    def load_combobox_data(self):  # đổi tên nếu muốn
        lops = self.model.get_all_lop()
        monhoc = self.model.get_all_monhoc()
        giangvien = self.model.get_all_giangvien()

        print("[DEBUG] Dữ liệu lớp:", lops)
        print("[DEBUG] Dữ liệu môn học:", monhoc)
        print("[DEBUG] Dữ liệu giảng viên:", giangvien)

        self.view.load_listbox_data(lops, monhoc, giangvien)  # gọi listbox

    def add_buoi_hoc(self):
        data = self.view.get_form_data()
        if data is None:
            return  # dừng, đã báo lỗi ở view
        if self.model.add_buoi_hoc(data):
            self.view.show_message("Thêm buổi học thành công!")
            self.load_buoi_hoc()

    def update_buoi_hoc(self):
        id_buoi = self.view.get_selected_buoi_id()
        if id_buoi:
            data = self.view.get_form_data()
            if data is None:
                return
            if self.model.update_buoi_hoc(id_buoi, data):
                self.view.show_message("Cập nhật buổi học thành công!")
                self.load_buoi_hoc()

    def delete_buoi_hoc(self):
        id_buoi = self.view.get_selected_buoi_id()
        if id_buoi:
            if self.model.delete_buoi_hoc(id_buoi):
                self.view.show_message("Xóa buổi học thành công!")
                self.load_buoi_hoc()
