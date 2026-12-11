
import uuid
import pytest

from app.de_xuat_chuyen_muc_db import DeXuatChuyenMucDB
from app.ket_noi_db import ket_noi


@pytest.fixture
def ql():
    return DeXuatChuyenMucDB()


def test_de_xuat_chuyen_muc_thanh_cong(ql):
    ten = "De xuat " + uuid.uuid4().hex[:10]

    chuyen_muc_id = ql.de_xuat(
        ten,
        "Chuyen muc do hoc sinh de xuat",
        2
    )

    assert isinstance(chuyen_muc_id, int)

    conn = ket_noi()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ten_chuyen_muc, trang_thai, nguoi_tao_id
                FROM chuyen_muc
                WHERE chuyen_muc_id = %s
                """,
                (chuyen_muc_id,)
            )

            ket_qua = cur.fetchone()

        assert ket_qua[0] == ten
        assert ket_qua[1] == "cho_duyet"
        assert ket_qua[2] == 2

    finally:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM chuyen_muc WHERE chuyen_muc_id = %s",
                    (chuyen_muc_id,)
                )
            conn.commit()
        finally:
            conn.close()


def test_khong_cho_phep_giao_vien_de_xuat(ql):
    with pytest.raises(PermissionError):
        ql.de_xuat(
            "Chuyen muc thu nghiem",
            "Mo ta",
            1
        )


def test_tai_khoan_khong_ton_tai(ql):
    with pytest.raises(ValueError):
        ql.de_xuat(
            "Chuyen muc thu nghiem",
            "Mo ta",
            999999
        )


def test_ten_chuyen_muc_rong(ql):
    with pytest.raises(ValueError):
        ql.de_xuat("   ", "Mo ta", 2)


def test_ten_chuyen_muc_khong_phai_chuoi(ql):
    with pytest.raises(TypeError):
        ql.de_xuat(123, "Mo ta", 2)


def test_mo_ta_khong_phai_chuoi(ql):
    with pytest.raises(TypeError):
        ql.de_xuat("Chuyen muc", 123, 2)


def test_id_nguoi_de_xuat_khong_hop_le(ql):
    with pytest.raises(ValueError):
        ql.de_xuat("Chuyen muc", "Mo ta", 0)


def test_hoc_sinh_de_xuat_ten_trung(ql):
    ten = "Trung lap " + uuid.uuid4().hex[:10]

    chuyen_muc_id = ql.de_xuat(
        ten,
        "Mo ta",
        2
    )

    try:
        with pytest.raises(Exception):
            ql.de_xuat(
                ten,
                "Mo ta khac",
                2
            )

    finally:
        conn = ket_noi()

        try:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM chuyen_muc WHERE chuyen_muc_id = %s",
                    (chuyen_muc_id,)
                )
            conn.commit()
        finally:
            conn.close()
