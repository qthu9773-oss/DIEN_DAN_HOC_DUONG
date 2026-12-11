
import os
import psycopg
from dotenv import load_dotenv

# Đọc thông tin từ file .env ở thư mục gốc dự án
load_dotenv()


def ket_noi():
    try:
        conn = psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )
        return conn

    except Exception as e:
        print("Lỗi kết nối cơ sở dữ liệu:", e)
        return None
