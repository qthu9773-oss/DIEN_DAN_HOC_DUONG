from app.quan_ly_binh_luan_db import QuanLyBinhLuanDB
import re

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    jsonify
)

from app.ket_noi_db import ket_noi
from app.auth import xac_thuc_dang_nhap

from app.xac_thuc_email import (
    gui_ma_xac_thuc,
    xac_nhan_ma_xac_thuc
)

from app.xu_ly_noi_dung_db import XuLyNoiDungDB
from app.tao_mat_khau import tao_mat_khau as tao_mat_khau_service
from app.quan_ly_tai_khoan_db import QuanLyTaiKhoanDB
from app.quan_ly_tu_khoa_db import QuanLyTuKhoaDB
from app.quan_ly_bai_viet_db import QuanLyBaiVietDB
from app.quan_ly_chuyen_muc_db import QuanLyChuyenMucDB
from app.quan_ly_tin_nhan_db import QuanLyTinNhanDB

main = Blueprint("main", __name__)

# ==========================================
# KHỞI TẠO CÁC ĐỐI TƯỢNG QUẢN LÝ
# ==========================================

quan_ly_tai_khoan_db = QuanLyTaiKhoanDB()
quan_ly_tu_khoa_db = QuanLyTuKhoaDB()
quan_ly_bai_viet_db = QuanLyBaiVietDB()
quan_ly_chuyen_muc_db = QuanLyChuyenMucDB()
xu_ly_noi_dung_db = XuLyNoiDungDB()
quan_ly_binh_luan_db = QuanLyBinhLuanDB()
quan_ly_tin_nhan_db = QuanLyTinNhanDB()


# ==========================================
# BỘ ĐẾM TIN NHẮN CHƯA ĐỌC TOÀN HỆ THỐNG
# ==========================================

@main.app_context_processor
def cung_cap_so_tin_nhan_chua_doc():

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        return {
            "so_tin_nhan_chua_doc": 0
        }

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        so_tin_nhan_chua_doc = (
            quan_ly_tin_nhan_db.dem_tin_nhan_chua_doc(
                tai_khoan_id
            )
        )

        return {
            "so_tin_nhan_chua_doc": so_tin_nhan_chua_doc
        }

    except Exception as e:
        print("LOI DEM TIN NHAN CHUA DOC:", repr(e))

        return {
            "so_tin_nhan_chua_doc": 0
        }

# ==========================================
# KIỂM TRA QUYỀN QUẢN TRỊ
# ==========================================

def kiem_tra_quyen_quan_tri():

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để tiếp tục.", "error")
        return False

    if tai_khoan.get("vai_tro") != "quan_tri":
        flash("Bạn không có quyền truy cập chức năng này.", "error")
        return False

    return True



# ==========================================
# QUẢN LÝ CHUYÊN MỤC - US06
# ==========================================

@main.route("/quan-ly-chuyen-muc", methods=["GET"])
def quan_ly_chuyen_muc():

    print("\n========== DEBUG QUAN LY CHUYEN MUC ==========")
    print("DEBUG 0: DA TRUY CAP ROUTE")

    # Kiểm tra quyền quản trị
    tai_khoan = session.get("tai_khoan")
    print("DEBUG 1: TAI KHOAN:", tai_khoan)

    if not kiem_tra_quyen_quan_tri():
        print("DEBUG 2: KHONG CO QUYEN QUAN TRI")
        return redirect(url_for("main.dang_nhap"))

    print("DEBUG 2: DA XAC NHAN QUYEN QUAN TRI")

    try:
        # Lấy danh sách chuyên mục
        print("DEBUG 3: BAT DAU LAY DANH SACH")

        danh_sach = quan_ly_chuyen_muc_db.xem_danh_sach()

        print("DEBUG 4: LAY DANH SACH THANH CONG")
        print("DEBUG 5: SO LUONG CHUYEN MUC:", len(danh_sach))
        print("DEBUG 6: DU LIEU:", danh_sach)

        # Hiển thị trang quản lý
        print("DEBUG 7: BAT DAU RENDER TEMPLATE")

        ket_qua = render_template(
            "quan_ly_chuyen_muc.html",
            danh_sach=danh_sach
        )

        print("DEBUG 8: RENDER TEMPLATE THANH CONG")
        print("============================================\n")

        return ket_qua

    except Exception as e:
        print("\n========== LOI QUAN LY CHUYEN MUC ==========")
        print("LOAI LOI:", type(e).__name__)
        print("NOI DUNG LOI:", repr(e))
        import traceback
        traceback.print_exc()
        print("============================================\n")

        flash(
            "Không thể tải danh sách chuyên mục.",
            "error"
        )

        return redirect(url_for("main.trang_chu"))


# 2. THÊM CHUYÊN MỤC
# ==========================================
# THÊM CHUYÊN MỤC - QUẢN TRỊ VIÊN
# ==========================================

@main.route("/quan-ly-chuyen-muc/them", methods=["POST"])
def them_chuyen_muc():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.trang_chu"))

    ten_chuyen_muc = request.form.get(
        "ten_chuyen_muc", ""
    ).strip()

    mo_ta = request.form.get(
        "mo_ta", ""
    ).strip()

    tai_khoan = session.get("tai_khoan", {})
    nguoi_tao_id = tai_khoan.get("tai_khoan_id")

    try:
        quan_ly_chuyen_muc_db.them_chuyen_muc(
            ten_chuyen_muc,
            mo_ta,
            nguoi_tao_id,
            trang_thai="hoat_dong"
        )

        flash(
            "Thêm chuyên mục thành công! "
            "Chuyên mục đã được kích hoạt và hiển thị trên diễn đàn.",
            "success"
        )

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI THEM CHUYEN MUC:", repr(e))
        flash(
            "Không thể thêm chuyên mục. Vui lòng thử lại.",
            "error"
        )

    return redirect(url_for("main.quan_ly_chuyen_muc"))


# ==========================================
# 3. SỬA CHUYÊN MỤC - QUẢN TRỊ VIÊN
# ==========================================

@main.route("/quan-ly-chuyen-muc/sua", methods=["POST"])
def sua_chuyen_muc():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    try:
        chuyen_muc_id = request.form.get(
            "chuyen_muc_id", type=int
        )

        ten_moi = request.form.get(
            "ten_chuyen_muc", ""
        ).strip()

        mo_ta_moi = request.form.get(
            "mo_ta", ""
        ).strip()

        quan_ly_chuyen_muc_db.sua_chuyen_muc(
            chuyen_muc_id,
            ten_moi,
            mo_ta_moi
        )

        flash(
            "Cập nhật chuyên mục thành công.",
            "success"
        )

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI SUA CHUYEN MUC:", repr(e))
        flash(
            "Không thể cập nhật chuyên mục. Vui lòng thử lại.",
            "error"
        )

    return redirect(url_for("main.quan_ly_chuyen_muc"))




# 4. DUYỆT CHUYÊN MỤC

@main.route("/quan-ly-chuyen-muc/<int:chuyen_muc_id>/duyet", methods=["POST"])
def duyet_chuyen_muc(chuyen_muc_id):

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    try:
        quan_ly_chuyen_muc_db.duyet_chuyen_muc(
            chuyen_muc_id
        )

        flash("Đã duyệt chuyên mục thành công.", "success")

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI DUYET CHUYEN MUC:", repr(e))
        flash("Không thể duyệt chuyên mục.", "error")

    return redirect(url_for("main.quan_ly_chuyen_muc"))


