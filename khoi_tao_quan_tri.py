
import re
from getpass import getpass

from app.ket_noi_db import ket_noi
from app.xac_thuc_email import (
    gui_ma_xac_thuc,
    xac_nhan_ma_xac_thuc
)
from app.tao_mat_khau import tao_mat_khau


MA_QUAN_TRI = "ADMIN_TEST"


def lay_tai_khoan_quan_tri():

    conn = ket_noi()

    if conn is None:
        raise ConnectionError("Không kết nối được cơ sở dữ liệu.")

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
                    trang_thai
                FROM tai_khoan
                WHERE ma_dinh_danh = %s
                """,
                (MA_QUAN_TRI,)
            )

            return cur.fetchone()

    finally:
        conn.close()


def cap_nhat_gmail_quan_tri(tai_khoan_id, email):

    conn = ket_noi()

    if conn is None:
        raise ConnectionError("Không kết nối được cơ sở dữ liệu.")

    try:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT tai_khoan_id
                FROM tai_khoan
                WHERE LOWER(email) = LOWER(%s)
                  AND tai_khoan_id <> %s
                """,
                (email, tai_khoan_id)
            )

            if cur.fetchone():
                conn.rollback()
                return False, "Gmail này đã được tài khoản khác sử dụng."

            cur.execute(
                """
                UPDATE tai_khoan
                SET email = %s,
                    trang_thai = 'cho_xac_thuc'
                WHERE tai_khoan_id = %s
                  AND vai_tro = 'quan_tri'
                  AND trang_thai = 'chua_dang_ky'
                """,
                (email, tai_khoan_id)
            )

            if cur.rowcount != 1:
                conn.rollback()
                return False, "Không thể cập nhật tài khoản quản trị."

        conn.commit()
        return True, "Đã cập nhật Gmail."

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def main():

    print("=" * 55)
    print("KHỞI TẠO TÀI KHOẢN QUẢN TRỊ")
    print("=" * 55)

    try:
        tai_khoan = lay_tai_khoan_quan_tri()

        if tai_khoan is None:
            print("Không tìm thấy tài khoản ADMIN_TEST.")
            return

        (
            tai_khoan_id,
            ma_dinh_danh,
            ho_ten,
            vai_tro,
            email_cu,
            trang_thai
        ) = tai_khoan

        if vai_tro != "quan_tri":
            print("Tài khoản không có quyền quản trị.")
            return

        if trang_thai == "khoa":
            print("Tài khoản quản trị đang bị khóa.")
            return

        if trang_thai == "hoat_dong":
            print("Tài khoản quản trị đã được kích hoạt.")
            print("Bạn có thể đăng nhập bằng mã ADMIN_TEST hoặc Gmail.")
            return

        print("Mã định danh:", ma_dinh_danh)
        print("Họ tên:", ho_ten)
        print("Trạng thái:", trang_thai)

        # --------------------------------------
        # NHẬP GMAIL
        # --------------------------------------

        if trang_thai == "chua_dang_ky":

            email = input("Nhập Gmail quản trị: ").strip().lower()

            if not re.fullmatch(
                r"[a-zA-Z0-9._%+-]+@gmail\.com",
                email
            ):
                print("Gmail không hợp lệ.")
                return

            thanh_cong, thong_bao = cap_nhat_gmail_quan_tri(
                tai_khoan_id,
                email
            )

            print(thong_bao)

            if not thanh_cong:
                return

        elif trang_thai in ("cho_xac_thuc", "da_xac_thuc"):

            email = email_cu

            if not email:
                print("Tài khoản chưa có Gmail.")
                return

            print("Gmail đã đăng ký:", email)

        else:
            print("Trạng thái tài khoản không hợp lệ.")
            return

        # --------------------------------------
        # GỬI VÀ XÁC THỰC OTP
        # --------------------------------------

        if trang_thai != "da_xac_thuc":

            thanh_cong, thong_bao = gui_ma_xac_thuc(
                tai_khoan_id,
                email
            )

            print(thong_bao)

            if not thanh_cong:
                return

            ma_otp = input("Nhập mã OTP nhận được qua Gmail: ").strip()

            thanh_cong, thong_bao = xac_nhan_ma_xac_thuc(
                tai_khoan_id,
                ma_otp
            )

            print(thong_bao)

            if not thanh_cong:
                return

        # --------------------------------------
        # TẠO MẬT KHẨU QUẢN TRỊ
        # --------------------------------------

        print("\nTẠO MẬT KHẨU QUẢN TRỊ")
        print("Mật khẩu phải có ít nhất 8 ký tự.")

        mat_khau = getpass("Nhập mật khẩu mới: ")
        xac_nhan = getpass("Nhập lại mật khẩu: ")

        thanh_cong, thong_bao = tao_mat_khau(
            tai_khoan_id,
            mat_khau,
            xac_nhan
        )

        print("\n" + thong_bao)

        if thanh_cong:
            print("\n" + "=" * 55)
            print("KHỞI TẠO QUẢN TRỊ VIÊN THÀNH CÔNG")
            print("=" * 55)
            print("Mã đăng nhập: ADMIN_TEST")
            print("Bạn cũng có thể đăng nhập bằng Gmail vừa xác thực.")

    except Exception as e:
        print("Có lỗi xảy ra:", e)


if __name__ == "__main__":
    from app import create_app

    app = create_app()

    with app.app_context():
        main()
