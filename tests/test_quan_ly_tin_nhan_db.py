
import pytest

from app.quan_ly_tin_nhan_db import QuanLyTinNhanDB
from app.ket_noi_db import ket_noi


# Tài khoản kiểm thử đang hoạt động trong PostgreSQL
NGUOI_GUI_ID = 1
NGUOI_NHAN_ID = 13


@pytest.fixture
def ql():
    return QuanLyTinNhanDB()


@pytest.fixture
def du_lieu():
    ql = QuanLyTinNhanDB()

    # Tạo tin nhắn kiểm thử
    tin_nhan_id_1 = ql.gui_tin_nhan(
        NGUOI_GUI_ID,
        NGUOI_NHAN_ID,
        "Xin chao, day la tin nhan kiem thu"
    )

    tin_nhan_id_2 = ql.gui_tin_nhan(
        NGUOI_NHAN_ID,
        NGUOI_GUI_ID,
        "Toi da nhan duoc tin nhan"
    )

    yield tin_nhan_id_1, tin_nhan_id_2

    # Xóa dữ liệu kiểm thử
    conn = ket_noi()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM tin_nhan
                WHERE tin_nhan_id IN (%s, %s)
                """,
                (tin_nhan_id_1, tin_nhan_id_2)
            )

        conn.commit()

    finally:
        conn.close()


# ==========================================
# 1. KIỂM THỬ GỬI TIN NHẮN
# ==========================================

def test_gui_tin_nhan_thanh_cong(ql, du_lieu):
    assert isinstance(du_lieu[0], int)


def test_khong_gui_tin_nhan_cho_chinh_minh(ql):
    with pytest.raises(ValueError):
        ql.gui_tin_nhan(
            NGUOI_GUI_ID,
            NGUOI_GUI_ID,
            "Tin nhan thu"
        )


def test_tin_nhan_rong(ql):
    with pytest.raises(ValueError):
        ql.gui_tin_nhan(
            NGUOI_GUI_ID,
            NGUOI_NHAN_ID,
            "   "
        )


def test_noi_dung_tin_nhan_khong_phai_chuoi(ql):
    with pytest.raises(TypeError):
        ql.gui_tin_nhan(
            NGUOI_GUI_ID,
            NGUOI_NHAN_ID,
            123
        )


def test_nguoi_nhan_khong_ton_tai(ql):
    with pytest.raises(ValueError):
        ql.gui_tin_nhan(
            NGUOI_GUI_ID,
            999999,
            "Tin nhan thu"
        )


# ==========================================
# 2. KIỂM THỬ XEM LỊCH SỬ TIN NHẮN
# ==========================================

def test_xem_lich_su_tin_nhan(ql, du_lieu):
    lich_su = ql.xem_lich_su_tin_nhan(
        NGUOI_GUI_ID,
        NGUOI_NHAN_ID
    )

    assert len(lich_su) >= 2

    noi_dung = [tin[3] for tin in lich_su]

    assert "Xin chao, day la tin nhan kiem thu" in noi_dung
    assert "Toi da nhan duoc tin nhan" in noi_dung


def test_xem_lich_su_khong_co_tin_nhan(ql):
    lich_su = ql.xem_lich_su_tin_nhan(
        NGUOI_GUI_ID,
        999999
    )

    assert lich_su == []


def test_khong_xem_cuoc_tro_chuyen_voi_chinh_minh(ql):
    with pytest.raises(ValueError):
        ql.xem_lich_su_tin_nhan(
            NGUOI_GUI_ID,
            NGUOI_GUI_ID
        )


# ==========================================
# 3. KIỂM THỬ DANH SÁCH NGƯỜI TRÒ CHUYỆN
# ==========================================

def test_xem_danh_sach_nguoi_tro_chuyen(ql, du_lieu):
    danh_sach = ql.xem_danh_sach_nguoi_tro_chuyen(
        NGUOI_GUI_ID
    )

    ids = [nguoi[0] for nguoi in danh_sach]

    assert NGUOI_NHAN_ID in ids


def test_tai_khoan_chua_tro_chuyen(ql):
    danh_sach = ql.xem_danh_sach_nguoi_tro_chuyen(999999)

    assert danh_sach == []


def test_id_tai_khoan_khong_hop_le(ql):
    with pytest.raises(ValueError):
        ql.xem_danh_sach_nguoi_tro_chuyen(0)