# 5. TỪ CHỐI CHUYÊN MỤC

@main.route("/quan-ly-chuyen-muc/<int:chuyen_muc_id>/tu-choi", methods=["POST"])
def tu_choi_chuyen_muc(chuyen_muc_id):

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    try:
        quan_ly_chuyen_muc_db.tu_choi_chuyen_muc(
            chuyen_muc_id
        )

        flash("Đã từ chối chuyên mục.", "success")

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI TU CHOI CHUYEN MUC:", repr(e))
        flash("Không thể từ chối chuyên mục.", "error")

    return redirect(url_for("main.quan_ly_chuyen_muc"))



# ==========================================
# HỌC SINH ĐỀ XUẤT CHUYÊN MỤC - US07
# ==========================================

@main.route("/de-xuat-chuyen-muc", methods=["GET", "POST"])
def de_xuat_chuyen_muc():

    tai_khoan = session.get("tai_khoan")

    # Kiểm tra đăng nhập
    if not tai_khoan:
        flash(
            "Vui lòng đăng nhập để đề xuất chuyên mục.",
            "error"
        )
        return redirect(url_for("main.dang_nhap"))

    # Chỉ học sinh được đề xuất chuyên mục
    if tai_khoan.get("vai_tro") != "hoc_sinh":
        flash(
            "Chức năng này chỉ dành cho học sinh.",
            "error"
        )
        return redirect(url_for("main.trang_chu"))

    if request.method == "POST":

        ten_chuyen_muc = request.form.get(
            "ten_chuyen_muc", ""
        ).strip()

        mo_ta = request.form.get(
            "mo_ta", ""
        ).strip()

        if not ten_chuyen_muc:
            flash(
                "Vui lòng nhập tên chuyên mục muốn đề xuất.",
                "error"
            )
            return render_template("de_xuat_chuyen_muc.html")

        try:
            nguoi_tao_id = int(
                tai_khoan.get("tai_khoan_id")
            )

            quan_ly_chuyen_muc_db.them_chuyen_muc(
                ten_chuyen_muc,
                mo_ta,
                nguoi_tao_id
            )

            flash(
                "Đề xuất chuyên mục thành công! "
                "Vui lòng chờ quản trị viên xét duyệt.",
                "success"
            )

            return redirect(
                url_for("main.de_xuat_chuyen_muc")
            )

        except ValueError as e:
            flash(str(e), "error")

        except Exception as e:
            print("LOI DE XUAT CHUYEN MUC:", repr(e))
            flash(
                "Không thể gửi đề xuất chuyên mục. "
                "Vui lòng thử lại.",
                "error"
            )

    return render_template("de_xuat_chuyen_muc.html")




# ==========================================
# QUẢN LÝ TÀI KHOẢN - US12
# ==========================================

@main.route("/quan-ly-tai-khoan")
def quan_ly_tai_khoan():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    tu_khoa = request.args.get("tu_khoa", "").strip()

    try:
        if tu_khoa:
            danh_sach = quan_ly_tai_khoan_db.tim_kiem_tai_khoan(
                tu_khoa
            )
        else:
            danh_sach = quan_ly_tai_khoan_db.xem_danh_sach()

        return render_template(
            "quan_ly_tai_khoan.html",
            danh_sach=danh_sach,
            tu_khoa=tu_khoa
        )

    except Exception as e:
        print("LOI QUAN LY TAI KHOAN:", repr(e))
        flash("Không thể tải danh sách tài khoản.", "error")
        return redirect(url_for("main.trang_chu"))


@main.route("/quan-ly-tai-khoan/<int:tai_khoan_id>")
def chi_tiet_tai_khoan(tai_khoan_id):

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    try:
        tai_khoan = quan_ly_tai_khoan_db.xem_chi_tiet(
            tai_khoan_id
        )

        if tai_khoan is None:
            flash("Không tìm thấy tài khoản.", "error")
            return redirect(url_for("main.quan_ly_tai_khoan"))

        return render_template(
            "chi_tiet_tai_khoan.html",
            tai_khoan=tai_khoan
        )

    except Exception as e:
        print("LOI CHI TIET TAI KHOAN:", repr(e))
        flash("Không thể xem chi tiết tài khoản.", "error")
        return redirect(url_for("main.quan_ly_tai_khoan"))


@main.route(
    "/quan-ly-tai-khoan/<int:tai_khoan_id>/doi-trang-thai",
    methods=["POST"]
)
def doi_trang_thai_tai_khoan(tai_khoan_id):

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    tai_khoan_dang_nhap = session.get("tai_khoan", {})

    if tai_khoan_dang_nhap.get("tai_khoan_id") == tai_khoan_id:
        flash("Không thể tự khóa tài khoản đang đăng nhập.", "error")
        return redirect(
            url_for(
                "main.chi_tiet_tai_khoan",
                tai_khoan_id=tai_khoan_id
            )
        )

    trang_thai_moi = request.form.get("trang_thai_moi", "")

    if trang_thai_moi not in ("khoa", "hoat_dong"):
        flash("Trạng thái yêu cầu không hợp lệ.", "error")
        return redirect(
            url_for(
                "main.chi_tiet_tai_khoan",
                tai_khoan_id=tai_khoan_id
            )
        )

    try:
        tai_khoan = quan_ly_tai_khoan_db.xem_chi_tiet(
            tai_khoan_id
        )

        if tai_khoan is None:
            flash("Không tìm thấy tài khoản.", "error")
            return redirect(url_for("main.quan_ly_tai_khoan"))

        if tai_khoan[5] not in ("khoa", "hoat_dong"):
            flash(
                "Chỉ tài khoản đang hoạt động hoặc bị khóa "
                "mới được thay đổi trạng thái theo chức năng này.",
                "error"
            )
            return redirect(
                url_for(
                    "main.chi_tiet_tai_khoan",
                    tai_khoan_id=tai_khoan_id
                )
            )

        quan_ly_tai_khoan_db.doi_trang_thai(
            tai_khoan_id,
            trang_thai_moi
        )

        flash("Cập nhật trạng thái tài khoản thành công.", "success")

    except Exception as e:
        print("LOI DOI TRANG THAI TAI KHOAN:", repr(e))
        flash("Không thể cập nhật trạng thái tài khoản.", "error")

    return redirect(
        url_for(
            "main.chi_tiet_tai_khoan",
            tai_khoan_id=tai_khoan_id
        )
    )


@main.route(
    "/quan-ly-tai-khoan/<int:tai_khoan_id>/cap-nhat-ma",
    methods=["POST"]
)
def cap_nhat_ma_dinh_danh(tai_khoan_id):

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    ma_moi = request.form.get("ma_moi", "").strip()
    if len(ma_moi) > 30:
        flash(
            "Mã định danh không được vượt quá 30 ký tự.",
            "error"
        )
        return redirect(
            url_for(
                "main.chi_tiet_tai_khoan",
                tai_khoan_id=tai_khoan_id
            )
        )

    
    if not ma_moi:
        flash("Mã định danh không được để trống.", "error")
        return redirect(
            url_for(
                "main.chi_tiet_tai_khoan",
                tai_khoan_id=tai_khoan_id
            )
        )

    try:
        quan_ly_tai_khoan_db.cap_nhat_ma_dinh_danh(
            tai_khoan_id,
            ma_moi
        )

        flash("Cập nhật mã định danh thành công.", "success")

    except Exception as e:
        print("LOI CAP NHAT MA DINH DANH:", repr(e))
        flash(
            "Không thể cập nhật mã định danh. "
            "Mã mới có thể đã được sử dụng.",
            "error"
        )

    return redirect(
        url_for(
            "main.chi_tiet_tai_khoan",
            tai_khoan_id=tai_khoan_id
        )
    )


