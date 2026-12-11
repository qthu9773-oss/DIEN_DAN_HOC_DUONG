
from werkzeug.security import generate_password_hash
from app.ket_noi_db import ket_noi


def tao_mat_khau(tai_khoan_id, mat_khau, xac_nhan_mat_khau):
    """
    Tạo mật khẩu cho tài khoản đã xác thực Gmail.
    Sau khi tạo mật khẩu thành công, kích hoạt tài khoản.
    """

    if not mat_khau or not xac_nhan_mat_khau:
        return False, "Vui lòng nhập đầy đủ mật khẩu."

    if len(mat_khau) < 8:
        return False, "Mật khẩu phải có ít nhất 8 ký tự."

    if mat_khau != xac_nhan_mat_khau:
        return False, "Mật khẩu xác nhận không khớp."

    conn = ket_noi()

    if conn is None:
        return False, "Không thể kết nối cơ sở dữ liệu."

    try:
        with conn.cursor() as cur:
            # Khóa tài khoản trong lúc xử lý
            cur.execute(
                """
                SELECT trang_thai
                FROM tai_khoan
                WHERE tai_khoan_id = %s
                FOR UPDATE
                """,
                (tai_khoan_id,)
            )

            tai_khoan = cur.fetchone()

            if tai_khoan is None:
                conn.rollback()
                return False, "Không tìm thấy tài khoản."

            if tai_khoan[0] != "da_xac_thuc":
                conn.rollback()
                return (
                    False,
                    "Tài khoản chưa xác thực Gmail hoặc không thể tạo mật khẩu."
                )

            # Mã hóa mật khẩu
            mat_khau_hash = generate_password_hash(mat_khau)

            # Lưu mật khẩu và kích hoạt tài khoản
            cur.execute(
                """
                UPDATE tai_khoan
                SET mat_khau_hash = %s,
                    trang_thai = 'hoat_dong'
                WHERE tai_khoan_id = %s
                """,
                (mat_khau_hash, tai_khoan_id)
            )

        conn.commit()

        return True, "Tạo mật khẩu thành công. Tài khoản đã được kích hoạt."

    except Exception:
        conn.rollback()
        return False, "Có lỗi xảy ra khi tạo mật khẩu."

    finally:
        conn.close()
