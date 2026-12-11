
from app.kiem_tra_noi_dung_db import (
    kiem_tra_noi_dung_db,
    kiem_tra_bai_viet_db,
    kiem_tra_binh_luan_db
)


def test_bai_viet_co_tu_khoa_cam():
    ket_qua, vi_pham = kiem_tra_bai_viet_db(
        "Tiêu đề bình thường",
        "Nội dung có kiem_thu_db_01"
    )

    assert ket_qua is False
    assert "kiem_thu_db_01" in vi_pham


def test_tieu_de_co_tu_khoa_cam():
    ket_qua, vi_pham = kiem_tra_bai_viet_db(
        "kiem_thu_db_01",
        "Nội dung bình thường"
    )

    assert ket_qua is False
    assert "kiem_thu_db_01" in vi_pham


def test_binh_luan_hop_le():
    ket_qua, vi_pham = kiem_tra_binh_luan_db(
        "Bình luận hoàn toàn bình thường"
    )

    assert ket_qua is True
    assert vi_pham == []


def test_binh_luan_co_tu_khoa_cam():
    ket_qua, vi_pham = kiem_tra_binh_luan_db(
        "Bình luận có kiem_thu_db_01"
    )

    assert ket_qua is False
    assert "kiem_thu_db_01" in vi_pham


def test_noi_dung_khong_phai_chuoi():
    import pytest

    with pytest.raises(TypeError):
        kiem_tra_noi_dung_db(123)