# ==========================================
# CẬP NHẬT HỌ TÊN HỌC SINH
# ==========================================

@main.route(
    "/quan-ly-tai-khoan/<int:tai_khoan_id>/cap-nhat-ho-ten",
    methods=["POST"]
)
def cap_nhat_ho_ten_hoc_sinh(tai_khoan_id):

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    ho_ten_moi = request.form.get(
        "ho_ten_moi", ""
    ).strip()

    try:
        quan_ly_tai_khoan_db.cap_nhat_ho_ten_hoc_sinh(
            tai_khoan_id,
            ho_ten_moi
        )

        flash(
            "Cập nhật họ tên học sinh thành công.",
            "success"
        )

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI CAP NHAT HO TEN HOC SINH:", repr(e))
        flash(
            "Không thể cập nhật họ tên học sinh. Vui lòng thử lại.",
            "error"
        )

    return redirect(
        url_for(
            "main.chi_tiet_tai_khoan",
            tai_khoan_id=tai_khoan_id
        )
    )


# ==========================================
# THÊM TÀI KHOẢN ĐỊNH DANH
# ==========================================

@main.route(
    "/quan-ly-tai-khoan/them",
    methods=["POST"]
)
def them_tai_khoan_dinh_danh():

    # 1. Kiểm tra quyền quản trị
    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    # 2. Lấy dữ liệu từ biểu mẫu
    ma_dinh_danh = request.form.get(
        "ma_dinh_danh", ""
    ).strip()

    ho_ten = request.form.get(
        "ho_ten", ""
    ).strip()

    vai_tro = request.form.get(
        "vai_tro", ""
    ).strip()

    # 3. Kiểm tra dữ liệu đầu vào
    if not ma_dinh_danh or not ho_ten or not vai_tro:
        flash(
            "Vui lòng nhập đầy đủ thông tin tài khoản.",
            "error"
        )
        return redirect(
            url_for("main.quan_ly_tai_khoan")
        )

    try:

        # 4. Gọi lớp xử lý cơ sở dữ liệu
        tai_khoan_id = (
            quan_ly_tai_khoan_db.them_tai_khoan_dinh_danh(
                ma_dinh_danh,
                ho_ten,
                vai_tro
            )
        )

        flash(
            f"Thêm tài khoản định danh thành công! "
            f"Mã tài khoản: {tai_khoan_id}.",
            "success"
        )

    except ValueError as e:

        flash(str(e), "error")

    except Exception as e:

        print(
            "LOI THEM TAI KHOAN DINH DANH:",
            repr(e)
        )

        flash(
            "Không thể thêm tài khoản. Vui lòng thử lại.",
            "error"
        )

    return redirect(
        url_for("main.quan_ly_tai_khoan")
    )

# ==========================================
# QUẢN LÝ TỪ KHÓA VI PHẠM - US08
# ==========================================

@main.route("/quan-ly-tu-khoa", methods=["GET"])
def quan_ly_tu_khoa():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    try:
        danh_sach = quan_ly_tu_khoa_db.xem_danh_sach()

        return render_template(
            "quan_ly_tu_khoa.html",
            danh_sach=danh_sach
        )

    except Exception as e:
        print("LOI QUAN LY TU KHOA:", repr(e))
        flash("Không thể tải danh sách từ khóa.", "error")
        return redirect(url_for("main.trang_chu"))


@main.route("/quan-ly-tu-khoa/them", methods=["POST"])
def them_tu_khoa():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    tu_khoa = request.form.get("tu_khoa", "").strip()

    if not tu_khoa:
        flash("Vui lòng nhập từ khóa.", "error")
        return redirect(url_for("main.quan_ly_tu_khoa"))

    tai_khoan = session.get("tai_khoan", {})
    nguoi_tao_id = tai_khoan.get("tai_khoan_id")

    try:
        quan_ly_tu_khoa_db.them_tu_khoa(
            tu_khoa,
            nguoi_tao_id
        )

        flash("Thêm từ khóa thành công.", "success")

    except Exception as e:
        print("LOI THEM TU KHOA:", repr(e))
        flash(
            "Không thể thêm từ khóa. "
            "Từ khóa có thể đã tồn tại.",
            "error"
        )

    return redirect(url_for("main.quan_ly_tu_khoa"))


@main.route("/quan-ly-tu-khoa/sua", methods=["POST"])
def sua_tu_khoa():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    tu_khoa_cu = request.form.get(
        "tu_khoa_cu", ""
    ).strip()

    tu_khoa_moi = request.form.get(
        "tu_khoa_moi", ""
    ).strip()

    try:
        quan_ly_tu_khoa_db.sua_tu_khoa(
            tu_khoa_cu,
            tu_khoa_moi
        )

        flash("Cập nhật từ khóa thành công.", "success")

    except Exception as e:
        print("LOI SUA TU KHOA:", repr(e))
        flash(str(e), "error")

    return redirect(url_for("main.quan_ly_tu_khoa"))


@main.route("/quan-ly-tu-khoa/xoa", methods=["POST"])
def xoa_tu_khoa():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    tu_khoa = request.form.get("tu_khoa", "").strip()

    try:
        quan_ly_tu_khoa_db.xoa_tu_khoa(tu_khoa)

        flash("Xóa từ khóa thành công.", "success")

    except Exception as e:
        print("LOI XOA TU KHOA:", repr(e))
        flash(str(e), "error")

    return redirect(url_for("main.quan_ly_tu_khoa"))


@main.route("/quan-ly-tu-khoa/doi-trang-thai", methods=["POST"])
def doi_trang_thai_tu_khoa():

    if not kiem_tra_quyen_quan_tri():
        return redirect(url_for("main.dang_nhap"))

    tu_khoa = request.form.get("tu_khoa", "").strip()

    try:
        trang_thai = quan_ly_tu_khoa_db.doi_trang_thai(
            tu_khoa
        )

        if trang_thai:
            flash("Đã kích hoạt từ khóa.", "success")
        else:
            flash("Đã vô hiệu hóa từ khóa.", "success")

    except Exception as e:
        print("LOI DOI TRANG THAI TU KHOA:", repr(e))
        flash(str(e), "error")

    return redirect(url_for("main.quan_ly_tu_khoa"))


# ==========================================
# TẠO BÀI VIẾT - US03
# ==========================================

