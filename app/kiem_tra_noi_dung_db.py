
from app.quan_ly_tu_khoa_db import QuanLyTuKhoaDB
from app.kiem_tra_tu_khoa import kiem_tra_tu_khoa


def kiem_tra_noi_dung_db(noi_dung):
    """
    Kiểm tra nội dung bằng danh sách từ khóa
    đang được kích hoạt trong PostgreSQL.
    """

    if not isinstance(noi_dung, str):
        raise TypeError("Nội dung phải là chuỗi")

    quan_ly = QuanLyTuKhoaDB()

    danh_sach_tu_khoa = quan_ly.lay_tu_khoa_dang_hoat_dong()

    return kiem_tra_tu_khoa(noi_dung, danh_sach_tu_khoa)


def kiem_tra_bai_viet_db(tieu_de, noi_dung):
    """
    Kiểm tra cả tiêu đề và nội dung bài viết.
    """

    if not isinstance(tieu_de, str):
        raise TypeError("Tiêu đề phải là chuỗi")

    if not isinstance(noi_dung, str):
        raise TypeError("Nội dung bài viết phải là chuỗi")

    noi_dung_day_du = tieu_de + " " + noi_dung

    return kiem_tra_noi_dung_db(noi_dung_day_du)


def kiem_tra_binh_luan_db(noi_dung):
    """
    Kiểm tra nội dung bình luận.
    """

    return kiem_tra_noi_dung_db(noi_dung)
