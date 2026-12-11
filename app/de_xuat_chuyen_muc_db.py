
from app.ket_noi_db import ket_noi


class DeXuatChuyenMucDB:

    def de_xuat(self, ten_chuyen_muc, mo_ta, nguoi_de_xuat_id):

        # 1. Kiểm tra dữ liệu đầu vào
        if not isinstance(ten_chuyen_muc, str):
            raise TypeError("Tên chuyên mục phải là chuỗi")

        if not isinstance(mo_ta, str):
            raise TypeError("Mô tả phải là chuỗi")

        if (
            not isinstance(nguoi_de_xuat_id, int)
            or nguoi_de_xuat_id <= 0
        ):
            raise ValueError("ID người đề xuất không hợp lệ")

        ten_chuyen_muc = ten_chuyen_muc.strip()
        mo_ta = mo_ta.strip()

        if not ten_chuyen_muc:
            raise ValueError("Tên chuyên mục không được để trống")

        # 2. Kết nối cơ sở dữ liệu
        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không kết nối được cơ sở dữ liệu"
            )

        try:
            with conn.cursor() as cur:

                # 3. Kiểm tra người đề xuất có phải học sinh
                cur.execute(
                    """
                    SELECT vai_tro
                    FROM tai_khoan
                    WHERE tai_khoan_id = %s
                    """,
                    (nguoi_de_xuat_id,)
                )

                tai_khoan = cur.fetchone()

                if tai_khoan is None:
                    raise ValueError(
                        "Không tìm thấy tài khoản người đề xuất"
                    )

                if tai_khoan[0] != "hoc_sinh":
                    raise PermissionError(
                        "Chỉ học sinh mới được đề xuất chuyên mục"
                    )

                # 4. Lưu đề xuất vào bảng chuyen_muc
                cur.execute(
                    """
                    INSERT INTO chuyen_muc (
                        ten_chuyen_muc,
                        mo_ta,
                        nguoi_tao_id,
                        trang_thai
                    )
                    VALUES (%s, %s, %s, 'cho_duyet')
                    RETURNING chuyen_muc_id
                    """,
                    (
                        ten_chuyen_muc,
                        mo_ta,
                        nguoi_de_xuat_id
                    )
                )

                chuyen_muc_id = cur.fetchone()[0]

            conn.commit()

            return chuyen_muc_id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