@main.route("/tao-bai-viet", methods=["GET", "POST"])
def tao_bai_viet():

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để tạo bài viết.", "error")
        return redirect(url_for("main.dang_nhap"))

    if tai_khoan.get("vai_tro") not in ("hoc_sinh", "giao_vien"):
        flash("Bạn không có quyền tạo bài viết.", "error")
        return redirect(url_for("main.trang_chu"))

    try:
        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không thể kết nối cơ sở dữ liệu.")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT chuyen_muc_id, ten_chuyen_muc
                    FROM chuyen_muc
                    WHERE trang_thai = 'hoat_dong'
                    ORDER BY ten_chuyen_muc
                    """
                )

                danh_sach_chuyen_muc = cur.fetchall()

        finally:
            conn.close()

    except Exception as e:
        print("LOI LAY CHUYEN MUC:", repr(e))
        flash("Không thể tải danh sách chuyên mục.", "error")
        return redirect(url_for("main.trang_chu"))

    if not danh_sach_chuyen_muc:
        flash("Hiện chưa có chuyên mục nào đang hoạt động.", "error")
        return redirect(url_for("main.trang_chu"))

    if request.method == "POST":

        tieu_de = request.form.get("tieu_de", "").strip()
        noi_dung = request.form.get("noi_dung", "").strip()
        chuyen_muc_id = request.form.get("chuyen_muc_id", "").strip()

        if not tieu_de or not noi_dung or not chuyen_muc_id:
            flash("Vui lòng nhập đầy đủ thông tin bài viết.", "error")

            return render_template(
                "tao_bai_viet.html",
                danh_sach_chuyen_muc=danh_sach_chuyen_muc
            )

        try:
            chuyen_muc_id = int(chuyen_muc_id)
            tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

            thanh_cong, bai_viet_id, vi_pham = (
                xu_ly_noi_dung_db.tao_bai_viet(
                    tai_khoan_id,
                    chuyen_muc_id,
                    tieu_de,
                    noi_dung
                )
            )

            if not thanh_cong:
                flash(
                    "Bài viết chứa từ khóa không phù hợp: "
                    + ", ".join(vi_pham)
                    + ". Vui lòng chỉnh sửa nội dung.",
                    "error"
                )

                return render_template(
                    "tao_bai_viet.html",
                    danh_sach_chuyen_muc=danh_sach_chuyen_muc
                )

            flash("Đăng bài viết thành công!", "success")
            return redirect(url_for("main.trang_chu"))

        except ValueError as e:
            flash(str(e), "error")

        except Exception as e:
            print("LOI TAO BAI VIET:", repr(e))
            flash("Không thể đăng bài viết. Vui lòng thử lại.", "error")

    return render_template(
        "tao_bai_viet.html",
        danh_sach_chuyen_muc=danh_sach_chuyen_muc
    )


# ==========================================
# BÀI VIẾT CỦA TÔI - US03
# ==========================================

@main.route("/bai-viet-cua-toi", methods=["GET"])
def bai_viet_cua_toi():

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để xem bài viết của bạn.", "error")
        return redirect(url_for("main.dang_nhap"))

    if tai_khoan.get("vai_tro") not in ("hoc_sinh", "giao_vien"):
        flash("Bạn không có quyền truy cập chức năng này.", "error")
        return redirect(url_for("main.trang_chu"))

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        danh_sach_bai_viet = (
            quan_ly_bai_viet_db.lay_bai_viet_cua_tai_khoan(
                tai_khoan_id
            )
        )

        return render_template(
            "bai_viet_cua_toi.html",
            danh_sach_bai_viet=danh_sach_bai_viet
        )

    except Exception as e:
        print("LOI BAI VIET CUA TOI:", repr(e))
        flash("Không thể tải danh sách bài viết của bạn.", "error")
        return redirect(url_for("main.trang_chu"))


# ==========================================
# CHỈNH SỬA BÀI VIẾT - US03
# ==========================================

@main.route(
    "/bai-viet/<int:bai_viet_id>/chinh-sua",
    methods=["GET", "POST"]
)
def chinh_sua_bai_viet(bai_viet_id):

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để chỉnh sửa bài viết.", "error")
        return redirect(url_for("main.dang_nhap"))

    if tai_khoan.get("vai_tro") not in ("hoc_sinh", "giao_vien"):
        flash("Bạn không có quyền chỉnh sửa bài viết.", "error")
        return redirect(url_for("main.trang_chu"))

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        # Chỉ lấy bài viết nếu bài viết thuộc tài khoản đang đăng nhập
        bai_viet = (
            quan_ly_bai_viet_db.xem_chi_tiet_bai_viet_cua_tai_khoan(
                bai_viet_id,
                tai_khoan_id
            )
        )

        if bai_viet is None:
            flash(
                "Không tìm thấy bài viết hoặc bạn không có quyền chỉnh sửa.",
                "error"
            )
            return redirect(url_for("main.bai_viet_cua_toi"))

        # Lấy danh sách chuyên mục đang hoạt động
        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không thể kết nối cơ sở dữ liệu.")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT chuyen_muc_id, ten_chuyen_muc
                    FROM chuyen_muc
                    WHERE trang_thai = 'hoat_dong'
                    ORDER BY ten_chuyen_muc
                    """
                )

                danh_sach_chuyen_muc = cur.fetchall()

        finally:
            conn.close()

        if request.method == "POST":

            tieu_de = request.form.get("tieu_de", "").strip()
            noi_dung = request.form.get("noi_dung", "").strip()
            chuyen_muc_id = request.form.get(
                "chuyen_muc_id", ""
            ).strip()

            if not tieu_de or not noi_dung or not chuyen_muc_id:
                flash("Vui lòng nhập đầy đủ thông tin bài viết.", "error")

                return render_template(
                    "chinh_sua_bai_viet.html",
                    bai_viet=bai_viet,
                    danh_sach_chuyen_muc=danh_sach_chuyen_muc
                )

            try:
                chuyen_muc_id = int(chuyen_muc_id)

                thanh_cong, vi_pham = (
                    xu_ly_noi_dung_db.cap_nhat_bai_viet(
                        bai_viet_id,
                        tai_khoan_id,
                        chuyen_muc_id,
                        tieu_de,
                        noi_dung
                    )
                )

                if not thanh_cong:
                    flash(
                        "Bài viết chứa từ khóa không phù hợp: "
                        + ", ".join(vi_pham)
                        + ". Vui lòng chỉnh sửa nội dung.",
                        "error"
                    )

                    # Giữ lại dữ liệu người dùng vừa nhập
                    bai_viet = (
                        bai_viet[0],
                        bai_viet[1],
                        chuyen_muc_id,
                        tieu_de,
                        noi_dung
                    )

                    return render_template(
                        "chinh_sua_bai_viet.html",
                        bai_viet=bai_viet,
                        danh_sach_chuyen_muc=danh_sach_chuyen_muc
                    )

                if thanh_cong:
                    flash("Cập nhật bài viết thành công!", "success")
                    return redirect(url_for("main.bai_viet_cua_toi"))

                flash(
                    "Không thể cập nhật bài viết. "
                    "Bài viết có thể đã bị xóa hoặc bạn không có quyền sửa.",
                    "error"
                )

            except ValueError as e:
                flash(str(e), "error")

            except Exception as e:
                print("LOI CAP NHAT BAI VIET:", repr(e))
                flash("Không thể cập nhật bài viết. Vui lòng thử lại.", "error")

            return render_template(
                "chinh_sua_bai_viet.html",
                bai_viet=bai_viet,
                danh_sach_chuyen_muc=danh_sach_chuyen_muc
            )

        return render_template(
            "chinh_sua_bai_viet.html",
            bai_viet=bai_viet,
            danh_sach_chuyen_muc=danh_sach_chuyen_muc
        )

    except Exception as e:
        print("LOI MO TRANG CHINH SUA:", repr(e))
        flash("Không thể mở trang chỉnh sửa bài viết.", "error")
        return redirect(url_for("main.bai_viet_cua_toi"))


# ==========================================
# XÓA BÀI VIẾT - US03
# ==========================================

