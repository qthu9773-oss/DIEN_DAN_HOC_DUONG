 **EduForum – Diễn đàn học đường**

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

Tìm file .env.example, sao chép file này và đổi tên file thành: .env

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

**Hướng dẫn điền từng thông tin**
- DB_HOST:	localhost
- DB_PORT:	5432 
- DB_NAME: dien_dan_hoc_duong
- DB_USER: postgres
- DB_PASSWORD:	Mật khẩu PostgreSQL của bạn
- MAIL_SERVER: smtp.gmail.com
- MAIL_PORT: 465
- MAIL_USE_TLS: False
- MAIL_USE_SSL: True
- MAIL_USERNAME:	Gmail của người nhận
- MAIL_PASSWORD:	Mật khẩu ứng dụng Gmail
- MAIL_DEFAULT_SENDER:	Gmail của người nhận
- SECRET_KEY:	Tự tạo một chuỗi bí mật riêng

**Cách tạo mật khẩu ứng dụng Gmail**
Người nhận cần:
- Đăng nhập Gmail.

- Bật xác minh 2 bước cho tài khoản Google.

- Truy cập Google App Passwords.

- Tạo mật khẩu ứng dụng.

- Sao chép mật khẩu được cấp và điền vào MAIL_PASSWORD.

Lưu ý: Đây là mật khẩu ứng dụng, không phải mật khẩu đăng nhập Gmail thông thường.

**Tạo SECRET_KEY riêng**
Người nhận mở PowerShell và chạy:python -c "import secrets; print(secrets.token_hex(32))"
Sao chép chuỗi kết quả và điền vào: SECRET_KEY=chuoi_vua_tao

**Kiểm tra sau khi chỉnh sửa**
python -c "from app.ket_noi_db import ket_noi; conn = ket_noi(); print('KET NOI DATABASE THANH CONG' if conn else 'KET NOI DATABASE THAT BAI'); conn and conn.close()"
Nếu hiện KET NOI DATABASE THANH CONG là thông tin PostgreSQL đã chính xác.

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

## Khắc phục lỗi xác thực mật khẩu PostgreSQL

Áp dụng khi đăng nhập PostgreSQL gặp lỗi `password authentication failed for user "postgres"` dù đã nhập mật khẩu.

**Bước 1. Tạm thời chuyển phương thức xác thực sang `trust`**

Mở PowerShell bằng quyền Administrator, sau đó mở file cấu hình:

```powershell
notepad "C:\Program Files\PostgreSQL\19\data\pg_hba.conf"
```

Tìm và thay đổi hai dòng IPv4, IPv6:

```conf
host    all    postgres    127.0.0.1/32    trust
host    all    postgres    ::1/128         trust
```

Lưu file bằng `Ctrl + S`.

**Bước 2. Khởi động lại PostgreSQL**

```powershell
Restart-Service postgresql-x64-19
```

**Bước 3. Đăng nhập và đặt lại mật khẩu**

```powershell
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -h 127.0.0.1 -p 5432 -d postgres
```

Khi xuất hiện dấu nhắc `postgres=#`, thực hiện:

```sql
\password postgres
```

Nhập mật khẩu mới hai lần theo yêu cầu.

**Bước 4. Khôi phục xác thực bảo mật**

Thoát PostgreSQL:

```sql
\q
```

Mở lại file `pg_hba.conf` và khôi phục hai dòng:

```conf
host    all    all    127.0.0.1/32    scram-sha-256
host    all    all    ::1/128         scram-sha-256
```

Lưu file và khởi động lại dịch vụ:

```powershell
Restart-Service postgresql-x64-19
```

**Bước 5. Kiểm tra kết nối**

```powershell
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -h 127.0.0.1 -p 5432 -d postgres
```

Nhập mật khẩu mới. Nếu đăng nhập thành công và xuất hiện `postgres=#` thì quá trình khắc phục đã hoàn tất.

**Lưu ý:** Chỉ sử dụng `trust` tạm thời trong quá trình đặt lại mật khẩu. Phải khôi phục `scram-sha-256` ngay sau đó để đảm bảo an toàn cho PostgreSQL.

## 8. Khởi tạo cấu trúc cơ sở dữ liệu

Đảm bảo đang ở thư mục gốc dự án `DIEN_DAN_HOC_DUONG`.

Chạy lệnh:

```powershell
psql -U postgres -h localhost -p 5432 -d dien_dan_hoc_duong -W -v ON_ERROR_STOP=1 -f database_schema.sql
```

Sau đó tạo tài khoản quản trị ban đầu:

```powershell
psql -U postgres -h localhost -p 5432 -d dien_dan_hoc_duong -W -v ON_ERROR_STOP=1 -f database_qtv.sql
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
