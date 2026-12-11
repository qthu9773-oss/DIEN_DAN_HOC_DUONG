
from app.ket_noi_db import ket_noi


class QuanLyChuyenMucDB:

    # ==========================================
    # 1. THÊM CHUYÊN MỤC
    # ==========================================

    def them_chuyen_muc(
        self,
        ten_chuyen_muc,
        mo_ta,
        nguoi_tao_id,
        trang_thai="cho_duyet"
    ):

        if not isinstance(ten_chuyen_muc, str):
            raise TypeError("Tên chuyên mục phải là chuỗi")

        if not isinstance(mo_ta, str):
            raise TypeError("Mô tả phải là chuỗi")

        ten_chuyen_muc = ten_chuyen_muc.strip()
        mo_ta = mo_ta.strip()

        if not ten_chuyen_muc:
            raise ValueError("Tên chuyên mục không được để trống")

        if trang_thai not in ("cho_duyet", "hoat_dong"):
            raise ValueError("Trạng thái chuyên mục không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO chuyen_muc (
                        ten_chuyen_muc,
                        mo_ta,
                        nguoi_tao_id,
                        trang_thai
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING chuyen_muc_id
                    """,
                    (
                        ten_chuyen_muc,
                        mo_ta,
                        nguoi_tao_id,
                        trang_thai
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

    # ==========================================
    # 2. XEM DANH SÁCH CHUYÊN MỤC
    # ==========================================

    def xem_danh_sach(self):

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        cm.chuyen_muc_id,
                        cm.ten_chuyen_muc,
                        cm.mo_ta,
                        tk.ho_ten,
                        cm.trang_thai,
                        cm.ngay_tao
                    FROM chuyen_muc cm
                    JOIN tai_khoan tk
                        ON cm.nguoi_tao_id = tk.tai_khoan_id
                    ORDER BY cm.chuyen_muc_id
                    """
                )

                return cur.fetchall()

        finally:
            conn.close()

    # ==========================================
    # 3. SỬA CHUYÊN MỤC
    # ==========================================

    def sua_chuyen_muc(self, chuyen_muc_id, ten_moi, mo_ta_moi):

        if not isinstance(chuyen_muc_id, int) or chuyen_muc_id <= 0:
            raise ValueError("ID chuyên mục không hợp lệ")

        if not isinstance(ten_moi, str):
            raise TypeError("Tên chuyên mục phải là chuỗi")

        if not isinstance(mo_ta_moi, str):
            raise TypeError("Mô tả phải là chuỗi")

        ten_moi = ten_moi.strip()
        mo_ta_moi = mo_ta_moi.strip()

        if not ten_moi:
            raise ValueError("Tên chuyên mục không được để trống")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE chuyen_muc
                    SET ten_chuyen_muc = %s,
                        mo_ta = %s
                    WHERE chuyen_muc_id = %s
                    RETURNING chuyen_muc_id
                    """,
                    (ten_moi, mo_ta_moi, chuyen_muc_id)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError("Không tìm thấy chuyên mục")

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # ==========================================
    # 4. DUYỆT CHUYÊN MỤC
    # ==========================================

    def duyet_chuyen_muc(self, chuyen_muc_id):

        if not isinstance(chuyen_muc_id, int) or chuyen_muc_id <= 0:
            raise ValueError("ID chuyên mục không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE chuyen_muc
                    SET trang_thai = 'hoat_dong'
                    WHERE chuyen_muc_id = %s
                    AND trang_thai = 'cho_duyet'
                    RETURNING chuyen_muc_id
                    """,
                    (chuyen_muc_id,)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError(
                        "Không tìm thấy chuyên mục chờ duyệt"
                    )

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # ==========================================
    # 5. TỪ CHỐI CHUYÊN MỤC
    # ==========================================

    def tu_choi_chuyen_muc(self, chuyen_muc_id):

        if not isinstance(chuyen_muc_id, int) or chuyen_muc_id <= 0:
            raise ValueError("ID chuyên mục không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE chuyen_muc
                    SET trang_thai = 'tu_choi'
                    WHERE chuyen_muc_id = %s
                    AND trang_thai = 'cho_duyet'
                    RETURNING chuyen_muc_id
                    """,
                    (chuyen_muc_id,)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError(
                        "Không tìm thấy chuyên mục chờ duyệt"
                    )

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