@main.route(
    "/bai-viet/<int:bai_viet_id>/xoa",
    methods=["POST"]
)
def xoa_bai_viet(bai_viet_id):

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để xóa bài viết.", "error")
        return redirect(url_for("main.dang_nhap"))

    if tai_khoan.get("vai_tro") not in ("hoc_sinh", "giao_vien"):
        flash("Bạn không có quyền xóa bài viết.", "error")
        return redirect(url_for("main.trang_chu"))

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        # Phương thức DB chỉ xóa khi đúng chủ sở hữu
        ket_qua = quan_ly_bai_viet_db.xoa_bai_viet(
            bai_viet_id,
            tai_khoan_id
        )

        if ket_qua:
            flash("Đã xóa bài viết thành công.", "success")
        else:
            flash(
                "Không tìm thấy bài viết hoặc bạn không có quyền xóa.",
                "error"
            )

    except Exception as e:
        print("LOI XOA BAI VIET:", repr(e))
        flash(
            "Không thể xóa bài viết. "
            "Có thể bài viết đang có dữ liệu liên quan.",
            "error"
        )

    return redirect(url_for("main.bai_viet_cua_toi"))


# ==========================================
# TRANG CHỦ - HIỂN THỊ BÀI VIẾT
# ==========================================

@main.route("/")
def trang_chu():

    tu_khoa = request.args.get("tu_khoa", "").strip()
    chuyen_muc_id = request.args.get("chuyen_muc_id", "").strip()

    try:
        if chuyen_muc_id:
            try:
                chuyen_muc_id = int(chuyen_muc_id)

                if chuyen_muc_id <= 0:
                    chuyen_muc_id = None

            except ValueError:
                chuyen_muc_id = None
                flash("Chuyên mục không hợp lệ.", "error")

        danh_sach_bai_viet = (
            quan_ly_bai_viet_db.lay_danh_sach_bai_viet(
                tu_khoa=tu_khoa or None,
                chuyen_muc_id=chuyen_muc_id
            )
        )

        print("DEBUG - SO BAI VIET:", len(danh_sach_bai_viet))
        print("DEBUG - DU LIEU BAI VIET:", danh_sach_bai_viet)

        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không thể kết nối cơ sở dữ liệu."
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT chuyen_muc_id, ten_chuyen_muc, mo_ta
                    FROM chuyen_muc
                    WHERE trang_thai = 'hoat_dong'
                    ORDER BY ten_chuyen_muc
                    """
                )

                danh_sach_chuyen_muc = cur.fetchall()

        finally:
            conn.close()

        print(
            "DEBUG - SO CHUYEN MUC:",
            len(danh_sach_chuyen_muc)
        )

        return render_template(
            "trang_chu.html",
            danh_sach_bai_viet=danh_sach_bai_viet,
            danh_sach_chuyen_muc=danh_sach_chuyen_muc,
            tu_khoa=tu_khoa,
            chuyen_muc_id=chuyen_muc_id
        )

    except Exception as e:

        print("LOI TRANG CHU:", repr(e))

        flash(
            "Lỗi tải trang chủ: " + str(e),
            "error"
        )

        return render_template(
            "trang_chu.html",
            danh_sach_bai_viet=[],
            danh_sach_chuyen_muc=[],
            tu_khoa=tu_khoa,
            chuyen_muc_id=chuyen_muc_id
        )


# =====================================================
# XEM CHI TIẾT BÀI VIẾT VÀ DANH SÁCH BÌNH LUẬN
# =====================================================

@main.route("/bai-viet/<int:bai_viet_id>")
def chi_tiet_bai_viet(bai_viet_id):

    try:
        bai_viet = quan_ly_bai_viet_db.xem_chi_tiet_bai_viet(
            bai_viet_id
        )

        if bai_viet is None:
            flash(
                "Bài viết không tồn tại hoặc không còn được hiển thị.",
                "error"
            )
            return redirect(url_for("main.trang_chu"))

        danh_sach_binh_luan = (
            quan_ly_binh_luan_db.lay_danh_sach_binh_luan(
                bai_viet_id
            )
        )

        return render_template(
            "chi_tiet_bai_viet.html",
            bai_viet=bai_viet,
            danh_sach_binh_luan=danh_sach_binh_luan
        )

    except Exception as e:
        print("LOI XEM CHI TIET BAI VIET:", repr(e))

        flash(
            "Đã xảy ra lỗi khi tải chi tiết bài viết.",
            "error"
        )

        return redirect(url_for("main.trang_chu"))

# =====================================================
# KIỂM TRA QUYỀN BÌNH LUẬN
# =====================================================

def kiem_tra_quyen_binh_luan():

    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash(
            "Vui lòng đăng nhập để sử dụng chức năng bình luận.",
            "error"
        )
        return None

    if tai_khoan.get("vai_tro") not in ("hoc_sinh", "giao_vien"):
        flash(
            "Bạn không có quyền sử dụng chức năng bình luận.",
            "error"
        )
        return None

    return tai_khoan


# =====================================================
# THÊM BÌNH LUẬN HOẶC TRẢ LỜI BÌNH LUẬN
# =====================================================

@main.route(
    "/bai-viet/<int:bai_viet_id>/binh-luan",
    methods=["POST"]
)
def them_binh_luan(bai_viet_id):

    tai_khoan = kiem_tra_quyen_binh_luan()

    if tai_khoan is None:
        return redirect(
            url_for(
                "main.chi_tiet_bai_viet",
                bai_viet_id=bai_viet_id
            )
        )

    noi_dung = request.form.get("noi_dung", "").strip()

    binh_luan_cha_id = request.form.get(
        "binh_luan_cha_id", ""
    ).strip()

    if not noi_dung:
        flash(
            "Vui lòng nhập nội dung bình luận.",
            "error"
        )
        return redirect(
            url_for(
                "main.chi_tiet_bai_viet",
                bai_viet_id=bai_viet_id
            )
        )

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        if binh_luan_cha_id:
            binh_luan_cha_id = int(binh_luan_cha_id)
        else:
            binh_luan_cha_id = None

        # Gọi lớp xử lý nội dung để kiểm tra từ khóa
        thanh_cong, binh_luan_id, vi_pham = (
            xu_ly_noi_dung_db.tao_binh_luan(
                bai_viet_id=bai_viet_id,
                tai_khoan_id=tai_khoan_id,
                noi_dung=noi_dung,
                binh_luan_cha_id=binh_luan_cha_id
            )
        )

        # Nếu phát hiện từ khóa vi phạm
        if not thanh_cong:
            flash(
                "Bình luận chứa từ khóa không phù hợp: "
                + ", ".join(vi_pham)
                + ". Vui lòng chỉnh sửa nội dung.",
                "error"
            )

        elif binh_luan_cha_id is None:
            flash(
                "Đăng bình luận thành công.",
                "success"
            )

        else:
            flash(
                "Trả lời bình luận thành công.",
                "success"
            )

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI THEM BINH LUAN:", repr(e))

        flash(
            "Không thể gửi bình luận. Vui lòng thử lại.",
            "error"
        )

    return redirect(
        url_for(
            "main.chi_tiet_bai_viet",
            bai_viet_id=bai_viet_id
        )
    )

# =====================================================
# CHỈNH SỬA BÌNH LUẬN
# =====================================================

@main.route(
    "/binh-luan/<int:binh_luan_id>/sua",
    methods=["POST"]
)
def sua_binh_luan(binh_luan_id):

    tai_khoan = kiem_tra_quyen_binh_luan()

    if tai_khoan is None:
        return redirect(url_for("main.trang_chu"))

    noi_dung = request.form.get("noi_dung", "").strip()

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        # Lấy bài viết chứa bình luận để quay lại đúng trang
        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không thể kết nối cơ sở dữ liệu."
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT bai_viet_id
                    FROM binh_luan
                    WHERE binh_luan_id = %s
                    """,
                    (binh_luan_id,)
                )

                ket_qua = cur.fetchone()

        finally:
            conn.close()

        if ket_qua is None:
            flash(
                "Bình luận không tồn tại.",
                "error"
            )
            return redirect(url_for("main.trang_chu"))

        bai_viet_id = ket_qua[0]

        # Gọi lớp xử lý nội dung để kiểm tra từ khóa
        thanh_cong, vi_pham = (
            xu_ly_noi_dung_db.cap_nhat_binh_luan(
                binh_luan_id,
                tai_khoan_id,
                noi_dung
            )
        )

        # Nếu phát hiện từ khóa vi phạm
        if vi_pham:
            flash(
                "Bình luận chứa từ khóa không phù hợp: "
                + ", ".join(vi_pham)
                + ". Vui lòng chỉnh sửa nội dung.",
                "error"
            )

        elif thanh_cong:
            flash(
                "Cập nhật bình luận thành công.",
                "success"
            )

        else:
            flash(
                "Không tìm thấy bình luận hoặc bạn không có quyền chỉnh sửa.",
                "error"
            )

        return redirect(
            url_for(
                "main.chi_tiet_bai_viet",
                bai_viet_id=bai_viet_id
            )
        )

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI SUA BINH LUAN:", repr(e))

        flash(
            "Không thể cập nhật bình luận.",
            "error"
        )

    return redirect(url_for("main.trang_chu"))

