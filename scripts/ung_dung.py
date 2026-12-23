# -*- coding: utf-8 -*-
"""
ỨNG DỤNG RA ĐỀ THEO MA TRẬN — chạy máy chủ nhỏ trên máy (127.0.0.1) và mở giao diện trong trình duyệt.
Mở bằng: nhấp đúp "Ra de theo ma tran.app" (hoặc file .command), hoặc:  python3 scripts/ung_dung.py
Không cần mạng, không cài thêm gì (chỉ dùng thư viện có sẵn của Python 3).
"""
import os, sys, json, re, csv, time, socket, shutil, threading, subprocess, webbrowser, collections
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nh_core import *

PY = sys.executable or "python3"
SCRIPTS = os.path.join(GOC, "scripts")
CAC_LOAI, CAC_MUC = ["TN", "DS", "TLN", "TL"], ["N", "H", "V", "C"]
lan_ping = [time.time()]
cong_viec = {"dang_chay": False, "nhat_ky": "", "xong": True}
_PHBL_WEB_TAM = ""

def chay(args, timeout=600):
    r = subprocess.run([PY] + args, cwd=GOC, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def dang_cua_ma(ds_ma):
    """{mã câu: mã dạng} đọc từ chỉ mục (sau khi nhập)."""
    can, ra = set(ds_ma or []), {}
    if not can:
        return ra
    try:
        for dong in open(os.path.join(GOC, "du-lieu", "chi_muc.jsonl"), encoding="utf-8"):
            if '"ma"' in dong:
                c = json.loads(dong)
                if c.get("ma") in can:
                    ra[c["ma"]] = c.get("dang_key") or ""
    except OSError:
        pass
    return ra


def nhap_tuong_tu_va_tao_phieu(t, cfg, so, vi_du_mau, bien_dich, nguon="Câu tương tự theo mẫu – AI soạn, nhập từ ứng dụng (Phiếu bài học)"):
    """Câu tương tự theo mẫu (LaTeX, có dòng % mau:) → ai-nhap → nhập kho (biên dịch thử từng câu) → tạo phiếu riêng theo mẫu."""
    import nhap_cau
    ten_tep_ai = time.strftime("%Y-%m-%d_%H%M%S") + "_tuong-tu-theo-mau.tex"
    p = os.path.join(GOC, "ai-nhap", ten_tep_ai)
    open(p, "w", encoding="utf-8").write("% " + nguon + "\n" + t + "\n")
    dong, ma_ra = [], []
    try:
        so_cau = nhap_cau.nhap([p], thu=False, in_ra=dong.append, ma_ra=ma_ra)
    except Exception as e:
        return {"ok": False, "nhat_ky": f"Chưa nhập được: {e}\n" + "\n".join(dong)}
    os.makedirs(os.path.join(GOC, "ai-nhap", "da-nhap"), exist_ok=True)
    try:
        shutil.move(p, os.path.join(GOC, "ai-nhap", "da-nhap", ten_tep_ai))
    except OSError:
        pass
    cfg.update(theo_mau=True, so_tuong_tu=int(so or cfg.get("so_tuong_tu") or 3), so_van_dung=0, vi_du_mau=vi_du_mau or cfg.get("vi_du_mau") or {},
               chi_ma=ma_ra)                           # phiếu dùng ĐÚNG các câu vừa sinh (đủ số câu đã sinh), không rút câu cũ trong kho
    dong.append(f"→ Đã nhập {so_cau} câu vào ngân hàng — phiếu dùng đúng {len(ma_ra)} câu vừa sinh.\n")
    try:
        if cfg.get("kieu_cau") == "luyen_ngay":
            import luyen_moi_ngay
            out_goc = luyen_moi_ngay.tao(cfg, dong.append)
        else:
            import phieu_bai_hoc
            cfg["kieu_cau"] = "tu_luan"
            out_goc = phieu_bai_hoc.tao(cfg, dong.append)
    except Exception as e:
        return {"ok": False, "so_cau": so_cau, "nhat_ky": "\n".join(dong) + f"\nChưa tạo được phiếu: {e}"}
    rel = os.path.relpath(out_goc, GOC)
    dang_bd = bool(bien_dich and tim_pdflatex())
    if dang_bd:
        threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
    return {"ok": True, "so_cau": so_cau, "thu_muc": rel, "bien_dich": dang_bd,
            "nhat_ky": "\n".join(x for x in dong if not x.startswith("THU_MUC:") and not x.startswith("   +"))}


def tu_sinh_nen(d):
    """Chạy nền cho /api/tu-sinh: nhật kí từng bước vào cong_viec, kết quả cuối ở cong_viec["ket_qua"]."""
    import random as _rd, sinh_tuong_tu as ST
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        cfg = dict(d.get("cau_hinh") or {})
        so = max(1, min(8, int(d.get("so") or 3))); kieu = d.get("kieu") or "giong"; cach = d.get("cach") or "python"
        rng = _rd.Random(cfg.get("seed") or time.time())
        khoi, vdm = [], {}
        if cach in ("python", "python_ai"):
            ghi("🐍 Python (đổi số liệu, tính lại lời giải):")
            t_py, vd_py, nk_py = ST.sinh_python(cfg, so, kieu, rng)
            for x in nk_py:
                ghi(x)
            if t_py:
                khoi.append(t_py)
            vdm.update(vd_py)
        if cach == "khuon":                       # 🧬 khuôn câu: AI viết khuôn 1 lần / mẫu, Python sinh & kiểm chứng
            import luyen_moi_ngay, khuon_cau as KC
            kq, cac_dang, _ = luyen_moi_ngay.chon(dict(cfg, so_tuong_tu=0, so_van_dung=0, theo_mau=False), rng)
            ds_ma = [kq[k]["vd"]["ma"] for k in cac_dang if k in kq]
            n_nc = so if kieu == "nang_cao" else (1 if kieu == "giong_nc" and so > 1 else 0)
            ghi(f"🧬 Khuôn câu cho {len(ds_ma)} mẫu ({so - n_nc} giống mẫu + {n_nc} nâng cao mỗi mẫu; mọi câu đều được tính lại đáp án):")
            kb, vd_k, tk = KC.sinh(ds_ma, so - n_nc, n_nc, ghi, seed=rng.randrange(1 << 30))
            khoi += kb; vdm.update(vd_k)
            ghi(f"   → {tk['cau']} câu từ {tk['mau']} khuôn ({tk['khuon_moi']} khuôn mới, {tk['khuon_cu']} khuôn dùng lại)"
                + (f"; {len(tk['bo'])} mẫu chưa làm khuôn được: {', '.join(tk['bo'])}" if tk["bo"] else ""))
        if cach in ("ai", "python_ai"):
            import luyen_moi_ngay
            kq, cac_dang, _ = luyen_moi_ngay.chon(dict(cfg, so_tuong_tu=0, so_van_dung=0, theo_mau=False), rng)
            con_lai = [k for k in cac_dang if k not in vdm]
            if con_lai:
                id_map = tai_id_map()
                mau = [{"ma": kq[k]["vd"]["ma"], "dang_key": k, "muc": kq[k]["vd"].get("muc_chuan") or "H",
                        "ten_dang": (id_map.get(k, {}).get("type_name") or "").strip(), "ten_bai": (id_map.get(k, {}).get("lesson_name") or "").strip(),
                        "de": kq[k]["vd"]["_tl"]["de"], "lg": kq[k]["vd"]["_tl"]["lg"]} for k in con_lai]
                ghi(f"🤖 AI soạn {len(mau)} mẫu (mỗi lượt một mẫu; bị ngắt / thiếu → tự hỏi tiếp; khoá hết lượt → đổi khoá):")
                try:
                    hd, xoay = None, None
                    if d.get("hoi_dong"):
                        import hoi_dong_ai as HD
                        hd = HD.HoiDong(ghi=ghi); hd.gioi_thieu(); xoay = hd.xoay("soan")
                    kb, vd_ai = ST.sinh_ai(mau, so, kieu, lop_tu_so(con_lai[0][0]), ghi, xoay=xoay, hoi_dong=hd)
                    khoi += kb; vdm.update(vd_ai)
                except ST.HetKhoa as e:
                    if cach == "ai" and not khoi:
                        raise
                    ghi(f"  ⚠ {e} — giữ các câu đã sinh.")
        if not khoi:
            raise RuntimeError("Chưa sinh được câu nào. Thầy thử cách khác hoặc 📝 Prompt AI (chép – dán).")
        ghi("\n📥 Nhập ngân hàng và tạo phiếu…")
        ra = nhap_tuong_tu_va_tao_phieu("\n\n".join(khoi), cfg, so, vdm, False,
                                        "Ngân hàng tự sinh (" + {"python": "Python", "ai": "AI", "python_ai": "Python + AI", "khuon": "Khuôn câu"}.get(cach, cach)
                                        + (" · Hội đồng AI" if d.get("hoi_dong") and cach != "python" else "") + ")")
        ghi(ra.get("nhat_ky", ""))
        if ra.get("ok") and d.get("bien_dich") and tim_pdflatex():
            ghi("Biên dịch PDF…")
            bien_dich_thu_muc(os.path.join(GOC, ra["thu_muc"]), ghi)
    except Exception as e:
        ghi(f"Lỗi: {e}")
        ra = {"ok": False}
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def ai_loi_sai_nen(d):
    """🤖 AI tạo lời giải có lỗi (vai Tổng biên tập — cẩn thận nhất) cho phiếu Tìm lỗi sai → kho lỗi sai."""
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        import phieu_hoat_dong as H, hoi_dong_ai as HD
        vai = HD.phan_vai()
        if not vai:
            raise RuntimeError("Chưa có khoá API AI — bấm ⚙ Khoá AI… hoặc dùng 📝 Prompt AI (chép – dán).")
        nha = vai.get("bien_tap")
        p, n = H.prompt_loi(d.get("dang") or [], int(d.get("so") or 4))
        ghi(f"🤖 {HD.ST.TEN_NHA.get(nha, nha)} viết {n} lời giải có lỗi từ câu gốc trong ngân hàng…")
        t, _, _ = HD.xoay_cho("bien_tap", nha, ghi=ghi).goi(p)
        ids = []
        so, bo = H.nhap_loi(t, ids)
        for x in bo:
            ghi("  ⚠ bỏ " + x)
        ghi(f"✓ Đã thêm {so} bài vào kho lỗi sai.")
        ra = {"ok": True, "so": so, "id": ids}
    except Exception as e:
        ghi(f"Lỗi: {e}")
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def pnc_ai_nen(d):
    """🔬 Phiếu nghiên cứu bài học: gọi AI (vai Soạn đề) theo prompt đúng cấu trúc → nhập ngân hàng → lưu lượt AI."""
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        import phieu_nghien_cuu as PNC, hoi_dong_ai as HD
        vai = HD.phan_vai()
        if not vai:
            raise RuntimeError("Chưa có khoá API AI — bấm ⚙ Khoá AI… hoặc dùng 📝 Prompt (chép – dán sang ChatGPT / Gemini / Claude).")
        cfg = d.get("cau_hinh") or {}
        p = PNC.prompt_ai(cfg, bool(d.get("kem_kt", True)))
        nha = vai.get("soan")
        ghi(f"🤖 {HD.ST.TEN_NHA.get(nha, nha)} đang soạn ví dụ minh hoạ + câu tương tự cho phiếu (1–3 phút)…")
        xk = HD.xoay_cho("soan", nha, ghi=ghi)
        xk.max_tok = max(xk.max_tok, 16000)            # nhiều câu kèm lời giải chi tiết → cần câu trả lời dài
        t, cat, _ = xk.goi(p)
        if cat:
            ghi("  ⚠ AI trả lời bị cắt giữa chừng — câu cuối dở dang sẽ bị bỏ; nên giảm số câu hoặc chạy lại.")
        r = PNC.nhap_ai(cfg.get("bai") or "", t, d.get("ghi_kt") or "neu_trong", ghi, cfg.get("doi_tuong"))
        ra = {"ok": True, "lo": r["lo"], "tom": r["tom"]}
    except Exception as e:
        ghi(f"Lỗi: {e}")
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def phbl_ai_nen(d):
    """📗 Phiếu học bài trên lớp: gọi AI (vai Soạn đề) theo prompt → trả kết quả văn bản để đọc & xuất."""
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        import phieu_hoc_bai_lop as PHBL, hoi_dong_ai as HD
        vai = HD.phan_vai()
        if not vai:
            raise RuntimeError("Chưa có khoá API AI — bấm ⚙ Khoá AI… hoặc dùng 📝 Tạo prompt (chép – dán sang ChatGPT / Gemini / Claude).")
        p = PHBL.prompt_ai(d.get("cfg") or {})
        nha = vai.get("soan")
        ghi(f"🤖 {HD.ST.TEN_NHA.get(nha, nha)} đang soạn Phiếu học bài trên lớp (1–3 phút)…")
        xk = HD.xoay_cho("soan", nha, ghi=ghi)
        xk.max_tok = max(xk.max_tok, 16000)
        t, cat, _ = xk.goi(p)
        if cat:
            ghi("  ⚠ AI trả lời bị cắt giữa chừng — nên giảm số dạng hoặc chạy lại.")
        ghi("✅ Đã nhận kết quả — đang đọc và phân tích cấu trúc phiếu.")
        ra = {"ok": True, "van_ban": t}
    except Exception as e:
        ghi(f"Lỗi: {e}")
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def bien_dich_phbl_nen(rel):
    cong_viec.update(dang_chay=True, xong=False, nhat_ky="")
    def ghi_log(x):
        cong_viec["nhat_ky"] += x + "\n"
    try:
        import phieu_hoc_bai_lop as PHBL
        PHBL.bien_dich(os.path.join(GOC, rel), ghi_log)
    except Exception as e:
        ghi_log(f"Lỗi biên dịch: {e}")
    ghi_log("Xong.")
    cong_viec.update(dang_chay=False, xong=True)


def phbl_nen(rel, bien_dich=False, slug_web=""):
    """📗 Sau khi tạo phiếu học bài: (1) biên dịch PDF 2 trang A4 + Beamer, (2) đăng trình chiếu HTML lên trang thi trực tuyến."""
    cong_viec.update(dang_chay=True, xong=False, nhat_ky="", thi_url="")
    def ghi_log(x):
        cong_viec["nhat_ky"] += x + "\n"
    if bien_dich:
        try:
            import phieu_hoc_bai_lop as PHBL
            PHBL.bien_dich(os.path.join(GOC, rel), ghi_log)
        except Exception as e:
            ghi_log(f"Lỗi biên dịch: {e}")
    if slug_web:
        import thi_truc_tuyen as T
        ghi_log("\n🌐 Đăng bài học (trình chiếu HTML) lên trang thi trực tuyến…")
        try:
            cong_viec["thi_url"] = T.dang(ghi_log)
            cong_viec["thi_ok"] = True
            ghi_log(f"   ✓ Bài học trên web: {T.goc_url()}/bai-giang/{slug_web}/")
        except Exception as e:
            cong_viec["thi_ok"] = False
            ghi_log(f"   ✗ Chưa đăng lên web được: {e}\n     (Bài đã nằm sẵn trong thư viện bài giảng — sửa lỗi rồi bấm 🌐 Thi trực tuyến → Đăng lại tất cả.)")
    ghi_log("Xong.")
    cong_viec.update(dang_chay=False, xong=True)


def otlt_ai_nen(d):
    """📚 Ôn thi lý thuyết: gọi AI (vai Soạn đề) theo prompt → trả nguyên văn kết quả để ứng dụng đọc, soát, trộn đề."""
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        import on_thi_ly_thuyet as OT, hoi_dong_ai as HD, kt_dau_gio as DG
        che_do = d.get("che_do") or "lt"
        vai = HD.phan_vai()
        if not vai:
            raise RuntimeError("Chưa có khoá API AI — bấm ⚙ Khoá AI… hoặc dùng 📝 Tạo prompt (chép – dán sang ChatGPT / Gemini / Claude).")
        p = OT.prompt(d.get("cfg") or {}) if che_do == "lt" else DG.prompt(che_do, d.get("cfg") or {})
        nha = vai.get("soan")
        ghi(f"🤖 {HD.ST.TEN_NHA.get(nha, nha)} đang soạn câu hỏi {'lý thuyết' if che_do == 'lt' else 'kiểm tra đầu giờ' if che_do == 'dg' else 'củng cố bài học'} (1–3 phút)…")
        xk = HD.xoay_cho("soan", nha, ghi=ghi)
        xk.max_tok = max(xk.max_tok, 16000)
        t, cat, _ = xk.goi(p)
        if cat:
            ghi("  ⚠ AI trả lời bị cắt giữa chừng — câu cuối dở dang sẽ bị bỏ; nên giảm số câu hoặc chạy lại.")
        ghi("✅ Đã nhận kết quả — đang đọc và soát từng câu.")
        ra = {"ok": True, "van_ban": t}
    except Exception as e:
        ghi(f"Lỗi: {e}")
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


TEP_KT_MAU = os.path.join(GOC, "du-lieu", "kt_mau.json")


def kt15_ds_mau():
    if not os.path.exists(TEP_KT_MAU):
        return []
    try:
        ds = json.load(open(TEP_KT_MAU, encoding="utf-8"))
        return ds if isinstance(ds, list) else []
    except Exception:
        return []


def kt15_luu_mau(ten_mau, cfg):
    ten_mau = (ten_mau or "").strip() or (cfg or {}).get("ten") or "Mẫu kiểm tra"
    ds = [x for x in kt15_ds_mau() if x.get("ten_mau") != ten_mau]
    item = {"id": time.strftime("%Y%m%d_%H%M%S"), "ten_mau": ten_mau, "luu_luc": time.strftime("%d/%m/%Y %H:%M"), "cfg": dict(cfg or {})}
    ds.insert(0, item)
    os.makedirs(os.path.dirname(TEP_KT_MAU), exist_ok=True)
    json.dump(ds[:50], open(TEP_KT_MAU, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return {"item": item, "ds": ds[:50]}


def kt15_xoa_mau(mid):
    ds = [x for x in kt15_ds_mau() if x.get("id") != mid]
    os.makedirs(os.path.dirname(TEP_KT_MAU), exist_ok=True)
    json.dump(ds, open(TEP_KT_MAU, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return ds


def kt15_tao_prompt(cfg):
    import kho_kien_thuc, de_ngoai
    cfg = cfg or {}
    ds = [x for x in (cfg.get("bai") or []) if x.get("bai") and sum(int(x.get(k) or 0) for k in ("tn_n", "tn_h", "ds_h", "tln_v", "tl")) > 0]
    if not ds:
        raise ValueError("Chọn ít nhất một bài và nhập số câu cần soạn.")
    cac = kho_kien_thuc.cac_bai(tai_id_map())
    hang, kt = [], []
    tong = {"tn_n": 0, "tn_h": 0, "ds_h": 0, "tln_v": 0, "tl": 0}
    for x in ds:
        b = x["bai"]; inf = cac.get(b)
        if not inf:
            raise ValueError(f"Không tìm thấy bài {b}.")
        v = {k: max(0, min(20, int(x.get(k) or 0))) for k in tong}
        for k in tong:
            tong[k] += v[k]
        c_hang = sum(v.values())
        hang.append(f"| Toán {inf['lop']} — Bài {inf['so_bai']}. {inf['ten_bai']} ({inf['ten_chuong']}) | `{b}` | {v['tn_n']} | {v['tn_h']} | {v['ds_h']} | {v['tln_v']} | {v['tl']} | **{c_hang}** |")
        if cfg.get("kem_kt", True):
            g = kho_kien_thuc.doc(b).strip()
            if g:
                g = re.split(r"^\s*%%\s*DANG\b", g, maxsplit=1, flags=re.M)[0]
                g = re.sub(r"(?<!\\)%[^\n]*", "", g).strip()[:2000]
                if g:
                    kt.append(f"### `{b}` — {inf['ten_bai']}\n{g}")
    tong_tat = sum(tong.values())
    chung, dm, so_dm = de_ngoai._phan_chung([x["bai"] for x in ds])
    ten = (cfg.get("ten") or "KIỂM TRA 15 PHÚT").strip()
    tg = (cfg.get("thoi_gian") or "15 phút").strip()
    ghi = (cfg.get("ghi_chu") or "").strip()
    p = (
        f"# NHIỆM VỤ — {ten} ({tg})\n"
        f"Bạn là giáo viên Toán giỏi (chương trình GDPT 2018, sách Kết nối tri thức). Hãy soạn **ĐÚNG {tong_tat} câu hỏi** "
        f"cho bài **{ten}** trên lớp (thời gian làm bài **{tg}**, đề bài mạch lạc, khối lượng tính toán vừa sức làm trong {tg}):\n"
        f"- Phần I — Trắc nghiệm 4 phương án: **{tong['tn_n'] + tong['tn_h']} câu** ({tong['tn_n']} Nhận biết `N`, {tong['tn_h']} Thông hiểu `H`).\n"
        f"- Phần II — Đúng/Sai: **{tong['ds_h']} câu** (mức Thông hiểu `H`, 4 ý tăng dần độ khó).\n"
        f"- Phần III — Trả lời ngắn: **{tong['tln_v']} câu** (mức Vận dụng `V`, đáp số tối đa 4 ký tự, dấu phẩy thập phân).\n"
        + (f"- Phần IV — Tự luận: **{tong['tl']} bài** (trình bày đủ bước).\n" if tong["tl"] else "")
        + "\n## Ma trận chi tiết theo từng bài\n"
        "| Bài | Mã bài | TN (NB) | TN (TH) | Đ/S (TH) | TLN (VD) | Tự luận | Cộng |\n"
        "|---|---|---|---|---|---|---|---|\n"
        + "\n".join(hang) + "\n\n"
        "## Quy ước 4 mức độ nhận thức\n"
        "- `N` (Nhận biết): 1 bước trực tiếp, nhận diện công thức/khái niệm.\n"
        "- `H` (Thông hiểu): 2–3 bước biến đổi quen thuộc trong bài.\n"
        "- `V` (Vận dụng): 3–4 bước suy luận / thực tế vừa tầm thời lượng làm bài.\n"
        "- `C` (Vận dụng cao): bài toán phân hoá sâu.\n"
        + (f"\n## Yêu cầu thêm / Đợt sinh đề của giáo viên\n{ghi}\n" if ghi else "")
        + "\n## Định dạng LaTeX bắt buộc (để ứng dụng đọc & trộn tự động)\n"
        "- Trắc nghiệm: `\\begin{ex}%[mã_dạng] … \\choice{…}{…}{…}{…} \\loigiai{…} \\end{ex}` (đúng 1 `\\True`, không ghi A./B./C./D., lời giải không ghi 'Chọn A').\n"
        "- Đúng/Sai: `\\begin{ex}%[mã_dạng] … \\choiceTF{…}{…}{…}{…} \\loigiai{\\begin{itemchoice} \\itemch Đúng./Sai. … (đủ 4 ý) \\end{itemchoice}} \\end{ex}`.\n"
        "- Trả lời ngắn: `\\begin{bt}%[mã_dạng] … \\shortans{đáp số} \\loigiai{…} \\end{bt}` (tự giải kỹ trước khi chốt `\\shortans`, khớp 100%).\n"
        "- Tự luận: `\\begin{bt}%[mã_dạng] … \\loigiai{…} \\end{bt}` (không có `\\shortans`).\n"
        "- Công thức dùng `$...$`, số thập phân `15{,}25`, vectơ dùng `\\overrightarrow{AB}` (không dùng `\\vec`), cung tròn `\\overset{\\frown}{AB}`.\n\n"
        + chung
        + (("\n# KIẾN THỨC TRỌNG TÂM CÁC BÀI ĐÃ CHỌN\n" + "\n\n".join(kt) + "\n") if kt else "")
        + f"\n# KẾT QUẢ TRẢ VỀ\nTrả về ĐÚNG MỘT khối mã ```latex … ``` chứa đủ {tong_tat} câu theo đúng thứ tự: TN → Đúng/Sai → Trả lời ngắn → Tự luận. Không viết lời dẫn ngoài khối mã.\n\n"
        + f"# DANH MỤC DẠNG ({so_dm} dạng) — chỉ dùng các mã dưới đây (thay ? bằng N/H/V/C)\n{dm}"
    )
    return re.sub(r"\n{3,}", "\n\n", p)


def kt15_ai_nen(d):
    """⏱ Kiểm tra trên lớp: gọi AI (vai Soạn đề) theo prompt ma trận vừa chọn → trả kết quả để đọc, soát & trộn đề."""
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        import hoi_dong_ai as HD
        vai = HD.phan_vai()
        if not vai:
            raise RuntimeError("Chưa có khoá API AI — bấm ⚙ Khoá AI… hoặc dùng 📝 Tạo prompt AI (chép – dán sang ChatGPT / Gemini / Claude).")
        p = kt15_tao_prompt(d.get("cfg") or {})
        nha = vai.get("soan")
        ghi(f"🤖 {HD.ST.TEN_NHA.get(nha, nha)} đang soạn bài kiểm tra trên lớp (1–3 phút)…")
        xk = HD.xoay_cho("soan", nha, ghi=ghi)
        xk.max_tok = max(xk.max_tok, 16000)
        t, cat, _ = xk.goi(p)
        if cat:
            ghi("  ⚠ AI trả lời bị cắt giữa chừng — câu cuối dở dang sẽ bị bỏ; nên giảm số câu hoặc chạy lại.")
        ghi("✅ Đã nhận kết quả — đang đọc và kiểm tra từng câu.")
        ra = {"ok": True, "van_ban": t}
    except Exception as e:
        ghi(f"Lỗi: {e}")
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def khuon_nen(d):
    """🧬 Song sinh: các câu chỉ định → khuôn (dùng lại / AI viết) → N câu giống + M nâng cao, đã kiểm chứng → nhập kho."""
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        import khuon_cau as KC, nhap_cau
        ds_ma = [m for m in (d.get("ma") or []) if re.fullmatch(r"[0-9a-f]{8}", m or "")]
        so = max(0, min(30, int(d.get("so") or 5))); so_nc = max(0, min(15, int(d.get("so_nc") or 0)))
        if not ds_ma or not (so or so_nc):
            raise RuntimeError("Chưa chọn câu mẫu hoặc số câu.")
        ghi(f"🧬 Khuôn câu: {len(ds_ma)} mẫu × ({so} giống + {so_nc} nâng cao)")
        kb, vdm, tk = KC.sinh(ds_ma, so, so_nc, ghi, viet_lai=bool(d.get("viet_lai")))
        if not kb:
            raise RuntimeError("Chưa sinh được câu nào." + (f" Mẫu chưa làm khuôn được: {', '.join(tk['bo'])}" if tk["bo"] else ""))
        ten = time.strftime("%Y-%m-%d_%H%M%S") + "_khuon_cau.tex"
        p = os.path.join(GOC, "ai-nhap", ten)
        open(p, "w", encoding="utf-8").write("% Khuôn câu — câu song sinh có kiểm chứng\n\n" + "\n\n".join(kb) + "\n")
        ghi(f"\n📥 Biên dịch thử & nhập {len(kb)} câu vào ngân hàng…")
        so_cau = nhap_cau.nhap([p], thu=False, in_ra=ghi)
        os.makedirs(os.path.join(GOC, "ai-nhap", "da-nhap"), exist_ok=True)
        try:
            shutil.move(p, os.path.join(GOC, "ai-nhap", "da-nhap", ten))
        except OSError:
            pass
        ghi(f"\n✓ Đã nhập {so_cau}/{len(kb)} câu song sinh (câu lỗi nếu có ở ai-nhap/_loi/).")
        ra = {"ok": True, "so_cau": so_cau, "tong_sinh": len(kb), "khuon_moi": tk["khuon_moi"], "bo": tk["bo"]}
    except Exception as e:
        ghi(f"Lỗi: {e}")
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def _tach_khoi_hk(t, mt_env, loai="TN"):
    """Tách các khối \\begin{ex|bt}…\\end{ex|bt} hoàn chỉnh từ phản hồi AI.
    Với TLN: hỗ trợ AI viết \\loigiai trước \\shortans (để giải xong mới chốt đáp số, tránh đoán mò sai),
    sau đó tự chuyển \\shortans về đúng vị trí trước \\loigiai và hậu kiểm cơ bản."""
    t = re.sub(r"```(?:latex|tex)?", "", t or "")
    pat = re.compile(r"\\begin\{(ex|bt)\}.*?\\end\{\1\}", re.S)
    ra = []
    for m in pat.finditer(t):
        k = m.group(0).strip()
        if "\\loigiai" not in k:
            continue
        if loai == "TLN":
            ms = re.search(r"\\shortans(?:\[[^\]]*\])?\{([^{}]+)\}", k)
            if not ms:
                continue
            ds_raw = ms.group(1).strip().replace("$", "").replace("{,}", ",").replace(" ", "").replace(".", ",")
            if not ds_raw or len(ds_raw) > 4:
                continue
            # Nếu AI viết \shortans sau \loigiai (do prompt yêu cầu giải trước), đưa về đúng vị trí trước \loigiai
            pos_lg = k.find("\\loigiai")
            if ms.start() > pos_lg:
                k = k[:ms.start()] + k[ms.end():]
                pos_lg = k.find("\\loigiai")
                k = k[:pos_lg] + f"\\shortans{{{ds_raw}}}\n\t" + k[pos_lg:]
            else:
                k = k[:ms.start()] + f"\\shortans{{{ds_raw}}}" + k[ms.end():]
            # Hậu kiểm: đáp số (dạng số không dấu cách) phải xuất hiện trong lời giải (tránh AI đoán mò lệch lời giải)
            lg_txt = k[k.find("\\loigiai"):].replace("{,}", ",").replace("\\,", "").replace(" ", "")
            so_kiem = ds_raw.lstrip("-")
            if so_kiem and (so_kiem not in lg_txt and so_kiem.replace(",", ".") not in lg_txt):
                continue
        than = k[k.find("\\loigiai"):]
        if than.count("{") != than.count("}"):
            continue
        k = re.sub(r"^\\begin\{(ex|bt)\}", rf"\\begin{{{mt_env}}}", k, count=1)
        k = re.sub(r"\\end\{(ex|bt)\}$", rf"\\end{{{mt_env}}}", k, count=1)
        k, _ = chuan_vecto(k)
        ra.append(k)
    return ra


MO_TA_MUC_HK = {
    "NB": (
        "NHẬN BIẾT (mức 1): 1 bước trực tiếp, nhận diện khái niệm, công thức, tính chất cơ bản hoặc đọc trực tiếp từ đề bài."
    ),
    "TH": (
        "THÔNG HIỂU (mức 2): 2–3 bước biến đổi quen thuộc, kết hợp 2 kiến thức cơ bản trong bài; không quá dễ kiểu 1 phép tính nhưng chưa quá lắt léo."
    ),
    "VD": (
        "VẬN DỤNG (mức 3 — câu phân hoá 8–9 điểm):\n"
        "  • BẮT BUỘC cần TỐI THIỂU 3–4 bước suy luận/tính toán liên kết nhau (ví dụ: đặt ẩn/tọa độ → lập phương trình hoặc điều kiện hình học → giải tìm đại lượng trung gian → tính kết quả cuối cùng).\n"
        "  • Ưu tiên: bài toán THỰC TẾ cần mô hình hoá (tọa độ, vectơ, quỹ đạo, tối ưu chi phí/diện tích/lực/vận tốc), HOẶC bài toán tham số, tìm điểm thoả mãn điều kiện hình học–đại số, kết hợp nhiều kiến thức.\n"
        "  • CẤM TUYỆT ĐỐI câu 1–2 bước kiểu chỉ thay số vào công thức (như chỉ tính trực tiếp tích vô hướng hai vectơ cho sẵn, chỉ tính độ dài đoạn thẳng AB, chỉ giải một phương trình bậc nhất đơn giản). Nếu câu nháp quá dễ phải tự nâng cấp ngay trước khi xuất."
    ),
    "VDC": (
        "VẬN DỤNG CAO (mức 4 — câu phân hoá 9,5–10 điểm):\n"
        "  • BẮT BUỘC là bài toán sâu, nhiều bước (≥ 4–5 bước): cực trị hình học/đại số, bài toán tối ưu thực tế phức tạp, biện luận đa điều kiện hoặc kết hợp nhiều chủ đề.\n"
        "  • CẤM TUYỆT ĐỐI câu dễ hoặc câu thông hiểu."
    ),
}


def _prompt_hk_ai(lop, it, thieu, ds_ma, da_de, ten_chuong="", ten_bai=""):
    loai = it.get("loai") or "TN"
    muc_code = it.get("muc") or "TH"
    muc_ten = {"NB": "Nhận biết", "TH": "Thông hiểu", "VD": "Vận dụng", "VDC": "Vận dụng cao"}.get(muc_code, "Thông hiểu")
    mt_env = "ex" if loai in ("TN", "DS") else "bt"
    if loai == "TN":
        quy_tac = (
            f"- Môi trường `\\begin{{ex}}%[MÃ_DẠNG]` … `\\end{{ex}}`, dùng `\\choice{{PA1}}{{PA2}}{{PA3}}{{PA4}}`.\n"
            "- Đúng MỘT phương án đúng đánh dấu `\\True` ở đầu ngoặc nhọn (vd `{\\True $3$}`). Không ghi A., B., C., D.\n"
            "- Trong `\\loigiai{...}` KHÔNG ghi 'Chọn A' hay 'Đáp án B'."
        )
    elif loai == "DS":
        quy_tac = (
            f"- Môi trường `\\begin{{ex}}%[MÃ_DẠNG]` … `\\end{{ex}}`, dùng `\\choiceTF{{y1}}{{y2}}{{y3}}{{y4}}`.\n"
            "- Ý đúng đánh dấu `\\True` ở đầu ngoặc nhọn; độ khó tăng dần từ ý 1 đến ý 4 (ý 4 khó nhất, mang tính phân hoá).\n"
            "- Trong `\\loigiai{...}` dùng `\\begin{itemchoice}` đủ 4 `\\itemch`, mỗi ý mở đầu 'Đúng.' hoặc 'Sai.'; không nhắc 'ý a', 'b)'."
        )
    elif loai == "TLN":
        quy_tac = (
            f"- Môi trường `\\begin{{bt}}%[MÃ_DẠNG]` … `\\end{{bt}}`.\n"
            "- BẮT BUỘC viết `\\loigiai{...}` TRƯỚC để giải trọn vẹn từng bước và tính ra đáp số chính xác, SAU ĐÓ mới viết `\\shortans{đáp số}` ngay trước `\\end{bt}` (để đáp số khớp 100% với lời giải, tuyệt đối không đoán mò).\n"
            "- Đáp số trong `\\shortans{...}` là số tối đa 4 ký tự (kể cả dấu - và dấu phẩy thập phân, vd `2,5`, `-12`, `47,1`). Nếu kết quả lẻ, ĐỀ BÀI phải nêu rõ quy tắc làm tròn (vd: làm tròn đến hàng phần mười) và đáp số làm tròn đúng quy tắc đó."
        )
    else:
        quy_tac = (
            f"- Môi trường `\\begin{{bt}}%[MÃ_DẠNG]` … `\\end{{bt}}` (KHÔNG có `\\shortans`), lời giải `\\loigiai{{...}}` đủ từng bước rõ ràng."
        )
    goi_ma = "\n".join(f"  - {ma}: {ten}" for ma, ten in ds_ma)
    da_dang = ""
    if thieu > 1:
        goc_kho = [
            "Bài toán THỰC TẾ / LIÊN MÔN (vật lí, kỹ thuật, xây dựng, kinh tế, chuyển động, đo đạc, tối ưu chi phí/diện tích/quỹ đạo — mô hình hoá sang Toán).",
            "Bài toán THAM SỐ / TÌM ĐIỂM / BIỆN LUẬN thoả mãn điều kiện hình học–đại số (vuông góc, thẳng hàng, cách đều, góc, đối xứng, ràng buộc miền).",
            "Bài toán CỰC TRỊ / TỐI ƯU (giá trị lớn nhất – nhỏ nhất, bất đẳng thức, tâm tỉ cự, hình học tối ưu, tam thức bậc hai).",
            "Bài toán TỔNG HỢP / TƯ DUY NGƯỢC (cho kết quả ngược tìm dữ kiện, kết hợp 2–3 định lí/tính chất khác nhau trong bài).",
            "Bài toán ĐỌC / KHAI THÁC ĐỒ THỊ, BẢNG SỐ LIỆU hoặc HÌNH HỌC PHỐI HỢP nhiều bước.",
        ]
        if muc_code in ("VD", "VDC"):
            phan_bo = "\n".join(
                f"  - Câu {i + 1}: {goc_kho[i % len(goc_kho)]}"
                + (f" (ưu tiên mã dạng `{ds_ma[i % len(ds_ma)][0]}`)" if len(ds_ma) > 1 else "")
                for i in range(thieu)
            )
            da_dang = (
                "\nYÊU CẦU ĐA DẠNG CÂU HỎI KHÓ (BẮT BUỘC — SÁNG TẠO KHÁC NHAU, KHÔNG RẬP KHUÔN MẪU):\n"
                "- CẤM TUYỆT ĐỐI sinh nhiều câu cùng một khuôn/ý tưởng rồi chỉ thay số liệu! Không nhất thiết giống câu mẫu có sẵn.\n"
                "- Hãy xoay quanh đúng Lớp, Tên bài, Chủ đề và các Dạng toán bên dưới, mỗi câu khai thác một hướng tư duy, bối cảnh và phương pháp giải KHÁC NHAU:\n"
                + phan_bo + "\n"
            )
        else:
            da_dang = (
                "\nYÊU CẦU ĐA DẠNG (BẮT BUỘC — KHÔNG RẬP KHUÔN MẪU):\n"
                "- Hãy sáng tạo ĐA DẠNG các câu hỏi mới xoay quanh đúng Lớp, Tên bài, Chủ đề và các Dạng toán bên dưới — KHÔNG nhất thiết giống mẫu, KHÔNG sinh các câu na ná nhau chỉ thay số liệu.\n"
                + (f"- Phân bổ đều qua các mã dạng khác nhau trong danh sách CÁC DẠNG TOÁN THUỘC BÀI.\n" if len(ds_ma) > 1 else "")
            )
    thang_muc = (
        "QUY ƯỚC 4 MỨC ĐỘ NHẬN THỨC (BẮT BUỘC PHÂN BIỆT RÕ):\n"
        "- NB = Nhận biết (mức 1): nhận diện khái niệm, định lí, công thức cơ bản hoặc tính trực tiếp 1 bước.\n"
        "- TH = Thông hiểu (mức 2): hiểu bản chất, biến đổi 2–3 bước quen thuộc, kết hợp 2 kiến thức cơ bản trong bài.\n"
        "- VD = Vận dụng (mức 3 — câu 8–9 điểm): bài toán ≥ 3–4 bước suy luận liên kết (mô hình hoá thực tế, tham số, tìm điểm, kết hợp nhiều tính chất).\n"
        "- VDC = Vận dụng cao (mức 4 — câu 9,5–10 điểm): bài toán phân hoá sâu ≥ 4–5 bước (cực trị, tối ưu phức tạp, biện luận đa điều kiện).\n"
    )
    p = (
        f"Bạn là giáo viên Toán THPT/THCS giỏi luyện thi học sinh giỏi và đề thi chuẩn GDPT 2018 (sách Kết nối tri thức). "
        f"Hãy soạn ĐÚNG {thieu} câu hỏi Toán Lớp {lop}, mức độ **{muc_code} ({muc_ten})**.\n\n"
        + thang_muc + "\n"
        f"YÊU CẦU CỤ THỂ CHO MỨC ĐANG SOẠN — {muc_code} ({muc_ten}):\n{MO_TA_MUC_HK.get(muc_code, MO_TA_MUC_HK['TH'])}\n"
        + da_dang + "\n"
        f"PHẠM VI KIẾN THỨC (SOẠN CÂU XOAY QUANH ĐÚNG BÀI & CHỦ ĐỀ NÀY, ĐA DẠNG CÁC DẠNG TOÁN KHÁC NHAU):\n"
        f"- Lớp: Toán Lớp {lop} (SGK Kết nối tri thức)\n"
        + (f"- Chương: {ten_chuong}\n" if ten_chuong else "")
        + (f"- Tên bài: {ten_bai}\n" if ten_bai else "")
        + f"- Chủ đề trọng tâm: {it.get('chu_de') or ''}\n"
        + (f"- Ngữ cảnh thực tế gợi ý: {it.get('ngu_canh')}\n" if it.get("ngu_canh") else "")
        + (f"- Tham khảo thêm của giáo viên (chỉ tham khảo phạm vi & tầm độ khó, tự do sáng tạo đa dạng câu hỏi khác nhau, KHÔNG nhất thiết giống khuôn mẫu):\n{it.get('mau')}\n" if it.get("mau") else "")
        + f"\nCÁC DẠNG TOÁN & MÃ DẠNG HỢP LỆ THUỘC BÀI NÀY (chọn đúng 1 mã ghi ngay sau `\\begin{{{mt_env}}}`):\n{goi_ma}\n\n"
        f"QUY TẮC ĐỊNH DẠNG LATEX NGÂN HÀNG (BẮT BUỘC):\n{quy_tac}\n"
        "- Công thức toán đặt trong `$...$` hoặc `$$...$$` (KHÔNG dùng `\\(` `\\[`; vectơ dùng `\\overrightarrow{AB}`, KHÔNG dùng `\\vec`; cung tròn dùng `\\overset{\\frown}{AB}`, KHÔNG dùng `\\wideparen`).\n"
        "- Số thập phân trong công thức viết `15{,}25`. Không dùng Markdown (`**`, `#`) trong khối LaTeX.\n"
        "- BẮT BUỘC tự giải lại kiểm tra từng phép tính, đáp số khớp 100% với lời giải trước khi xuất.\n"
        "- CHỈ trả về các khối LaTeX `\\begin{" + mt_env + "}...\\end{" + mt_env + "}`, không viết lời dẫn thừa.\n"
    )
    if da_de:
        p += "\nKHÔNG LẶP LẠI các đề bài đã có sau (soạn câu MỚI khác hẳn kiểu bài và số liệu):\n" + "\n".join("- " + d[:150] for d in list(da_de)[:12])
    return p


def hk_sinh_ai_nen(d):
    """Chạy nền cho /api/hk-sinh-ai: dùng chung khoá AI (ai_khoa.json) sinh câu thiếu/ít ở Ôn thi HK và nhập thẳng vào ngân hàng."""
    import sinh_tuong_tu as ST, nhap_cau
    def ghi(x):
        cong_viec["nhat_ky"] += x + "\n"
    ra = {"ok": False}
    try:
        lop = int(d.get("lop") or 12)
        muc_tieu = [x for x in (d.get("muc_tieu") or []) if int(x.get("so_sinh") or 0) > 0]
        if not muc_tieu:
            raise RuntimeError("Chưa chọn dòng nào để AI sinh câu.")
        id_map = tai_id_map()
        hd = None
        if d.get("hoi_dong"):                             # Hội đồng AI: vai Soạn dùng hãng được phân, rồi giải – phản biện – biên tập
            import hoi_dong_ai as HD
            hd = HD.HoiDong(ghi=ghi)
            hd.gioi_thieu()
            xoay = hd.xoay("soan")
        else:
            xoay = ST.XoayKhoa(ghi=ghi)
        nhan = d.get("nhan") or f"Ôn thi HK Lớp {lop}"
        muc_map = {"NB": "N", "TH": "H", "VD": "V", "VDC": "C"}
        muc_ten_map = {"NB": "Nhận biết", "TH": "Thông hiểu", "VD": "Vận dụng", "VDC": "Vận dụng cao"}
        tat_ca = []
        ghi(f"🤖 AI sinh câu cho {nhan} ({len(muc_tieu)} mục · tổng {sum(int(x.get('so_sinh') or 1) for x in muc_tieu)} câu)…")
        for idx, it in enumerate(muc_tieu, 1):
            lop_i = int(it.get("lop") or lop)
            loai = it.get("loai") or "TN"
            muc_code = it.get("muc") or "TH"
            muc_ma = muc_map.get(muc_code, "H")
            so_can = max(1, min(15, int(it.get("so_sinh") or 3)))
            mt_env = "ex" if loai in ("TN", "DS") else "bt"
            bai = (it.get("bai") or "").strip()
            ds_ma, ten_chuong, ten_bai = [], "", ""
            if bai:
                if "-" in bai and bai in id_map:
                    v = id_map[bai]
                    ten_chuong = (v.get("chap_name") or "").strip()
                    ten_bai = (v.get("lesson_name") or "").strip()
                    ds_ma.append((bai.replace("?", muc_ma), (v.get("type_name") or bai).strip()))
                elif re.fullmatch(r"\d[DHC][0-9A-Z]\?\d+-\d+", bai) and it.get("ten_dang"):   # dạng có trong mục lục SGK nhưng chưa có trong id_map
                    ten_chuong, ten_bai = it.get("ten_chuong") or "", it.get("ten_bai") or ""
                    ds_ma.append((bai.replace("?", muc_ma), it["ten_dang"]))
                else:
                    for k, v in id_map.items():
                        if k == bai or k.startswith(bai + "-"):
                            if not ten_chuong:
                                ten_chuong = (v.get("chap_name") or "").strip()
                            if not ten_bai:
                                ten_bai = (v.get("lesson_name") or "").strip()
                            ds_ma.append((k.replace("?", muc_ma), (v.get("type_name") or k).strip()))
            if not ds_ma:                                 # không đoán mã (vd 0D1?1-1 = Mệnh đề) → câu sẽ lạc chương; bỏ qua mục này
                ghi(f"  [{idx}/{len(muc_tieu)}] ⚠ Bỏ qua «{it.get('chu_de') or '(chưa đặt tên)'}»: chưa có mã bài/dạng hợp lệ"
                    f"{' (' + bai + ')' if bai else ''} — thầy chọn mã bài cho dòng này rồi sinh lại.")
                continue
            ma_mac_dinh = ds_ma[0][0]
            ghi(f"  [{idx}/{len(muc_tieu)}] {loai} · {muc_code} ({muc_ten_map.get(muc_code, muc_code)}) · {ten_bai or it.get('chu_de') or bai} → cần {so_can} câu đa dạng ({len(ds_ma)} dạng)")
            co, da_de = [], set()
            for lan in range(4):
                thieu = so_can - len(co)
                if thieu <= 0:
                    break
                p = _prompt_hk_ai(lop_i, it, thieu, ds_ma[:10], da_de, ten_chuong=ten_chuong, ten_bai=ten_bai)
                try:
                    t, cat, k = xoay.goi(p)
                except ST.HetKhoa as e:
                    if not tat_ca and not co:
                        raise
                    ghi(f"  ⚠ {e} — giữ các câu đã sinh được.")
                    break
                except Exception as e:                    # lỗi lạ của một lượt (mạng, JSON…) → thử lượt sau
                    ghi(f"  ⚠ {str(e)[:120]}")
                    continue
                moi = 0
                for kb in _tach_khoi_hk(t, mt_env, loai=loai):
                    dong0 = kb.split("\n", 1)[0]
                    if "%[" not in dong0:
                        kb = re.sub(r"^(\\begin\{(?:ex|bt)\})", rf"\1%[{ma_mac_dinh}]", kb, count=1)
                    if "% nguon:" not in kb:
                        kb = re.sub(r"^(\\begin\{(?:ex|bt)\}[^\n]*\n)", r"\1% nguon: AI tự sinh (Ôn thi HK)\n", kb, count=1)
                    de = re.sub(r"\s+", " ", re.sub(r"^\\begin\{(?:ex|bt)\}[^\n]*\n", "", kb).split("\\loigiai")[0]).strip()
                    if not de or de in da_de or len(co) >= so_can:
                        continue
                    da_de.add(de); co.append(kb); moi += 1
                ghi(f"    lượt {lan + 1} ({ST.TEN_NHA.get(k['nha'], k['nha'])} {ST.che(k['khoa'])}): +{moi} câu đạt kiểm tra"
                    + (" · bị ngắt → hỏi tiếp" if cat else "") + f" · có {len(co)}/{so_can}")
            if hd and co:
                co = hd.duyet(co, ngu_canh=f"Toán lớp {lop_i}, {ten_chuong} — {ten_bai}; chủ đề: {it.get('chu_de') or ''}; loại {loai}", muc=muc_code)
            tat_ca += co
        if hd:
            tk = hd.thong_ke
            ghi(f"\n🧑‍⚖️ Hội đồng: {tk['vao']} câu soạn → {tk['dat']} đạt ngay · {tk['sua']} đã sửa · {tk['loai']} bị loại")
        if not tat_ca:
            raise RuntimeError("AI chưa sinh được câu hợp lệ nào. Thầy kiểm tra lại ⚙ Khoá AI…")
        os.makedirs(os.path.join(GOC, "ai-nhap"), exist_ok=True)
        ten_tep = time.strftime("%Y-%m-%d_%H%M%S") + (f"_hoi_dong_ai_lop{lop}.tex" if hd else f"_hk_ai_lop{lop}.tex")
        duong_dan = os.path.join(GOC, "ai-nhap", ten_tep)
        open(duong_dan, "w", encoding="utf-8").write(f"% AI tự sinh cho {nhan}\n\n" + "\n\n".join(tat_ca) + "\n")
        ghi(f"\n📥 Biên dịch thử & nhập {len(tat_ca)} câu vào ngân hàng…")
        so_cau = nhap_cau.nhap([duong_dan], thu=False, in_ra=ghi)
        os.makedirs(os.path.join(GOC, "ai-nhap", "da-nhap"), exist_ok=True)
        try:
            shutil.move(duong_dan, os.path.join(GOC, "ai-nhap", "da-nhap", ten_tep))
        except OSError:
            pass
        ghi(f"\n✓ Hoàn tất: đã nhập {so_cau}/{len(tat_ca)} câu hợp lệ vào ngân hàng (câu lỗi nếu có đã tách vào ai-nhap/_loi/).")
        ra = {"ok": True, "so_cau": so_cau, "tong_sinh": len(tat_ca)}
    except Exception as e:
        ghi(f"Lỗi: {e}")
        ra = {"ok": False}
    ra["nhat_ky"] = cong_viec["nhat_ky"]
    cong_viec.update(dang_chay=False, xong=True, ket_qua=ra)


def chi_muc_cu():
    p = os.path.join(GOC, "du-lieu", "chi_muc.jsonl")
    if not os.path.exists(p):
        return True
    t = os.path.getmtime(p)
    for f in glob.glob(os.path.join(GOC, "cau-hoi", "**", "*.tex"), recursive=True):
        if os.path.getmtime(f) > t:
            return True
    return False

def hop_le(c):
    l, d = c["loai"], c["dap_an"]
    return l == "TL" or (l == "TN" and d and len(d) == 1) or (l == "DS" and d and len(d) == 4) or (l == "TLN" and bool(d))

def du_lieu_cay():
    id_map = tai_id_map()
    kho = collections.defaultdict(lambda: {l: [0, 0, 0, 0] for l in CAC_LOAI})
    moi = collections.defaultdict(lambda: {l: [0, 0, 0, 0] for l in CAC_LOAI})
    ls = doc_lich_su()
    for c in map(json.loads, open(os.path.join(GOC, "du-lieu", "chi_muc.jsonl"), encoding="utf-8")):
        if c["dang_key"] and hop_le(c) and c["muc_chuan"] in CAC_MUC:
            i = CAC_MUC.index(c["muc_chuan"])
            kho[c["dang_key"]][c["loai"]][i] += 1
            if not ls.get(c["ma"]):
                moi[c["dang_key"]][c["loai"]][i] += 1
    # Lớp 4, 5 (tư duy theo SGK KNTT), 8, 9 (SGK KNTT), chuyên đề 10, 11: hiện đủ mục lục kể cả dạng chưa có câu (= 0)
    for ten_f in ("toan4_tuduy", "toan5_tuduy", "toan8_kntt", "toan9_kntt", "toan10_chuyende_kntt", "toan11_chuyende_kntt"):
        try:
            src = json.load(open(os.path.join(GOC, "du-lieu", f"{ten_f}.json"), encoding="utf-8"))
        except Exception:
            continue
        for ch_ in src.get("chuong", []):
            for b in ch_.get("bai", []):
                for j in range(1, len(b.get("dang", [])) + 1):
                    kho[f"{ch_['ma']}?{b['so']}-{j}"]          # defaultdict: tạo ô rỗng nếu chưa có
    ds = []
    for k, v in kho.items():
        m = re.match(r"(\d)([A-Z])(\d+)\?(\d+)-(\d+)", k)
        if not m:
            continue
        t = id_map.get(k, {})
        ds.append({"k": k, "lop": lop_tu_so(m.group(1)), "mon": m.group(2), "chuong": int(m.group(3)),
                   "bai": so_bai_sgk(k, id_map), "dang": int(m.group(5)),
                   "ten_chuong": t.get("chap_name") or f"Chương {m.group(3)} ({k[:3]})",
                   "ten_bai": t.get("lesson_name") or f"Bài {m.group(4)}",
                   "ten_dang": t.get("type_name") or f"Dạng {m.group(5)}", "kho": v, "moi": moi[k]})
    ds.sort(key=lambda d: (d["lop"], 0, 0, d["bai"], d["dang"]) if d["lop"] <= 9 else   # THCS: theo thứ tự bài SGK
                          (d["lop"], "DHC".find(d["mon"]), d["chuong"], d["bai"], d["k"].split("-")[0], d["dang"]))
    ch = cau_hinh()
    mac_dinh = {"so_gd": "SỞ GD&ĐT TP. HỒ CHÍ MINH", "truong": "TRƯỜNG THPT NGUYỄN HỮU CẢNH",
                "nam_hoc": "NĂM HỌC 2026 -- 2027", "thoi_gian": "90 phút", "giao_vien": "Vũ Tiến Lực"}
    mac_dinh.update({k: v for k, v in ch.get("thong_tin_de", {}).items() if not k.startswith("_")})
    ma_tran = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(GOC, "ma-tran")) if f.endswith(".json"))
    return {"dang": ds, "thong_tin": mac_dinh, "ma_tran": ma_tran, "pdflatex": bool(tim_pdflatex()),
            "tong_cau": sum(sum(sum(x) for x in d["kho"].values()) for d in ds)}

def doc_lich_su():
    p = os.path.join(GOC, "du-lieu", "lich_su_dung.json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}

def tom_tat_lich_su():
    ls = doc_lich_su()
    theo_de = collections.Counter(d for v in ls.values() for d in v)
    return {"so_cau": sum(1 for v in ls.values() if v),
            "de": [{"ten": d, "so_cau": n} for d, n in sorted(theo_de.items())]}

def doc_csv(p):
    phan = collections.OrderedDict((l, []) for l in CAC_LOAI)
    with open(p, encoding="utf-8-sig", newline="") as f:
        s = f.read(4096); f.seek(0)
        dl = csv.Sniffer().sniff(s, delimiters=",;\t") if s else csv.excel
        for r in csv.DictReader(f, dialect=dl):
            for l in CAC_LOAI:
                for m in CAC_MUC:
                    v = (r.get(f"{l}_{m}") or "").strip()
                    if v and v not in ("0", "-"):
                        phan[l].append({"dang": r["ma_dang"].strip(), "muc": m, "so": int(float(v))})
    return [{"loai": l, "yeu_cau": y} for l, y in phan.items() if y]

def doc_ma_tran(ten):
    p = os.path.join(GOC, "ma-tran", ten + ".json")
    mt = json.load(open(p, encoding="utf-8"))
    if "ma_tran_csv" in mt and not mt.get("phan"):
        q = mt["ma_tran_csv"]; q = q if os.path.isabs(q) else os.path.join(GOC, q)
        mt["phan"] = doc_csv(q)
    return mt

def ten_an_toan(s):
    s = ten_khong_dau(s or "De", 60) or "De"
    goc, i = s, 2
    while os.path.exists(os.path.join(GOC, "de-da-ra", s)):
        s = f"{goc}_{i}"; i += 1
    return s

def bien_dich_nen(rel):
    cong_viec.update(dang_chay=True, xong=False, nhat_ky="")
    def ghi_log(x):
        cong_viec["nhat_ky"] += x + "\n"
    try:
        bien_dich_thu_muc(os.path.join(GOC, rel), ghi_log)
    except Exception as e:
        ghi_log(f"Lỗi biên dịch: {e}")
    ghi_log("Xong.")
    cong_viec.update(dang_chay=False, xong=True)

def chay_bo_de(cfg, bd):
    import bo_de
    cong_viec.update(dang_chay=True, xong=False, nhat_ky="")
    def ghi_log(x):
        cong_viec["nhat_ky"] += x + "\n"
    try:
        bo_de.chay(cfg, ghi_log, bien_dich=bd)
    except Exception as e:
        ghi_log(f"Lỗi: {e}")
    ghi_log("Xong.")
    cong_viec.update(dang_chay=False, xong=True)

def bien_dich_ts10(out):
    import ts10
    cong_viec.update(dang_chay=True, xong=False, nhat_ky="")
    def ghi_log(x):
        cong_viec["nhat_ky"] += x + "\n"
    try:
        ghi_log("Biên dịch PDF…"); ts10.bien_dich(out, ghi_log)
    except Exception as e:
        ghi_log(f"Lỗi biên dịch: {e}")
    ghi_log("Xong.")
    cong_viec.update(dang_chay=False, xong=True)

def bai_giang_pdf(d, log):
    """Bài giảng PDF chữa đề: xuất đúng bộ câu đã đăng (không đảo) → biên dịch Beamer sửa bài → đưa vào mục lục lớp."""
    import thi_truc_tuyen as T
    bo = d.get("bo") or []
    if not bo:
        return
    log(f"Dựng bài giảng PDF (Beamer sửa bài) cho {len(bo)} bộ câu…")
    mt = dict(d.get("mt") or {})
    mt.update({"ten": ten_khong_dau((d.get("slug") or "bai_giang") + "_baigiang", 60), "so_ma_de": len(bo),
               "ma_de_bat_dau": int(d.get("bat_dau") or 101), "moi_ma_de_cau_khac_nhau": len(bo) > 1, "chon_san": bo,
               "xao_cau": False, "xao_phuong_an": False, "xao_y_dung_sai": False, "xuat_beamer": True, "beamer_tat_ca": True, "xuat_leftnote": False,
               "xuat_word": False, "xuat_word_k12": False, "xuat_word_de": False, "de_cuong": False})
    mt.pop("tranh_ma", None)
    p = os.path.join(GOC, "du-lieu", "_ma_tran_tam.json")
    json.dump(mt, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    rc, ra = chay([os.path.join(SCRIPTS, "tron_de.py"), p])
    m = re.search(r"^THU_MUC:(.*)$", ra, re.M)
    if rc != 0 or not m:
        log("✗ Chưa xuất được đề cho bài giảng PDF:\n" + ra[-800:]); return
    thu = os.path.join(GOC, m.group(1).strip()); tex = os.path.join(thu, "tex")
    pdfl = tim_pdflatex()
    if not pdfl:
        log("✗ Máy chưa có pdflatex — bỏ qua bài giảng PDF."); return
    for i in range(len(bo)):
        so = int(d.get("bat_dau") or 101) + i
        f = f"BeamerTrang_{so}.tex"
        if not os.path.exists(os.path.join(tex, f)):
            log(f"   ✗ không thấy {f}"); continue
        for _ in range(2):
            subprocess.run([pdfl, "-interaction=nonstopmode", f], cwd=tex, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
        pdf = os.path.join(tex, f[:-4] + ".pdf")
        if not os.path.exists(pdf):
            log(f"   ✗ biên dịch lỗi {f} (xem {os.path.relpath(tex, GOC)}/{f[:-4]}.log)"); continue
        nhieu = len(bo) > 1
        sl = T.them_bai_giang(f"{d.get('slug')}{'-' + str(so) if nhieu else ''}-pdf",
                              f"{d.get('ten')}{' – Mã ' + str(so) if nhieu else ''} – chữa đề (PDF)", int(d.get("lop") or 10), "pdf",
                              open(pdf, "rb").read(), ghi_de=True, nguon=os.path.relpath(pdf, GOC))
        log(f"   ✓ bài giảng PDF: bai-giang/{sl}/")


def de_in_song_song(x, log):
    """🖨 Bộ đề PDF in trên lớp — ĐÚNG các câu vừa đăng (link thi / bài giảng), cùng thứ tự, cùng phương án,
    mã đề trùng mã trên mạng; lưu vào thư mục đề mặc định (de-da-ra/Lớp N/…) kèm lời giải, đáp án Excel."""
    bo = [b for b in (x.get("bo") or []) if any(b.get(l) for l in ("TN", "DS", "TLN", "TL"))]
    if not bo:
        return
    mt = dict(x.get("mt") or {})
    ten = (x.get("ten") or mt.get("ten_ky_thi") or "Đề kiểm tra").strip()
    mt.update({"ten": ten_khong_dau(f"{x.get('slug') or ten}_in_tren_lop", 60) or "De_in_tren_lop", "ten_ky_thi": ten,
               "so_ma_de": len(bo), "ma_de_bat_dau": int(x.get("bat_dau") or 101), "moi_ma_de_cau_khac_nhau": len(bo) > 1,
               "chon_san": bo, "sap_xep": "giu_nguyen", "xao_cau": False, "xao_phuong_an": False, "xao_y_dung_sai": False,
               "loi_giai_rieng": True, "de_cuong": False, "xuat_beamer": False, "xuat_leftnote": False,
               "xuat_word": False, "xuat_word_k12": False, "xuat_word_de": False, "kem_phieu_omr": bool(x.get("kem_phieu_omr"))})
    for k in ("tranh_ma", "thu_muc_ra"):
        mt.pop(k, None)
    if not mt.get("phan"):                     # bộ câu đến từ nơi khác (bài giảng): dựng ma trận tối thiểu theo số câu
        mt["phan"] = [{"loai": l, "yeu_cau": [{"dang": "", "muc": "", "so": len(bo[0].get(l) or [])}]} for l in ("TN", "DS", "TLN", "TL") if bo[0].get(l)]
    log(f"\n🖨 Bộ đề PDF in trên lớp (đúng {sum(len(v) for v in bo[0].values())} câu đã đăng, {len(bo)} mã đề)…")
    p = os.path.join(GOC, "du-lieu", "_ma_tran_tam.json")
    json.dump(mt, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    rc, ra = chay([os.path.join(SCRIPTS, "tron_de.py"), p])
    m = re.search(r"^THU_MUC:(.*)$", ra, re.M)
    if rc != 0 or not m:
        log("   ✗ Chưa tạo được bộ đề in:\n" + ra[-600:]); return
    thu = os.path.join(GOC, m.group(1).strip())
    if tim_pdflatex():
        bien_dich_thu_muc(thu, lambda s: log("   " + s) if ("✗" in s or "✓" in s) else None)
    else:
        log("   (máy chưa có pdflatex — mở thư mục tex/ bằng TeXstudio để in)")
    log(f"   ✓ Bộ đề in trên lớp: {os.path.relpath(thu, GOC)}")
    cong_viec["de_in"] = os.path.relpath(thu, GOC)


def cap_nhat_so_tay_nen(cac_bai=None, dang_web=True):
    """Tự động kết xuất lại thẻ ảnh điện thoại cho bài vừa lưu/nhập và đẩy lên Cloudflare Pages nếu đã dựng dự án."""
    try:
        import the_kien_thuc, thi_truc_tuyen as T
        the_kien_thuc.cap_nhat_site(cac_bai=cac_bai, in_ra=lambda *_: None)
        if dang_web and T.cau_hinh().get("da_tao_du_an") and not cong_viec.get("dang_chay"):
            dang_thi_nen()
    except Exception:
        pass


def dang_thi_nen(viec=None, sau=None):
    """Đổi đề (nếu có) rồi đăng thư mục thi-truc-tuyen/site lên Cloudflare Pages; `sau` chạy tiếp (vd tạo bộ đề in)."""
    import thi_truc_tuyen as T
    cong_viec.update(dang_chay=True, xong=False, nhat_ky="", thi_url="", de_in="")
    def ghi_log(x):
        cong_viec["nhat_ky"] += x + "\n"
    try:
        if viec:
            viec(ghi_log)
        cong_viec["thi_url"] = T.dang(ghi_log)
        cong_viec["thi_ok"] = True
    except Exception as e:
        cong_viec["thi_ok"] = False
        ghi_log(f"✗ {e}")
    if sau:
        try:
            sau(ghi_log)
        except Exception as e:
            ghi_log(f"   ✗ bộ đề in: {e}")
    ghi_log("Xong.")
    cong_viec.update(dang_chay=False, xong=True)

class XuLy(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def gui(self, ma, du_lieu, loai="application/json; charset=utf-8"):
        b = du_lieu if isinstance(du_lieu, bytes) else json.dumps(du_lieu, ensure_ascii=False).encode("utf-8")
        self.send_response(ma); self.send_header("Content-Type", loai)
        self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(b)

    def doc_than(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        lan_ping[0] = time.time()
        try:
            if u.path in ("/", "/index.html"):
                return self.gui(200, open(os.path.join(SCRIPTS, "ung_dung.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path == "/tong_hop.js":
                return self.gui(200, open(os.path.join(SCRIPTS, "tong_hop.js"), "rb").read(), "text/javascript; charset=utf-8")
            if u.path == "/api/du-lieu":
                return self.gui(200, du_lieu_cay())
            if u.path == "/api/ma-tran":
                return self.gui(200, doc_ma_tran(q["ten"][0]))
            if u.path == "/api/lich-su":
                return self.gui(200, tom_tat_lich_su())
            if u.path == "/api/trang-thai":
                return self.gui(200, cong_viec)
            if u.path == "/trinh-chieu-app":
                return self.gui(200, open(os.path.join(GOC, "khung", "TrinhChieu", "ung_dung_trinh_chieu.html"), "rb").read(),
                                "text/html; charset=utf-8")
            if u.path == "/so-tay":
                self.send_response(302); self.send_header("Location", "/so-tay/"); self.end_headers(); return
            if u.path.startswith("/so-tay/"):
                import the_kien_thuc
                goc_st = os.path.realpath(the_kien_thuc.THU_SITE_SOTAY)
                sub = u.path[len("/so-tay/"):] or "index.html"
                if sub in ("index.html", "du-lieu.json") and not os.path.exists(os.path.join(goc_st, sub)):
                    the_kien_thuc.ghi_trang_so_tay(lambda *_: None)
                fp = os.path.realpath(os.path.join(goc_st, sub))
                if (fp == goc_st or fp.startswith(goc_st + os.sep)) and os.path.isfile(fp):
                    ext = os.path.splitext(fp)[1].lower()
                    loai = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8",
                            ".png": "image/png"}.get(ext, "application/octet-stream")
                    return self.gui(200, open(fp, "rb").read(), loai)
                return self.gui(404, {"loi": "Chưa có thẻ ảnh cho bài này."})
            if u.path == "/so-tay-zip":
                from urllib.parse import quote
                import the_kien_thuc
                lop_q = (q.get("lop") or [""])[0]
                ch_q = (q.get("chuong") or [""])[0]
                du_lieu_zip = the_kien_thuc.dong_goi_zip(lop=int(lop_q) if lop_q.isdigit() else None, chuong=ch_q or None)
                ten_z = f"TheKienThuc_Toan{lop_q or 'THPT'}{('_' + ch_q) if ch_q else ''}.zip"
                self.send_response(200); self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Length", str(len(du_lieu_zip)))
                self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(ten_z))
                self.end_headers(); self.wfile.write(du_lieu_zip); return
            if u.path == "/phbl-slide":
                rel_p = (q.get("p") or [""])[0]
                if rel_p:
                    goc = os.path.realpath(os.path.join(GOC, "de-da-ra"))
                    fp = os.path.realpath(os.path.join(GOC, rel_p))
                    if fp.startswith(goc + os.sep) and os.path.isfile(fp):
                        return self.gui(200, open(fp, "rb").read(), "text/html; charset=utf-8")
                if globals().get("_PHBL_WEB_TAM"):
                    return self.gui(200, _PHBL_WEB_TAM.encode("utf-8"), "text/html; charset=utf-8")
                return self.gui(404, {"loi": "Chưa có slide trình chiếu nào."})
            if u.path == "/api/ping":
                return self.gui(200, {"ok": True, "ban": MA_KHOI, "cu": ma_ma_nguon() != MA_KHOI})
            if u.path == "/tai":            # tải file đề đã xuất (chỉ trong de-da-ra)
                from urllib.parse import quote
                goc = os.path.realpath(os.path.join(GOC, "de-da-ra"))
                f = os.path.realpath(os.path.join(GOC, (q.get("p") or [""])[0]))
                if not f.startswith(goc + os.sep) or not os.path.isfile(f):
                    return self.gui(404, {"loi": "không có file"})
                b = open(f, "rb").read(); ten = os.path.basename(f)
                loai = {".html": "text/html; charset=utf-8", ".pdf": "application/pdf", ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}.get(os.path.splitext(f)[1].lower(), "application/octet-stream")
                self.send_response(200); self.send_header("Content-Type", loai); self.send_header("Content-Length", str(len(b)))
                self.send_header("Content-Disposition", ("inline" if f.endswith((".pdf", ".html")) and "xem" in q else "attachment") + "; filename*=UTF-8''" + quote(ten))
                self.end_headers(); self.wfile.write(b); return
            self.gui(404, {"loi": "không có"})
        except Exception as e:
            self.gui(500, {"loi": str(e)})

    def do_POST(self):
        u = urlparse(self.path); lan_ping[0] = time.time()
        try:
            d = self.doc_than()
            if isinstance(d, dict) and isinstance(d.get("van_ban"), str):   # văn bản dán từ AI: gỡ rác trích dẫn của Gemini/ChatGPT
                import don_rac_ai
                d["van_ban"] = don_rac_ai.don(d["van_ban"])
            if u.path == "/api/xuat":
                mt = d["ma_tran"]; thu = d.get("thu", False)
                if not any(p["yeu_cau"] for p in mt.get("phan", [])):
                    return self.gui(200, {"ok": False, "nhat_ky": "Ma trận chưa có số câu nào."})
                if thu:
                    p = os.path.join(GOC, "du-lieu", "_ma_tran_tam.json")
                    mt = {**mt, "ten": "_xem_truoc"}
                else:
                    mt = {**mt, "ten": ten_khong_dau(mt.get("ten") or "De", 60) or "De"}
                    p = os.path.join(GOC, "ma-tran", mt["ten"] + ".json")
                    if mt.get("chon_san"):      # bộ câu đã xác nhận: lưu ma trận sạch, chạy bằng file tạm có danh sách câu
                        json.dump({k: v for k, v in mt.items() if k != "chon_san"}, open(p, "w", encoding="utf-8"),
                                  ensure_ascii=False, indent=2)
                        p = os.path.join(GOC, "du-lieu", "_ma_tran_tam.json")
                json.dump(mt, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
                rc, log = chay([os.path.join(SCRIPTS, "tron_de.py"), p] + (["--thu"] if thu else []))
                ok = rc == 0
                m = re.search(r"^THU_MUC:(.*)$", log, re.M)
                rel = m.group(1).strip() if m else ""
                log = re.sub(r"^THU_MUC:.*\n?", "", log, flags=re.M)
                dang_bd = False
                if ok and rel and not thu and d.get("bien_dich") and tim_pdflatex():
                    dang_bd = True
                    threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
                bo = None
                if thu and ok:
                    try:
                        import xem_truoc
                        x = json.load(open(os.path.join(GOC, "du-lieu", "_xem_truoc.json"), encoding="utf-8"))
                        bo = {"khac_cau": x["khac_cau"], "bo": xem_truoc.bo_cau(x["bo"])}
                    except Exception as e:
                        log += f"\n(không dựng được bản xem trước: {e})"
                ma_dung = []
                if ok and rel and not thu:
                    try:
                        ma_dung = json.load(open(os.path.join(GOC, rel, "_ma_cau_dung.json"), encoding="utf-8"))
                    except Exception:
                        pass
                return self.gui(200, {"ok": ok, "nhat_ky": log, "ten": mt["ten"], "thu_muc": rel, "bien_dich": dang_bd, "xem": bo,
                                      "ma_dung": ma_dung})
            if u.path == "/api/thu-muc-de":  # cây thư mục đề + sắp xếp thư mục cũ theo lớp / chương / kỳ
                import sap_xep_de as SX
                v = d.get("viec") or "xem"
                if v in ("don_rac_xem", "don_rac"):
                    import thu_muc_de as TM
                    return self.gui(200, {"ok": True, **TM.don_rac(v == "don_rac")})
                if v in ("ds", "ghim", "ghi", "cat"):          # giao diện Thư mục đề theo lớp
                    import thu_muc_de as TM
                    try:
                        moi = None
                        if v == "ghim":
                            TM.ghim(d.get("p"), bool(d.get("bat", True)))
                        elif v == "ghi":
                            TM.ghi_chu(d.get("p"), d.get("noi"))
                        elif v == "cat":
                            moi = TM.cat(d.get("p"))
                    except ValueError as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                    import glob as _g
                    return self.gui(200, {"ok": True, **TM.danh_sach(), "moi": moi, "so_cu": len(SX.ke_hoach()),
                                          "co_hoan_tac": bool(_g.glob(os.path.join(SX.NHAT_KY, "*.json")))})
                dong = []
                if v == "lam":
                    SX.lam(dong.append)
                elif v == "hoan_tac":
                    SX.hoan_tac(dong.append)
                import glob as _g
                return self.gui(200, {"ok": True, "cay": SX.cay(), "ke_hoach": SX.ke_hoach(), "nhat_ky": "\n".join(dong),
                                      "co_hoan_tac": bool(_g.glob(os.path.join(SX.NHAT_KY, "*.json")))})
            if u.path == "/api/tep-de":     # file PDF / Excel / Word ở gốc thư mục đề vừa xuất
                thu = os.path.realpath(os.path.join(GOC, d.get("thu_muc") or ""))
                if not thu.startswith(os.path.realpath(os.path.join(GOC, "de-da-ra")) + os.sep) or not os.path.isdir(thu):
                    return self.gui(200, {"ok": False, "ds": []})
                ds = sorted(f for f in os.listdir(thu) if os.path.splitext(f)[1].lower() in (".pdf", ".xlsx", ".docx"))
                return self.gui(200, {"ok": True, "ds": [{"ten": f, "p": os.path.relpath(os.path.join(thu, f), GOC)} for f in ds]})
            if u.path == "/api/de-ai/kiem":
                import de_ai
                return self.gui(200, de_ai.kiem(d.get("van_ban") or "", d.get("can")))
            if u.path == "/api/khoi-dong-lai":
                if cong_viec.get("dang_chay"):
                    return self.gui(200, {"ok": False, "loi": "Đang có việc chạy, đợi xong rồi khởi động lại."})
                self.gui(200, {"ok": True})
                threading.Thread(target=khoi_dong_lai, args=(self.server.server_address[1],), daemon=True).start()
                return
            if u.path.startswith("/api/thi/"):
                import thi_truc_tuyen as T
                viec = u.path.rsplit("/", 1)[1]
                if viec == "ds":
                    ds = T.danh_sach()
                    for x in ds:
                        try:
                            x["pl"] = T.phan_loai(x, ds)
                        except Exception:
                            x["pl"] = {"lop": 0, "chuong": "", "chuong_so": 0, "bai": "", "bai_so": 0}
                    return self.gui(200, {"ok": True, "ds": ds, "cau_hinh": T.cau_hinh(), "goc": T.goc_url(),
                                          "co_node": T.co_node()})
                if viec == "cau-hinh":
                    c = T.luu_cau_hinh(d)
                    return self.gui(200, {"ok": True, "cau_hinh": c, "goc": T.goc_url(c)})
                if viec == "du-lieu":
                    import trinh_chieu
                    nk = []
                    try:
                        du = trinh_chieu.lap_du_lieu(d.get("ma") or [], (d.get("ten") or "Đề thi").strip(), in_ra=nk.append)
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e), "nhat_ky": "\n".join(nk)})
                    return self.gui(200, {"ok": True, "du_lieu": du, "nhat_ky": "\n".join(nk)})
                if viec == "tk-ds":
                    return self.gui(200, T.goi("tk/ds"))
                if viec == "tk-nhap":
                    return self.gui(200, T.nhap_hs(d.get("van_ban") or "", d.get("lop") or ""))
                if viec == "tk-dat-lai":
                    return self.gui(200, T.dat_lai_mk(d.get("ten") or ""))
                if viec == "tk-khoa":
                    return self.gui(200, T.goi("tk/khoa", {"ten": d.get("ten"), "khoa": bool(d.get("khoa"))}))
                if viec == "tk-xoa":
                    return self.gui(200, T.goi("tk/xoa", {"ten": d.get("ten")}))
                if viec == "gv-them":
                    return self.gui(200, T.them_gv(d.get("ten"), d.get("ho_ten"), d.get("mk")))
                if viec == "phieu":
                    return self.gui(200, {"ok": True, "html": T.phieu_tai_khoan(d.get("lop") or "")})
                if viec in ("theo-doi", "theo-doi-dat", "de-giao", "de-giao-ds", "bang-diem", "lo-hong"):
                    return self.gui(200, T.goi(viec, d))
                if viec == "loi-nhan":
                    return self.gui(200, T.goi("loi-nhan", {"ds": d.get("ds") or []}))
                if viec == "tong-hop":
                    return self.gui(200, T.goi("tong-hop", {"lop": d.get("lop") or ""}))
                if viec == "diem":
                    return self.gui(200, T.goi("diem", {"nhom": d.get("nhom")}))
                if viec == "luot-them":
                    return self.gui(200, T.goi("luot/them", {"tk": d.get("tk"), "nhom": d.get("nhom"), "so": int(d.get("so") or 1)}))
                if viec == "bai-xoa":
                    return self.gui(200, T.goi("bai/xoa", {"id": d.get("id")}))
                if viec == "de-sua":
                    ds = T.danh_sach()
                    for x in ds:
                        if x["slug"] == d.get("slug") and x.get("loai") != "bai_giang":
                            x["lop_giao"] = T.chuan_lop(d.get("lop_giao") or ""); x["so_luot"] = int(d.get("so_luot") or 0)
                            for y in ds:      # nhóm: áp cho mã con
                                if y.get("nhom") == x["slug"]:
                                    y["lop_giao"], y["so_luot"] = x["lop_giao"], x["so_luot"]
                    T.luu_ds(ds)
                    return self.gui(200, {"ok": T.dong_bo_de(lambda *_: None)})
                if viec == "bg-nguon":
                    return self.gui(200, {"ok": True, "ds": T.nguon_ung_dung()})
                if viec == "bg-json":
                    try:
                        return self.gui(200, {"ok": True, "du_lieu": json.loads(T.doc_nguon(d["duong_dan"]).decode("utf-8"))})
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                if viec.startswith("tu-luan-"):                         # luyện tập tự luận: prompt / AI / kiểm tra / PDF / kho riêng
                    import tu_luan as TL, base64 as _b64
                    try:
                        tep = [(x.get("mime") or "image/jpeg", x["base64"]) for x in (d.get("tep") or []) if x.get("base64")][:12]
                        pr = lambda: TL.prompt(d.get("che_do") or "theo_bai", d.get("lop") or "", d.get("bai") or "", d.get("muc") or "tb", int(d.get("so_cau") or 6),
                                               d.get("de_go") or "", bool(tep or d.get("co_tep")), d.get("ghi_chu") or "", bool(d.get("song_song")), bool(d.get("kien_thuc", True)), bool(d.get("tong_hop")), bool(d.get("pdf_gv")))
                        if viec == "tu-luan-prompt":
                            return self.gui(200, {"ok": True, "prompt": pr()})
                        if viec == "tu-luan-ai":
                            import sinh_tuong_tu as ST
                            van, cat, k_ = ST.XoayKhoa(ghi=lambda x: None, timeout=300, max_tok=16000).goi(pr(), tep=tep or None)
                            return self.gui(200, {"ok": True, "json": van, "nha": ST.TEN_NHA.get(k_["nha"], k_["nha"])})
                        if viec.startswith("tu-luan-vdm-"):      # 📘 phiếu ví dụ mẫu (TB – khá): ví dụ có lời giải | 3 câu tương tự, 2 trang A4
                            import vi_du_mau as VM
                            v = viec[12:]
                            pv = lambda: VM.prompt(d.get("lop") or "", d.get("bai") or "", d.get("so_dang") or 4, d.get("de_go") or "", bool(tep or d.get("co_tep")), d.get("ghi_chu") or "", d.get("muc") or "tb_kha", bool(d.get("tai_lieu")))
                            if v == "ai" and d.get("tai_lieu") and not tep and not (d.get("de_go") or "").strip():
                                raise ValueError("Chế độ lấy từ tài liệu: thầy đính kèm PDF / ảnh hoặc dán đề trước.")
                            if v == "prompt":
                                return self.gui(200, {"ok": True, "prompt": pv()})
                            if v == "ai":
                                import sinh_tuong_tu as ST
                                van, cat, k_ = ST.XoayKhoa(ghi=lambda x: None, timeout=300, max_tok=16000).goi(pv(), tep=tep or None)
                                return self.gui(200, {"ok": True, "json": van, "nha": ST.TEN_NHA.get(k_["nha"], k_["nha"])})
                            if v == "nhap":
                                if "Chưa thấy tài liệu" in (d.get("json") or "")[:300] and "{" not in d["json"]:
                                    raise ValueError("AI báo chưa thấy tài liệu: thầy đính kèm lại PDF / ảnh rồi thử lại.")
                                js = TL.trich_json(d.get("json") or "")
                                if d.get("tai_lieu"):
                                    js["tai_lieu"] = True
                                dl = VM.chuan(js); loi, cb = VM.kiem_tra(dl)
                                return self.gui(200, {"ok": not loi, "du_lieu": dl, "canh_bao": cb, "loi": "; ".join(loi[:5])})
                            if v in ("pdf", "xem"):
                                r = VM.xuat(d["du_lieu"], d.get("gv") or "", d.get("truong") or "", d.get("co_chu") or "auto", bool(d.get("dap_an", True)), v == "xem", bool(d.get("dong_ke", True)),
                                            dap_so=bool(d.get("dap_so", True)), in_qr=bool(d.get("in_qr")), qr_url=d.get("qr_url") or "", luu_drive=d.get("luu_drive") or "", mat_khau=d.get("mat_khau") or "", thu_muc_drive=d.get("thu_muc_drive") or "")
                                return self.gui(200, {"ok": True, "tep": [os.path.basename(x) for x in r["ds"]], "trang": r["trang"], "chu": r["chu"], "canh_bao": r["canh_bao"], "pdf": _b64.b64encode(open(r["pdf"], "rb").read()).decode()})
                            if v == "luu":
                                VM.luu(d["du_lieu"]); return self.gui(200, {"ok": True, "ds": VM.ds()})
                            if v == "mo":
                                return self.gui(200, {"ok": True, "du_lieu": VM.mo(d["tep_mau"])})
                            if v == "bo":
                                VM.bo(d["tep_mau"])
                            return self.gui(200, {"ok": True, "ds": VM.ds()})
                        if viec == "tu-luan-bs-prompt":
                            return self.gui(200, {"ok": True, "prompt": TL.prompt_bo_sung(d["du_lieu"])})
                        if viec == "tu-luan-bs-ai":              # AI viết thêm phần giáo viên + lời giải ghi tắt cho phiếu đang mở
                            import sinh_tuong_tu as ST
                            van, cat, k_ = ST.XoayKhoa(ghi=lambda x: None, timeout=300, max_tok=16000).goi(TL.prompt_bo_sung(d["du_lieu"]))
                            return self.gui(200, {"ok": True, "du_lieu": TL.tron_bo_sung(d["du_lieu"], TL.trich_json(van)), "nha": ST.TEN_NHA.get(k_["nha"], k_["nha"])})
                        if viec == "tu-luan-nhap":
                            js = TL.trich_json(d.get("json") or "")
                            if isinstance(js.get("bo_sung"), list) and not js.get("cau"):
                                if not (d.get("du_lieu") or {}).get("cau"):
                                    raise ValueError("Đây là khối bổ sung: hãy nhập phiếu gốc trước rồi mới dán khối này.")
                                js = TL.tron_bo_sung(d["du_lieu"], js)
                            dl = TL.chuan(js); loi, cb = TL.kiem_tra(dl)
                            return self.gui(200, {"ok": not loi, "du_lieu": dl, "loi_ds": loi[:12], "canh_bao": cb[:10], "loi": ("Dữ liệu chưa đúng: " + "; ".join(loi[:5])) if loi else ""})
                        if viec == "tu-luan-xem-cau":
                            p = TL.xem_mot_cau(d["cau"], d.get("muc") or "tb")
                            return self.gui(200, {"ok": True, "pdf": _b64.b64encode(open(p, "rb").read()).decode()})
                        if viec == "tu-luan-so-dong":
                            return self.gui(200, {"ok": True, "dong": TL.so_dong_tu_dong(d["du_lieu"], d.get("muc") or "tb", d.get("kieu") or "auto", int(d.get("n_co_dinh") or 6))})
                        if viec in ("tu-luan-pdf", "tu-luan-xem-phieu"):
                            r = TL.xuat_pdf(d["du_lieu"], muc=d.get("muc"), kieu=d.get("kieu") or "auto", n_co_dinh=d.get("n_co_dinh") or 6, gv=d.get("gv") or "",
                                            truong=d.get("truong") or "", tiet_kiem=bool(d.get("tiet_kiem", True)), dap_an=bool(d.get("dap_an")),
                                            phien_ban=d.get("phien_ban") or [], goi_y=bool(d.get("goi_y", True)),
                                            co_dong=d.get("co_dong") or "nho", dong_giua=bool(d.get("dong_giua")), dien_cuoi=bool(d.get("dien_cuoi", True)), song_song=bool(d.get("song_song")),
                                            so_trang=d.get("so_trang") or 0, co_chu=d.get("co_chu") or "auto", kien_thuc=bool(d.get("kien_thuc", True)), do_kho=bool(d.get("do_kho", True)), tieu_de_phan=bool(d.get("tieu_de_phan", True)),
                                            loi_giai=bool(d.get("loi_giai")), qr_url=d.get("qr_url") or "", in_qr=bool(d.get("in_qr")), luu_drive=d.get("luu_drive") or "",
                                            mat_khau=d.get("mat_khau") or "", thu_muc_drive=d.get("thu_muc_drive") or "", xem_truoc=(viec == "tu-luan-xem-phieu"),
                                            beamer_kt=bool(d.get("beamer_kt")), beamer_cau=bool(d.get("beamer_cau")), beamer_lg=bool(d.get("beamer_lg")), bang=d.get("bang") or "den", pdf_gv=bool(d.get("pdf_gv")))
                            return self.gui(200, {"ok": True, "tep": [os.path.basename(x) for x in (r["ds"] + ([r["dap_an"]] if r["dap_an"] else []) + ([r["loi_giai"]] if r.get("loi_giai") else []) + ([r["giao_vien"]] if r.get("giao_vien") else []) + r.get("beamer", []))], "thu_muc": os.path.dirname(r["pdf"]), "thong_tin": r.get("thong_tin") or [], "qr_url": r.get("qr_url") or "", "canh_bao": r.get("canh_bao") or [], "loi_giai": os.path.basename(r["loi_giai"]) if r.get("loi_giai") else "",
                                                  "pdf": _b64.b64encode(open(r["pdf"], "rb").read()).decode()})
                        if viec == "tu-luan-luu":
                            return self.gui(200, {"ok": True, **TL.luu_kho(d["du_lieu"])})
                        if viec == "tu-luan-danh-dau":
                            return self.gui(200, {"ok": True, "n": TL.danh_dau(d.get("ids") or [], bool(d.get("sai", True)))})
                        if viec == "tu-luan-on":
                            return self.gui(200, {"ok": True, **TL.on_tap(d.get("so") or 5, d.get("lop") or "")})
                        if viec == "tu-luan-yt-luu":
                            return self.gui(200, {"ok": True, "id": TL.yt_luu(d["du_lieu"], d.get("opt") or {}, d.get("ten") or "")})
                        if viec == "tu-luan-apps-script":
                            return self.gui(200, {"ok": True, "ma": open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "apps_script_loi_giai.gs"), encoding="utf-8").read()})
                        if viec == "tu-luan-yt-ds":
                            return self.gui(200, {"ok": True, "ds": TL.yt_ds()})
                        if viec == "tu-luan-yt-mo":
                            return self.gui(200, {"ok": True, **TL.yt_mo(d["id"])})
                        if viec == "tu-luan-yt-xoa":
                            return self.gui(200, {"ok": True, "n": TL.yt_xoa(d.get("ids") or [])})
                        if viec == "tu-luan-yt-gop":
                            r = TL.gop_de_cuong(d.get("ids") or [], d)
                            return self.gui(200, {"ok": True, "tep": [os.path.basename(x) for x in r["ds"]], "thu_muc": r["thu_muc"], "so_phieu": r["so_phieu"],
                                                  "pdf": _b64.b64encode(open(r["pdf"], "rb").read()).decode()})
                        if viec == "tu-luan-kho":
                            return self.gui(200, {"ok": True, "ds": TL.ds_kho(d.get("lop") or "", d.get("muc") or "", d.get("q") or "")})
                        if viec == "tu-luan-xoa":
                            return self.gui(200, {"ok": True, "tong": TL.xoa_kho(d.get("ids") or [])})
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                if viec.startswith("giai-sgk"):                        # giải bài tập SGK trình chiếu: AI / câu lệnh / xem thử / lưu
                    import giai_sgk_web as GS
                    try:
                        tep = [(x.get("mime") or "image/jpeg", x["base64"]) for x in (d.get("tep") or []) if x.get("base64")][:12]
                        if viec == "giai-sgk-prompt":
                            return self.gui(200, {"ok": True, "prompt": (GS.prompt_sua(d["cau"], d.get("ghi_chu") or "", d.get("ten") or "", d.get("lop") or "", bool(d.get("co_tep")))
                                                                         if d.get("cau") else GS.prompt(d.get("ten") or "", d.get("lop") or "", d.get("ghi_chu") or "", bool(d.get("co_tep"))))})
                        if viec == "giai-sgk-html":
                            dl = GS.trich_json(d.get("json") or "")
                            loi, cb = GS.kiem_tra(dl)
                            ra = {"ok": not loi, "canh_bao": cb[:10], "loi_ds": loi[:12], "du_lieu": dl, "ten": (dl.get("ten_bai") or "").strip(), "lop": dl.get("lop"),
                                  "so_cau": len(dl.get("cau") or []) if isinstance(dl.get("cau"), list) else 0}
                            if loi:
                                ra["loi"] = "Dữ liệu chưa đúng: " + "; ".join(loi[:6])
                            else:
                                ra["html"] = GS.dung_html(dl, int(d.get("bat_dau") or 0))
                            return self.gui(200, ra)
                        if viec == "giai-sgk-cau-html":                    # xem thử RIÊNG một câu (bìa → câu → bảng đáp số, mở thẳng câu đó)
                            c = d.get("cau")
                            loi, _ = GS.kiem_tra({"cau": [c]})
                            if loi:
                                return self.gui(200, {"ok": False, "loi": "; ".join(loi[:4])})
                            return self.gui(200, {"ok": True, "html": GS.dung_html({"ten_bai": d.get("ten") or "Xem thử một câu", "lop": d.get("lop"), "cau": [c]}, 1)})
                        if viec in ("giai-sgk-ai", "giai-sgk-sua-ai"):
                            import sinh_tuong_tu as ST
                            if viec == "giai-sgk-ai":
                                p_ = GS.prompt(d.get("ten") or "", d.get("lop") or "", d.get("ghi_chu") or "", bool(tep))
                            else:
                                p_ = GS.prompt_sua(d["cau"], d.get("ghi_chu") or "", d.get("ten") or "", d.get("lop") or "", bool(tep))
                            van, cat, k_ = ST.XoayKhoa(ghi=lambda x: None, timeout=300, max_tok=16000).goi(p_, tep=tep or None)
                            if viec == "giai-sgk-ai":
                                return self.gui(200, {"ok": True, "json": van, "cat": bool(cat), "nha": ST.TEN_NHA.get(k_["nha"], k_["nha"])})
                            return self.gui(200, {"ok": True, "cau": GS.trich_cau(van), "nha": ST.TEN_NHA.get(k_["nha"], k_["nha"])})
                        if viec == "giai-sgk-thay-cau":                    # thay đúng một câu bằng câu mới nhập
                            moi = GS.trich_cau(d.get("moi") or "")
                            dl = d["du_lieu"]; i = int(d["i"])
                            dl["cau"][i] = moi
                            return self.gui(200, {"ok": True, "du_lieu": dl})
                        if viec == "giai-sgk-luu":
                            dl = d["du_lieu"]; loi, _ = GS.kiem_tra(dl)
                            if loi:
                                raise ValueError("Chưa lưu được vì dữ liệu còn lỗi: " + "; ".join(loi[:4]))
                            return self.gui(200, {"ok": True, "slug": GS.luu_bai(d.get("slug") or d.get("ten"), d.get("ten") or dl.get("ten_bai") or "Bài", d.get("lop") or dl.get("lop"), dl)})
                        if viec == "giai-sgk-ds":
                            return self.gui(200, {"ok": True, "ds": GS.ds_bai()})
                        if viec == "giai-sgk-mo":
                            return self.gui(200, {"ok": True, **GS.mo_bai(d["slug"])})
                        if viec == "giai-sgk-xoa":
                            GS.xoa_bai(d["slug"]); return self.gui(200, {"ok": True})
                    except json.JSONDecodeError as e:
                        return self.gui(200, {"ok": False, "loi": f"JSON chưa hợp lệ (dòng {e.lineno}, cột {e.colno}): {e.msg}."})
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                if cong_viec.get("dang_chay"):
                    return self.gui(200, {"ok": False, "loi": "Đang có việc chạy, đợi xong rồi bấm lại."})
                if viec == "bg-dang":
                    import base64
                    try:
                        if d.get("duong_dan"):
                            noi = T.doc_nguon(d["duong_dan"])
                        elif d.get("base64"):
                            noi = base64.b64decode(d["base64"])
                        else:
                            noi = (d.get("html") or "").encode("utf-8")
                        if not noi:
                            raise RuntimeError("Chưa có nội dung bài giảng.")
                        slug = T.them_bai_giang(d.get("slug"), (d.get("ten") or "Bài giảng").strip(), int(d.get("lop") or 10),
                                                d.get("kieu") or "html", noi, bool(d.get("ghi_de")), d.get("nguon") or "",
                                                d.get("chuong") or "", d.get("bai") or "", d.get("chuong_so") or 0)
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                    if d.get("dang_ngay", True):
                        de_in = d.get("de_in")
                        threading.Thread(target=dang_thi_nen, kwargs={"sau": (lambda log: de_in_song_song(de_in, log)) if de_in else None},
                                         daemon=True).start()
                    return self.gui(200, {"ok": True, "slug": slug, "url": f"{T.goc_url()}/bai-giang/{slug}/",
                                          "muc_luc": f"{T.goc_url()}/toan{int(d.get('lop') or 10)}/"})
                if viec == "bg-hs":
                    try:
                        T.dat_hs(d.get("slug"), bool(d.get("hs")))
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                    threading.Thread(target=dang_thi_nen, daemon=True).start()
                    return self.gui(200, {"ok": True})
                if viec == "phieu-web":      # phiếu học tập → HTML (+ đăng lên web: chỉ GV hoặc cho HS khối lớp)
                    import phieu_web
                    dong = []
                    try:
                        p, P = phieu_web.ghi(d.get("thu_muc") or "", dong.append)
                        ra = {"ok": True, "tep": os.path.relpath(p, GOC), "nhat_ky": "\n".join(dong)}
                        if d.get("dang") in ("gv", "hs"):
                            ten = (d.get("ten") or P.get("ten") or "Phiếu học tập").strip()
                            if P.get("kieu") == "luyen_ngay":
                                ten = ten if ten.lower().startswith("luyện") else "Luyện mỗi ngày – " + ten
                            else:
                                ten = ten if ten.lower().startswith("phiếu") else ("Phiếu tự luận – " if P.get("kieu") == "tu_luan" else "Phiếu học tập – ") + ten
                            lop = int(re.sub(r"\D", "", str(P.get("lop") or "")) or 10)
                            slug = T.them_bai_giang(d.get("slug") or (("luyen-ngay-" if P.get("kieu") == "luyen_ngay" else "phieu-") + T.lam_slug(P.get("ten") or ten)
                                                                       + ("-tl" if P.get("kieu") == "tu_luan" else "")),
                                                    ten, lop, "html", open(p, "rb").read(), True, "phiếu học tập",
                                                    P.get("chuong") or "", P.get("ten") or "", 0, hs=d["dang"] == "hs", loai_bg="phieu")
                            T.dat_thu_muc(slug, os.path.relpath(os.path.dirname(p), GOC))
                            threading.Thread(target=dang_thi_nen, daemon=True).start()
                            ra.update(slug=slug, url=f"{T.goc_url()}/bai-giang/{slug}/")
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e), "nhat_ky": "\n".join(dong)})
                    return self.gui(200, ra)
                if viec == "phieu-lam-lai":   # phiếu đã đăng → dựng lại HTML bằng mẫu mới nhất (trình chiếu, nền sáng/tối…)
                    import phieu_web
                    x = next((y for y in T.danh_sach() if y["slug"] == d.get("slug") and y.get("loai") == "bai_giang"), None)
                    if not x:
                        return self.gui(200, {"ok": False, "loi": "Không thấy bài này."})
                    tm = T.tim_thu_muc_phieu(x)
                    if not tm:
                        return self.gui(200, {"ok": False, "loi": "Không tìm thấy thư mục phiếu gốc trong de-da-ra. Thầy mở Phiếu bài học → 🌐 Phiếu HTML lên web… và chọn lại thư mục phiếu."})
                    dong = []
                    try:
                        p, P = phieu_web.ghi(tm, dong.append)
                        T.them_bai_giang(x["slug"], x["ten"], x.get("lop") or 10, "html", open(p, "rb").read(), True, x.get("nguon") or "phiếu học tập",
                                         x.get("chuong") or "", x.get("bai") or "", x.get("chuong_so") or 0, hs=bool(x.get("hs")), loai_bg="phieu")
                        T.dat_thu_muc(x["slug"], os.path.relpath(tm, GOC))
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e), "nhat_ky": "\n".join(dong)})
                    threading.Thread(target=dang_thi_nen, daemon=True).start()
                    return self.gui(200, {"ok": True, "nhat_ky": "\n".join(dong)})
                if viec == "bg-pdf":
                    de_in = d.get("de_in")
                    threading.Thread(target=dang_thi_nen, args=(lambda log: bai_giang_pdf(d, log),),
                                     kwargs={"sau": (lambda log: de_in_song_song(de_in, log)) if de_in else None}, daemon=True).start()
                    return self.gui(200, {"ok": True})
                if viec == "bg-trang-thai":
                    sl, tt = d.get("slug"), d.get("tt")
                    threading.Thread(target=dang_thi_nen, args=(lambda log: (T.doi_bai_giang(sl, tt),
                                     log(f"Bài giảng {sl} → {tt}")),), daemon=True).start()
                    return self.gui(200, {"ok": True})
                if viec == "dang":
                    try:
                        slug = T.them_de(d.get("slug"), (d.get("ten") or "Đề thi").strip(), d["html"],
                                         bool(d.get("an_dap_an", True)), d.get("phut"), lop_giao=d.get("lop_giao") or "",
                                         so_luot=int(d.get("so_luot") if d.get("so_luot") is not None else 2),
                                         goi_y_ai=bool(d.get("goi_y_ai")))
                    except Exception as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                    if d.get("dang_ngay", True):
                        threading.Thread(target=dang_thi_nen, daemon=True).start()
                    return self.gui(200, {"ok": True, "slug": slug, "url": T.goc_url() + "/" + slug + "/"})
                if viec == "nhom":
                    slug = T.them_nhom(d.get("slug"), (d.get("ten") or "Đề thi").strip(), d.get("con") or [],
                                       d.get("lop_giao") or "", int(d.get("so_luot") if d.get("so_luot") is not None else 2))
                    if d.get("dang_ngay", True):
                        threading.Thread(target=dang_thi_nen, daemon=True).start()
                    return self.gui(200, {"ok": True, "slug": slug, "url": T.goc_url() + "/" + slug + "/"})
                if viec == "trang-thai":
                    sl, tt = d.get("slug"), d.get("tt")
                    threading.Thread(target=dang_thi_nen, args=(lambda log: (T.doi_trang_thai(sl, tt),
                                     log(f"Đã đổi đề {sl} → {tt}")),), daemon=True).start()
                    return self.gui(200, {"ok": True})
                if viec == "goi-y":            # bật / tắt 💡 Gợi ý AI cho đề đã đăng
                    sl, bat = d.get("slug"), bool(d.get("bat"))
                    threading.Thread(target=dang_thi_nen, args=(lambda log: (T.dat_goi_y(sl, bat),
                                     log(f"Gợi ý AI đề {sl}: {'bật' if bat else 'tắt'}")),), daemon=True).start()
                    return self.gui(200, {"ok": True})
                if viec == "dang-lai":
                    de_in = d.get("de_in")
                    threading.Thread(target=dang_thi_nen, kwargs={"sau": (lambda log: de_in_song_song(de_in, log)) if de_in else None},
                                     daemon=True).start()
                    return self.gui(200, {"ok": True})
            if u.path == "/api/trinh-chieu":
                import trinh_chieu
                nk = []
                try:
                    kq = trinh_chieu.tao(d.get("ma") or [], (d.get("ten") or "Đề trình chiếu").strip(), in_ra=nk.append)
                except Exception as e:
                    return self.gui(200, {"ok": False, "nhat_ky": "\n".join(nk + [f"Lỗi: {e}"])})
                if d.get("mo", True):
                    p = kq["html"]
                    try:
                        if sys.platform.startswith("win"):
                            os.startfile(p)
                        else:
                            subprocess.Popen(["open", p] if sys.platform == "darwin" else ["xdg-open", p])
                    except Exception:
                        nk.append("  (Không tự mở được trình duyệt — thầy mở file HTML trong thư mục trên.)")
                return self.gui(200, {"ok": True, "nhat_ky": "\n".join(nk), "html": os.path.relpath(kq["html"], GOC),
                                      "thu_muc": os.path.relpath(os.path.dirname(kq["html"]), GOC)})
            if u.path == "/api/doi-cau":
                import xem_truoc
                t = xem_truoc.doi(d.get("ma"), d.get("tranh") or [], da_dung=d.get("da_dung") or "uu_tien", tu_luan=bool(d.get("tu_luan")))
                return self.gui(200, {"ok": bool(t), "cau": t})
            if u.path == "/api/ds-cau-nhom":
                import xem_truoc
                r = xem_truoc.ds_theo_nhom(
                    loai=d.get("loai") or "", lop=d.get("lop") or "", chuong=d.get("chuong") or "",
                    bai=d.get("bai") or "", dang=d.get("dang") or "", muc=d.get("muc") or "",
                    tim=d.get("tim") or "", chi_chua_dung=bool(d.get("chi_chua_dung")),
                    tranh=d.get("tranh") or [], offset=d.get("offset") or 0, limit=d.get("limit") or 30,
                    tu_luan=bool(d.get("tu_luan")),
                )
                return self.gui(200, r)
            if u.path == "/api/luu-ma-tran":
                mt = d["ma_tran"]; ten = ten_khong_dau(mt.get("ten") or "MaTran", 60)
                json.dump({**mt, "ten": ten}, open(os.path.join(GOC, "ma-tran", ten + ".json"), "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
                return self.gui(200, {"ok": True, "ten": ten})
            if u.path == "/api/sao-luu":          # sao lưu những gì GitHub không giữ + tình trạng an toàn dữ liệu
                import sao_luu as SL
                if d.get("viec") == "tao":
                    dong = []
                    try:
                        p = SL.tao(d.get("dich"), d.get("de_ra") or "ket_qua", d.get("kem_kho", True), dong.append)
                    except (ValueError, OSError) as e:
                        return self.gui(200, {"ok": False, "loi": str(e)})
                    return self.gui(200, {"ok": True, "tep": p, "nhat_ky": "\n".join(dong), **SL.tinh_trang()})
                if d.get("viec") == "tu-dong":         # bật/tắt, đổi nơi lưu, chạy ngay, lịch của máy
                    dong, ghi = [], ""
                    try:
                        SL.dat_tu_dong(d.get("bat"), d.get("dich"), d.get("giu"), d.get("kem_kho"))
                        if d.get("lich") is not None and bool(d.get("lich")) != SL.co_lich():
                            ghi = SL.dat_lich(bool(d.get("lich")))
                        if d.get("chay"):
                            SL.tu_dong(bat_buoc=True, in_ra=dong.append)
                    except (ValueError, OSError) as e:
                        return self.gui(200, {"ok": False, "loi": str(e), **SL.tinh_trang()})
                    return self.gui(200, {"ok": True, "nhat_ky": "\n".join(([ghi] if ghi else []) + dong), **SL.tinh_trang()})
                if d.get("viec") == "dong-bo":
                    f = "Dong bo (Windows).bat" if sys.platform.startswith("win") else "Dong bo (Mac).command"
                    p = os.path.join(GOC, f)
                    if not os.path.exists(p):
                        return self.gui(200, {"ok": False, "loi": "Không thấy file " + f})
                    if sys.platform.startswith("win"):
                        os.startfile(p)
                    else:
                        subprocess.Popen(["open", "-a", "Terminal", p] if sys.platform == "darwin" else ["xdg-open", p])
                    return self.gui(200, {"ok": True})
                if d.get("viec") == "mo-dich":
                    p = os.path.expanduser(d.get("dich") or "")
                    if os.path.isdir(p):
                        if sys.platform.startswith("win"):
                            os.startfile(p)
                        else:
                            subprocess.Popen(["open", p] if sys.platform == "darwin" else ["xdg-open", p])
                    return self.gui(200, {"ok": True})
                return self.gui(200, {"ok": True, **SL.tinh_trang()})
            if u.path == "/api/mo":
                p = os.path.realpath(os.path.join(GOC, d.get("duong_dan", "")))
                if not p.startswith(os.path.realpath(GOC)) or not os.path.exists(p):
                    return self.gui(400, {"ok": False})
                if sys.platform.startswith("win"):
                    os.startfile(p)
                else:
                    subprocess.Popen(["open", p] if sys.platform == "darwin" else ["xdg-open", p])
                return self.gui(200, {"ok": True})
            if u.path.startswith("/api/ngoai/"):        # ĐỀ TỪ NGUỒN NGOÀI: prompt → dán kết quả AI → xem trước, chèn hình → trộn
                import de_ngoai as DN
                v = u.path.rsplit("/", 1)[1]
                try:
                    if v == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": DN.prompt(d.get("kieu"), d.get("cfg") or {})})
                    if v == "doc":
                        ks = DN.doc(d.get("van_ban") or "", d.get("ten") or "de_ai.tex") if d.get("van_ban") is not None else \
                            [DN.chuan(k) for k in (d.get("khoi") or [])]
                        if not ks:
                            return self.gui(200, {"ok": False, "loi": "Không thấy câu nào: kết quả AI cần các khối \\begin{ex}…\\end{ex} / \\begin{bt}…\\end{bt} hoặc JSON trac_nghiem / dung_sai / tra_loi_ngan."})
                        return self.gui(200, {"ok": True, **DN.kiem_tat_ca(ks)})
                    if v == "xem":
                        return self.gui(200, DN.xem_truoc(d.get("khoi") or [], bat_dau=int(d.get("bat_dau") or 0)))
                    if v == "chen-hinh":
                        k = DN.chen_hinh(d.get("tex") or "", d.get("tikz") or "", d.get("vi_tri") or "giua", bool(d.get("thay")))
                        return self.gui(200, {"ok": True, "tex": k, **DN.thong_tin(k)})
                    if v == "bo-cho-hinh":
                        k = DN.bo_cho_hinh(d.get("tex") or "")
                        return self.gui(200, {"ok": True, "tex": k, **DN.thong_tin(k)})
                    if v == "sua":
                        ks = DN.doc(d.get("tex") or "")
                        if len(ks) != 1:
                            return self.gui(200, {"ok": False, "loi": "Mã câu phải là đúng MỘT khối \\begin{ex}…\\end{ex} hoặc \\begin{bt}…\\end{bt}."})
                        return self.gui(200, {"ok": True, "tex": ks[0], **DN.thong_tin(ks[0])})
                    if v == "prompt-hinh":
                        return self.gui(200, {"ok": True, "noi_dung": DN.prompt_ve_hinh(d.get("tex") or "")})
                    if v == "ghep":
                        return self.gui(200, {"ok": True, "noi_dung": DN.ghep(d.get("khoi") or [], d.get("nguon") or "")})
                except ValueError as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"ok": False})
            if u.path == "/api/tron-file":
                # TRỘN ĐỀ CÓ SẴN: lưu file đề vào de-da-ra/_nguon/, chạy tron_de với tu_file
                t = d.get("tep") or {}
                ten_goc = os.path.basename(t.get("ten") or "de.tex")
                thu_nguon = os.path.join(GOC, "de-da-ra", "_nguon"); os.makedirs(thu_nguon, exist_ok=True)
                p_nguon = os.path.join(thu_nguon, time.strftime("%Y%m%d-%H%M%S_") + ten_goc)
                open(p_nguon, "w", encoding="utf-8").write(t.get("noi_dung") or "")
                mt = {**(d.get("ma_tran") or {}), "tu_file": os.path.relpath(p_nguon, GOC), "phan": []}
                mt["ten"] = ten_khong_dau(os.path.splitext(ten_goc)[0], 60) or "De"
                p = os.path.join(GOC, "du-lieu", "_tron_file.json")
                json.dump(mt, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
                rc, log = chay([os.path.join(SCRIPTS, "tron_de.py"), p], timeout=1800)
                m = re.search(r"^THU_MUC:(.*)$", log, re.M)
                rel = m.group(1).strip() if m else ""
                log = re.sub(r"^THU_MUC:.*\n?", "", log, flags=re.M)
                dang_bd = False
                if rc == 0 and rel and d.get("bien_dich") and tim_pdflatex():
                    dang_bd = True
                    threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
                return self.gui(200, {"ok": rc == 0, "nhat_ky": log, "thu_muc": rel, "bien_dich": dang_bd})
            if u.path == "/api/prompt":
                import tao_prompt
                return self.gui(200, {"ok": True, "noi_dung": tao_prompt.tao_prompt(d.get("pham_vi") or [])})
            if u.path == "/api/prompt-soan":
                import tao_prompt
                try:
                    nd = tao_prompt.tao_prompt_soan(d.get("dang") or [], d.get("so_cau") or {}, d.get("tai_lieu") or "",
                                                    d.get("cach") or "ket_hop", bool(d.get("thuc_te")), d.get("ghi_chu") or "")
                except ValueError as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(200, {"ok": True, "noi_dung": nd})
            if u.path == "/api/cau-trung":
                import cau_trung
                return self.gui(200, {"ok": True, "nhom": cau_trung.tim(float(d.get("nguong") or 0.9))})
            if u.path == "/api/xoa-trung":
                import cau_trung
                dong = []
                so = cau_trung.xoa(d.get("ma") or [], dong.append)
                return self.gui(200, {"ok": True, "so": so, "nhat_ky": "\n".join(dong)})
            if u.path == "/api/cau-lac":
                import quan_ly_cau
                if d.get("tim"):
                    return self.gui(200, {"ok": True, "ds": quan_ly_cau.tim_cau(d["tim"])})
                return self.gui(200, {"ok": True, "ds": quan_ly_cau.tim_lac()})
            if u.path == "/api/sua-cau":
                import quan_ly_cau
                dong = []
                try:
                    if d.get("viec") == "chuyen":
                        so = quan_ly_cau.chuyen(d.get("ds") or [], dong.append)
                    elif d.get("viec") == "xoa":
                        so = quan_ly_cau.xoa(d.get("ma") or [], dong.append)
                    else:
                        so = quan_ly_cau.bo_qua(d.get("ma") or [])
                        dong.append(f"Đã đánh dấu {so} câu là đúng bài (lần sau không báo nữa).")
                except ValueError as e:
                    return self.gui(200, {"ok": False, "nhat_ky": str(e)})
                return self.gui(200, {"ok": True, "so": so, "nhat_ky": "\n".join(dong)})
            if u.path == "/api/bo-de":
                if cong_viec.get("dang_chay"):
                    return self.gui(200, {"ok": False, "loi": "Đang có việc chạy (biên dịch…), đợi xong rồi bấm lại."})
                bd = bool(d.get("bien_dich")) and bool(tim_pdflatex())
                threading.Thread(target=chay_bo_de, args=(d.get("cau_hinh") or {}, bd), daemon=True).start()
                return self.gui(200, {"ok": True, "bien_dich": bd})
            if u.path.startswith("/api/ts10/"):
                import ts10
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "thong-ke":
                        return self.gui(200, {"ok": True, **ts10.thong_ke()})
                    if viec == "nhap":
                        return self.gui(200, {"ok": True, **ts10.nhap(d.get("van_ban") or "", bool(d.get("thu")))})
                    if viec == "dong-bo":
                        import ts10_tu_kho9
                        dong = []
                        kq = ts10_tu_kho9.chay(bool(d.get("thu")), in_ra=dong.append)
                        return self.gui(200, {"ok": True, **kq, "nhat_ky": "\n".join(dong)})
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": ts10.prompt(d["bai"], d.get("dang") or [], int(d.get("so_luong") or 5))})
                    if viec == "xem":
                        bo, thieu = ts10.chon_bo(d.get("cau_hinh") or {})
                        return self.gui(200, {"ok": True, "thieu": thieu,
                                              "bo": [{b: ts10.the_xem(x) for b, x in de.items()} for de in bo]})
                    if viec == "doi":
                        x = ts10.doi(d["bai"], d.get("kieu"), d.get("tranh") or [], d.get("ma"), d.get("da_dung") or "uu_tien")
                        return self.gui(200, {"ok": bool(x), "bai": ts10.the_xem(x) if x else None})
                    if viec == "tao":
                        dong = []
                        out = ts10.tao(d.get("cau_hinh") or {}, dong.append, d.get("chon_san"))
                        bd = bool(d.get("bien_dich")) and bool(tim_pdflatex())
                        if bd:
                            threading.Thread(target=bien_dich_ts10, args=(out,), daemon=True).start()
                        return self.gui(200, {"ok": True, "thu_muc": os.path.relpath(out, GOC), "bien_dich": bd,
                                              "nhat_ky": "\n".join(x for x in dong if not x.startswith("THU_MUC:"))})
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
            if u.path.startswith("/api/kho-kt/"):
                import kho_kien_thuc as K, the_kien_thuc as TK
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "ds":
                        return self.gui(200, {"ok": True, "bai": K.danh_sach(d.get("lop") or 12)})
                    if viec == "doc":
                        b = d["bai"]
                        mf = TK.ma_tep(b)
                        co_anh = os.path.exists(os.path.join(TK.THU_ANH, mf + ".png"))
                        return self.gui(200, {"ok": True, "noi_dung": K.doc(b), "ma_tep": mf, "co_anh": co_anh})
                    if viec == "luu":
                        so_pp = K.luu(d["bai"], d.get("noi_dung") or "")
                        if (d.get("noi_dung") or "").strip():
                            threading.Thread(target=cap_nhat_so_tay_nen,
                                             args=([d["bai"]], bool(d.get("tu_dang_web", True))), daemon=True).start()
                        return self.gui(200, {"ok": True, "so_pp": so_pp, "ma_tep": TK.ma_tep(d["bai"])})
                    if viec == "nhap":
                        kq = K.nhap(d.get("van_ban") or "", d.get("bai"))
                        cac_ok = [x[0] for x in kq if x[1] >= 0]
                        if cac_ok:
                            threading.Thread(target=cap_nhat_so_tay_nen,
                                             args=(cac_ok, bool(d.get("tu_dang_web", True))), daemon=True).start()
                        return self.gui(200, {"ok": True, "ket_qua": kq})
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": K.prompt(d.get("bai") or [])})
                    if viec == "dong-bo-web":
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có tác vụ nền khác chạy, đợi xong rồi bấm lại."})
                        threading.Thread(target=dang_thi_nen, daemon=True).start()
                        return self.gui(200, {"ok": True})
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
            if u.path == "/api/kien-thuc":
                import phieu_bai_hoc
                return self.gui(200, {"ok": True, "noi_dung": phieu_bai_hoc.doc_kien_thuc(d.get("pham_vi") or [])})
            if u.path.startswith("/api/hd/"):          # 🎲 phiếu hoạt động: Mật mã · Tìm lỗi sai · Ôn tập ngắt quãng
                import phieu_hoat_dong as H
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "thong-tin":
                        dang = d.get("dang") or []
                        g = H.goi_y_on(set(d.get("dang_nay") or []), d.get("lop")) if d.get("goi_y") else {}
                        return self.gui(200, {"ok": True, "loi": H.dem_loi(dang), "goi_y": g, "thong_diep": H.THONG_DIEP_MAU})
                    if viec == "prompt":
                        if d.get("kieu") == "tim_loi":
                            p, n = H.prompt_loi(d.get("dang") or [], int(d.get("so") or 4))
                            return self.gui(200, {"ok": True, "prompt": p, "so": n})
                        return self.gui(200, {"ok": True, "prompt": H.prompt_cau(d.get("dang") or [], int(d.get("so") or 4), d.get("kieu") or "mat_ma")})
                    if viec == "nhap-loi":
                        ids = []
                        so, bo = H.nhap_loi(d.get("van") or "", ids)
                        return self.gui(200, {"ok": True, "so": so, "bo": bo, "id": ids})
                    if viec == "ai-loi":
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có việc khác chạy, đợi xong rồi bấm lại."})
                        cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                        threading.Thread(target=ai_loi_sai_nen, args=(dict(d),), daemon=True).start()
                        return self.gui(200, {"ok": True})
                    if viec == "tao":
                        dong = []
                        ham = {"mat_ma": H.mat_ma, "tim_loi": H.tim_loi_sai, "on_tap": H.on_tap,
                                "thu_thach": H.thu_thach, "manh_ghep": H.manh_ghep}[d.get("kieu")]
                        out_goc = ham(d.get("cau_hinh") or {}, dong.append)
                        rel = os.path.relpath(out_goc, GOC)
                        dang_bd = bool(d.get("bien_dich")) and bool(tim_pdflatex())
                        if dang_bd:
                            threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
                        return self.gui(200, {"ok": True, "nhat_ky": "\n".join(dong), "thu_muc": rel, "bien_dich": dang_bd})
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"loi": "không có"})
            if u.path.startswith(("/api/dgio/", "/api/ccb/")):      # ⏱ kiểm tra đầu giờ · ✅ củng cố bài học (dùng chung hộp Ôn thi lý thuyết)
                import kt_dau_gio as DG
                che_do = "dg" if u.path.startswith("/api/dgio/") else "cc"
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": DG.prompt(che_do, d.get("cfg") or {})})
                    if viec == "mau-ds":
                        return self.gui(200, {"ok": True, "ds": DG.ds_mau(che_do)})
                    if viec == "mau-luu":
                        return self.gui(200, {"ok": True, **DG.luu_mau(che_do, d.get("ten_mau") or "", d.get("cfg") or {}, d.get("prompt") or "")})
                    if viec == "mau-xoa":
                        return self.gui(200, {"ok": True, "ds": DG.xoa_mau(che_do, d.get("id") or "")})
                    if viec == "ai":
                        DG.prompt(che_do, d.get("cfg") or {})
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có việc khác chạy, đợi xong rồi bấm lại."})
                        cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                        threading.Thread(target=otlt_ai_nen, args=(dict(d, che_do=che_do),), daemon=True).start()
                        return self.gui(200, {"ok": True})
                except ValueError as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"loi": "không có"})
            if u.path.startswith("/api/otlt/"):      # 📚 ôn thi học kì — lý thuyết (công thức, định nghĩa, tính chất)
                import on_thi_ly_thuyet as OT
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": OT.prompt(d.get("cfg") or {})})
                    if viec == "mau-ds":
                        return self.gui(200, {"ok": True, "ds": OT.ds_mau()})
                    if viec == "mau-luu":
                        r = OT.luu_mau(d.get("ten_mau") or "", d.get("cfg") or {}, d.get("prompt") or "")
                        return self.gui(200, {"ok": True, **r})
                    if viec == "mau-xoa":
                        return self.gui(200, {"ok": True, "ds": OT.xoa_mau(d.get("id") or "")})
                    if viec == "ai":
                        OT.prompt(d.get("cfg") or {})                      # báo lỗi cấu hình ngay
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có việc khác chạy, đợi xong rồi bấm lại."})
                        cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                        threading.Thread(target=otlt_ai_nen, args=(dict(d),), daemon=True).start()
                        return self.gui(200, {"ok": True})
                except ValueError as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"loi": "không có"})
            if u.path == "/api/lich-tuan":            # 📅 lịch làm việc & checklist tuần trên màn hình chính (lưu du-lieu/lich_tuan.json)
                p_lt = os.path.join(GOC, "du-lieu", "lich_tuan.json")
                if d.get("luu") and isinstance(d.get("du_lieu"), dict):
                    os.makedirs(os.path.dirname(p_lt), exist_ok=True)
                    json.dump(d["du_lieu"], open(p_lt, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
                    return self.gui(200, {"ok": True})
                try:
                    dl_lt = json.load(open(p_lt, encoding="utf-8")) if os.path.exists(p_lt) else {}
                except Exception:
                    dl_lt = {}
                return self.gui(200, {"ok": True, "du_lieu": dl_lt})
            if u.path.startswith("/api/kt15/"):      # ⏱ bài kiểm tra trên lớp (5p · 15p · 45p)
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": kt15_tao_prompt(d.get("cfg") or {})})
                    if viec == "ai":
                        kt15_tao_prompt(d.get("cfg") or {})
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có việc khác chạy, đợi xong rồi bấm lại."})
                        cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                        threading.Thread(target=kt15_ai_nen, args=(dict(d),), daemon=True).start()
                        return self.gui(200, {"ok": True})
                    if viec == "mau-ds":
                        return self.gui(200, {"ok": True, "ds": kt15_ds_mau()})
                    if viec == "mau-luu":
                        return self.gui(200, {"ok": True, **kt15_luu_mau(d.get("ten_mau") or "", d.get("cfg") or {})})
                    if viec == "mau-xoa":
                        return self.gui(200, {"ok": True, "ds": kt15_xoa_mau(d.get("id") or "")})
                except ValueError as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"loi": "không có"})
            if u.path.startswith("/api/pnc/"):       # 🔬 phiếu nghiên cứu bài học
                import phieu_nghien_cuu as PNC
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "bai":
                        return self.gui(200, {"ok": True, "bai": PNC.bai_cua_lop(int(d.get("lop") or 10))})
                    if viec == "xem":
                        return self.gui(200, {"ok": True, **PNC.tao(d.get("cau_hinh") or {}, chi_tinh=True)})
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": PNC.prompt_ai(d.get("cau_hinh") or {}, bool(d.get("kem_kt", True)))})
                    if viec == "lo":
                        return self.gui(200, {"ok": True, "lo": PNC.lo_ai(d.get("bai") or "")})
                    if viec == "nhap":
                        dong = []
                        r = PNC.nhap_ai(d.get("bai") or "", d.get("van_ban") or "", d.get("ghi_kt") or "neu_trong", dong.append,
                                        d.get("doi_tuong"))
                        return self.gui(200, {"ok": True, "lo": r["lo"], "tom": r["tom"], "kien_thuc": r["kien_thuc"], "nhat_ky": "\n".join(dong)})
                    if viec == "ai":
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có việc khác chạy, đợi xong rồi bấm lại."})
                        cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                        threading.Thread(target=pnc_ai_nen, args=(dict(d),), daemon=True).start()
                        return self.gui(200, {"ok": True})
                    if viec == "tao":
                        dong = []
                        out_goc = PNC.tao(d.get("cau_hinh") or {}, dong.append)
                        rel = os.path.relpath(out_goc, GOC)
                        dang_bd = bool(d.get("bien_dich")) and bool(tim_pdflatex())
                        if dang_bd:
                            threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
                        return self.gui(200, {"ok": True, "nhat_ky": "\n".join(dong), "thu_muc": rel, "bien_dich": dang_bd})
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"loi": "không có"})
            if u.path.startswith("/api/phbl/"):      # 📗 phiếu học bài trên lớp (2 trang A4 + Beamer + Web)
                import phieu_hoc_bai_lop as PHBL, phieu_nghien_cuu as PNC
                from urllib.parse import quote
                global _PHBL_WEB_TAM
                viec = u.path.rsplit("/", 1)[1]
                try:
                    if viec == "bai":
                        return self.gui(200, {"ok": True, "bai": PNC.bai_cua_lop(int(d.get("lop") or 10))})
                    if viec == "kho-bai-cu":
                        cau = PHBL.lay_cau_bai_cu(d.get("bai_cu") or [], int(d.get("so") or 4), d.get("tranh") or [])
                        return self.gui(200, {"ok": True, "cau": cau})
                    if viec == "kho-bai-moi":
                        bm = PHBL.lay_bai_moi_tu_kho(d.get("cfg") or {})
                        return self.gui(200, {"ok": True, **bm})
                    if viec == "prompt":
                        return self.gui(200, {"ok": True, "noi_dung": PHBL.prompt_ai(d.get("cfg") or {})})
                    if viec == "doc":
                        kq = PHBL.phan_tich_ket_qua(d.get("van_ban") or "", d.get("cfg") or {})
                        return self.gui(200, {"ok": True, **kq})
                    if viec == "ai":
                        PHBL.prompt_ai(d.get("cfg") or {})
                        if cong_viec.get("dang_chay"):
                            return self.gui(200, {"ok": False, "loi": "Đang có việc khác chạy, đợi xong rồi bấm lại."})
                        cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                        threading.Thread(target=phbl_ai_nen, args=(dict(d),), daemon=True).start()
                        return self.gui(200, {"ok": True})
                    if viec == "web-slide":
                        cfg = d.get("cfg") or {}
                        dl = dict(d.get("dl") or {})
                        if not (dl.get("kien_thuc") or "").strip() and not (dl.get("cac_dang") or []):
                            bm = PHBL.lay_bai_moi_tu_kho(cfg)
                            dl["kien_thuc"] = bm.get("kien_thuc") or ""
                            dl["cac_dang"] = bm.get("cac_dang") or []
                        _PHBL_WEB_TAM = PHBL.dung_trinh_chieu_web(cfg, dl)
                        return self.gui(200, {"ok": True, "url": "/phbl-slide", "dl": dl})
                    if viec == "tao":
                        dong = []
                        out_goc, files = PHBL.tao(dict(d.get("cfg") or {}, dang_web=("hs" if str((d.get("cfg") or {}).get("thoi_luong")) == "90"
                                                                                else d.get("dang_web") or "khong")), d.get("dl") or {}, dong.append)
                        rel = os.path.relpath(out_goc, GOC)
                        html_rel = os.path.join(rel, files["html_slide"])
                        _PHBL_WEB_TAM = open(os.path.join(out_goc, files["html_slide"]), encoding="utf-8").read()
                        dang_bd = bool(d.get("bien_dich")) and bool(tim_pdflatex())
                        slug_web, url_online = "", ""
                        if str((d.get("cfg") or {}).get("thoi_luong")) == "90":
                            d["dang_web"] = "hs"          # phiếu 90 phút có mã QR → luôn đăng bài học cho HS khối xem, song song với QR
                        if d.get("dang_web") in ("gv", "hs"):     # 🌐 đồng thời đưa bài học (HTML trình chiếu) lên trang thi trực tuyến
                            import thi_truc_tuyen as T
                            cfg = d.get("cfg") or {}
                            ten_bai = (cfg.get("ten_bai") or "Bài học").strip()
                            lop = int(re.sub(r"\D", "", str(cfg.get("lop") or "")) or 10)
                            try:
                                slug_web = T.them_bai_giang(T.slug_bai_hoc(lop, ten_bai), f"Bài học – {ten_bai}", lop, "html",
                                                            open(os.path.join(out_goc, files["html_slide"]), "rb").read(), True, html_rel,
                                                            cfg.get("ten_chuong") or "", ten_bai, 0, hs=d["dang_web"] == "hs")
                                url_online = f"{T.goc_url()}/bai-giang/{slug_web}/"
                                dong.append(f"🌐 Bài học trên web ({'học sinh khối ' + str(lop) + ' đăng nhập tài khoản HS là xem được — mã QR trên phiếu mở thẳng bài này' if d['dang_web'] == 'hs' else 'chỉ giáo viên xem, phiếu không in mã QR'}): {url_online}")
                            except Exception as e:
                                dong.append(f"✗ Chưa đưa được bài học lên web: {e}")
                        if dang_bd or slug_web:
                            threading.Thread(target=phbl_nen, args=(rel, dang_bd, slug_web), daemon=True).start()
                        return self.gui(200, {
                            "url_online": url_online,
                            "dang_nen": dang_bd or bool(slug_web),
                            "ok": True,
                            "nhat_ky": "\n".join(dong),
                            "thu_muc": rel,
                            "bien_dich": dang_bd,
                            "pdf_phieu": os.path.join(rel, files["pdf_phieu"]),
                            "pdf_beamer": os.path.join(rel, files["pdf_beamer"]),
                            "pdf_loigiai": os.path.join(rel, files["pdf_loigiai"]),
                            "html_slide": html_rel,
                            "url_web": "/phbl-slide?p=" + quote(html_rel),
                        })
                    if viec == "tv-ds":                  # 📚 thư viện bài đã soạn
                        return self.gui(200, {"ok": True, "ds": PHBL.tv_ds()})
                    if viec == "tv-mo":
                        return self.gui(200, {"ok": True, "bai": PHBL.tv_mo(d.get("id") or "")})
                    if viec == "tv-luu":
                        m = PHBL.tv_luu(d.get("du_lieu") or {}, d.get("id") or None, d.get("ten"), d.get("thu_muc"), d.get("html"), d.get("ghi_chu"))
                        return self.gui(200, {"ok": True, "bai": m})
                    if viec == "tv-xoa":
                        PHBL.tv_xoa(d.get("id") or "")
                        return self.gui(200, {"ok": True})
                    if viec == "nhap-kho":
                        dong = []
                        r = PHBL.luu_vao_kho(d.get("bai_moi") or "", d.get("dl") or {}, d.get("ghi_kt") or "neu_trong", dong.append)
                        return self.gui(200, {"ok": True, **r, "nhat_ky": "\n".join(dong)})
                    if viec == "mau-ds":
                        return self.gui(200, {"ok": True, "ds": PHBL.ds_mau()})
                    if viec == "mau-luu":
                        return self.gui(200, {"ok": True, **PHBL.luu_mau(d.get("ten_mau") or "", d.get("du_lieu") or {})})
                    if viec == "mau-xoa":
                        return self.gui(200, {"ok": True, "ds": PHBL.xoa_mau(d.get("id") or "")})
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(404, {"loi": "không có"})
            if u.path == "/api/so-tay-dm":           # 📐 sổ tay công thức: cây chương → bài → dạng của một lớp
                import so_tay_cong_thuc
                return self.gui(200, {"ok": True, "cay": so_tay_cong_thuc.danh_muc(int(d.get("lop") or 10)),
                                      "kho": [{"ma": k, "ten": v["ten"]} for k, v in so_tay_cong_thuc.KHO.items()]})
            if u.path == "/api/so-tay":
                import so_tay_cong_thuc
                dong = []
                try:
                    out_goc = so_tay_cong_thuc.tao(d.get("cau_hinh") or {}, dong.append)
                except Exception as e:
                    return self.gui(200, {"ok": False, "nhat_ky": f"Chưa tạo được: {e}"})
                rel = os.path.relpath(out_goc, GOC)
                dang_bd = bool(d.get("bien_dich")) and bool(tim_pdflatex())
                if dang_bd:
                    threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
                return self.gui(200, {"ok": True, "nhat_ky": "\n".join(x for x in dong if not x.startswith("THU_MUC:")), "thu_muc": rel, "bien_dich": dang_bd})
            if u.path == "/api/phieu-xem-truoc":     # phiếu bài học: chọn thử bộ câu để thầy xem, đổi câu ưng ý rồi mới tạo
                import phieu_bai_hoc
                cfg = d.get("cau_hinh") or {}
                if cfg.get("kieu_cau") == "luyen_ngay":
                    return self.gui(200, {"ok": False, "loi": "Luyện mỗi ngày chưa hỗ trợ xem trước — thầy chọn Trắc nghiệm hoặc Tự luận."})
                try:
                    r = phieu_bai_hoc.chon_xem_truoc(cfg)
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                if not any(r["bo"][0].values()):
                    return self.gui(200, {"ok": False, "loi": "Không tìm thấy câu nào trong phạm vi đã chọn.", "thieu": r["thieu"]})
                return self.gui(200, {"ok": True, **r})
            if u.path == "/api/phieu-thieu":
                import phieu_bai_hoc
                cfg = d.get("cau_hinh") or {}
                if cfg.get("kieu_cau") == "luyen_ngay":      # luyện mỗi ngày: kiểm kho như phiếu tự luận (ví dụ mẫu + tự luyện mỗi dạng)
                    cfg = dict(cfg, kieu_cau="tu_luan")
                try:
                    thieu = phieu_bai_hoc.tao(cfg, lambda x: None, chi_tinh=True)
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(200, {"ok": True, "thieu": thieu,
                                      "bo_sung": phieu_bai_hoc.goi_y_bo_sung(cfg.get("dang") or [], phieu_bai_hoc.tai_id_map())})
            if u.path == "/api/phieu":
                import phieu_bai_hoc
                dong = []
                cfg = d.get("cau_hinh") or {}
                def bo_sung():
                    try:
                        return phieu_bai_hoc.goi_y_bo_sung(cfg.get("dang") or [], phieu_bai_hoc.tai_id_map())
                    except Exception:
                        return None
                try:
                    if cfg.get("kieu_cau") == "luyen_ngay":
                        import luyen_moi_ngay
                        out_goc = luyen_moi_ngay.tao(cfg, dong.append)
                    else:
                        out_goc = phieu_bai_hoc.tao(cfg, dong.append)
                except Exception as e:
                    return self.gui(200, {"ok": False, "nhat_ky": f"Chưa tạo được phiếu: {e}", "bo_sung": bo_sung()})
                rel = os.path.relpath(out_goc, GOC)
                dang_bd = False
                if d.get("bien_dich") and tim_pdflatex():
                    dang_bd = True
                    threading.Thread(target=bien_dich_nen, args=(rel,), daemon=True).start()
                log = "\n".join(x for x in dong if not x.startswith("THU_MUC:"))
                return self.gui(200, {"ok": True, "nhat_ky": log, "thu_muc": rel, "bien_dich": dang_bd, "bo_sung": bo_sung()})
            if u.path == "/api/prompt-tuong-tu":      # phiếu tự luận: prompt AI soạn câu tương tự BÁM SÁT từng ví dụ mẫu
                import random, luyen_moi_ngay, tao_prompt
                cfg = dict(d.get("cau_hinh") or {}, so_tuong_tu=0, so_van_dung=0, theo_mau=False)
                try:
                    kq, cac_dang, _ = luyen_moi_ngay.chon(cfg, random.Random(cfg.get("seed") or time.time()))
                    if not kq:
                        return self.gui(200, {"ok": False, "loi": "Phạm vi đã chọn chưa có câu tự luận (có lời giải) nào để làm ví dụ mẫu."})
                    id_map = tai_id_map()
                    mau = [{"ma": kq[k]["vd"]["ma"], "dang_key": k, "muc": kq[k]["vd"].get("muc_chuan") or "H",
                            "ten_dang": (id_map.get(k, {}).get("type_name") or "").strip(), "ten_bai": (id_map.get(k, {}).get("lesson_name") or "").strip(),
                            "de": kq[k]["vd"]["_tl"]["de"], "lg": kq[k]["vd"]["_tl"]["lg"]} for k in cac_dang]
                    lop = lop_tu_so(cac_dang[0][0])
                    p = tao_prompt.prompt_tuong_tu(mau, d.get("so") or 3, d.get("kieu") or "giong", lop, d.get("ghi_chu") or "")
                except Exception as e:
                    return self.gui(200, {"ok": False, "loi": str(e)})
                return self.gui(200, {"ok": True, "noi_dung": p, "vi_du_mau": {m["dang_key"]: m["ma"] for m in mau}, "so_mau": len(mau)})
            if u.path == "/api/tuong-tu-nhap":        # dán kết quả AI → nhập kho → tạo phiếu riêng: ví dụ mẫu + đúng các câu tương tự theo mẫu
                import nhap_cau
                t = (d.get("van") or "").strip()
                m = re.search(r"```(?:latex|tex)?\s*\n([\s\S]*?)```", t)
                t = m.group(1) if m else t
                if "\\begin{bt}" not in t and "\\begin{ex}" not in t:
                    return self.gui(200, {"ok": False, "nhat_ky": "Chưa thấy câu nào (\\begin{bt} … \\end{bt}) trong nội dung dán vào."})
                if not re.search(r"%\s*mau:\s*[0-9a-f]{8}", t):
                    return self.gui(200, {"ok": False, "nhat_ky": "Các câu chưa có dòng '% mau: <mã câu mẫu>' — AI cần giữ dòng này (xem lại prompt)."})
                return self.gui(200, nhap_tuong_tu_va_tao_phieu(t, dict(d.get("cau_hinh") or {}), d.get("so"), d.get("vi_du_mau"),
                                                                d.get("bien_dich")))
            if u.path == "/api/khoa-ai":              # nhiều khoá API (Gemini / DeepSeek / Claude / OpenAI) — tự nhận dạng, lưu ai_khoa.json trên máy
                import sinh_tuong_tu as ST
                if d.get("luu"):
                    ST.luu_khoa(d.get("van") or "", them=bool(d.get("them")))
                ra = {"ok": True, "ds": [{"nha": ST.TEN_NHA.get(k["nha"], k["nha"]), "khoa": ST.che(k["khoa"]), "mo_hinh": k.get("mo_hinh") or ""}
                                         for k in ST.doc_khoa()["ds"]]}
                ra["co_khoa"] = bool(ra["ds"])
                import hoi_dong_ai as HD                     # phân vai Hội đồng AI
                if isinstance(d.get("vai"), dict):
                    HD.luu_vai(d["vai"])
                ra["vai"] = HD.mo_ta_vai(HD.phan_vai())
                ra["vai_chon"] = ST.doc_khoa().get("vai") or {}
                ra["co_nha"] = [{"nha": n, "ten": ST.TEN_NHA.get(n, n)} for n in HD.cac_nha()]
                if d.get("thu"):
                    ra["thu"] = [{"nha": a, "khoa": b, "ok": c, "ghi": e} for a, b, c, e in ST.kiem_tra_khoa()]
                return self.gui(200, ra)
            if u.path == "/api/tu-sinh":              # NGÂN HÀNG TỰ SINH (chạy nền): rút mẫu → Python / AI sinh câu tương tự → nhập kho → in phiếu theo mẫu
                if cong_viec.get("dang_chay"):
                    return self.gui(200, {"ok": False, "nhat_ky": "Đang có việc khác chạy (biên dịch / đăng web…) — thầy đợi xong rồi bấm lại."})
                cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                threading.Thread(target=tu_sinh_nen, args=(dict(d),), daemon=True).start()
                return self.gui(200, {"ok": True, "nen": True})
            if u.path == "/api/khuon":                # 🧬 câu song sinh từ khuôn (chạy nền)
                if cong_viec.get("dang_chay"):
                    return self.gui(200, {"ok": False, "nhat_ky": "Đang có việc khác chạy — thầy đợi xong rồi bấm lại."})
                cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                threading.Thread(target=khuon_nen, args=(dict(d),), daemon=True).start()
                return self.gui(200, {"ok": True, "nen": True})
            if u.path == "/api/khuon-xem":            # xem khuôn đã lưu của một câu
                import khuon_cau as KC
                return self.gui(200, {"ok": True, "code": KC.doc_khuon(d.get("ma") or "") or ""})
            if u.path in ("/api/hk-sinh-ai", "/api/ai-hoi-dong"):   # AI sinh câu (Ôn thi HK / Hội đồng AI mọi mục) → phản biện chéo → biên dịch thử → nhập kho
                if u.path == "/api/ai-hoi-dong":
                    d["hoi_dong"] = True
                    d.setdefault("nhan", "Hội đồng AI")
                if cong_viec.get("dang_chay"):
                    return self.gui(200, {"ok": False, "nhat_ky": "Đang có việc khác chạy (biên dịch / đăng web…) — thầy đợi xong rồi bấm lại."})
                cong_viec.update(dang_chay=True, xong=False, nhat_ky="", ket_qua=None)
                threading.Thread(target=hk_sinh_ai_nen, args=(dict(d),), daemon=True).start()
                return self.gui(200, {"ok": True, "nen": True})
            if u.path == "/api/chon-theo-dang":      # phiếu vá lỗ hổng / phiếu cuối giờ: rút câu ngân hàng theo dạng hoặc theo bài
                import random
                from xem_truoc import kho, hop_le
                dang = set(d.get("dang") or []); bai = set(d.get("bai") or [])
                loai = set(d.get("loai") or ["TN", "DS", "TLN"]); moi = max(1, min(6, int(d.get("moi") or 2))); tong = int(d.get("tong") or 0)
                thu_tu = {"N": 0, "H": 1, "V": 2, "C": 3}
                theo = {}
                for c in kho().values():
                    k = c.get("dang_key") or ""
                    if not k or c.get("loai") not in loai or not hop_le(c):
                        continue
                    if k in dang or k.split("-")[0] in bai:
                        theo.setdefault(k, []).append(c)
                chon, thieu = [], []
                for k in sorted(theo) if bai else [x for x in d.get("dang") or [] if x in theo]:
                    ds = theo[k]; random.shuffle(ds)
                    ds.sort(key=lambda c: (thu_tu.get(c.get("muc_chuan") or c.get("muc") or "H", 1), c.get("so_lan_dung") or 0))
                    # dễ → khó: lấy rải theo mức (câu dễ nhất, rồi câu khó hơn)
                    buoc = max(1, len(ds) // moi) if len(ds) > moi else 1
                    chon += [ds[min(i * buoc, len(ds) - 1)] for i in range(min(moi, len(ds)))]
                thieu = [x for x in (d.get("dang") or []) if x not in theo]
                if tong and len(chon) > tong:            # phiếu cuối giờ: N câu rải đều các dạng, dễ → khó
                    chon.sort(key=lambda c: thu_tu.get(c.get("muc_chuan") or c.get("muc") or "H", 1))
                    b = len(chon) / tong; chon = [chon[int(i * b)] for i in range(tong)]
                chon.sort(key=lambda c: ({"TN": 0, "DS": 1, "TLN": 2}.get(c["loai"], 3), thu_tu.get(c.get("muc_chuan") or c.get("muc") or "H", 1)))
                return self.gui(200, {"ok": bool(chon), "ma": [c["ma"] for c in chon], "thieu": thieu,
                                      "loi": "" if chon else "Ngân hàng chưa có câu hợp lệ cho các dạng/bài đã chọn."})
            if u.path == "/api/danh-muc-dang":
                import tao_prompt
                return self.gui(200, {"ok": True, "dang": tao_prompt.danh_sach_dang()})
            if u.path == "/api/nhap":
                import nhap_cau, tempfile
                thu_muc = tempfile.mkdtemp(prefix="nhap_")
                duong = []
                for t in d.get("tep", []):
                    ten = os.path.basename(t["ten"]) or "cau_moi.tex"
                    p = os.path.join(thu_muc, ten)
                    open(p, "w", encoding="utf-8").write(t["noi_dung"])
                    duong.append(p)
                dong, ma_ra = [], []
                so = nhap_cau.nhap(duong, thu=d.get("thu", True), in_ra=dong.append, ma_dang=(d.get("ma_dang") or None), ma_ra=ma_ra)
                shutil.rmtree(thu_muc, ignore_errors=True)
                return self.gui(200, {"ok": True, "so_cau": so, "nhat_ky": "\n".join(dong), "ma": ma_ra, "dang_cua": dang_cua_ma(ma_ra)})
            if u.path == "/api/lich-su-nhap":
                # Lịch sử các lượt nhập từ ai-nhap/da-nhap; chỉ đọc, không sửa kho.
                thu = os.path.join(GOC, "ai-nhap", "da-nhap")
                ra = []
                for ten in sorted(os.listdir(thu), reverse=True) if os.path.isdir(thu) else []:
                    if not ten.lower().endswith((".tex", ".txt", ".md")):
                        continue
                    p = os.path.join(thu, ten)
                    try:
                        van = open(p, encoding="utf-8", errors="replace").read()
                        khoi = tach_khoi(van)
                        ma = []
                        for k in khoi:
                            m = MA_CAU.search(k.split("\\n", 1)[0])
                            if m: ma.append(m.group(1))
                        ra.append({"ten": ten, "so": len(khoi), "ma": ma,
                                   "kich_thuoc": os.path.getsize(p),
                                   "sua": time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p)))})
                    except OSError:
                        continue
                return self.gui(200, {"ok": True, "luot": ra})
            if u.path == "/api/xoa-luot-nhap":
                ten = os.path.basename(str(d.get("ten") or ""))
                thu = os.path.join(GOC, "ai-nhap", "da-nhap")
                p = os.path.join(thu, ten)
                if not ten or not os.path.isfile(p) or os.path.commonpath([thu, p]) != thu:
                    return self.gui(200, {"ok": False, "loi": "Không tìm thấy file lượt nhập."})
                van = open(p, encoding="utf-8", errors="replace").read()
                khoi = tach_khoi(van)
                ma = []
                for k in khoi:
                    m = MA_CAU.search(k.split("\\n", 1)[0])
                    if m: ma.append(m.group(1))
                if not ma:
                    return self.gui(200, {"ok": False, "loi": "File không có mã câu để xoá an toàn."})
                # xoa() tạo bản sao trong du-lieu/da_xoa/ trước khi gỡ khỏi kho.
                import cau_trung
                log = []
                cau_trung.xoa(ma, in_ra=log.append, nhan="xoa_luot_nhap", lap_lai=True)
                cu = os.path.join(GOC, "_cu", "luot_nhap")
                os.makedirs(cu, exist_ok=True)
                shutil.move(p, os.path.join(cu, ten))
                return self.gui(200, {"ok": True, "da_xoa": len(ma), "nhat_ky": "\\n".join(log), "file": ten})
            if u.path == "/api/lich-su":
                p = os.path.join(GOC, "du-lieu", "lich_su_dung.json")
                cu_dir = os.path.join(GOC, "du-lieu", "_cu")
                if d.get("hoan_tac"):            # trả lại bản lịch sử trước lần reset
                    f = os.path.join(cu_dir, os.path.basename(d["hoan_tac"]))
                    if not os.path.isfile(f):
                        return self.gui(200, {"ok": False, "loi": "Không còn bản sao lưu để hoàn tác."})
                    shutil.copy(f, p)
                    return self.gui(200, {"ok": True, **tom_tat_lich_su()})
                ls = doc_lich_su()
                os.makedirs(cu_dir, exist_ok=True)
                sao = f"lich_su_dung_{time.strftime('%Y%m%d-%H%M%S')}.json"
                json.dump(ls, open(os.path.join(cu_dir, sao), "w", encoding="utf-8"), ensure_ascii=False)
                truoc = len(ls)
                if d.get("xoa_het"):
                    ls = {}
                elif d.get("bo_de"):
                    ls = {k: [x for x in v if x != d["bo_de"]] for k, v in ls.items()}
                    ls = {k: v for k, v in ls.items() if v}
                elif d.get("bo_ma") is not None:  # cho lấy lại các câu này (reset câu đã rút của bộ đề)
                    bo = set(d["bo_ma"])
                    ls = {k: v for k, v in ls.items() if k not in bo}
                elif d.get("bo_lop"):            # reset mọi câu đã dùng của một lớp
                    ma_lop = {"10": "0", "11": "1", "12": "2"}.get(str(d["bo_lop"]), str(d["bo_lop"]))
                    lop_cua = {}
                    for dong in open(os.path.join(GOC, "du-lieu", "chi_muc.jsonl"), encoding="utf-8"):
                        c = json.loads(dong); lop_cua[c["ma"]] = (c.get("dang_key") or "")[:1]
                    ls = {k: v for k, v in ls.items() if lop_cua.get(k) != ma_lop}
                json.dump(ls, open(p, "w", encoding="utf-8"), ensure_ascii=False)
                return self.gui(200, {"ok": True, "da_xoa": truoc - len(ls), "sao_luu": sao, **tom_tat_lich_su()})
            if u.path == "/api/lap-chi-muc":
                rc, log = chay([os.path.join(SCRIPTS, "lap_chi_muc.py")])
                return self.gui(200, {"ok": rc == 0, "nhat_ky": log})
            if u.path == "/api/thoat":
                self.gui(200, {"ok": True})
                threading.Thread(target=lambda: (time.sleep(0.3), os._exit(0)), daemon=True).start()
                return
            self.gui(404, {"loi": "không có"})
        except Exception as e:
            self.gui(500, {"ok": False, "nhat_ky": f"Lỗi: {e}"})

