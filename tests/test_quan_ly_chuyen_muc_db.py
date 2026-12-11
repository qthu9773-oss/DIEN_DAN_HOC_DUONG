
import pytest

from app.quan_ly_chuyen_muc_db import QuanLyChuyenMucDB
from app.ket_noi_db import ket_noi


@pytest.fixture
def du_lieu():
    ql = QuanLyChuyenMucDB()

    # Tạo chuyên mục kiểm thử
    chuyen_muc_id = ql.them_chuyen_muc(
        "Chuyen muc kiem thu tam thoi",
        "Chuyen muc dung de kiem thu",
        1
    )

    yield chuyen_muc_id

    # Xóa chuyên mục sau khi kiểm thử
    conn = ket_noi()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM chuyen_muc
                WHERE chuyen_muc_id = %s
                """,
                (chuyen_muc_id,)
            )

        conn.commit()

    finally:
        conn.close()


def test_them_chuyen_muc(du_lieu):
    ql = QuanLyChuyenMucDB()

    danh_sach = ql.xem_danh_sach()

    ids = [item[0] for item in danh_sach]

    assert du_lieu in ids


def test_xem_danh_sach_chuyen_muc():
    ql = QuanLyChuyenMucDB()

    danh_sach = ql.xem_danh_sach()

    assert isinstance(danh_sach, list)


def test_sua_chuyen_muc(du_lieu):
    ql = QuanLyChuyenMucDB()

    ket_qua = ql.sua_chuyen_muc(
        du_lieu,
        "Chuyen muc da cap nhat",
        "Mo ta da duoc cap nhat"
    )

    assert ket_qua is True

    danh_sach = ql.xem_danh_sach()

    chuyen_muc = [
        item for item in danh_sach
        if item[0] == du_lieu
    ]

    assert chuyen_muc[0][1] == "Chuyen muc da cap nhat"


def test_duyet_chuyen_muc(du_lieu):
    ql = QuanLyChuyenMucDB()

    ket_qua = ql.duyet_chuyen_muc(du_lieu)

    assert ket_qua is True

    conn = ket_noi()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT trang_thai
                FROM chuyen_muc
                WHERE chuyen_muc_id = %s
                """,
                (du_lieu,)
            )

            trang_thai = cur.fetchone()[0]

        assert trang_thai == "hoat_dong"

    finally:
        conn.close()


def test_tu_choi_chuyen_muc(du_lieu):
    ql = QuanLyChuyenMucDB()

    ket_qua = ql.tu_choi_chuyen_muc(du_lieu)

    assert ket_qua is True

    conn = ket_noi()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT trang_thai
                FROM chuyen_muc
                WHERE chuyen_muc_id = %s
                """,
                (du_lieu,)
            )

            trang_thai = cur.fetchone()[0]

        assert trang_thai == "tu_choi"

    finally:
        conn.close()


def test_ten_chuyen_muc_rong():
    ql = QuanLyChuyenMucDB()

    with pytest.raises(ValueError):
        ql.them_chuyen_muc("   ", "Mo ta", 1)


def test_id_chuyen_muc_khong_hop_le():
    ql = QuanLyChuyenMucDB()

    with pytest.raises(ValueError):
        ql.sua_chuyen_muc(0, "Ten moi", "Mo ta moi")


def test_sua_chuyen_muc_khong_ton_tai():
    ql = QuanLyChuyenMucDB()

    with pytest.raises(ValueError):
        ql.sua_chuyen_muc(
            999999,
            "Ten moi",
            "Mo ta moi"
        )