# =====================================================
# XÓA BÌNH LUẬN
# =====================================================

@main.route(
    "/binh-luan/<int:binh_luan_id>/xoa",
    methods=["POST"]
)
def xoa_binh_luan(binh_luan_id):

    tai_khoan = kiem_tra_quyen_binh_luan()

    if tai_khoan is None:
        return redirect(url_for("main.trang_chu"))

    try:
        tai_khoan_id = int(tai_khoan.get("tai_khoan_id"))

        # Lấy bài viết chứa bình luận
        conn = ket_noi()

        if conn is None:
            raise ConnectionError(
                "Không thể kết nối cơ sở dữ liệu."
            )

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT bai_viet_id
                    FROM binh_luan
                    WHERE binh_luan_id = %s
                    """,
                    (binh_luan_id,)
                )

                ket_qua = cur.fetchone()

        finally:
            conn.close()

        if ket_qua is None:
            flash(
                "Bình luận không tồn tại.",
                "error"
            )
            return redirect(url_for("main.trang_chu"))

        bai_viet_id = ket_qua[0]

        thanh_cong = quan_ly_binh_luan_db.xoa_binh_luan(
            binh_luan_id,
            tai_khoan_id
        )

        if thanh_cong:
            flash(
                "Đã xóa bình luận thành công.",
                "success"
            )
        else:
            flash(
                "Bạn không có quyền xóa bình luận này.",
                "error"
            )

        return redirect(
            url_for(
                "main.chi_tiet_bai_viet",
                bai_viet_id=bai_viet_id
            )
        )

    except Exception as e:
        print("LOI XOA BINH LUAN:", repr(e))

        flash(
            "Không thể xóa bình luận. Vui lòng thử lại.",
            "error"
        )

        return redirect(url_for("main.trang_chu"))



    
# ==========================================
# TÌM KIẾM BÀI VIẾT BẰNG AJAX
# ==========================================

@main.route("/tim-kiem-bai-viet", methods=["GET"])
def tim_kiem_bai_viet_ajax():

    tu_khoa = request.args.get("tu_khoa", "").strip()
    chuyen_muc_id = request.args.get("chuyen_muc_id", "").strip()

    if chuyen_muc_id:
        try:
            chuyen_muc_id = int(chuyen_muc_id)

            if chuyen_muc_id <= 0:
                return jsonify({
                    "thanh_cong": False,
                    "thong_bao": "Mã chuyên mục không hợp lệ."
                }), 400

        except (TypeError, ValueError):
            return jsonify({
                "thanh_cong": False,
                "thong_bao": "Mã chuyên mục không hợp lệ."
            }), 400

    else:
        chuyen_muc_id = None

    try:
        danh_sach_bai_viet = (
            quan_ly_bai_viet_db.lay_danh_sach_bai_viet(
                tu_khoa=tu_khoa or None,
                chuyen_muc_id=chuyen_muc_id
            )
        )

        ket_qua = []

        for bai_viet in danh_sach_bai_viet:

            ngay_dang = bai_viet[5]

            if hasattr(ngay_dang, "strftime"):
                ngay_dang = ngay_dang.strftime("%d/%m/%Y")

            elif ngay_dang is not None:
                ngay_dang = str(ngay_dang)

            else:
                ngay_dang = ""

            ket_qua.append({
                "bai_viet_id": bai_viet[0],
                "tieu_de": bai_viet[1] or "",
                "noi_dung": bai_viet[2] or "",
                "ho_ten": bai_viet[3] or "",
                "ten_chuyen_muc": bai_viet[4] or "",
                "ngay_dang": ngay_dang
            })

        return jsonify({
            "thanh_cong": True,
            "so_luong": len(ket_qua),
            "danh_sach_bai_viet": ket_qua
        })

    except Exception as e:

        print("LOI TIM KIEM AJAX:", repr(e))

        return jsonify({
            "thanh_cong": False,
            "thong_bao": (
                "Không thể tìm kiếm bài viết. "
                "Vui lòng thử lại."
            )
        }), 500


# ==========================================
# ĐĂNG KÝ TÀI KHOẢN
# ==========================================

@main.route("/dang-ky", methods=["GET", "POST"])
def dang_ky():

    if request.method == "POST":

        ma_dinh_danh = request.form.get(
            "ma_dinh_danh", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        if not ma_dinh_danh or not email:
            flash("Vui lòng nhập đầy đủ thông tin.", "error")
            return render_template("dang_ky.html")

        if not re.fullmatch(
            r"[a-zA-Z0-9._%+-]+@gmail\.com",
            email
        ):
            flash(
                "Vui lòng sử dụng địa chỉ Gmail hợp lệ.",
                "error"
            )
            return render_template("dang_ky.html")

        conn = ket_noi()

        if conn is None:
            flash(
                "Không thể kết nối cơ sở dữ liệu.",
                "error"
            )
            return render_template("dang_ky.html")

        try:
            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT tai_khoan_id, vai_tro, email, trang_thai
                    FROM tai_khoan
                    WHERE ma_dinh_danh = %s
                    FOR UPDATE
                    """,
                    (ma_dinh_danh,)
                )

                tai_khoan = cur.fetchone()

                if tai_khoan is None:
                    conn.rollback()
                    flash(
                        "Mã định danh không tồn tại trong hệ thống.",
                        "error"
                    )
                    return render_template("dang_ky.html")

                (
                    tai_khoan_id,
                    vai_tro,
                    email_cu,
                    trang_thai
                ) = tai_khoan

                if vai_tro == "quan_tri":
                    conn.rollback()
                    flash(
                        "Tài khoản quản trị không đăng ký tại đây.",
                        "error"
                    )
                    return render_template("dang_ky.html")

                if trang_thai == "khoa":
                    conn.rollback()
                    flash(
                        "Tài khoản đã bị khóa.",
                        "error"
                    )
                    return render_template("dang_ky.html")

                if trang_thai == "hoat_dong":
                    conn.rollback()
                    flash(
                        "Tài khoản đã được đăng ký và kích hoạt.",
                        "error"
                    )
                    return render_template("dang_ky.html")

                if trang_thai == "da_xac_thuc":
                    conn.rollback()
                    flash(
                        "Gmail đã được xác thực. "
                        "Vui lòng tiếp tục quy trình tạo mật khẩu "
                        "từ phiên đăng ký đã xác thực.",
                        "error"
                    )
                    return render_template("dang_ky.html")

                cur.execute(
                    """
                    SELECT tai_khoan_id
                    FROM tai_khoan
                    WHERE LOWER(email) = LOWER(%s)
                      AND tai_khoan_id <> %s
                    """,
                    (email, tai_khoan_id)
                )

                email_trung = cur.fetchone()

                if email_trung:
                    conn.rollback()
                    flash(
                        "Gmail này đã được sử dụng cho tài khoản khác.",
                        "error"
                    )
                    return render_template("dang_ky.html")

                if trang_thai == "cho_xac_thuc":

                    if email_cu and email_cu.lower() != email:
                        conn.rollback()
                        flash(
                            "Tài khoản đang chờ xác thực bằng "
                            "Gmail đã đăng ký trước đó.",
                            "error"
                        )
                        return render_template("dang_ky.html")

                else:

                    cur.execute(
                        """
                        UPDATE tai_khoan
                        SET email = %s,
                            trang_thai = 'cho_xac_thuc'
                        WHERE tai_khoan_id = %s
                        """,
                        (email, tai_khoan_id)
                    )

            conn.commit()

        except Exception as e:
            conn.rollback()
            print("LOI DANG KY:", repr(e))
            flash(
                "Có lỗi xảy ra khi đăng ký tài khoản.",
                "error"
            )
            return render_template("dang_ky.html")

        finally:
            conn.close()

        session["tai_khoan_dang_ky_id"] = tai_khoan_id

        thanh_cong, thong_bao = gui_ma_xac_thuc(
            tai_khoan_id,
            email
        )

        if not thanh_cong:
            flash(thong_bao, "error")
            return render_template("dang_ky.html")

        flash(thong_bao, "success")

        return redirect(url_for("main.xac_thuc_email"))

    return render_template("dang_ky.html")


