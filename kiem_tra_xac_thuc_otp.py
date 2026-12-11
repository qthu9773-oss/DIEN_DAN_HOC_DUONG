
from app import create_app
from app.xac_thuc_email import xac_nhan_ma_xac_thuc

app = create_app()

with app.app_context():
    ma_otp = input("Nhập mã OTP nhận được trong Gmail: ").strip()

    thanh_cong, thong_bao = xac_nhan_ma_xac_thuc(
        tai_khoan_id=11,
        ma_otp=ma_otp
    )

    print("\nKẾT QUẢ XÁC THỰC")
    print("--------------------")
    print(thong_bao)
