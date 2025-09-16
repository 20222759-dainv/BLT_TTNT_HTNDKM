class HomeController:
    def __init__(self, view_manager, user_info):
        self.view_manager = view_manager
        self.view = None
        self.user_info = user_info

    def set_view(self, view):
        self.view = view

    def handle_function(self, function_label):
        label = function_label.lower()
        if label == "quản lý sinh viên":
            self.view_manager.show_student_management()
        elif label == "quản lý môn học":
            self.view_manager.show_subject_management()
        elif label == "quản lý lớp học":
            self.view_manager.show_class_management()
        elif label == "quản lý giảng viên":
            self.view_manager.show_giangvien_management()
        elif label == "thông tin sinh viên":
            self.view_manager.show_student_management()
        elif label == "đăng ký khuôn mặt":
            self.view_manager.show_register_face()
        elif label == "điểm danh":
            self.view_manager.show_attendance_face()
        elif label == "thống kê":
            self.view_manager.show_attendance_report()
        else:
            self.view_manager.show_buoi_hoc_management()

    def logout(self):
        self.view_manager.show_login_view()
