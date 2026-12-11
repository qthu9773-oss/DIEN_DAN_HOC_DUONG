
from app.kiem_tra_tu_khoa import kiem_tra_tu_khoa


# TC01: Nội dung hợp lệ
def test_noi_dung_hop_le():
    ket_qua = kiem_tra_tu_khoa(
        "Hom nay toi dang bai viet hoc tap",
        ["spam", "quang cao"]
    )
    print(ket_qua[0])
    assert ket_qua == (True, [])


# TC02: Có một từ khóa cấm
def test_co_mot_tu_khoa_cam():
    ket_qua = kiem_tra_tu_khoa(
        "Bai viet nay co spam",
        ["spam", "quang cao"]
    )
    print(ket_qua[0])
    assert ket_qua == (False, ["spam"])


# TC03: Có nhiều từ khóa cấm
def test_co_nhieu_tu_khoa_cam():
    ket_qua = kiem_tra_tu_khoa(
        "Spam va quang cao",
        ["spam", "quang cao"]
    )
    assert ket_qua == (False, ["spam", "quang cao"])


# TC04: Danh sách từ khóa rỗng
def test_danh_sach_tu_khoa_rong():
    ket_qua = kiem_tra_tu_khoa(
        "Noi dung binh thuong",
        []
    )
    assert ket_qua == (True, [])


# TC05: Không phân biệt chữ hoa và chữ thường
def test_khong_phan_biet_chu_hoa_chu_thuong():
    ket_qua = kiem_tra_tu_khoa(
        "Bai viet co SPAM",
        ["spam"]
    )
    print(ket_qua)
    assert ket_qua == (False, ["spam"])


# TC06: Nội dung không phải chuỗi
def test_noi_dung_khong_phai_chuoi():
    try:
        kiem_tra_tu_khoa(123, ["spam"])
        assert False
    except TypeError:
        assert True


# TC07: Từ khóa không phải chuỗi
def test_tu_khoa_khong_phai_chuoi():
    try:
        kiem_tra_tu_khoa("Bai viet binh thuong", [123])
        assert False
    except TypeError:
        assert True

# TC08: Danh sách từ khóa không phải kiểu list
def test_danh_sach_tu_khoa_khong_phai_list():
    import pytest

    with pytest.raises(TypeError):
        kiem_tra_tu_khoa(
            "Bai viet binh thuong",
            "spam"
        )
