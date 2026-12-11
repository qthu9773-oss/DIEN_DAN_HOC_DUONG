INSERT INTO public.tai_khoan (
    ma_dinh_danh,
    ho_ten,
    vai_tro,
    trang_thai
)
VALUES (
    'ADMIN_TEST',
    'Quan tri vien',
    'quan_tri',
    'chua_dang_ky'
)
ON CONFLICT (ma_dinh_danh) DO NOTHING;
