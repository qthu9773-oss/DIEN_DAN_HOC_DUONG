
import pytest

from app.quan_ly_bai_viet_db import QuanLyBaiVietDB
from app.xu_ly_noi_dung_db import XuLyNoiDungDB


@pytest.fixture
def du_lieu():
    xl = XuLyNoiDungDB()

    hop_le, bai_viet_id, vi_pham = xl.tao_bai_viet(
        1,
        1,
        "Bai viet kiem thu tim kiem",
        "Noi dung dung de kiem tra chuc nang tim kiem bai viet."
    )

    assert hop_le is True, f"Không tạo được bài viết: {vi_pham}"

    yield bai_viet_id

    from app.ket_noi_db import ket_noi

    conn = ket_noi()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM binh_luan WHERE bai_viet_id = %s",
                (bai_viet_id,)
            )
            cur.execute(
                "DELETE FROM bai_viet WHERE bai_viet_id = %s",
                (bai_viet_id,)
            )
        conn.commit()
    finally:
        conn.close()


def test_lay_danh_sach_bai_viet():
    ql = QuanLyBaiVietDB()

    danh_sach = ql.lay_danh_sach_bai_viet()

    assert isinstance(danh_sach, list)


def test_tim_kiem_bai_viet(du_lieu):
    ql = QuanLyBaiVietDB()

    danh_sach = ql.lay_danh_sach_bai_viet(
        tu_khoa="kiem thu tim kiem"
    )

    ids = [bai[0] for bai in danh_sach]

    assert du_lieu in ids


def test_loc_bai_viet_theo_chuyen_muc(du_lieu):
    ql = QuanLyBaiVietDB()

    danh_sach = ql.lay_danh_sach_bai_viet(
        chuyen_muc_id=1
    )

    ids = [bai[0] for bai in danh_sach]

    assert du_lieu in ids


def test_xem_chi_tiet_bai_viet(du_lieu):
    ql = QuanLyBaiVietDB()

    bai_viet = ql.xem_chi_tiet_bai_viet(du_lieu)

    assert bai_viet is not None
    assert bai_viet[0] == du_lieu
    assert bai_viet[1] == "Bai viet kiem thu tim kiem"


def test_bai_viet_khong_ton_tai():
    ql = QuanLyBaiVietDB()

    bai_viet = ql.xem_chi_tiet_bai_viet(999999)

    assert bai_viet is None


def test_id_bai_viet_khong_hop_le():
    ql = QuanLyBaiVietDB()

    with pytest.raises(ValueError):
        ql.xem_chi_tiet_bai_viet(0)


def test_id_chuyen_muc_khong_hop_le():
    ql = QuanLyBaiVietDB()

    with pytest.raises(ValueError):
        ql.lay_danh_sach_bai_viet(chuyen_muc_id=-1)
