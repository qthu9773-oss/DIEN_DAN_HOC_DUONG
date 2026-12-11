
import pytest
from unittest.mock import MagicMock, patch

from app.quan_ly_tai_khoan_db import QuanLyTaiKhoanDB


@pytest.fixture
def du_lieu_db():
    conn = MagicMock()
    cur = MagicMock()

    conn.cursor.return_value.__enter__.return_value = cur

    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=conn
    ):
        yield conn, cur


@pytest.fixture
def quan_ly():
    return QuanLyTaiKhoanDB()


# ==========================================
# 1. XEM DANH SÁCH TÀI KHOẢN
# ==========================================

def test_xem_danh_sach_thanh_cong(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    du_lieu = [
        (1, "HS001", "Nguyen Van A", "hoc_sinh",
         "a@gmail.com", "hoat_dong", None)
    ]

    cur.fetchall.return_value = du_lieu

    ket_qua = quan_ly.xem_danh_sach()

    assert ket_qua == du_lieu
    cur.execute.assert_called_once()
    conn.close.assert_called_once()


def test_xem_danh_sach_khong_ket_noi_duoc(quan_ly):
    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=None
    ):
        with pytest.raises(ConnectionError):
            quan_ly.xem_danh_sach()


# ==========================================
# 2. TÌM KIẾM TÀI KHOẢN
# ==========================================

