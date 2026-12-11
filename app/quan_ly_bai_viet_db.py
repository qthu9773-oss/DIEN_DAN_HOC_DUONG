
from app.ket_noi_db import ket_noi


class QuanLyBaiVietDB:

    def lay_danh_sach_bai_viet(self, tu_khoa=None, chuyen_muc_id=None):
        """
        Lấy danh sách bài viết.
        Có thể tìm theo từ khóa và lọc theo chuyên mục.
        Chỉ lấy bài viết thuộc chuyên mục đang hoạt động.
        """

        if tu_khoa is not None and not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa tìm kiếm phải là chuỗi")

        if chuyen_muc_id == "":
            chuyen_muc_id = None

        if chuyen_muc_id is not None:
            try:
                chuyen_muc_id = int(chuyen_muc_id)
            except (ValueError, TypeError):
                raise ValueError("ID chuyên mục không hợp lệ")

            if chuyen_muc_id <= 0:
                raise ValueError("ID chuyên mục không hợp lệ")

        sql = """
            SELECT
                bv.bai_viet_id,
                bv.tieu_de,
                bv.noi_dung,
                tk.ho_ten,
                cm.ten_chuyen_muc,
                bv.ngay_dang
            FROM bai_viet bv
            JOIN tai_khoan tk
                ON bv.tai_khoan_id = tk.tai_khoan_id
            JOIN chuyen_muc cm
                ON bv.chuyen_muc_id = cm.chuyen_muc_id
            WHERE cm.trang_thai = 'hoat_dong'
        """

        tham_so = []

        if tu_khoa and tu_khoa.strip():
            sql += """
                AND (
                    bv.tieu_de ILIKE %s
                    OR bv.noi_dung ILIKE %s
                )
            """
            gia_tri = f"%{tu_khoa.strip()}%"
            tham_so.extend([gia_tri, gia_tri])

        if chuyen_muc_id is not None:
            sql += " AND bv.chuyen_muc_id = %s"
            tham_so.append(chuyen_muc_id)

        sql += " ORDER BY bv.ngay_dang DESC"

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(sql, tham_so)
                return cur.fetchall()
        finally:
            conn.close()

    def xem_chi_tiet_bai_viet(self, bai_viet_id):
        """
        Xem chi tiết một bài viết theo ID.
        Trả về None nếu không tìm thấy bài viết.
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
                        bv.bai_viet_id,
                        bv.tieu_de,
                        bv.noi_dung,
                        tk.ho_ten,
                        cm.ten_chuyen_muc,
                        bv.ngay_dang
                    FROM bai_viet bv
                    JOIN tai_khoan tk
                        ON bv.tai_khoan_id = tk.tai_khoan_id
                    JOIN chuyen_muc cm
                        ON bv.chuyen_muc_id = cm.chuyen_muc_id
                    WHERE bv.bai_viet_id = %s
                    AND cm.trang_thai = 'hoat_dong'
                    """,
                    (bai_viet_id,)
                )
                return cur.fetchone()
        finally:
            conn.close()

    def lay_bai_viet_cua_tai_khoan(self, tai_khoan_id):
        """
        Lấy danh sách bài viết do một tài khoản tạo.
        """

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        bv.bai_viet_id,
                        bv.tieu_de,
                        bv.noi_dung,
                        cm.ten_chuyen_muc,
                        bv.ngay_dang
                    FROM bai_viet bv
                    JOIN chuyen_muc cm
                        ON bv.chuyen_muc_id = cm.chuyen_muc_id
                    WHERE bv.tai_khoan_id = %s
                    ORDER BY bv.ngay_dang DESC
                    """,
                    (tai_khoan_id,)
                )
                return cur.fetchall()
        finally:
            conn.close()

    def xem_chi_tiet_bai_viet_cua_tai_khoan(
        self, bai_viet_id, tai_khoan_id
    ):
        """
        Chỉ lấy bài viết nếu bài viết thuộc tài khoản được cung cấp.
        """

        if not isinstance(bai_viet_id, int) or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        bai_viet_id,
                        tai_khoan_id,
                        chuyen_muc_id,
                        tieu_de,
                        noi_dung
                    FROM bai_viet
                    WHERE bai_viet_id = %s
                      AND tai_khoan_id = %s
                    """,
                    (bai_viet_id, tai_khoan_id)
                )
                return cur.fetchone()
        finally:
            conn.close()

    def cap_nhat_bai_viet(
        self,
        bai_viet_id,
        tai_khoan_id,
        chuyen_muc_id,
        tieu_de,
        noi_dung
    ):
        """
        Cập nhật bài viết.
        Chỉ chủ sở hữu bài viết mới được cập nhật.
        Chuyên mục phải đang hoạt động.
        """

        if not isinstance(bai_viet_id, int) or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(chuyen_muc_id, int) or chuyen_muc_id <= 0:
            raise ValueError("ID chuyên mục không hợp lệ")

        if not isinstance(tieu_de, str) or not tieu_de.strip():
            raise ValueError("Tiêu đề không được để trống")

        if not isinstance(noi_dung, str) or not noi_dung.strip():
            raise ValueError("Nội dung không được để trống")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE bai_viet
                    SET
                        chuyen_muc_id = %s,
                        tieu_de = %s,
                        noi_dung = %s
                    WHERE bai_viet_id = %s
                      AND tai_khoan_id = %s
                      AND EXISTS (
                          SELECT 1
                          FROM chuyen_muc
                          WHERE chuyen_muc.chuyen_muc_id = %s
                            AND chuyen_muc.trang_thai = 'hoat_dong'
                      )
                    """,
                    (
                        chuyen_muc_id,
                        tieu_de.strip(),
                        noi_dung.strip(),
                        bai_viet_id,
                        tai_khoan_id,
                        chuyen_muc_id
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

    def xoa_bai_viet(self, bai_viet_id, tai_khoan_id):
        """
        Xóa bài viết.
        Chỉ chủ sở hữu bài viết mới được xóa.
        """

        if not isinstance(bai_viet_id, int) or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        if not isinstance(tai_khoan_id, int) or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM bai_viet
                    WHERE bai_viet_id = %s
                      AND tai_khoan_id = %s
                    """,
                    (bai_viet_id, tai_khoan_id)
                )

                thanh_cong = cur.rowcount > 0
                conn.commit()
                return thanh_cong

        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
