
def kiem_tra_tu_khoa(noi_dung, danh_sach_tu_khoa):
    """
    Kiểm tra nội dung có chứa từ khóa cấm hay không.
    """

    if not isinstance(noi_dung, str):
        raise TypeError("Nội dung phải là chuỗi")

    if not isinstance(danh_sach_tu_khoa, list):
        raise TypeError("Danh sách từ khóa phải là list")

    tu_khoa_vi_pham = []

    noi_dung = noi_dung.casefold()

    for tu_khoa in danh_sach_tu_khoa:
        if not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa phải là chuỗi")

        if tu_khoa.casefold() in noi_dung:
            tu_khoa_vi_pham.append(tu_khoa)

    if tu_khoa_vi_pham:
        return False, tu_khoa_vi_pham

    return True, []