def test_tim_kiem_tai_khoan_thanh_cong(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    du_lieu = [
        (1, "HS001", "Nguyen Van A", "hoc_sinh",
         "a@gmail.com", "hoat_dong", None)
    ]

    cur.fetchall.return_value = du_lieu

    ket_qua = quan_ly.tim_kiem_tai_khoan("Nguyen")

    assert ket_qua == du_lieu
    cur.execute.assert_called_once()
    conn.close.assert_called_once()


def test_tim_kiem_tu_khoa_co_khoang_trang(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    cur.fetchall.return_value = []

    quan_ly.tim_kiem_tai_khoan("  Nguyen  ")

    tham_so = cur.execute.call_args[0][1]

    assert tham_so == ("%Nguyen%", "%Nguyen%")
    conn.close.assert_called_once()


def test_tim_kiem_tai_khoan_tu_khoa_khong_phai_chuoi(quan_ly):
    with pytest.raises(TypeError):
        quan_ly.tim_kiem_tai_khoan(123)


def test_tim_kiem_tai_khoan_tu_khoa_rong(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.tim_kiem_tai_khoan("   ")


def test_tim_kiem_tai_khoan_khong_ket_noi_duoc(quan_ly):
    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=None
    ):
        with pytest.raises(ConnectionError):
            quan_ly.tim_kiem_tai_khoan("Nguyen")


# ==========================================
# 3. XEM CHI TIẾT TÀI KHOẢN
# ==========================================

def test_xem_chi_tiet_thanh_cong(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    du_lieu = (
        1, "HS001", "Nguyen Van A", "hoc_sinh",
        "a@gmail.com", "hoat_dong", None
    )

    cur.fetchone.return_value = du_lieu

    ket_qua = quan_ly.xem_chi_tiet(1)

    assert ket_qua == du_lieu
    cur.execute.assert_called_once()
    conn.close.assert_called_once()


@pytest.mark.parametrize(
    "tai_khoan_id",
    [0, -1, "1", None]
)
def test_xem_chi_tiet_id_khong_hop_le(quan_ly, tai_khoan_id):
    with pytest.raises(ValueError):
        quan_ly.xem_chi_tiet(tai_khoan_id)


def test_xem_chi_tiet_khong_ket_noi_duoc(quan_ly):
    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=None
    ):
        with pytest.raises(ConnectionError):
            quan_ly.xem_chi_tiet(1)


# ==========================================
# 4. THAY ĐỔI TRẠNG THÁI TÀI KHOẢN
# ==========================================

def test_doi_trang_thai_thanh_cong(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    cur.fetchone.return_value = (1,)

    ket_qua = quan_ly.doi_trang_thai(1, "khoa")

    assert ket_qua is True
    conn.commit.assert_called_once()
    conn.close.assert_called_once()


@pytest.mark.parametrize(
    "tai_khoan_id",
    [0, -1, "1", None]
)
def test_doi_trang_thai_id_khong_hop_le(quan_ly, tai_khoan_id):
    with pytest.raises(ValueError):
        quan_ly.doi_trang_thai(tai_khoan_id, "khoa")


def test_doi_trang_thai_khong_hop_le(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.doi_trang_thai(1, "khong_hop_le")


def test_doi_trang_thai_khong_tim_thay_tai_khoan(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    cur.fetchone.return_value = None

    with pytest.raises(ValueError):
        quan_ly.doi_trang_thai(999, "khoa")

    conn.rollback.assert_called_once()


def test_doi_trang_thai_khong_ket_noi_duoc(quan_ly):
    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=None
    ):
        with pytest.raises(ConnectionError):
            quan_ly.doi_trang_thai(1, "khoa")


# ==========================================
# 5. CẬP NHẬT MÃ ĐỊNH DANH
# ==========================================

def test_cap_nhat_ma_dinh_danh_thanh_cong(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db
    cur.fetchone.return_value = (1,)

    ket_qua = quan_ly.cap_nhat_ma_dinh_danh(1, "GV001")

    assert ket_qua is True
    conn.commit.assert_called_once()
    conn.close.assert_called_once()


@pytest.mark.parametrize(
    "tai_khoan_id",
    [0, -1, "1", None, True]
)
def test_cap_nhat_ma_dinh_danh_id_khong_hop_le(
    quan_ly, tai_khoan_id
):
    with pytest.raises(ValueError):
        quan_ly.cap_nhat_ma_dinh_danh(tai_khoan_id, "GV001")


def test_cap_nhat_ma_dinh_danh_ma_khong_phai_chuoi(quan_ly):
    with pytest.raises(TypeError):
        quan_ly.cap_nhat_ma_dinh_danh(1, 123)


def test_cap_nhat_ma_dinh_danh_ma_rong(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.cap_nhat_ma_dinh_danh(1, "   ")


def test_cap_nhat_ma_dinh_danh_ma_qua_dai(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.cap_nhat_ma_dinh_danh(1, "A" * 31)


def test_cap_nhat_ma_dinh_danh_khong_tim_thay(
    quan_ly, du_lieu_db
):
    conn, cur = du_lieu_db
    cur.fetchone.return_value = None

    with pytest.raises(ValueError):
        quan_ly.cap_nhat_ma_dinh_danh(999, "GV001")

    conn.rollback.assert_called_once()
    conn.close.assert_called_once()


def test_cap_nhat_ma_dinh_danh_trung_ma(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    loi = Exception("Duplicate key")
    loi.sqlstate = "23505"
    cur.execute.side_effect = loi

    with pytest.raises(ValueError, match="Mã định danh đã tồn tại"):
        quan_ly.cap_nhat_ma_dinh_danh(1, "GV001")

    conn.rollback.assert_called_once()
    conn.close.assert_called_once()


def test_cap_nhat_ma_dinh_danh_khong_ket_noi_duoc(quan_ly):
    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=None
    ):
        with pytest.raises(ConnectionError):
            quan_ly.cap_nhat_ma_dinh_danh(1, "GV001")


# ==========================================
# 6. THÊM TÀI KHOẢN ĐỊNH DANH MỚI
# ==========================================

def test_them_tai_khoan_dinh_danh_thanh_cong(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db
    cur.fetchone.return_value = (10,)

    ket_qua = quan_ly.them_tai_khoan_dinh_danh(
        "GV002", "Nguyen Van B", "giao_vien"
    )

    assert ket_qua == 10
    conn.commit.assert_called_once()
    conn.close.assert_called_once()


def test_them_tai_khoan_dinh_danh_chuan_hoa_du_lieu(
    quan_ly, du_lieu_db
):
    conn, cur = du_lieu_db
    cur.fetchone.return_value = (11,)

    quan_ly.them_tai_khoan_dinh_danh(
        " GV003 ", " Nguyen Van C ", "giao_vien"
    )

    tham_so = cur.execute.call_args[0][1]

    assert tham_so == ("GV003", "Nguyen Van C", "giao_vien")


def test_them_tai_khoan_dinh_danh_ma_khong_phai_chuoi(quan_ly):
    with pytest.raises(TypeError):
        quan_ly.them_tai_khoan_dinh_danh(
            123, "Nguyen Van A", "hoc_sinh"
        )


def test_them_tai_khoan_dinh_danh_ma_rong(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.them_tai_khoan_dinh_danh(
            "   ", "Nguyen Van A", "hoc_sinh"
        )


def test_them_tai_khoan_dinh_danh_ma_qua_dai(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.them_tai_khoan_dinh_danh(
            "A" * 31, "Nguyen Van A", "hoc_sinh"
        )


def test_them_tai_khoan_dinh_danh_ho_ten_khong_phai_chuoi(quan_ly):
    with pytest.raises(TypeError):
        quan_ly.them_tai_khoan_dinh_danh(
            "HS001", 123, "hoc_sinh"
        )


def test_them_tai_khoan_dinh_danh_ho_ten_rong(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.them_tai_khoan_dinh_danh(
            "HS001", "   ", "hoc_sinh"
        )


def test_them_tai_khoan_dinh_danh_ho_ten_qua_dai(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.them_tai_khoan_dinh_danh(
            "HS001", "A" * 151, "hoc_sinh"
        )


def test_them_tai_khoan_dinh_danh_vai_tro_khong_hop_le(quan_ly):
    with pytest.raises(ValueError):
        quan_ly.them_tai_khoan_dinh_danh(
            "HS001", "Nguyen Van A", "quan_tri"
        )


def test_them_tai_khoan_dinh_danh_trung_ma(quan_ly, du_lieu_db):
    conn, cur = du_lieu_db

    loi = Exception("Duplicate key")
    loi.sqlstate = "23505"
    cur.execute.side_effect = loi

    with pytest.raises(ValueError, match="Mã định danh đã tồn tại"):
        quan_ly.them_tai_khoan_dinh_danh(
            "GV001", "Nguyen Van A", "giao_vien"
        )

    conn.rollback.assert_called_once()
    conn.close.assert_called_once()


def test_them_tai_khoan_dinh_danh_khong_ket_noi_duoc(quan_ly):
    with patch(
        "app.quan_ly_tai_khoan_db.ket_noi",
        return_value=None
    ):
        with pytest.raises(ConnectionError):
            quan_ly.them_tai_khoan_dinh_danh(
                "GV001", "Nguyen Van A", "giao_vien"
            )
