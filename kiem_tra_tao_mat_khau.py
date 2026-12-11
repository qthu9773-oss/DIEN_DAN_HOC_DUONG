
from getpass import getpass

from app.tao_mat_khau import tao_mat_khau

tai_khoan_id = 11

mat_khau = getpass("Nhập mật khẩu mới (ít nhất 8 ký tự): ")
xac_nhan = getpass("Nhập lại mật khẩu: ")

thanh_cong, thong_bao = tao_mat_khau(
    tai_khoan_id,
    mat_khau,
    xac_nhan
)

print("\nKẾT QUẢ TẠO MẬT KHẨU")
print("--------------------------")
print(thong_bao)
