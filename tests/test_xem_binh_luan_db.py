
import pytest

from app.ket_noi_db import ket_noi
from app.xu_ly_noi_dung_db import XuLyNoiDungDB


@pytest.fixture
def du_lieu_binh_luan():
    xl = XuLyNoiDungDB()

    # Tạo bài viết thử nghiệm
    hop_le, bai_viet_id, _ = xl.tao_bai_viet(
        1, 1,
        "Bai viet kiem thu binh luan",
        "Noi dung dung de kiem thu."
    )

    assert hop_le is True

    # Tạo bình luận gốc
    hop_le, binh_luan_id, _ = xl.tao_binh_luan(
        bai_viet_id, 1, "Binh luan goc."
    )

    assert hop_le is True

    # Tạo câu trả lời
    hop_le, tra_loi_id, _ = xl.tao_binh_luan(
        bai_viet_id, 1, "Cau tra loi.",
        binh_luan_cha_id=binh_luan_id
    )

    assert hop_le is True

    yield bai_viet_id, binh_luan_id, tra_loi_id

    # Xóa dữ liệu thử nghiệm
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


def test_lay_danh_sach_binh_luan(du_lieu_binh_luan):
    bai_viet_id, binh_luan_id, _ = du_lieu_binh_luan

    xl = XuLyNoiDungDB()
    danh_sach = xl.lay_danh_sach_binh_luan(bai_viet_id)

    ids = [item[0] for item in danh_sach]

    assert binh_luan_id in ids


def test_lay_cau_tra_loi(du_lieu_binh_luan):
    _, binh_luan_id, tra_loi_id = du_lieu_binh_luan

    xl = XuLyNoiDungDB()
    danh_sach = xl.lay_cau_tra_loi(binh_luan_id)

    ids = [item[0] for item in danh_sach]

    assert tra_loi_id in ids




def test_bai_viet_chua_co_binh_luan():
    xl = XuLyNoiDungDB()

    # Tạo bài viết mới để kiểm thử
    hop_le, bai_viet_id, vi_pham = xl.tao_bai_viet(
        1,
        1,
        "Bai viet chua co binh luan kiem thu",
        "Noi dung bai viet dung de kiem tra."
    )

    assert hop_le is True, f"Không tạo được bài viết: {vi_pham}"

    try:
        danh_sach = xl.lay_danh_sach_binh_luan(bai_viet_id)

        assert isinstance(danh_sach, list)
        assert danh_sach == []

    finally:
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



def test_id_binh_luan_khong_hop_le():
    xl = XuLyNoiDungDB()

    with pytest.raises(ValueError):
        xl.lay_cau_tra_loi(0)


def test_id_bai_viet_khong_hop_le():
    xl = XuLyNoiDungDB()

    with pytest.raises(ValueError):
        xl.lay_danh_sach_binh_luan(-1)
