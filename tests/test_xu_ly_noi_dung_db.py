from app.quan_ly_tu_khoa_db import QuanLyTuKhoaDB
import pytest

from app.ket_noi_db import ket_noi
from app.xu_ly_noi_dung_db import XuLyNoiDungDB


@pytest.fixture
def du_lieu():
    conn = ket_noi()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT chuyen_muc_id
                FROM chuyen_muc
                WHERE ten_chuyen_muc = 'Chuyen muc kiem thu'
                """
            )
            ket_qua = cur.fetchone()

            assert ket_qua is not None, "Chưa tạo chuyên mục kiểm thử"

            chuyen_muc_id = ket_qua[0]

        return {
            "tai_khoan_id": 1,
            "chuyen_muc_id": chuyen_muc_id
        }

    finally:
        conn.close()


def xoa_bai_viet(bai_viet_id):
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


def test_tao_bai_viet_hop_le(du_lieu):
    xl = XuLyNoiDungDB()

    hop_le, bai_viet_id, vi_pham = xl.tao_bai_viet(
        du_lieu["tai_khoan_id"],
        du_lieu["chuyen_muc_id"],
        "Bai viet kiem thu hop le",
        "Noi dung binh thuong, khong vi pham."
    )

    try:
        assert hop_le is True
        assert bai_viet_id is not None
        assert vi_pham == []

    finally:
        if bai_viet_id is not None:
            xoa_bai_viet(bai_viet_id)


def test_tu_choi_bai_viet_vi_pham(du_lieu):
    xl = XuLyNoiDungDB()

    hop_le, bai_viet_id, vi_pham = xl.tao_bai_viet(
        du_lieu["tai_khoan_id"],
        du_lieu["chuyen_muc_id"],
        "Bai viet vi pham",
        "Noi dung co kiem_thu_db_01"
    )

    assert hop_le is False
    assert bai_viet_id is None
    assert "kiem_thu_db_01" in vi_pham


def test_tao_binh_luan_hop_le(du_lieu):
    xl = XuLyNoiDungDB()

    hop_le, bai_viet_id, _ = xl.tao_bai_viet(
        du_lieu["tai_khoan_id"],
        du_lieu["chuyen_muc_id"],
        "Bai viet de thu binh luan",
        "Noi dung binh thuong."
    )

    assert hop_le is True

    try:
        hop_le, binh_luan_id, vi_pham = xl.tao_binh_luan(
            bai_viet_id,
            du_lieu["tai_khoan_id"],
            "Binh luan hop le."
        )

        assert hop_le is True
        assert binh_luan_id is not None
        assert vi_pham == []

    finally:
        xoa_bai_viet(bai_viet_id)


def test_tu_choi_binh_luan_vi_pham(du_lieu):
    xl = XuLyNoiDungDB()

    hop_le, bai_viet_id, _ = xl.tao_bai_viet(
        du_lieu["tai_khoan_id"],
        du_lieu["chuyen_muc_id"],
        "Bai viet de thu binh luan vi pham",
        "Noi dung binh thuong."
    )

    assert hop_le is True

    try:
        hop_le, binh_luan_id, vi_pham = xl.tao_binh_luan(
            bai_viet_id,
            du_lieu["tai_khoan_id"],
            "Binh luan co kiem_thu_db_01"
        )

        assert hop_le is False
        assert binh_luan_id is None
        assert "kiem_thu_db_01" in vi_pham

    finally:
        xoa_bai_viet(bai_viet_id)


def test_tu_choi_tieu_de_rong(du_lieu):
    xl = XuLyNoiDungDB()

    with pytest.raises(ValueError):
        xl.tao_bai_viet(
            du_lieu["tai_khoan_id"],
            du_lieu["chuyen_muc_id"],
            "   ",
            "Noi dung binh thuong."
        )


def test_tu_choi_bai_viet_co_tu_khoa_vi_pham_trong_tieu_de(du_lieu):
    xl = XuLyNoiDungDB()
    ql = QuanLyTuKhoaDB()

    ten = "kiem_thu_tieu_de_01"

    try:
        ql.them_tu_khoa(ten, 1)

        hop_le, bai_viet_id, vi_pham = xl.tao_bai_viet(
            du_lieu["tai_khoan_id"],
            du_lieu["chuyen_muc_id"],
            "Bai viet co kiem_thu_tieu_de_01",
            "Noi dung binh thuong."
        )

        assert hop_le is False
        assert bai_viet_id is None
        assert ten in vi_pham

    finally:
        try:
            ql.xoa_tu_khoa(ten)
        except ValueError:
            pass


def test_tu_khoa_vo_hieu_hoa_khong_chan_bai_viet(du_lieu):
    xl = XuLyNoiDungDB()
    ql = QuanLyTuKhoaDB()

    ten = "kiem_thu_vo_hieu_hoa_01"
    bai_viet_id = None

    try:
        ql.them_tu_khoa(ten, 1)

        # Vô hiệu hóa từ khóa
        trang_thai = ql.doi_trang_thai(ten)
        assert trang_thai is False

        hop_le, bai_viet_id, vi_pham = xl.tao_bai_viet(
            du_lieu["tai_khoan_id"],
            du_lieu["chuyen_muc_id"],
            "Bai viet kiem tra tu khoa vo hieu hoa",
            "Noi dung co kiem_thu_vo_hieu_hoa_01"
        )

        assert hop_le is True
        assert bai_viet_id is not None
        assert vi_pham == []

    finally:
        if bai_viet_id is not None:
            xoa_bai_viet(bai_viet_id)

        try:
            ql.xoa_tu_khoa(ten)
        except ValueError:
            pass
