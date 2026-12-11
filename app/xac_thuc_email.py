
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from flask import current_app


def _tao_hash_otp(ma_otp):
    """Băm OTP bằng SECRET_KEY của ứng dụng."""
    secret_key = current_app.config["SECRET_KEY"]

    return hmac.new(
        secret_key.encode("utf-8"),
        ma_otp.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def gui_ma_xac_thuc(tai_khoan_id, email):
    """
    Tạo và gửi mã OTP đến Gmail.
    OTP có hiệu lực 5 phút.
    Mỗi tài khoản chỉ được gửi lại sau ít nhất 60 giây.
    """
    from app.ket_noi_db import ket_noi

    conn = ket_noi()

    if conn is None:
        return False, "Không thể kết nối cơ sở dữ liệu."

    try:
        with conn.cursor() as cur:
            # Kiểm tra tài khoản
            cur.execute(
                """
                SELECT email, trang_thai
                FROM tai_khoan
                WHERE tai_khoan_id = %s
                """,
                (tai_khoan_id,)
            )

            tai_khoan = cur.fetchone()

            if tai_khoan is None:
                return False, "Không tìm thấy tài khoản."

            email_db, trang_thai = tai_khoan

            if trang_thai != "cho_xac_thuc":
                return False, "Tài khoản không ở trạng thái chờ xác thực."

            if not email_db or email_db.lower() != email.strip().lower():
                return False, "Địa chỉ Gmail không khớp với tài khoản."

            # Kiểm tra thời gian gửi lại OTP
            cur.execute(
                """
                SELECT ngay_tao
                FROM ma_xac_thuc_email
                WHERE tai_khoan_id = %s
                """,
                (tai_khoan_id,)
            )

            otp_cu = cur.fetchone()
            thoi_gian_hien_tai = datetime.now()

            if otp_cu is not None:
                thoi_gian_gui_cu = otp_cu[0]
                khoang_cach = (
                    thoi_gian_hien_tai - thoi_gian_gui_cu
                ).total_seconds()

                if khoang_cach < 60:
                    conn.rollback()
                    return (
                        False,
                        "Vui lòng chờ 60 giây trước khi gửi mã mới."
                    )

            # Tạo OTP 6 chữ số
            ma_otp = f"{secrets.randbelow(1000000):06d}"
            otp_hash = _tao_hash_otp(ma_otp)
            het_han = thoi_gian_hien_tai + timedelta(minutes=5)

            # Lưu OTP dưới dạng mã băm
            cur.execute(
                """
                INSERT INTO ma_xac_thuc_email (
                    tai_khoan_id,
                    otp_hash,
                    het_han_luc,
                    so_lan_nhap_sai,
                    ngay_tao
                )
                VALUES (%s, %s, %s, 0, %s)
                ON CONFLICT (tai_khoan_id)
                DO UPDATE SET
                    otp_hash = EXCLUDED.otp_hash,
                    het_han_luc = EXCLUDED.het_han_luc,
                    so_lan_nhap_sai = 0,
                    ngay_tao = EXCLUDED.ngay_tao
                """,
                (
                    tai_khoan_id,
                    otp_hash,
                    het_han,
                    thoi_gian_hien_tai
                )
            )

        conn.commit()

        # Gửi email
        from flask_mail import Message
        from app import mail

        noi_dung = f"""
Xin chào!

Bạn vừa yêu cầu xác thực địa chỉ Gmail để đăng ký
tài khoản Diễn đàn học đường trực tuyến.

Mã xác thực của bạn là: {ma_otp}

Mã có hiệu lực trong 5 phút.
Bạn không chia sẻ mã này cho bất kỳ ai.

Nếu bạn không thực hiện yêu cầu này, hãy bỏ qua email.

Trân trọng,
Diễn đàn học đường trực tuyến
"""

        thu = Message(
            subject="Mã xác thực tài khoản - Diễn đàn học đường",
            recipients=[email_db],
            body=noi_dung
        )

        try:
            mail.send(thu)

        except Exception:
            # Xóa OTP nếu gửi email thất bại
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM ma_xac_thuc_email
                    WHERE tai_khoan_id = %s
                      AND otp_hash = %s
                    """,
                    (tai_khoan_id, otp_hash)
                )

            conn.commit()

            return False, "Không thể gửi email xác thực. Vui lòng thử lại."

        return True, "Đã gửi mã xác thực đến Gmail của bạn."

    except Exception:
        conn.rollback()
        current_app.logger.exception("Lỗi khi gửi mã xác thực email.")
        return False, "Có lỗi xảy ra khi gửi mã xác thực."

    finally:
        conn.close()


def xac_nhan_ma_xac_thuc(tai_khoan_id, ma_otp):
    """
    Kiểm tra mã OTP.
    Nếu đúng, chuyển tài khoản sang trạng thái da_xac_thuc.
    Giới hạn tối đa 5 lần nhập sai.
    """
    from app.ket_noi_db import ket_noi

    conn = ket_noi()

    if conn is None:
        return False, "Không thể kết nối cơ sở dữ liệu."

    try:
        with conn.cursor() as cur:
            # Kiểm tra trạng thái tài khoản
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
                return False, "Không tìm thấy tài khoản."

            if tai_khoan[0] != "cho_xac_thuc":
                return False, "Tài khoản không ở trạng thái chờ xác thực."

            # Lấy OTP và khóa bản ghi trong lúc kiểm tra
            cur.execute(
                """
                SELECT otp_hash, het_han_luc, so_lan_nhap_sai
                FROM ma_xac_thuc_email
                WHERE tai_khoan_id = %s
                FOR UPDATE
                """,
                (tai_khoan_id,)
            )

            otp = cur.fetchone()

            if otp is None:
                return False, "Không tìm thấy mã xác thực. Vui lòng gửi mã mới."

            otp_hash_db, het_han_luc, so_lan_sai = otp

            if so_lan_sai >= 5:
                return False, "Bạn đã nhập sai 5 lần. Vui lòng gửi mã mới."

            # Kiểm tra hết hạn
            if datetime.now() > het_han_luc:
                cur.execute(
                    """
                    DELETE FROM ma_xac_thuc_email
                    WHERE tai_khoan_id = %s
                    """,
                    (tai_khoan_id,)
                )

                conn.commit()
                return False, "Mã xác thực đã hết hạn. Vui lòng gửi mã mới."

            # Kiểm tra định dạng OTP
            ma_otp = str(ma_otp).strip()

            if len(ma_otp) != 6 or not ma_otp.isdigit():
                cur.execute(
                    """
                    UPDATE ma_xac_thuc_email
                    SET so_lan_nhap_sai = so_lan_nhap_sai + 1
                    WHERE tai_khoan_id = %s
                    """,
                    (tai_khoan_id,)
                )

                conn.commit()
                return False, "Mã xác thực không đúng."

            # So sánh mã băm
            otp_hash_nhap = _tao_hash_otp(ma_otp)

            if not hmac.compare_digest(otp_hash_nhap, otp_hash_db):
                cur.execute(
                    """
                    UPDATE ma_xac_thuc_email
                    SET so_lan_nhap_sai = so_lan_nhap_sai + 1
                    WHERE tai_khoan_id = %s
                    """,
                    (tai_khoan_id,)
                )

                conn.commit()
                return False, "Mã xác thực không đúng."

            # OTP chính xác: chuyển trạng thái tài khoản
            cur.execute(
                """
                UPDATE tai_khoan
                SET trang_thai = 'da_xac_thuc'
                WHERE tai_khoan_id = %s
                """,
                (tai_khoan_id,)
            )

            # Xóa OTP đã sử dụng
            cur.execute(
                """
                DELETE FROM ma_xac_thuc_email
                WHERE tai_khoan_id = %s
                """,
                (tai_khoan_id,)
            )

        conn.commit()

        return True, "Xác thực Gmail thành công. Vui lòng tạo mật khẩu."

    except Exception:
        conn.rollback()
        current_app.logger.exception("Lỗi khi xác thực mã OTP.")
        return False, "Có lỗi xảy ra khi xác thực mã."

    finally:
        conn.close()
