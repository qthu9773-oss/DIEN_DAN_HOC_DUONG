
from app.ket_noi_db import ket_noi


class QuanLyTuKhoaDB:

    def them_tu_khoa(self, tu_khoa, nguoi_tao_id):
        if not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa phải là chuỗi")

        tu_khoa = tu_khoa.strip()

        if not tu_khoa:
            raise ValueError("Từ khóa không được để trống")

        conn = ket_noi()
        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO tu_khoa_cam (tu_khoa, nguoi_tao_id)
                    VALUES (%s, %s)
                    RETURNING tu_khoa_id
                    """,
                    (tu_khoa, nguoi_tao_id)
                )
                tu_khoa_id = cur.fetchone()[0]

            conn.commit()
            return tu_khoa_id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def xem_danh_sach(self):
        conn = ket_noi()
        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT tu_khoa_id, tu_khoa, kich_hoat, nguoi_tao_id
                    FROM tu_khoa_cam
                    ORDER BY tu_khoa_id
                    """
                )
                return cur.fetchall()

        finally:
            conn.close()

    def sua_tu_khoa(self, tu_khoa_cu, tu_khoa_moi):
        if not isinstance(tu_khoa_cu, str):
            raise TypeError("Từ khóa cũ phải là chuỗi")

        if not isinstance(tu_khoa_moi, str):
            raise TypeError("Từ khóa mới phải là chuỗi")

        tu_khoa_cu = tu_khoa_cu.strip()
        tu_khoa_moi = tu_khoa_moi.strip()

        if not tu_khoa_moi:
            raise ValueError("Từ khóa mới không được để trống")

        conn = ket_noi()
        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT tu_khoa_id
                    FROM tu_khoa_cam
                    WHERE LOWER(tu_khoa) = LOWER(%s)
                    """,
                    (tu_khoa_cu,)
                )
                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError("Không tìm thấy từ khóa")

                tu_khoa_id = ket_qua[0]

                cur.execute(
                    """
                    SELECT 1
                    FROM tu_khoa_cam
                    WHERE LOWER(tu_khoa) = LOWER(%s)
                    AND tu_khoa_id <> %s
                    """,
                    (tu_khoa_moi, tu_khoa_id)
                )

                if cur.fetchone():
                    raise ValueError("Từ khóa mới đã tồn tại")

                cur.execute(
                    """
                    UPDATE tu_khoa_cam
                    SET tu_khoa = %s
                    WHERE tu_khoa_id = %s
                    """,
                    (tu_khoa_moi, tu_khoa_id)
                )

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def xoa_tu_khoa(self, tu_khoa):
        if not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa phải là chuỗi")

        conn = ket_noi()
        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM tu_khoa_cam
                    WHERE LOWER(tu_khoa) = LOWER(%s)
                    """,
                    (tu_khoa.strip(),)
                )

                if cur.rowcount == 0:
                    raise ValueError("Không tìm thấy từ khóa")

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def doi_trang_thai(self, tu_khoa):
        if not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa phải là chuỗi")

        conn = ket_noi()
        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE tu_khoa_cam
                    SET kich_hoat = NOT kich_hoat
                    WHERE LOWER(tu_khoa) = LOWER(%s)
                    RETURNING kich_hoat
                    """,
                    (tu_khoa.strip(),)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError("Không tìm thấy từ khóa")

            conn.commit()
            return ket_qua[0]

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def lay_tu_khoa_dang_hoat_dong(self):
        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT tu_khoa
                    FROM tu_khoa_cam
                    WHERE kich_hoat = TRUE
                    ORDER BY tu_khoa_id
                    """
                )

                return [row[0] for row in cur.fetchall()]

        finally:
            conn.close()
