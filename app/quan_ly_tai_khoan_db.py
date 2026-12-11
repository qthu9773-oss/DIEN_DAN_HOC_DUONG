
import unicodedata
from difflib import SequenceMatcher
from app.ket_noi_db import ket_noi


class QuanLyTaiKhoanDB:

    # ==========================================
    # 1. XEM DANH SÁCH TÀI KHOẢN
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
                        tai_khoan_id,
                        ma_dinh_danh,
                        ho_ten,
                        vai_tro,
                        email,
                        trang_thai,
                        ngay_tao
                    FROM tai_khoan
                    ORDER BY tai_khoan_id
                    """
                )

                return cur.fetchall()

        finally:
            conn.close()

    # ==========================================
    # 2. TÌM KIẾM TÀI KHOẢN
    # ==========================================

    def tim_kiem_tai_khoan(self, tu_khoa):

        if not isinstance(tu_khoa, str):
            raise TypeError("Từ khóa tìm kiếm phải là chuỗi")

        tu_khoa = tu_khoa.strip()

        if not tu_khoa:
            raise ValueError("Từ khóa tìm kiếm không được để trống")

        # Chuẩn hóa chuỗi: bỏ dấu tiếng Việt, chuyển chữ thường
        def chuan_hoa(chuoi):

            chuoi = chuoi.lower().strip()
            chuoi = chuoi.replace("đ", "d")

            chuoi = unicodedata.normalize("NFD", chuoi)

            chuoi = "".join(
                ky_tu for ky_tu in chuoi
                if unicodedata.category(ky_tu) != "Mn"
            )

            return " ".join(chuoi.split())

        tu_khoa_chuan = chuan_hoa(tu_khoa)
        do_dai = len(tu_khoa_chuan)

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:

                # Truy vấn các tài khoản có chứa từ khóa
                cur.execute(
                    """
                    SELECT
                        tai_khoan_id,
                        ma_dinh_danh,
                        ho_ten,
                        vai_tro,
                        email,
                        trang_thai,
                        ngay_tao
                    FROM tai_khoan
                    WHERE
                        ma_dinh_danh ILIKE %s
                        OR ho_ten ILIKE %s
                    """,
                    (
                        f"%{tu_khoa}%",
                        f"%{tu_khoa}%"
                    )
                )

                danh_sach = cur.fetchall()

                ket_qua = []

                for tk in danh_sach:

                    ma_dinh_danh = chuan_hoa(tk[1] or "")
                    ho_ten = chuan_hoa(tk[2] or "")

                    cac_tu_trong_ten = ho_ten.split()

                    diem = 0

                    # 1. Khớp chính xác
                    if (
                        tu_khoa_chuan == ma_dinh_danh
                        or tu_khoa_chuan == ho_ten
                    ):
                        diem = 100

                    # 2. Khớp mã định danh
                    elif (
                        do_dai >= 3
                        and tu_khoa_chuan in ma_dinh_danh
                    ):
                        diem = 90

                    elif (
                        do_dai <= 2
                        and ma_dinh_danh.startswith(tu_khoa_chuan)
                    ):
                        diem = 90

                    # 3. Tìm kiếm theo họ tên
                    elif (
                        do_dai >= 3
                        and tu_khoa_chuan in ho_ten
                    ):
                        diem = 85

                    # 4. Từ khóa ngắn: khớp đầu mỗi từ
                    elif (
                        do_dai <= 2
                        and any(
                            tu.startswith(tu_khoa_chuan)
                            for tu in cac_tu_trong_ten
                        )
                    ):
                        diem = 85

                    # 5. Tìm kiếm gần đúng từ 70%
                    else:

                        diem_ten = SequenceMatcher(
                            None,
                            tu_khoa_chuan,
                            ho_ten
                        ).ratio()

                        diem_tung_tu = max(
                            [
                                SequenceMatcher(
                                    None,
                                    tu_khoa_chuan,
                                    tu
                                ).ratio()
                                for tu in cac_tu_trong_ten
                            ],
                            default=0
                        )

                        diem_tuong_dong = max(
                            diem_ten,
                            diem_tung_tu
                        )

                        if diem_tuong_dong >= 0.70:
                            diem = diem_tuong_dong * 80

                    if diem > 0:
                        ket_qua.append((diem, tk))

                # Sắp xếp kết quả phù hợp nhất lên đầu
                ket_qua.sort(
                    key=lambda item: item[0],
                    reverse=True
                )

                return [tk for diem, tk in ket_qua]

        finally:
            conn.close()

    # ==========================================
    # 3. XEM CHI TIẾT TÀI KHOẢN
    # ==========================================

    def xem_chi_tiet(self, tai_khoan_id):

        if (
            not isinstance(tai_khoan_id, int)
            or isinstance(tai_khoan_id, bool)
            or tai_khoan_id <= 0
        ):
            raise ValueError("ID tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        tai_khoan_id,
                        ma_dinh_danh,
                        ho_ten,
                        vai_tro,
                        email,
                        trang_thai,
                        ngay_tao
                    FROM tai_khoan
                    WHERE tai_khoan_id = %s
                    """,
                    (tai_khoan_id,)
                )

                return cur.fetchone()

        finally:
            conn.close()

    # ==========================================
    # 4. THAY ĐỔI TRẠNG THÁI TÀI KHOẢN
    # ==========================================

    def doi_trang_thai(self, tai_khoan_id, trang_thai_moi):

        if (
            not isinstance(tai_khoan_id, int)
            or isinstance(tai_khoan_id, bool)
            or tai_khoan_id <= 0
        ):
            raise ValueError("ID tài khoản không hợp lệ")

        # Bao gồm đầy đủ 5 trạng thái trong hệ thống
        if trang_thai_moi not in (
            "chua_dang_ky",
            "cho_xac_thuc",
            "da_xac_thuc",
            "hoat_dong",
            "khoa"
        ):
            raise ValueError("Trạng thái tài khoản không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE tai_khoan
                    SET trang_thai = %s
                    WHERE tai_khoan_id = %s
                    RETURNING tai_khoan_id
                    """,
                    (trang_thai_moi, tai_khoan_id)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError("Không tìm thấy tài khoản")

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # ==========================================
    # 5. CẬP NHẬT MÃ ĐỊNH DANH
    # ==========================================

   

    # ==========================================
    # 5. CẬP NHẬT MÃ ĐỊNH DANH
    # ==========================================

    def cap_nhat_ma_dinh_danh(self, tai_khoan_id, ma_moi):

        if (
            not isinstance(tai_khoan_id, int)
            or isinstance(tai_khoan_id, bool)
            or tai_khoan_id <= 0
        ):
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(ma_moi, str):
            raise TypeError("Mã định danh phải là chuỗi")

        ma_moi = ma_moi.strip()

        if not ma_moi:
            raise ValueError("Mã định danh không được để trống")

        if len(ma_moi) > 30:
            raise ValueError("Mã định danh không được vượt quá 30 ký tự")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE tai_khoan
                    SET ma_dinh_danh = %s
                    WHERE tai_khoan_id = %s
                    RETURNING tai_khoan_id
                    """,
                    (ma_moi, tai_khoan_id)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError("Không tìm thấy tài khoản")

            conn.commit()
            return True

        except Exception as e:
            conn.rollback()

            if getattr(e, "sqlstate", None) == "23505":
                raise ValueError(
                    "Mã định danh đã tồn tại trong hệ thống"
                ) from e

            raise

        finally:
            conn.close()

    # ==========================================
    # 6. THÊM TÀI KHOẢN ĐỊNH DANH MỚI
    # ==========================================

    def them_tai_khoan_dinh_danh(
        self,
        ma_dinh_danh,
        ho_ten,
        vai_tro
    ):

        if not isinstance(ma_dinh_danh, str):
            raise TypeError("Mã định danh phải là chuỗi")

        ma_dinh_danh = ma_dinh_danh.strip()

        if not ma_dinh_danh:
            raise ValueError("Mã định danh không được để trống")

        if len(ma_dinh_danh) > 30:
            raise ValueError("Mã định danh không được vượt quá 30 ký tự")

        if not isinstance(ho_ten, str):
            raise TypeError("Họ tên phải là chuỗi")

        ho_ten = ho_ten.strip()

        if not ho_ten:
            raise ValueError("Họ tên không được để trống")

        if len(ho_ten) > 150:
            raise ValueError("Họ tên không được vượt quá 150 ký tự")

        if vai_tro not in ("hoc_sinh", "giao_vien"):
            raise ValueError("Vai trò không hợp lệ")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không kết nối được cơ sở dữ liệu"
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO tai_khoan (
                        ma_dinh_danh,
                        ho_ten,
                        vai_tro,
                        trang_thai
                    )
                    VALUES (%s, %s, %s, 'chua_dang_ky')
                    RETURNING tai_khoan_id
                    """,
                    (
                        ma_dinh_danh,
                        ho_ten,
                        vai_tro
                    )
                )

                ket_qua = cur.fetchone()

            conn.commit()
            return ket_qua[0]

        except Exception as e:
            conn.rollback()

            if getattr(e, "sqlstate", None) == "23505":
                raise ValueError(
                    "Mã định danh đã tồn tại trong hệ thống"
                ) from e

            raise

        finally:
            conn.close()
        # ==========================================
    # 7. CẬP NHẬT HỌ TÊN HỌC SINH
    # ==========================================

    def cap_nhat_ho_ten_hoc_sinh(
        self,
        tai_khoan_id,
        ho_ten_moi
    ):

        if (
            not isinstance(tai_khoan_id, int)
            or isinstance(tai_khoan_id, bool)
            or tai_khoan_id <= 0
        ):
            raise ValueError("ID tài khoản không hợp lệ")

        if not isinstance(ho_ten_moi, str):
            raise TypeError("Họ tên phải là chuỗi")

        ho_ten_moi = ho_ten_moi.strip()

        if not ho_ten_moi:
            raise ValueError("Họ tên không được để trống")

        if len(ho_ten_moi) > 150:
            raise ValueError("Họ tên không được vượt quá 150 ký tự")

        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không kết nối được cơ sở dữ liệu"
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE tai_khoan
                    SET ho_ten = %s
                    WHERE tai_khoan_id = %s
                      AND vai_tro = 'hoc_sinh'
                    RETURNING tai_khoan_id
                    """,
                    (ho_ten_moi, tai_khoan_id)
                )

                ket_qua = cur.fetchone()

                if ket_qua is None:
                    raise ValueError(
                        "Không tìm thấy tài khoản học sinh"
                    )

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