def canh_gac():
    """Tự tắt khi không còn cửa sổ nào mở giao diện (không ping quá 3 phút)."""
    while True:
        time.sleep(30)
        if time.time() - lan_ping[0] > 180 and not cong_viec["dang_chay"]:
            os._exit(0)

def ma_ma_nguon():
    """Dấu vân tay mã chương trình (giờ sửa các file .py) — đổi sau git pull → nhắc khởi động lại."""
    return str(int(sum(os.path.getmtime(os.path.join(SCRIPTS, f)) for f in os.listdir(SCRIPTS) if f.endswith(".py"))))


MA_KHOI = ma_ma_nguon()


def khoi_dong_lai(cong):
    time.sleep(0.6)
    try:
        SV[0].server_close()
    except Exception:
        pass
    os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), "--khong-mo", "--cong", str(cong)])


SV = [None]


def tu_sao_luu():
    """Khi ứng dụng mở: mỗi 3 giờ kiểm tra, đủ 7 ngày thì tự sao lưu lên Google Drive (nếu thầy đã bật)."""
    import sao_luu as SL
    time.sleep(90)
    while True:
        if not cong_viec.get("dang_chay"):
            try:
                SL.tu_dong(in_ra=lambda *_: None)
            except Exception:
                pass                                  # lỗi đã ghi vào du-lieu/_sao_luu.json, hiện trong hộp Sao lưu
        time.sleep(3 * 3600)


def cong_trong():
    if "--cong" in sys.argv:                       # khởi động lại: giữ cổng cũ để trang đang mở chạy tiếp
        c = int(sys.argv[sys.argv.index("--cong") + 1])
        for _ in range(25):
            with socket.socket() as s:
                try:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", c)); return c
                except OSError:
                    time.sleep(0.2)
    for c in range(8765, 8800):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", c)); return c
            except OSError:
                pass
    return 0

if __name__ == "__main__":
    if chi_muc_cu():
        print("Đang lập chỉ mục ngân hàng…")
        chay([os.path.join(SCRIPTS, "lap_chi_muc.py")])
    cong = cong_trong()
    sv = SV[0] = ThreadingHTTPServer(("127.0.0.1", cong), XuLy)
    url = f"http://127.0.0.1:{cong}/"
    print("Ứng dụng ra đề đang chạy tại", url)
    threading.Thread(target=canh_gac, daemon=True).start()
    threading.Thread(target=tu_sao_luu, daemon=True).start()
    if "--khong-mo" not in sys.argv:
        webbrowser.open(url)
    sv.serve_forever()
