CREATE TABLE IF NOT EXISTS lop_buoi (id INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT, slug TEXT, ten_bai TEXT, lop_chon TEXT, tk TEXT, ho_ten TEXT, lop TEXT, stt INTEGER, co_mat INTEGER, phut REAL, roi_so INTEGER, roi_phut REAL, dung INTEGER, tong INTEGER, da_lam INTEGER, diem_xh INTEGER, hoi INTEGER, thoi_luong REAL, tao_luc TEXT);
CREATE INDEX IF NOT EXISTS lop_buoi_tk ON lop_buoi(tk);
CREATE INDEX IF NOT EXISTS lop_buoi_ma ON lop_buoi(ma);
CREATE TABLE IF NOT EXISTS lop_dang_day (ma TEXT PRIMARY KEY, slug TEXT, ten TEXT, cac_lop TEXT, tao_luc TEXT, ket_luc TEXT);
