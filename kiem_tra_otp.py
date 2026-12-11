
from app import create_app
from app.xac_thuc_email import gui_ma_xac_thuc

app = create_app()

with app.app_context():
    thanh_cong, thong_bao = gui_ma_xac_thuc(
        tai_khoan_id=11,
        email="buithithuhuong15102005@gmail.com"
    )

    print("KẾT QUẢ KIỂM TRA OTP")
    print("--------------------")
    print(thong_bao)

    if thanh_cong:
        print("Hãy kiểm tra hộp thư Gmail để nhận mã OTP.")
