
from app.quan_ly_binh_luan_db import QuanLyBinhLuanDB
from app.ket_noi_db import ket_noi
from app.kiem_tra_noi_dung_db import (
    kiem_tra_bai_viet_db,
    kiem_tra_binh_luan_db
)
from app.quan_ly_bai_viet_db import QuanLyBaiVietDB


class XuLyNoiDungDB:

    def __init__(self):
        self.quan_ly_bai_viet_db = QuanLyBaiVietDB()
        self.quan_ly_binh_luan_db = QuanLyBinhLuanDB()

    # ==========================================
    # TẠO BÀI VIẾT
    # ==========================================

    def tao_bai_viet(
        self,
        tai_khoan_id,
        chuyen_muc_id,
        tieu_de,
        noi_dung
    ):
        # Kiểm tra kiểu dữ liệu ID
        if type(tai_khoan_id) is not int or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if type(chuyen_muc_id) is not int or chuyen_muc_id <= 0:
            raise ValueError("ID chuyên mục không hợp lệ")

        if not isinstance(tieu_de, str):
            raise TypeError("Tiêu đề phải là chuỗi")

        if not isinstance(noi_dung, str):
            raise TypeError("Nội dung phải là chuỗi")

        if not tieu_de.strip():
            raise ValueError("Tiêu đề không được để trống")

        if not noi_dung.strip():
            raise ValueError("Nội dung không được để trống")

        # Kiểm tra từ khóa cấm
        hop_le, vi_pham = kiem_tra_bai_viet_db(
            tieu_de,
            noi_dung
        )

        if not hop_le:
            return False, None, vi_pham

        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không kết nối được cơ sở dữ liệu"
            )

        try:
            with conn.cursor() as cur:

                # Kiểm tra tài khoản tồn tại
                cur.execute(
                    """
                    SELECT tai_khoan_id
                    FROM tai_khoan
                    WHERE tai_khoan_id = %s
                    """,
                    (tai_khoan_id,)
                )

                if cur.fetchone() is None:
                    raise ValueError("Tài khoản không tồn tại")

                # Kiểm tra chuyên mục tồn tại và đang hoạt động
                cur.execute(
                    """
                    SELECT chuyen_muc_id
                    FROM chuyen_muc
                    WHERE chuyen_muc_id = %s
                    AND trang_thai = 'hoat_dong'
                    """,
                    (chuyen_muc_id,)
                )

                if cur.fetchone() is None:
                    raise ValueError(
                        "Chuyên mục không tồn tại hoặc chưa hoạt động"
                    )

                # Tạo bài viết
                cur.execute(
                    """
                    INSERT INTO bai_viet (
                        tai_khoan_id,
                        chuyen_muc_id,
                        tieu_de,
                        noi_dung
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING bai_viet_id
                    """,
                    (
                        tai_khoan_id,
                        chuyen_muc_id,
                        tieu_de.strip(),
                        noi_dung.strip()
                    )
                )

                bai_viet_id = cur.fetchone()[0]

            conn.commit()

            return True, bai_viet_id, []

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # ==========================================
    # CẬP NHẬT BÀI VIẾT
    # ==========================================

    def cap_nhat_bai_viet(
        self,
        bai_viet_id,
        tai_khoan_id,
        chuyen_muc_id,
        tieu_de,
        noi_dung
    ):
        """
        Kiểm tra dữ liệu và từ khóa cấm trước khi cập nhật bài viết.
        Chỉ chủ sở hữu bài viết mới được cập nhật.
        """

        if type(bai_viet_id) is not int or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        if type(tai_khoan_id) is not int or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if type(chuyen_muc_id) is not int or chuyen_muc_id <= 0:
            raise ValueError("ID chuyên mục không hợp lệ")

        if not isinstance(tieu_de, str):
            raise TypeError("Tiêu đề phải là chuỗi")

        if not isinstance(noi_dung, str):
            raise TypeError("Nội dung phải là chuỗi")

        if not tieu_de.strip():
            raise ValueError("Tiêu đề không được để trống")

        if not noi_dung.strip():
            raise ValueError("Nội dung không được để trống")

        # Kiểm tra từ khóa cấm
        hop_le, vi_pham = kiem_tra_bai_viet_db(
            tieu_de.strip(),
            noi_dung.strip()
        )

        if not hop_le:
            return False, vi_pham

        # Gọi tầng quản lý cơ sở dữ liệu
        ket_qua = self.quan_ly_bai_viet_db.cap_nhat_bai_viet(
            bai_viet_id,
            tai_khoan_id,
            chuyen_muc_id,
            tieu_de.strip(),
            noi_dung.strip()
        )

        return ket_qua, []

    # ==========================================
    # TẠO BÌNH LUẬN HOẶC TRẢ LỜI
    # ==========================================

    def tao_binh_luan(
        self,
        bai_viet_id,
        tai_khoan_id,
        noi_dung,
        binh_luan_cha_id=None
    ):
        # Kiểm tra ID
        if type(bai_viet_id) is not int or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        if type(tai_khoan_id) is not int or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if binh_luan_cha_id is not None:
            if (
                type(binh_luan_cha_id) is not int
                or binh_luan_cha_id <= 0
            ):
                raise ValueError("ID bình luận cha không hợp lệ")

        if not isinstance(noi_dung, str):
            raise TypeError("Nội dung bình luận phải là chuỗi")

        if not noi_dung.strip():
            raise ValueError("Bình luận không được để trống")

        noi_dung = noi_dung.strip()

        # Kiểm tra từ khóa vi phạm trước khi lưu
        hop_le, vi_pham = kiem_tra_binh_luan_db(
            noi_dung
        )

        if not hop_le:
            return False, None, vi_pham

        # Lưu bình luận qua lớp quản lý bình luận
        binh_luan_id = self.quan_ly_binh_luan_db.them_binh_luan(
            bai_viet_id=bai_viet_id,
            tai_khoan_id=tai_khoan_id,
            noi_dung=noi_dung,
            binh_luan_cha_id=binh_luan_cha_id
        )

        return True, binh_luan_id, []

    # ==========================================
    # CẬP NHẬT BÌNH LUẬN
    # ==========================================

    def cap_nhat_binh_luan(
        self,
        binh_luan_id,
        tai_khoan_id,
        noi_dung
    ):
        # Kiểm tra ID
        if type(binh_luan_id) is not int or binh_luan_id <= 0:
            raise ValueError("ID bình luận không hợp lệ")

        if type(tai_khoan_id) is not int or tai_khoan_id <= 0:
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(noi_dung, str):
            raise TypeError("Nội dung bình luận phải là chuỗi")

        if not noi_dung.strip():
            raise ValueError("Bình luận không được để trống")

        noi_dung = noi_dung.strip()

        if len(noi_dung) > 5000:
            raise ValueError(
                "Bình luận không được vượt quá 5000 ký tự"
            )

        # Kiểm tra từ khóa vi phạm trước khi cập nhật
        hop_le, vi_pham = kiem_tra_binh_luan_db(
            noi_dung
        )

        if not hop_le:
            return False, vi_pham

        # Cập nhật qua lớp quản lý bình luận
        # Lớp này vẫn kiểm tra quyền sở hữu
        thanh_cong = self.quan_ly_binh_luan_db.cap_nhat_binh_luan(
            binh_luan_id,
            tai_khoan_id,
            noi_dung
        )

        return thanh_cong, []

    # ==========================================
    # LẤY DANH SÁCH BÌNH LUẬN
    # ==========================================

    def lay_danh_sach_binh_luan(self, bai_viet_id):
        """
        Lấy danh sách bình luận gốc của một bài viết.
        """

        if type(bai_viet_id) is not int or bai_viet_id <= 0:
            raise ValueError("ID bài viết không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không kết nối được cơ sở dữ liệu"
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        binh_luan_id,
                        bai_viet_id,
                        tai_khoan_id,
                        binh_luan_cha_id,
                        noi_dung,
                        ngay_tao
                    FROM binh_luan
                    WHERE bai_viet_id = %s
                    AND binh_luan_cha_id IS NULL
                    ORDER BY ngay_tao ASC, binh_luan_id ASC
                    """,
                    (bai_viet_id,)
                )

                return cur.fetchall()

        finally:
            conn.close()

    # ==========================================
    # LẤY CÂU TRẢ LỜI
    # ==========================================

    def lay_cau_tra_loi(self, binh_luan_id):
        """
        Lấy danh sách câu trả lời của một bình luận gốc.
        """

        if type(binh_luan_id) is not int or binh_luan_id <= 0:
            raise ValueError("ID bình luận không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không kết nối được cơ sở dữ liệu"
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        binh_luan_id,
                        bai_viet_id,
                        tai_khoan_id,
                        binh_luan_cha_id,
                        noi_dung,
                        ngay_tao
                    FROM binh_luan
                    WHERE binh_luan_cha_id = %s
                    ORDER BY ngay_tao ASC, binh_luan_id ASC
                    """,
                    (binh_luan_id,)
                )

                return cur.fetchall()

        finally:
            conn.close()
