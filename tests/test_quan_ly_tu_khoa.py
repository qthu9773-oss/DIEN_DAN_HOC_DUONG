
import pytest
from app.quan_ly_tu_khoa import QuanLyTuKhoa


def tao_quan_ly():
    ql = QuanLyTuKhoa()
    ql.them_tu_khoa("spam")
    ql.them_tu_khoa("quang cao")
    return ql


# TC01: Thêm từ khóa thành công
def test_them_tu_khoa():
    ql = QuanLyTuKhoa()
    assert ql.them_tu_khoa("spam") is True
    assert len(ql.xem_danh_sach()) == 1


# TC02: Không cho thêm từ khóa trùng
def test_them_tu_khoa_trung():
    ql = tao_quan_ly()
    with pytest.raises(ValueError):
        ql.them_tu_khoa("SPAM")


# TC03: Không cho thêm từ khóa rỗng
def test_them_tu_khoa_rong():
    ql = QuanLyTuKhoa()
    with pytest.raises(ValueError):
        ql.them_tu_khoa("   ")


# TC04: Xem danh sách từ khóa
def test_xem_danh_sach():
    ql = tao_quan_ly()
    assert len(ql.xem_danh_sach()) == 2


# TC05: Sửa từ khóa thành công
def test_sua_tu_khoa():
    ql = tao_quan_ly()
    assert ql.sua_tu_khoa("spam", "noi_dung_xau") is True
    assert ql.xem_danh_sach()[0]["ten"] == "noi_dung_xau"


# TC06: Xóa từ khóa thành công
def test_xoa_tu_khoa():
    ql = tao_quan_ly()
    assert ql.xoa_tu_khoa("spam") is True
    assert len(ql.xem_danh_sach()) == 1


# TC07: Bật/tắt trạng thái từ khóa
def test_doi_trang_thai():
    ql = tao_quan_ly()
    ket_qua = ql.doi_trang_thai("spam")
    assert ket_qua is False


# TC08: Không tìm thấy từ khóa cần sửa
def test_sua_tu_khoa_khong_ton_tai():
    ql = QuanLyTuKhoa()
    with pytest.raises(ValueError):
        ql.sua_tu_khoa("khong_co", "tu_moi")


# TC09: Không tìm thấy từ khóa cần xóa
def test_xoa_tu_khoa_khong_ton_tai():
    ql = QuanLyTuKhoa()
    with pytest.raises(ValueError):
        ql.xoa_tu_khoa("khong_co")


# TC10: Không cho thêm từ khóa không phải chuỗi
def test_them_tu_khoa_khong_phai_chuoi():
    ql = QuanLyTuKhoa()

    with pytest.raises(TypeError):
        ql.them_tu_khoa(123)


# TC11: Không cho sửa thành từ khóa đã tồn tại
def test_sua_tu_khoa_bi_trung():
    ql = tao_quan_ly()

    with pytest.raises(ValueError):
        ql.sua_tu_khoa("spam", "quang cao")


# TC12: Không cho sửa thành từ khóa rỗng
def test_sua_tu_khoa_rong():
    ql = tao_quan_ly()

    with pytest.raises(ValueError):
        ql.sua_tu_khoa("spam", "   ")


# TC13: Không tìm thấy từ khóa cần đổi trạng thái
def test_doi_trang_thai_khong_ton_tai():
    ql = QuanLyTuKhoa()

    with pytest.raises(ValueError):
        ql.doi_trang_thai("khong_co")
