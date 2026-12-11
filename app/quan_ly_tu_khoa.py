
class QuanLyTuKhoa:
    def __init__(self):
        self.danh_sach = []

    # Thêm từ khóa
    def them_tu_khoa(self, tu_khoa):
        if not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa phải là chuỗi")

        tu_khoa = tu_khoa.strip()

        if not tu_khoa:
            raise ValueError("Từ khóa không được để trống")

        for tu in self.danh_sach:
            if tu["ten"].casefold() == tu_khoa.casefold():
                raise ValueError("Từ khóa đã tồn tại")

        self.danh_sach.append({
            "ten": tu_khoa,
            "trang_thai": True
        })

        return True

    # Xem danh sách từ khóa
    def xem_danh_sach(self):
        return self.danh_sach

    # Sửa từ khóa
    def sua_tu_khoa(self, tu_khoa_cu, tu_khoa_moi):
        if not tu_khoa_moi or not tu_khoa_moi.strip():
            raise ValueError("Từ khóa mới không được để trống")

        for tu in self.danh_sach:
            if tu["ten"].casefold() == tu_khoa_cu.casefold():
                tu_khoa_moi = tu_khoa_moi.strip()

                for item in self.danh_sach:
                    if (
                        item["ten"].casefold() == tu_khoa_moi.casefold()
                        and item is not tu
                    ):
                        raise ValueError("Từ khóa mới đã tồn tại")

                tu["ten"] = tu_khoa_moi
                return True

        raise ValueError("Không tìm thấy từ khóa")

    # Xóa từ khóa
    def xoa_tu_khoa(self, tu_khoa):
        for tu in self.danh_sach:
            if tu["ten"].casefold() == tu_khoa.casefold():
                self.danh_sach.remove(tu)
                return True

        raise ValueError("Không tìm thấy từ khóa")

    # Bật hoặc tắt trạng thái từ khóa
    def doi_trang_thai(self, tu_khoa):
        for tu in self.danh_sach:
            if tu["ten"].casefold() == tu_khoa.casefold():
                tu["trang_thai"] = not tu["trang_thai"]
                return tu["trang_thai"]

        raise ValueError("Không tìm thấy từ khóa")
