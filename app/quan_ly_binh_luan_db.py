
from app.ket_noi_db import ket_noi


class QuanLyBinhLuanDB:

    def them_binh_luan(
        self,
        bai_viet_id,
        tai_khoan_id,
        noi_dung,
        binh_luan_cha_id=None
    ):
        """Thêm bình luận mới hoặc trả lời bất kỳ bình luận nào."""

        if not isinstance(bai_viet_id, int) or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(noi_dung, str) or not noi_dung.strip():
            raise ValueError("Nội dung bình luận không được để trống")

        noi_dung = noi_dung.strip()

        if len(noi_dung) > 5000:
            raise ValueError("Bình luận không được vượt quá 5000 ký tự")

        if binh_luan_cha_id is not None:
            if (
                not isinstance(binh_luan_cha_id, int)
                or binh_luan_cha_id <= 0
            ):
                raise ValueError("ID bình luận cha không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:

                # Kiểm tra bài viết còn hiển thị
                cur.execute(
                    """
                    SELECT 1
                    FROM bai_viet bv
                    JOIN chuyen_muc cm
                        ON bv.chuyen_muc_id = cm.chuyen_muc_id
                    WHERE bv.bai_viet_id = %s
                      AND cm.trang_thai = 'hoat_dong'
                    """,
                    (bai_viet_id,)
                )

                if cur.fetchone() is None:
                    raise ValueError(
                        "Bài viết không tồn tại hoặc không còn hiển thị"
                    )

                # Nếu là trả lời, kiểm tra bình luận cha.
                # Cho phép trả lời cả bình luận gốc lẫn câu trả lời.
                if binh_luan_cha_id is not None:
                    cur.execute(
                        """
                        SELECT binh_luan_id
                        FROM binh_luan
                        WHERE binh_luan_id = %s
                          AND bai_viet_id = %s
                        """,
                        (binh_luan_cha_id, bai_viet_id)
                    )

                    if cur.fetchone() is None:
                        raise ValueError(
                            "Bình luận cần trả lời không hợp lệ"
                        )

                cur.execute(
                    """
                    INSERT INTO binh_luan (
                        bai_viet_id,
                        tai_khoan_id,
                        binh_luan_cha_id,
                        noi_dung,
                        ngay_tao
                    )
                    VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
                    RETURNING binh_luan_id
                    """,
                    (
                        bai_viet_id,
                        tai_khoan_id,
                        binh_luan_cha_id,
                        noi_dung
                    )
                )

                binh_luan_id = cur.fetchone()[0]

                conn.commit()

                return binh_luan_id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def lay_danh_sach_binh_luan(self, bai_viet_id):
        """
        Lấy toàn bộ bình luận và câu trả lời.
        Giữ tai_khoan_id để giao diện xác định màu avatar cố định.
        """

        if not isinstance(bai_viet_id, int) or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        bl.binh_luan_id,
                        bl.bai_viet_id,
                        bl.tai_khoan_id,
                        tk.ho_ten,
                        bl.binh_luan_cha_id,
                        bl.noi_dung,
                        bl.ngay_tao
                    FROM binh_luan bl
                    JOIN tai_khoan tk
                        ON bl.tai_khoan_id = tk.tai_khoan_id
                    WHERE bl.bai_viet_id = %s
                    ORDER BY
                        bl.ngay_tao ASC,
                        bl.binh_luan_id ASC
                    """,
                    (bai_viet_id,)
                )

                return cur.fetchall()

        finally:
            conn.close()

    def xoa_binh_luan(self, binh_luan_id, tai_khoan_id):
        """
        Chỉ chủ sở hữu được xóa.
        Khi xóa một bình luận, xóa toàn bộ câu trả lời
        thuộc bình luận đó ở tất cả các cấp.
        """

        if not isinstance(binh_luan_id, int) or binh_luan_id <= 0:
            raise ValueError("ID bình luận không hợp lệ")

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:

                # Kiểm tra quyền sở hữu và khóa bình luận cần xóa
                cur.execute(
                    """
                    SELECT binh_luan_id
                    FROM binh_luan
                    WHERE binh_luan_id = %s
                      AND tai_khoan_id = %s
                    FOR UPDATE
                    """,
                    (binh_luan_id, tai_khoan_id)
                )

                if cur.fetchone() is None:
                    conn.rollback()
                    return False

                # Lấy toàn bộ hậu duệ của bình luận cần xóa.
                # Cấp càng sâu sẽ được xóa trước.
                cur.execute(
                    """
                    WITH RECURSIVE cay_binh_luan AS (
                        SELECT
                            binh_luan_id,
                            binh_luan_cha_id,
                            1 AS cap
                        FROM binh_luan
                        WHERE binh_luan_cha_id = %s

                        UNION ALL

                        SELECT
                            con.binh_luan_id,
                            con.binh_luan_cha_id,
                            cha.cap + 1
                        FROM binh_luan con
                        JOIN cay_binh_luan cha
                            ON con.binh_luan_cha_id =
                               cha.binh_luan_id
                    )
                    SELECT binh_luan_id
                    FROM cay_binh_luan
                    ORDER BY cap DESC
                    """,
                    (binh_luan_id,)
                )

                danh_sach_con = cur.fetchall()

                # Xóa từ cấp sâu nhất lên cấp gần bình luận gốc
                for dong in danh_sach_con:
                    cur.execute(
                        """
                        DELETE FROM binh_luan
                        WHERE binh_luan_id = %s
                        """,
                        (dong[0],)
                    )

                # Cuối cùng xóa bình luận được chọn
                cur.execute(
                    """
                    DELETE FROM binh_luan
                    WHERE binh_luan_id = %s
                      AND tai_khoan_id = %s
                    """,
                    (binh_luan_id, tai_khoan_id)
                )

                thanh_cong = cur.rowcount > 0

                conn.commit()

                return thanh_cong

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def cap_nhat_binh_luan(
        self,
        binh_luan_id,
        tai_khoan_id,
        noi_dung
    ):
        """Chỉ chủ sở hữu được chỉnh sửa bình luận."""

        if not isinstance(binh_luan_id, int) or binh_luan_id <= 0:
            raise ValueError("ID bình luận không hợp lệ")

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(noi_dung, str) or not noi_dung.strip():
            raise ValueError("Nội dung bình luận không được để trống")

        noi_dung = noi_dung.strip()

        if len(noi_dung) > 5000:
            raise ValueError("Bình luận không được vượt quá 5000 ký tự")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE binh_luan
                    SET noi_dung = %s
                    WHERE binh_luan_id = %s
                      AND tai_khoan_id = %s
                    """,
                    (
                        noi_dung,
                        binh_luan_id,
                        tai_khoan_id
                    )
                )

                thanh_cong = cur.rowcount > 0

                conn.commit()

                return thanh_cong

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
