
from getpass import getpass

from app.auth import xac_thuc_dang_nhap


print("KIỂM TRA ĐĂNG NHẬP DIỄN ĐÀN")
print("-----------------------------")

thong_tin = input(
    "Nhập mã định danh hoặc Gmail: "
).strip()

mat_khau = getpass("Nhập mật khẩu: ")

thanh_cong, thong_bao, tai_khoan = xac_thuc_dang_nhap(
    thong_tin,
    mat_khau
)

print("\nKẾT QUẢ")
print("-----------------------------")
print(thong_bao)

if thanh_cong:
    print("Mã tài khoản:", tai_khoan["tai_khoan_id"])
    print("Họ tên:", tai_khoan["ho_ten"])
    print("Vai trò:", tai_khoan["vai_tro"])
    print("Mã định danh:", tai_khoan["ma_dinh_danh"])
