
import os
import smtplib
import ssl
from dotenv import load_dotenv

load_dotenv()

email = os.getenv("MAIL_USERNAME")
password = os.getenv("MAIL_PASSWORD")

print("1. Kiểm tra cấu hình...")

if not email or not password:
    print("LỖI: Chưa đọc được Gmail hoặc mật khẩu ứng dụng từ .env")
    raise SystemExit

print("Đã đọc được Gmail:", email)
print("Đã đọc được mật khẩu ứng dụng.")

print("\n2. Kiểm tra kết nối SMTP_SSL cổng 465...")

try:
    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=20,
        context=context
    ) as server:

        print("Kết nối SSL thành công.")

        server.set_debuglevel(1)

        print("\n3. Đang xác thực Gmail...")

        server.login(email, password)

        print("\nĐĂNG NHẬP SMTP THÀNH CÔNG!")

except Exception as e:
    print("\nKIỂM TRA THẤT BẠI!")
    print("Loại lỗi:", type(e).__name__)
    print("Chi tiết:", str(e))
