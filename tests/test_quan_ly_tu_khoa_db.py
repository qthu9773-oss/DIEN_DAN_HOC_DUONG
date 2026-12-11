
import pytest
from app.quan_ly_tu_khoa_db import QuanLyTuKhoaDB


@pytest.fixture
def ql():
    return QuanLyTuKhoaDB()


def tao_tu_khoa(ql, ten):
    return ql.them_tu_khoa(ten, 1)


def test_them_tu_khoa_db(ql):
    ten = "test_them_db"

    try:
        ma = tao_tu_khoa(ql, ten)

        assert isinstance(ma, int)
        assert any(item[1] == ten for item in ql.xem_danh_sach())

    finally:
        try:
            ql.xoa_tu_khoa(ten)
        except ValueError:
            pass


def test_them_tu_khoa_trung_db(ql):
    ten = "test_tu_khoa_trung_db"

    try:
        ql.them_tu_khoa(ten, 1)

        with pytest.raises(Exception):
            ql.them_tu_khoa(ten, 1)

    finally:
        try:
            ql.xoa_tu_khoa(ten)
        except ValueError:
            pass


def test_sua_tu_khoa_db(ql):
    ten_cu = "test_sua_cu_db"
    ten_moi = "test_sua_moi_db"

    try:
        ql.them_tu_khoa(ten_cu, 1)

        assert ql.sua_tu_khoa(ten_cu, ten_moi) is True

        danh_sach = ql.xem_danh_sach()
        assert any(item[1] == ten_moi for item in danh_sach)

    finally:
        for ten in [ten_cu, ten_moi]:
            try:
                ql.xoa_tu_khoa(ten)
            except ValueError:
                pass


def test_xoa_tu_khoa_db(ql):
    ten = "test_xoa_db"

    ql.them_tu_khoa(ten, 1)
    assert ql.xoa_tu_khoa(ten) is True

    with pytest.raises(ValueError):
        ql.xoa_tu_khoa(ten)


def test_doi_trang_thai_db(ql):
    ten = "test_trang_thai_db"

    try:
        ql.them_tu_khoa(ten, 1)

        trang_thai_dau = next(
            item[2] for item in ql.xem_danh_sach()
            if item[1] == ten
        )

        trang_thai_moi = ql.doi_trang_thai(ten)

        assert trang_thai_moi is not trang_thai_dau

    finally:
        try:
            ql.xoa_tu_khoa(ten)
        except ValueError:
            pass
