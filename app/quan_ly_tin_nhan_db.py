
from app.ket_noi_db import ket_noi


class QuanLyTinNhanDB:

    # ==========================================
    # 1. GỬI TIN NHẮN
    # ==========================================

    def gui_tin_nhan(self, nguoi_gui_id, nguoi_nhan_id, noi_dung):

        if not isinstance(nguoi_gui_id, int) or nguoi_gui_id <= 0:
            raise ValueError("ID người gửi không hợp lệ")

        if not isinstance(nguoi_nhan_id, int) or nguoi_nhan_id <= 0:
            raise ValueError("ID người nhận không hợp lệ")

        if nguoi_gui_id == nguoi_nhan_id:
            raise ValueError("Không thể gửi tin nhắn cho chính mình")

        if not isinstance(noi_dung, str):
            raise TypeError("Nội dung tin nhắn phải là chuỗi")

        noi_dung = noi_dung.strip()

        if not noi_dung:
            raise ValueError("Tin nhắn không được để trống")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:

                # Kiểm tra cả hai tài khoản đang hoạt động
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM tai_khoan
                    WHERE tai_khoan_id IN (%s, %s)
                      AND trang_thai = 'hoat_dong'
                    """,
                    (nguoi_gui_id, nguoi_nhan_id)
                )

                so_tai_khoan = cur.fetchone()[0]

                if so_tai_khoan != 2:
                    raise ValueError(
                        "Người gửi hoặc người nhận không tồn tại "
                        "hoặc tài khoản chưa hoạt động"
                    )

                # Lưu tin nhắn
                # Cột da_doc mặc định FALSE trong PostgreSQL
                cur.execute(
                    """
                    INSERT INTO tin_nhan (
                        nguoi_gui_id,
                        nguoi_nhan_id,
                        noi_dung
                    )
                    VALUES (%s, %s, %s)
                    RETURNING tin_nhan_id
                    """,
                    (nguoi_gui_id, nguoi_nhan_id, noi_dung)
                )

                tin_nhan_id = cur.fetchone()[0]

            conn.commit()
            return tin_nhan_id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # ==========================================
    # 2. XEM LỊCH SỬ TIN NHẮN GIỮA HAI NGƯỜI
    # ==========================================

    def xem_lich_su_tin_nhan(self, tai_khoan_id, nguoi_kia_id):

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(nguoi_kia_id, int) or nguoi_kia_id <= 0:
            raise ValueError("ID người trò chuyện không hợp lệ")

        if tai_khoan_id == nguoi_kia_id:
            raise ValueError("Không thể xem cuộc trò chuyện với chính mình")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        tin_nhan_id,
                        nguoi_gui_id,
                        nguoi_nhan_id,
                        noi_dung,
                        thoi_gian_gui
                    FROM tin_nhan
                    WHERE
                        (
                            nguoi_gui_id = %s
                            AND nguoi_nhan_id = %s
                        )
                        OR
                        (
                            nguoi_gui_id = %s
                            AND nguoi_nhan_id = %s
                        )
                    ORDER BY thoi_gian_gui ASC, tin_nhan_id ASC
                    """,
                    (
                        tai_khoan_id,
                        nguoi_kia_id,
                        nguoi_kia_id,
                        tai_khoan_id
                    )
                )

                return cur.fetchall()

        finally:
            conn.close()

    # ==========================================
    # 3. XEM DANH SÁCH NGƯỜI ĐÃ TRÒ CHUYỆN
    # ==========================================

    def xem_danh_sach_nguoi_tro_chuyen(self, tai_khoan_id):

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT DISTINCT
                        tk.tai_khoan_id,
                        tk.ho_ten
                    FROM tin_nhan tn
                    JOIN tai_khoan tk
                        ON tk.tai_khoan_id =
                            CASE
                                WHEN tn.nguoi_gui_id = %s
                                THEN tn.nguoi_nhan_id
                                ELSE tn.nguoi_gui_id
                            END
                    WHERE
                        tn.nguoi_gui_id = %s
                        OR tn.nguoi_nhan_id = %s
                    ORDER BY tk.ho_ten
                    """,
                    (
                        tai_khoan_id,
                        tai_khoan_id,
                        tai_khoan_id
                    )
                )

                return cur.fetchall()

        finally:
            conn.close()

    # ==========================================
    # 4. ĐẾM SỐ TIN NHẮN CHƯA ĐỌC
    # ==========================================

    def dem_tin_nhan_chua_doc(self, tai_khoan_id):

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM tin_nhan
                    WHERE nguoi_nhan_id = %s
                      AND da_doc = FALSE
                    """,
                    (tai_khoan_id,)
                )

                return cur.fetchone()[0]

        finally:
            conn.close()

    # ==========================================
    # 5. ĐÁNH DẤU TIN NHẮN ĐÃ ĐỌC
    # ==========================================

    def danh_dau_tin_nhan_da_doc(self, tai_khoan_id, nguoi_kia_id):

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(nguoi_kia_id, int) or nguoi_kia_id <= 0:
            raise ValueError("ID người trò chuyện không hợp lệ")

        if tai_khoan_id == nguoi_kia_id:
            raise ValueError("ID người trò chuyện không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE tin_nhan
                    SET da_doc = TRUE
                    WHERE nguoi_nhan_id = %s
                      AND nguoi_gui_id = %s
                      AND da_doc = FALSE
                    """,
                    (tai_khoan_id, nguoi_kia_id)
                )

                so_tin_nhan_da_doc = cur.rowcount

            conn.commit()
            return so_tin_nhan_da_doc

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
