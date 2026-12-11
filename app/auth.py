
from werkzeug.security import check_password_hash

from app.ket_noi_db import ket_noi


def xac_thuc_dang_nhap(thong_tin_dang_nhap, mat_khau):
    """
    Đăng nhập bằng mã định danh hoặc Gmail và mật khẩu.

    Chỉ tài khoản có trạng thái hoat_dong mới được đăng nhập.
    """

    if not thong_tin_dang_nhap or not mat_khau:
        return False, "Vui lòng nhập đầy đủ thông tin đăng nhập.", None

    thong_tin_dang_nhap = thong_tin_dang_nhap.strip()

    conn = ket_noi()

    if conn is None:
        return False, "Không thể kết nối cơ sở dữ liệu.", None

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
                    mat_khau_hash,
                    trang_thai
                FROM tai_khoan
                WHERE ma_dinh_danh = %s
                   OR LOWER(email) = LOWER(%s)
                """,
                (thong_tin_dang_nhap, thong_tin_dang_nhap)
            )

            tai_khoan = cur.fetchone()

        if tai_khoan is None:
            return False, "Thông tin đăng nhập hoặc mật khẩu không chính xác.", None

        (
            tai_khoan_id,
            ma_dinh_danh,
            ho_ten,
            vai_tro,
            email,
            mat_khau_hash,
            trang_thai
        ) = tai_khoan

        # Tài khoản bị khóa
        if trang_thai == "khoa":
            return False, "Tài khoản đã bị khóa.", None

        # Tài khoản chưa hoàn thành đăng ký
        if trang_thai != "hoat_dong":
            return False, "Tài khoản chưa hoàn tất đăng ký hoặc chưa được kích hoạt.", None

        # Kiểm tra mật khẩu
        if not mat_khau_hash or not check_password_hash(
            mat_khau_hash,
            mat_khau
        ):
            return False, "Thông tin đăng nhập hoặc mật khẩu không chính xác.", None

        # Thông tin tài khoản trả về khi đăng nhập thành công
        thong_tin_tai_khoan = {
            "tai_khoan_id": tai_khoan_id,
            "ma_dinh_danh": ma_dinh_danh,
            "ho_ten": ho_ten,
            "vai_tro": vai_tro,
            "email": email
        }

        return (
            True,
            "Đăng nhập thành công.",
            thong_tin_tai_khoan
        )

    except Exception:
        return False, "Có lỗi xảy ra khi đăng nhập.", None

    finally:
        conn.close()