# ==========================================
# XÁC THỰC OTP
# ==========================================

@main.route("/xac-thuc-email", methods=["GET", "POST"])
def xac_thuc_email():

    tai_khoan_id = session.get("tai_khoan_dang_ky_id")

    if not tai_khoan_id:
        flash(
            "Vui lòng thực hiện đăng ký trước.",
            "error"
        )
        return redirect(url_for("main.dang_ky"))

    if request.method == "POST":

        ma_otp = request.form.get(
            "ma_otp", ""
        ).strip()

        thanh_cong, thong_bao = xac_nhan_ma_xac_thuc(
            tai_khoan_id,
            ma_otp
        )

        if not thanh_cong:
            flash(thong_bao, "error")
            return render_template("xac_thuc_email.html")

        flash(thong_bao, "success")

        return redirect(url_for("main.tao_mat_khau"))

    return render_template("xac_thuc_email.html")


# ==========================================
# GỬI LẠI OTP
# ==========================================

@main.route("/gui-lai-otp")
def gui_lai_otp():

    tai_khoan_id = session.get("tai_khoan_dang_ky_id")

    if not tai_khoan_id:
        flash(
            "Phiên đăng ký không hợp lệ. Vui lòng đăng ký lại.",
            "error"
        )
        return redirect(url_for("main.dang_ky"))

    conn = ket_noi()

    if conn is None:
        flash(
            "Không thể kết nối cơ sở dữ liệu.",
            "error"
        )
        return redirect(url_for("main.xac_thuc_email"))

    try:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT email, trang_thai
                FROM tai_khoan
                WHERE tai_khoan_id = %s
                """,
                (tai_khoan_id,)
            )

            tai_khoan = cur.fetchone()

        if tai_khoan is None or tai_khoan[1] != "cho_xac_thuc":
            session.pop("tai_khoan_dang_ky_id", None)
            flash(
                "Không thể tiếp tục xác thực tài khoản.",
                "error"
            )
            return redirect(url_for("main.dang_ky"))

        email = tai_khoan[0]

    finally:
        conn.close()

    thanh_cong, thong_bao = gui_ma_xac_thuc(
        tai_khoan_id,
        email
    )

    flash(
        thong_bao,
        "success" if thanh_cong else "error"
    )

    return redirect(url_for("main.xac_thuc_email"))


# ==========================================
# TẠO MẬT KHẨU
# ==========================================

@main.route("/tao-mat-khau", methods=["GET", "POST"])
def tao_mat_khau():

    tai_khoan_id = session.get("tai_khoan_dang_ky_id")

    if not tai_khoan_id:
        flash(
            "Vui lòng xác thực Gmail trước.",
            "error"
        )
        return redirect(url_for("main.dang_ky"))

    if request.method == "POST":

        mat_khau = request.form.get(
            "mat_khau", ""
        )

        xac_nhan = request.form.get(
            "xac_nhan_mat_khau", ""
        )

        thanh_cong, thong_bao = tao_mat_khau_service(
            tai_khoan_id,
            mat_khau,
            xac_nhan
        )

        if not thanh_cong:
            flash(thong_bao, "error")
            return render_template("tao_mat_khau.html")

        session.pop("tai_khoan_dang_ky_id", None)

        flash(
            "Đăng ký hoàn tất. Bạn có thể đăng nhập.",
            "success"
        )

        return redirect(url_for("main.dang_nhap"))

    return render_template("tao_mat_khau.html")


# ==========================================
# ĐĂNG NHẬP
# ==========================================

@main.route("/dang-nhap", methods=["GET", "POST"])
def dang_nhap():

    if request.method == "POST":

        thong_tin = request.form.get(
            "thong_tin_dang_nhap", ""
        ).strip()

        mat_khau = request.form.get(
            "mat_khau", ""
        )

        thanh_cong, thong_bao, tai_khoan = xac_thuc_dang_nhap(
            thong_tin,
            mat_khau
        )

        if not thanh_cong:
            flash(thong_bao, "error")
            return render_template("dang_nhap.html")

        session.clear()
        session["tai_khoan"] = tai_khoan

        flash(
            "Đăng nhập thành công.",
            "success"
        )

        return redirect(url_for("main.trang_chu"))

    return render_template("dang_nhap.html")


# ==========================================
# ĐĂNG XUẤT
# ==========================================

@main.route("/dang-xuat")
def dang_xuat():

    session.clear()

    flash(
        "Bạn đã đăng xuất thành công.",
        "success"
    )

    return redirect(url_for("main.trang_chu"))

# ==========================================
# NHẮN TIN RIÊNG - US10
# ==========================================


@main.route("/tin-nhan", methods=["GET"])
def nhan_tin():

    # Kiểm tra đăng nhập
    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để sử dụng chức năng nhắn tin.", "error")
        return redirect(url_for("main.dang_nhap"))

    tai_khoan_id = tai_khoan.get("tai_khoan_id")

    try:
        tai_khoan_id = int(tai_khoan_id)

        # Lấy danh sách người đã trò chuyện
        danh_sach_goc = (
            quan_ly_tin_nhan_db.xem_danh_sach_nguoi_tro_chuyen(
                tai_khoan_id
            )
        )

        danh_sach_nguoi_tro_chuyen = []

        for dong in danh_sach_goc:

            nguoi_kia_id = dong[0]
            ho_ten = dong[1]

            # Lấy lịch sử để hiển thị tin nhắn cuối cùng
            lich_su = (
                quan_ly_tin_nhan_db.xem_lich_su_tin_nhan(
                    tai_khoan_id,
                    nguoi_kia_id
                )
            )

            tin_nhan_cuoi = ""

            if lich_su:
                tin_nhan_cuoi = lich_su[-1][3]

            danh_sach_nguoi_tro_chuyen.append({
                "tai_khoan_id": nguoi_kia_id,
                "ho_ten": ho_ten,
                "tin_nhan_cuoi": tin_nhan_cuoi
            })

        # ==========================================
        # LẤY DANH SÁCH THÀNH VIÊN CHƯA TỪNG TRÒ CHUYỆN
        # ==========================================

        cac_id_da_tro_chuyen = {
            nguoi["tai_khoan_id"]
            for nguoi in danh_sach_nguoi_tro_chuyen
        }

        conn = ket_noi()

        if conn is None:
            raise ConnectionError("Không kết nối được cơ sở dữ liệu")

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT tai_khoan_id, ho_ten
                    FROM tai_khoan
                    WHERE trang_thai = 'hoat_dong'
                      AND tai_khoan_id <> %s
                    ORDER BY ho_ten
                    """,
                    (tai_khoan_id,)
                )

                thanh_vien_goc = cur.fetchall()

        finally:
            conn.close()

        danh_sach_thanh_vien_moi = []

        for thanh_vien in thanh_vien_goc:

            thanh_vien_id = thanh_vien[0]

            # Chỉ lấy người chưa từng trò chuyện
            if thanh_vien_id not in cac_id_da_tro_chuyen:

                danh_sach_thanh_vien_moi.append({
                    "tai_khoan_id": thanh_vien_id,
                    "ho_ten": thanh_vien[1]
                })


        # Lấy ID người đang được chọn để trò chuyện
        nguoi_kia_id = request.args.get("nguoi_kia_id")

        nguoi_dang_tro_chuyen = None
        lich_su_tin_nhan = []

        if nguoi_kia_id:

            try:
                nguoi_kia_id = int(nguoi_kia_id)
            except (TypeError, ValueError):
                flash("Tài khoản người nhận không hợp lệ.", "error")
                return redirect(url_for("main.nhan_tin"))

            if nguoi_kia_id <= 0 or nguoi_kia_id == tai_khoan_id:
                flash("Không thể trò chuyện với tài khoản này.", "error")
                return redirect(url_for("main.nhan_tin"))

            # Kiểm tra người nhận có tồn tại và đang hoạt động
            conn = ket_noi()

            if conn is None:
                raise ConnectionError("Không kết nối được cơ sở dữ liệu")

            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT tai_khoan_id, ho_ten
                        FROM tai_khoan
                        WHERE tai_khoan_id = %s
                          AND trang_thai = 'hoat_dong'
                        """,
                        (nguoi_kia_id,)
                    )

                    nguoi_nhan = cur.fetchone()

            finally:
                conn.close()

            if nguoi_nhan is None:
                flash("Người nhận không tồn tại hoặc tài khoản chưa hoạt động.", "error")
                return redirect(url_for("main.nhan_tin"))

            nguoi_dang_tro_chuyen = {
                "tai_khoan_id": nguoi_nhan[0],
                "ho_ten": nguoi_nhan[1]
            }

            # Đánh dấu các tin nhắn người kia gửi cho mình là đã đọc
            quan_ly_tin_nhan_db.danh_dau_tin_nhan_da_doc(
                tai_khoan_id,
                nguoi_kia_id
            )

            # Lấy lịch sử tin nhắn giữa hai người
            lich_su_goc = (
                quan_ly_tin_nhan_db.xem_lich_su_tin_nhan(
                    tai_khoan_id,
                    nguoi_kia_id
                )
            )

            for dong in lich_su_goc:
                lich_su_tin_nhan.append({
                    "tin_nhan_id": dong[0],
                    "nguoi_gui_id": dong[1],
                    "nguoi_nhan_id": dong[2],
                    "noi_dung": dong[3],
                    "thoi_gian_gui": dong[4]
                })

            # Nếu đây là cuộc trò chuyện mới, thêm người nhận vào danh sách
            da_co_trong_danh_sach = any(
                nguoi["tai_khoan_id"] == nguoi_kia_id
                for nguoi in danh_sach_nguoi_tro_chuyen
            )

            if not da_co_trong_danh_sach:
                danh_sach_nguoi_tro_chuyen.append({
                    "tai_khoan_id": nguoi_kia_id,
                    "ho_ten": nguoi_nhan[1],
                    "tin_nhan_cuoi": ""
                })

        # Đếm tổng số tin nhắn chưa đọc sau khi cập nhật trạng thái
        so_tin_nhan_chua_doc = (
            quan_ly_tin_nhan_db.dem_tin_nhan_chua_doc(
                tai_khoan_id
            )
        )

        return render_template(
            "tin_nhan.html",
            danh_sach_nguoi_tro_chuyen=danh_sach_nguoi_tro_chuyen,
            danh_sach_thanh_vien_moi=danh_sach_thanh_vien_moi,
            nguoi_kia_id=nguoi_kia_id,
            nguoi_dang_tro_chuyen=nguoi_dang_tro_chuyen,
            lich_su_tin_nhan=lich_su_tin_nhan,
            tai_khoan_id=tai_khoan_id,
            so_tin_nhan_chua_doc=so_tin_nhan_chua_doc
        )

    except Exception as e:
        print("LOI NHAN TIN:", repr(e))
        flash("Không thể tải chức năng nhắn tin.", "error")
        return redirect(url_for("main.trang_chu"))


# ==========================================
# GỬI TIN NHẮN - US10
# ==========================================

@main.route("/tin-nhan/gui", methods=["POST"])
def gui_tin_nhan():

    # Kiểm tra đăng nhập
    tai_khoan = session.get("tai_khoan")

    if not tai_khoan:
        flash("Vui lòng đăng nhập để gửi tin nhắn.", "error")
        return redirect(url_for("main.dang_nhap"))

    tai_khoan_id = tai_khoan.get("tai_khoan_id")

    try:
        tai_khoan_id = int(tai_khoan_id)

        nguoi_nhan_id = request.form.get("nguoi_nhan_id", "").strip()
        noi_dung = request.form.get("noi_dung", "").strip()

        if not nguoi_nhan_id:
            flash("Vui lòng chọn người nhận.", "error")
            return redirect(url_for("main.nhan_tin"))

        try:
            nguoi_nhan_id = int(nguoi_nhan_id)
        except ValueError:
            flash("ID người nhận không hợp lệ.", "error")
            return redirect(url_for("main.nhan_tin"))

        # Gửi tin nhắn thông qua lớp xử lý cơ sở dữ liệu
        quan_ly_tin_nhan_db.gui_tin_nhan(
            tai_khoan_id,
            nguoi_nhan_id,
            noi_dung
        )

        flash("Gửi tin nhắn thành công.", "success")

    except ValueError as e:
        flash(str(e), "error")

    except Exception as e:
        print("LOI GUI TIN NHAN:", repr(e))
        flash("Không thể gửi tin nhắn. Vui lòng thử lại.", "error")

        nguoi_nhan_id = request.form.get("nguoi_nhan_id", "")

        return redirect(
            url_for(
                "main.nhan_tin",
                nguoi_kia_id=nguoi_nhan_id
            )
        )

    return redirect(
        url_for(
            "main.nhan_tin",
            nguoi_kia_id=nguoi_nhan_id
        )
    )