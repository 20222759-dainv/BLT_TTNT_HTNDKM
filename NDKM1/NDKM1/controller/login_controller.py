# login_controller.py

from db import Database


class LoginController:
    def __init__(self, view_manager):
        self.view_manager = view_manager
        self.view = None
        self.db = Database()

    def set_view(self, view):
        self.view = view

    def handle_login(self):
        username, password = self.view.get_login_data()

        if not username or not password:
            self.view.show_message("Vui lòng nhập đầy đủ thông tin!")
            return

        try:
            query = """
                SELECT ID, Username, Password, Role, ID_SinhVien 
                FROM Users 
                WHERE Username=? AND Password=?
            """
            # Truy vấn cơ sở dữ liệu để lấy thông tin người dùng
            row, _ = self.db.fetch_one(query, (username, password))  # fetch_one trả về (row, description)

            if row:
                # Kiểm tra nếu row có đủ số lượng phần tử (5 phần tử: ID, Username, Password, Role, ID_SinhVien)
                if len(row) >= 5:
                    user_info = {
                        "ID": row[0],
                        "Username": row[1],
                        "Password": row[2],
                        "Role": row[3].lower(),  # Đảm bảo role luôn viết thường
                        "ID_SinhVien": row[4] if row[4] is not None else None
                    }
                    print(f"Đăng nhập thành công với role: {user_info['Role']}")  # In ra để debug
                    self.view.show_message(f"Đăng nhập thành công với vai trò: {user_info['Role']}")
                    self.view_manager.show_home_view(user_info)  # Chuyển đến màn hình chính với user_info
                else:
                    self.view.show_message("Dữ liệu không hợp lệ từ cơ sở dữ liệu.")
            else:
                self.view.show_message("Sai tên đăng nhập hoặc mật khẩu!")
        except Exception as e:
            self.view.show_message(f"Lỗi khi truy vấn: {e}")
