# EduForum – Diễn đàn học đường

EduForum là hệ thống diễn đàn trực tuyến dành cho học sinh THPT và giáo viên. Hệ thống hỗ trợ đăng bài, bình luận, trao đổi tin nhắn, quản lý chuyên mục, từ khóa và tài khoản.

## 1. Công nghệ sử dụng

- Python
- Flask
- PostgreSQL
- psycopg
- HTML, CSS, JavaScript

## 2. Yêu cầu cài đặt

Trước khi chạy dự án, cần cài đặt:

- Python (khuyến nghị Python 3.13).
- PostgreSQL.
- Git.

## 3. Tải mã nguồn

Mở PowerShell tại thư mục muốn lưu dự án và chạy:

```powershell
git clone https://github.com/qthu9773-oss/DIEN_DAN_HOC_DUONG.git
cd DIEN_DAN_HOC_DUONG
```

## 4. Tạo môi trường Python

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Nếu PowerShell không cho phép kích hoạt môi trường, chạy:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 5. Cài đặt thư viện

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 6. Tạo và cấu hình file môi trường

Tạo file `.env` từ file mẫu:

```powershell
Copy-Item .env.example .env
```

Mở file `.env` và thay các giá trị mẫu bằng thông tin của máy tính đang cài đặt.

Các biến cần cấu hình:

- DB_HOST: địa chỉ máy chủ PostgreSQL.
- DB_PORT: cổng PostgreSQL.
- DB_NAME: tên cơ sở dữ liệu.
- DB_USER: tài khoản PostgreSQL.
- DB_PASSWORD: mật khẩu PostgreSQL.
- MAIL_SERVER: máy chủ gửi email.
- MAIL_PORT: cổng gửi email.
- MAIL_USE_TLS: cấu hình TLS.
- MAIL_USE_SSL: cấu hình SSL.
- MAIL_USERNAME: Gmail gửi mã OTP.
- MAIL_PASSWORD: mật khẩu ứng dụng Gmail.
- MAIL_DEFAULT_SENDER: địa chỉ email gửi.
- SECRET_KEY: khóa bí mật của ứng dụng Flask.

Lưu ý:
- Không sử dụng mật khẩu Gmail thông thường. Hãy tạo mật khẩu ứng dụng Gmail nếu sử dụng SMTP Gmail.
- SECRET_KEY cần được thay bằng một chuỗi ngẫu nhiên riêng.
- Không chia sẻ file `.env` hoặc tải file này lên GitHub.

## 7. Tạo cơ sở dữ liệu PostgreSQL

Mở PowerShell và đăng nhập PostgreSQL:

```powershell
psql -U postgres -h localhost -p 5432 -d postgres
```

Tạo cơ sở dữ liệu:

```sql
CREATE DATABASE dien_dan_hoc_duong;
```

Thoát PostgreSQL:

```sql
\q
```

## 8. Khởi tạo cấu trúc cơ sở dữ liệu

Đảm bảo đang ở thư mục gốc dự án `DIEN_DAN_HOC_DUONG`.

Chạy lệnh:

```powershell
psql -U postgres -h localhost -p 5432 -d dien_dan_hoc_duong -v ON_ERROR_STOP=1 -f database_schema.sql
```

Sau đó tạo tài khoản quản trị ban đầu:

```powershell
psql -U postgres -h localhost -p 5432 -d dien_dan_hoc_duong -v ON_ERROR_STOP=1 -f database_qtv.sql
```

Hai file SQL cần được thực hiện theo đúng thứ tự trên.

## 9. Khởi tạo tài khoản quản trị

Chạy:

```powershell
python khoi_tao_quan_tri.py
```

Chương trình sẽ hướng dẫn:

1. Nhập Gmail quản trị.
2. Nhận mã OTP qua Gmail.
3. Nhập mã OTP để xác thực.
4. Tạo mật khẩu quản trị mới.

Sau khi hoàn tất, có thể đăng nhập bằng mã định danh `ADMIN_TEST` hoặc Gmail đã xác thực.

## 10. Chạy ứng dụng

Chạy lệnh:

```powershell
python run.py
```

Mở trình duyệt và truy cập:

http://127.0.0.1:5000

## 11. Cập nhật mã nguồn

Khi có phiên bản mới trên GitHub, có thể cập nhật bằng:

```powershell
git pull origin main
```

## 12. Lưu ý

- Mỗi người sử dụng cần tự tạo cơ sở dữ liệu PostgreSQL riêng.
- Mỗi người cần tự cấu hình file `.env`.
- Gmail gửi OTP phải được cấu hình đúng và có quyền gửi email qua SMTP.
- Không sử dụng chung mật khẩu PostgreSQL, Gmail hoặc SECRET_KEY với người phát triển.
- `database_schema.sql` chứa cấu trúc bảng; `database_qtv.sql` tạo tài khoản quản trị ban đầu.
- Dự án hiện sử dụng cấu hình Flask phục vụ môi trường phát triển. Không triển khai trực tiếp chế độ debug ra môi trường Internet công khai.

---
EduForum – Diễn đàn học đường
