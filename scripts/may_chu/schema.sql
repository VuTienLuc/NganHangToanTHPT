CREATE TABLE IF NOT EXISTS tk (ten TEXT PRIMARY KEY, ho_ten TEXT, lop TEXT, stt INTEGER, vai TEXT DEFAULT 'hs', muoi TEXT, bam TEXT,
  doi_mk INTEGER DEFAULT 1, khoa INTEGER DEFAULT 0, sai INTEGER DEFAULT 0, khoa_den INTEGER DEFAULT 0, lan_cuoi TEXT, tao_luc TEXT);
CREATE TABLE IF NOT EXISTS de (slug TEXT PRIMARY KEY, ten TEXT, lop TEXT DEFAULT '', so_luot INTEGER DEFAULT 2, nhom TEXT DEFAULT '',
  con TEXT DEFAULT '', khoa TEXT, trang_thai TEXT DEFAULT 'dang_mo', tao_luc TEXT);
CREATE TABLE IF NOT EXISTS bai (id INTEGER PRIMARY KEY AUTOINCREMENT, tk TEXT, de TEXT, nhom TEXT, lan INTEGER, bat_dau TEXT,
  nop_luc TEXT, tra_loi TEXT, diem REAL, cham TEXT, chuyen_tab INTEGER DEFAULT 0, thoi_gian INTEGER, cam_xuc TEXT, goi_y INTEGER DEFAULT 0);
CREATE INDEX IF NOT EXISTS bai_tk ON bai(tk, nhom);
CREATE TABLE IF NOT EXISTS luot_them (tk TEXT, nhom TEXT, so INTEGER, PRIMARY KEY (tk, nhom));
CREATE TABLE IF NOT EXISTS loi_nhan (id INTEGER PRIMARY KEY AUTOINCREMENT, tk TEXT, noi_dung TEXT, tu TEXT, tao_luc TEXT, xem_luc TEXT);
CREATE INDEX IF NOT EXISTS loi_nhan_tk ON loi_nhan(tk);
CREATE TABLE IF NOT EXISTS theo_doi (tk TEXT PRIMARY KEY, ghi_chu TEXT, tu_luc TEXT);
ALTER TABLE de ADD COLUMN giao INTEGER;
CREATE TABLE IF NOT EXISTS thi_dau (id INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT, slug TEXT, ten_de TEXT, tk TEXT, ten TEXT, lop TEXT, doi INTEGER, diem INTEGER, dung INTEGER, so_cau INTEGER, diem10 REAL, hang INTEGER, tao_luc TEXT);
CREATE INDEX IF NOT EXISTS thi_dau_ma ON thi_dau(ma);
ALTER TABLE thi_dau ADD COLUMN kieu TEXT;
ALTER TABLE thi_dau ADD COLUMN danh_gia INTEGER;
ALTER TABLE thi_dau ADD COLUMN chi_tiet TEXT;
CREATE TABLE IF NOT EXISTS lop_buoi (id INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT, slug TEXT, ten_bai TEXT, lop_chon TEXT, tk TEXT, ho_ten TEXT, lop TEXT, stt INTEGER, co_mat INTEGER, phut REAL, roi_so INTEGER, roi_phut REAL, dung INTEGER, tong INTEGER, da_lam INTEGER, diem_xh INTEGER, hoi INTEGER, thoi_luong REAL, tao_luc TEXT);
CREATE INDEX IF NOT EXISTS lop_buoi_tk ON lop_buoi(tk);
CREATE INDEX IF NOT EXISTS lop_buoi_ma ON lop_buoi(ma);
CREATE TABLE IF NOT EXISTS lop_dang_day (ma TEXT PRIMARY KEY, slug TEXT, ten TEXT, cac_lop TEXT, tao_luc TEXT, ket_luc TEXT);
