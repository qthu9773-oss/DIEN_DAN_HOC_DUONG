
from flask_mail import Message
from app import create_app, mail

app = create_app()

with app.app_context():
    email_nhan = input("Nhập Gmail nhận email kiểm tra: ").strip()

    if not email_nhan:
        print("Bạn chưa nhập Gmail nhận.")
    else:
        try:
            msg = Message(
                subject="Kiểm tra gửi email - Diễn đàn học đường",
                recipients=[email_nhan],
                body=(
                    "Xin chào!\n\n"
                    "Đây là email kiểm tra chức năng gửi Gmail "
                    "của hệ thống Diễn đàn học đường trực tuyến.\n\n"
                    "Nếu nhận được email này, chức năng gửi email "
                    "đã hoạt động."
                )
            )

            mail.send(msg)
            print("GỬI EMAIL THÀNH CÔNG!")

        except Exception as e:
            print("GỬI EMAIL THẤT BẠI!")
            print("Chi tiết lỗi:", e)
