# -*- coding: utf-8 -*-
"""📗 PHIẾU HỌC BÀI TRÊN LỚP (luôn 2 trang A4) + BEAMER TRÌNH CHIẾU (mỗi nội dung 1 slide).

Xuất CHUNG một lần cho bài học (in 1 lần cho học sinh + 1 bộ Beamer trình chiếu cả tiết):
  I.   Trắc nghiệm kiểm tra bài cũ (~4 câu, chọn đích danh bài cũ cần ra — lấy từ kho hoặc AI soạn)
  II.  Kiến thức trọng tâm bài mới (ngắn gọn, rõ ràng)
  III. Các dạng toán cơ bản (bám SGK / ảnh SGK cung cấp): Phương pháp + Ví dụ mẫu + Thực hành tương tự
Xuất:
  • <Tên bài> - Phieu hoc bai (2 trang A4).pdf  (tự cân mật độ để LUÔN ĐÚNG 2 TRANG A4)
  • <Tên bài> - Beamer trinh chieu.pdf          (16:9 — mỗi nội dung 1 slide, ngắn gọn rõ ràng)
  • <Tên bài> - Loi giai.pdf                     (đáp án bài cũ + lời giải bài tập tương tự cho GV)
"""
import os, re, json, time, random, shutil, subprocess
from nh_core import (GOC, doc as doc_tep, ghi, cau_hinh, thu_muc_xuat, tai_id_map,
                     chuan_vecto, tim_pdflatex)

TEP_MAU = os.path.join(GOC, "du-lieu", "phbl_mau.json")

DOI_TUONG = {
    "yeu": ("Học sinh yếu / mất gốc", "số liệu nguyên nhỏ gọn, 1–2 bước trực tiếp, lời giải rõ từng dòng"),
    "tb": ("Học sinh trung bình", "bám sát SGK, 2 bước cơ bản, số đẹp, lời giải ngắn gọn dễ theo"),
    "tbk": ("Học sinh trung bình – khá", "bám sát SGK Kết nối tri thức, vừa sức trung bình khá (2–3 bước chuẩn mực), số đẹp, lời giải súc tích không dài dòng"),
    "kg": ("Học sinh khá – giỏi", "có thêm biến đổi nhẹ hoặc câu hỏi tư duy vừa tầm, lời giải mạch lạc"),
}

# Các bậc mật độ tự cân cho PhieuHocBai.tex luôn khớp đúng 2 trang A4
MUC_MAT_DO = [
    {"co": "11", "le": "left=1.15cm,right=1.05cm,top=0.9cm,bottom=1.1cm,footskip=0.5cm",
     "parskip": "2.2pt", "stretch": "1.05", "dong": 4, "cot": 1, "dong_h": "7mm"},
    {"co": "11", "le": "left=1.0cm,right=0.95cm,top=0.8cm,bottom=1.0cm,footskip=0.45cm",
     "parskip": "1.5pt", "stretch": "1.0", "dong": 3, "cot": 1, "dong_h": "6.2mm"},
    {"co": "10", "le": "left=0.95cm,right=0.9cm,top=0.75cm,bottom=0.95cm,footskip=0.45cm",
     "parskip": "1.5pt", "stretch": "1.0", "dong": 3, "cot": 1, "dong_h": "6mm"},
    {"co": "10", "le": "left=0.9cm,right=0.85cm,top=0.7cm,bottom=0.9cm,footskip=0.42cm",
     "parskip": "1pt", "stretch": "0.96", "dong": 2, "cot": 2, "dong_h": "5.5mm"},
    {"co": "10", "le": "left=0.8cm,right=0.75cm,top=0.65cm,bottom=0.85cm,footskip=0.4cm",
     "parskip": "0.5pt", "stretch": "0.92", "dong": 1, "cot": 2, "dong_h": "4.8mm"},
    {"co": "10", "le": "left=0.72cm,right=0.68cm,top=0.58cm,bottom=0.8cm,footskip=0.38cm",
     "parskip": "0.3pt", "stretch": "0.88", "dong": 0, "cot": 2, "dong_h": "4.5mm", "font9": True},
]


def _chuan_math(s):
    s = (s or "").strip()
    s = re.sub(r"\\\((.*?)\\\)", lambda m: "$" + m.group(1) + "$", s, flags=re.S)
    s = re.sub(r"\\\[(.*?)\\\]", lambda m: "$$" + m.group(1) + "$$", s, flags=re.S)
    return chuan_vecto(s)[0].strip()


def _thu_gon_ten_tep(s, n=65):
    from phieu_bai_hoc import ten_tep
    return ten_tep(s, n)


def _chuan_bai_cu(raw_bc, so_mac_dinh=4, cac=None):
    """Chuẩn hoá danh sách bài cũ thành [{'bai': mã_bài, 'so': số_câu}, ...]."""
    items = []
    for x in (raw_bc or []):
        if isinstance(x, dict):
            b = (x.get("bai") or "").strip()
            s = max(0, min(8, int(x.get("so") if x.get("so") is not None else 0)))
        else:
            b = str(x or "").strip()
            s = None
        if not b or (cac is not None and b not in cac):
            continue
        if all(it["bai"] != b for it in items):
            items.append({"bai": b, "so": s})
    if not items:
        return []
    if any(it["so"] is None for it in items):
        tong = max(1, min(8, int(so_mac_dinh if so_mac_dinh is not None else 4)))
        n = len(items)
        for i, it in enumerate(items):
            if it["so"] is None:
                it["so"] = tong // n + (1 if i < tong % n else 0)
    return [it for it in items if it["so"] > 0] or items


# ------------------------------------------------------------------ MẪU ĐÃ LƯU
def ds_mau():
    if not os.path.exists(TEP_MAU):
        return []
    try:
        ds = json.load(open(TEP_MAU, encoding="utf-8"))
        return ds if isinstance(ds, list) else []
    except Exception:
        return []


def luu_mau(ten_mau, du_lieu):
    ten_mau = (ten_mau or "").strip() or (du_lieu or {}).get("ten_bai") or "Phiếu học bài"
    ds = [x for x in ds_mau() if x.get("ten_mau") != ten_mau]
    item = {"id": time.strftime("%Y%m%d_%H%M%S"), "ten_mau": ten_mau,
            "luu_luc": time.strftime("%d/%m/%Y %H:%M"), "du_lieu": dict(du_lieu or {})}
    ds.insert(0, item)
    os.makedirs(os.path.dirname(TEP_MAU), exist_ok=True)
    json.dump(ds[:40], open(TEP_MAU, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return {"item": item, "ds": ds[:40]}


def xoa_mau(mid):
    ds = [x for x in ds_mau() if x.get("id") != mid]
    os.makedirs(os.path.dirname(TEP_MAU), exist_ok=True)
    json.dump(ds, open(TEP_MAU, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return ds


# ------------------------------------------------------------------ 📚 THƯ VIỆN BÀI ĐÃ SOẠN (lưu theo từng bài để mở lại, sửa, xuất lại)
THU_VIEN = os.path.join(GOC, "du-lieu", "phieu-hoc-bai")      # mỗi bản lưu một tệp <id>.json; xoá → dời vào _da_xoa/


def _tv_meta(x):
    d = x.get("du_lieu") or {}
    c, dl = d.get("cfg") or {}, d.get("dl") or {}
    return {"id": x["id"], "ten": x.get("ten") or c.get("ten_bai") or "Phiếu học bài", "lop": int(c.get("lop") or 0),
            "bai": c.get("bai_moi") or "", "ten_bai": c.get("ten_bai") or "", "ten_chuong": c.get("ten_chuong") or "",
            "so_bai": x.get("so_bai") or 0, "luu_luc": x.get("luu_luc") or "", "cap_nhat": x.get("cap_nhat") or x.get("luu_luc") or "",
            "so_bc": len(dl.get("bai_cu") or []), "so_dang": len(dl.get("cac_dang") or []), "co_kt": bool((dl.get("kien_thuc") or "").strip()),
            "doi_tuong": c.get("doi_tuong") or "", "thu_muc": x.get("thu_muc") or "", "html": x.get("html") or "", "ghi_chu": x.get("ghi_chu") or ""}


def _tv_doc(mid):
    p = os.path.join(THU_VIEN, re.sub(r"[^\w-]", "", mid) + ".json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None


def _tv_chuyen_mau_cu():
    """Lần đầu: chép các 'mẫu đã lưu' kiểu cũ (phbl_mau.json) vào thư viện (giữ nguyên tệp cũ)."""
    if os.path.isdir(THU_VIEN) or not os.path.exists(TEP_MAU):
        return
    os.makedirs(THU_VIEN, exist_ok=True)
    for m in ds_mau():
        x = {"id": "m" + m.get("id", time.strftime("%Y%m%d_%H%M%S")), "ten": m.get("ten_mau") or "", "luu_luc": m.get("luu_luc") or "",
             "du_lieu": m.get("du_lieu") or {}}
        json.dump(x, open(os.path.join(THU_VIEN, x["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def tv_ds():
    _tv_chuyen_mau_cu()
    ra = []
    if os.path.isdir(THU_VIEN):
        for f in os.listdir(THU_VIEN):
            if f.endswith(".json"):
                try:
                    x = json.load(open(os.path.join(THU_VIEN, f), encoding="utf-8"))
                    ra.append(_tv_meta(x))
                except Exception:
                    pass
    so = {}
    try:
        import phieu_nghien_cuu as PNC
        for l in {m["lop"] for m in ra if m["lop"]}:
            for b in PNC.bai_cua_lop(l):
                so[b["bai"]] = b.get("so_bai") or 0
    except Exception:
        pass
    for m in ra:
        m["so_bai"] = so.get(m["bai"], m["so_bai"])
    ra.sort(key=lambda m: _ngay_sx(m["cap_nhat"]), reverse=True)
    return ra


def _ngay_sx(s):
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})\s*(\d{2}:\d{2})?", s or "")
    return f"{m.group(3)}{m.group(2)}{m.group(1)}{m.group(4) or ''}" if m else ""


def tv_mo(mid):
    x = _tv_doc(mid)
    if not x:
        raise ValueError("Không tìm thấy bài đã lưu.")
    return x


def tv_luu(du_lieu, mid=None, ten=None, thu_muc=None, html=None, ghi_chu=None):
    """Lưu (mid có sẵn → ghi đè đúng bản đó, giữ ngày tạo) hoặc tạo bản mới. Trả meta."""
    os.makedirs(THU_VIEN, exist_ok=True)
    cu = _tv_doc(mid) if mid else None
    bay_gio = time.strftime("%d/%m/%Y %H:%M")
    c = (du_lieu or {}).get("cfg") or {}
    x = cu or {"id": time.strftime("%Y%m%d_%H%M%S") + f"_{random.randint(100, 999)}", "luu_luc": bay_gio}
    x["du_lieu"] = du_lieu or {}
    x["ten"] = (ten or "").strip() or x.get("ten") or (c.get("ten_bai") or "Phiếu học bài") + (f" — Lớp {c.get('lop')}" if c.get("lop") else "")
    x["cap_nhat"] = bay_gio
    if thu_muc:
        x["thu_muc"] = thu_muc
    if html:
        x["html"] = html
    if ghi_chu is not None:
        x["ghi_chu"] = ghi_chu
    p = os.path.join(THU_VIEN, x["id"] + ".json")
    tam = p + ".tam"
    json.dump(x, open(tam, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tam, p)
    return _tv_meta(x)


def tv_xoa(mid):
    """Không xoá hẳn: dời vào du-lieu/phieu-hoc-bai/_da_xoa/."""
    p = os.path.join(THU_VIEN, re.sub(r"[^\w-]", "", mid) + ".json")
    if os.path.exists(p):
        d = os.path.join(THU_VIEN, "_da_xoa"); os.makedirs(d, exist_ok=True)
        shutil.move(p, os.path.join(d, os.path.basename(p)))
    return True


# ------------------------------------------------------------------ CÂU HỎI BÀI CŨ TỪ KHO
def lay_cau_bai_cu(bai_cu, so=4, tranh=()):
    """Rút câu TN (ưu tiên mức N, H) đúng theo từng bài cũ đã chọn (và số câu mỗi bài nếu có)."""
    import kho_kien_thuc
    from phieu_nghien_cuu import _kho, _lich_su, _dung_duoc, _tach, dap_an

    cac = kho_kien_thuc.cac_bai(tai_id_map())
    items = _chuan_bai_cu(bai_cu, so_mac_dinh=so, cac=cac)
    if not items:
        return []

    K, ls = _kho(), _lich_su()
    tr = set(tranh or ())
    ma_bai_set = {it["bai"] for it in items}
    theo_bai = {it["bai"]: [] for it in items}

    for c in K.values():
        dk = c.get("dang_key") or ""
        b = dk.split("-")[0]
        if b in ma_bai_set and c.get("loai") == "TN" and c["ma"] not in tr and _dung_duoc(c):
            theo_bai[b].append(c)

    for b, ds in theo_bai.items():
        random.shuffle(ds)
        ds.sort(key=lambda c: (0 if c.get("muc_chuan") == "N" else 1 if c.get("muc_chuan") == "H" else 2,
                               bool(ls.get(c["ma"]))))

    chon = []
    for it in items:
        b = it["bai"]
        ten_b = f"Bài {cac[b]['so_bai']}. {cac[b]['ten_bai']}" if b in cac else b
        lay = theo_bai.get(b, [])[:it["so"]]
        for c in lay:
            p = _tach(c) or {}
            da = dap_an(c["noi_dung"], "TN")
            chon.append({"ma": c["ma"], "ma_dang": c.get("dang_key") or "", "bai": b, "ten_bai": ten_b,
                         "muc": c.get("muc_chuan") or "H", "de": p.get("de") or "",
                         "pa": p.get("pa") or ["", "", "", ""], "dap_an": da,
                         "lg": p.get("lg") or "", "tex": c["noi_dung"], "nguon": "kho", "loi": []})
    return chon


def lay_bai_moi_tu_kho(cfg):
    """Lấy phần bài mới từ kho (Kiến thức trọng tâm + Phương pháp + Ví dụ mẫu + Thực hành tương tự cho mỗi dạng)."""
    import kho_kien_thuc, beamer_phieu
    from phieu_nghien_cuu import _kho, _lich_su, _dung_duoc, _tach, _lg_tot

    cfg = cfg or {}
    id_map = tai_id_map()
    cac = kho_kien_thuc.cac_bai(id_map)
    bai_moi = cfg.get("bai_moi") or ""
    inf = cac.get(bai_moi)
    if not inf:
        raise ValueError("Chưa chọn bài học hôm nay.")

    kt_full = kho_kien_thuc.doc(bai_moi).strip()
    kt_chung, pp_map = beamer_phieu.tach_phuong_phap(kt_full, inf["dang"])
    so_dang = max(1, min(4, int(cfg.get("so_dang") or min(3, max(1, len(inf["dang"]))))))
    dang_chon = [d for d in (cfg.get("dang_chon") or []) if d in inf["dang"]] or inf["dang"][:so_dang]

    K, ls = _kho(), _lich_su()
    cac_dang = []
    thieu = []
    for d in dang_chon:
        ten_d = (id_map.get(d, {}).get("type_name") or d).strip()
        pp = (pp_map.get(d) or beamer_phieu.doc_pp(d) or "").strip()
        ung = [c for c in K.values() if c.get("dang_key") == d and _dung_duoc(c)]
        # Ưu tiên câu có lời giải ngắn gọn rõ ràng (tránh bài quá dài gây chật trang), mức N/H
        ung.sort(key=lambda c: (
            0 if c.get("loai") == "TL" else 1 if c.get("loai") == "TLN" else 2,
            0 if (c.get("muc_chuan") or "H") in ("N", "H") else 1,
            0 if 30 <= _lg_tot(c) <= 420 else 1,
            len(c.get("noi_dung") or ""),
            bool(ls.get(c["ma"])),
        ))
        def _pack(c):
            p = _tach(c) or {}
            return {"ma": c["ma"], "ma_dang": c.get("dang_key") or d, "loai": c.get("loai") or "TL",
                    "de": p.get("de") or "", "pa": p.get("pa") or [], "dap_an": "",
                    "lg": p.get("lg") or "", "tex": c.get("noi_dung") or "", "loi": []}
        vd = _pack(ung[0]) if len(ung) >= 1 else None
        tt = _pack(ung[1]) if len(ung) >= 2 else None
        if not vd:
            thieu.append(f"Dạng «{ten_d}» chưa có câu ví dụ trong kho.")
        if not tt:
            thieu.append(f"Dạng «{ten_d}» chưa có câu thực hành tương tự trong kho.")
        if vd or tt or pp:
            cac_dang.append({"ten": ten_d, "phuong_phap": _chuan_math(pp), "vi_du": vd, "tuong_tu": tt})

    if not kt_chung and not cac_dang:
        raise ValueError(f"Bài «{inf['ten_bai']}» chưa có kiến thức lẫn câu hỏi trong kho — thầy hãy dùng Prompt / AI API để soạn.")
    return {"kien_thuc": _chuan_math(kt_chung), "cac_dang": cac_dang, "canh_bao": thieu}


# ------------------------------------------------------------------ PROMPT AI
def _kt_ngan(bai):
    import kho_kien_thuc
    g = kho_kien_thuc.doc(bai).strip()
    if not g:
        return ""
    g = re.split(r"^\s*%%\s*DANG\b", g, maxsplit=1, flags=re.M)[0]
    return re.sub(r"(?<!\\)%[^\n]*", "", g).strip()[:1400]


MUC_DICH_BC = {
    "nen": "Kiến thức nền cho bài mới",
    "cung_co": "Củng cố kiến thức quan trọng đã học",
    "ca_hai": "Cả hai: củng cố + nền cho bài mới",
}


def _yc_bai_cu_chuyen_giao(ten_bai, muc="nen"):
    """Yêu cầu câu bài cũ theo mục đích: nền cho bài mới / củng cố kiến thức quan trọng / cả hai."""
    chung = "- Mức độ: **Nhận biết – Thông hiểu** (mức `N`/`H`), hỏi công thức, định nghĩa, tính chất hoặc tính 1–2 bước (KHÔNG hỏi nội dung của bài mới).\n"
    nhieu = "- Phương án nhiễu là **lỗi sai hay gặp** của chính kiến thức đó (để lộ lỗ hổng cần lấp).\n"
    if muc == "cung_co":
        return (chung
                + "- **Mục đích: CỦNG CỐ** — mỗi câu ôn 1 kiến thức / kĩ năng **QUAN TRỌNG NHẤT** của các bài cũ (trọng tâm, học sinh hay sai, hay gặp trong kiểm tra), "
                f"**không bắt buộc liên quan bài «{ten_bai}»**. Mỗi câu 1 kiến thức khác nhau, không trùng lặp.\n"
                + nhieu
                + "- Lời giải **1–2 dòng ngắn gọn**, nêu rõ đáp số, **cuối lời giải ghi** ` → Ghi nhớ: <điều cần nhớ / lỗi cần tránh>` (ngắn).\n")
    if muc == "ca_hai":
        return (chung
                + "- **Mục đích: CẢ HAI** — khoảng **một nửa số câu (làm tròn lên) ôn kiến thức NỀN sẽ được DÙNG LẠI trực tiếp trong bài "
                f"«{ten_bai}»**, số câu còn lại **CỦNG CỐ kiến thức quan trọng nhất** của các bài cũ (trọng tâm, hay sai), không cần liên quan bài mới.\n"
                + "- Xếp **câu củng cố trước, câu kiến thức nền sau**; câu cuối là câu nền, nối thẳng sang Câu hỏi chuyển giao.\n"
                + nhieu
                + "- Lời giải **1–2 dòng ngắn gọn**, nêu rõ đáp số; cuối lời giải câu nền ghi ` → Dùng ở bài mới: <bước / dạng nào>`, "
                "câu củng cố ghi ` → Ghi nhớ: <điều cần nhớ / lỗi cần tránh>`.\n")
    return (chung
            + f"- **Mỗi câu ôn đúng 1 kiến thức / kĩ năng NỀN sẽ được DÙNG LẠI trực tiếp trong bài «{ten_bai}»** "
            "(công thức, phép biến đổi, tính chất mà các dạng của bài mới cần). Không hỏi kiến thức cũ không liên quan tới bài mới.\n"
            "- Xếp câu **từ nền tảng → gần bài mới nhất**; câu cuối nối thẳng sang Câu hỏi chuyển giao.\n"
            + nhieu
            + "- Lời giải **1–2 dòng ngắn gọn**, nêu rõ đáp số, **cuối lời giải ghi** ` → Dùng ở bài mới: <bước / dạng nào>` (ngắn).\n")


def prompt_ai(cfg):
    """Tạo prompt chuẩn: tách bạch đúng các bài cũ cần ra câu TN + kiến thức & dạng cơ bản của bài học hôm nay."""
    import kho_kien_thuc
    cfg = cfg or {}
    id_map = tai_id_map()
    cac = kho_kien_thuc.cac_bai(id_map)
    bai_moi = cfg.get("bai_moi") or ""
    inf = cac.get(bai_moi)
    if not inf:
        raise ValueError("Chưa chọn bài học chính hôm nay.")
    ten_bai = (cfg.get("ten_bai") or "").strip() or inf["ten_bai"]
    nguon_bc = cfg.get("nguon_bai_cu") or "ai"
    so_bc_tong = max(0, min(8, int(cfg.get("so_bai_cu") if cfg.get("so_bai_cu") is not None else 4)))
    bc_items = _chuan_bai_cu(cfg.get("bai_cu"), so_mac_dinh=so_bc_tong, cac=cac)
    tong_bc = sum(it["so"] for it in bc_items) if bc_items else 0

    tu_chon_bc = nguon_bc == "ai" and not bc_items and cfg.get("bai_cu_tu_chon", True)
    import phieu_90_phut as P90
    la90 = P90.la_90(cfg)
    if tu_chon_bc:                     # chưa chọn bài cũ → mặc định AI tự chọn kiến thức NỀN mà bài mới cần
        tong_bc = 4 if la90 else 3

    so_dang = max(1, min(4, int(cfg.get("so_dang") or min(3, max(1, len(inf["dang"]))))))
    dang_chon = [d for d in (cfg.get("dang_chon") or []) if d in inf["dang"]] or inf["dang"][:so_dang]
    dt_key = cfg.get("doi_tuong") or "tbk"
    dt_ten, dt_mo = DOI_TUONG.get(dt_key, DOI_TUONG["tbk"])
    co_anh = bool(cfg.get("co_anh_sgk", True))
    ghi_chu = (cfg.get("ghi_chu") or "").strip()
    co_pt = bool(cfg.get("phieu_thoat", True))
    co_cg = bool(cfg.get("chuyen_giao", True))
    muc_bc = cfg.get("muc_dich_bc") if cfg.get("muc_dich_bc") in MUC_DICH_BC else "nen"
    duoi_lg = {"nen": "→ Dùng ở bài mới: <...>", "cung_co": "→ Ghi nhớ: <...>",
               "ca_hai": "→ Dùng ở bài mới: <...> hoặc → Ghi nhớ: <...>"}[muc_bc]

    dm_bai_moi = "\n".join(f"- `{d}`: {(id_map.get(d, {}).get('type_name') or d).strip()}" for d in inf["dang"])
    kt_bai_moi = _kt_ngan(bai_moi)

    if tong_bc > 0 and nguon_bc == "ai" and not tu_chon_bc:
        dong_bc, kt_bc = [], []
        for it in bc_items:
            b = it["bai"]; v = cac[b]
            dms = ", ".join(f"`{d}` ({(id_map.get(d, {}).get('type_name') or d).strip()})" for d in v["dang"][:6])
            dong_bc.append(f"| Toán {v['lop']} — Bài {v['so_bai']}. {v['ten_bai']} (`{b}`) | **{it['so']} câu** | {dms} |")
            k_b = _kt_ngan(b)
            if k_b:
                kt_bc.append(f"#### `{b}` — Bài {v['so_bai']}. {v['ten_bai']}\n{k_b}")
        phan_bc = (
            f"### 1) `%%% BAI_CU` — ĐÚNG {tong_bc} câu Trắc nghiệm 4 phương án (CHỈ ra đúng các bài cũ dưới đây · mục đích: {MUC_DICH_BC[muc_bc].lower()})\n"
            "| Bài cũ cần kiểm tra | Số câu | Mã dạng hợp lệ của bài cũ |\n"
            "|---|---|---|\n"
            + "\n".join(dong_bc) + "\n\n"
            + _yc_bai_cu_chuyen_giao(ten_bai, muc_bc) +
            "- Định dạng mỗi câu:\n"
            "  `\\begin{ex}%[ma_dang]`\n  <đề bài>\n  `\\choice{PA1}{PA2}{PA3}{PA4}` (đặt `\\True` trước đúng 1 phương án đúng; không ghi A./B./C./D.)\n"
            f"  `\\loigiai{{<1–2 dòng ngắn gọn, không viết 'Chọn A'> {duoi_lg}}}`\n  `\\end{{ex}}`\n\n"
            + (("**Kiến thức các bài cũ (để ra câu bám sát):**\n" + "\n".join(kt_bc) + "\n\n") if kt_bc else "")
        )
    elif tu_chon_bc:
        phan_bc = (
            f"### 1) `%%% BAI_CU` — ĐÚNG {tong_bc} câu Trắc nghiệm 4 phương án (mục đích: {MUC_DICH_BC[muc_bc].lower()})\n"
            + ("- Giáo viên chưa chỉ định bài cũ: **bạn tự chọn** kiến thức quan trọng nhất của **các bài liền trước** bài mới trong cùng chương (hoặc chương trước). "
               if muc_bc == "cung_co" else
               "- Giáo viên chưa chỉ định bài cũ: **bạn tự xác định** các kiến thức, kĩ năng đã học (ở bài trước hoặc lớp dưới) mà các dạng của bài mới sẽ dùng tới"
               + (", cùng kiến thức quan trọng của các bài liền trước. " if muc_bc == "ca_hai" else ". "))
            + "Mã dạng để trống `%[]` nếu không chắc.\n"
            + _yc_bai_cu_chuyen_giao(ten_bai, muc_bc) +
            "- Định dạng mỗi câu:\n"
            "  `\\begin{ex}%[ma_dang]`\n  <đề bài>\n  `\\choice{PA1}{PA2}{PA3}{PA4}` (đặt `\\True` trước đúng 1 phương án đúng; không ghi A./B./C./D.)\n"
            f"  `\\loigiai{{<1–2 dòng ngắn gọn> {duoi_lg}}}`\n  `\\end{{ex}}`\n\n"
        )
    else:
        phan_bc = "### 1) Phần trắc nghiệm bài cũ: giáo viên đã chọn lấy sẵn từ ngân hàng → **KHÔNG cần viết mục `%%% BAI_CU`**.\n\n"
    if co_cg:
        phan_bc += (
            f"### 1b) `%%% CHUYEN_GIAO` — Câu hỏi chuyển giao sang bài mới (in ngay sau phần bài cũ, chiếu 1 slide)\n"
            f"Mục tiêu: ôn bài cũ xong, học sinh **tự thấy vì sao cần học bài «{ten_bai}»**: kiến thức cũ giúp được đến đâu, chỗ nào phải cần kiến thức mới.\n"
            "- Đúng **1 bài toán thực tế ngắn (2–4 dòng)**, gần gũi đời sống học sinh (có thể dùng lại kiến thức các câu bài cũ ở trên). "
            "Phiếu tự in sẵn lời dẫn «Xét bài toán thực tế sau, em hãy thử giải quyết.» nên **vào thẳng tình huống**, viết tự nhiên như lời thầy cô kể; "
            "**không** dùng chữ «chuyển giao», «bài mới», «câu hỏi gợi mở».\n"
            "- Học sinh **làm được bước đầu bằng kiến thức cũ** nhưng **bị vướng đúng ở chỗ bài mới giải quyết** (thiếu công thức, làm thủ công quá dài, chưa biết khái niệm). "
            "Kết thúc bằng câu hỏi mở kiểu: «Làm thế nào…?», «Có cách nào nhanh hơn…?», «Em hãy dự đoán…».\n"
            "- **Không** hỏi thẳng định nghĩa/công thức của bài mới; không đòi học sinh trả lời đúng ngay — mục đích là **gợi nhu cầu học**. Số liệu đẹp, không cần hình.\n"
            "- `\\loigiai{...}` dành cho giáo viên, 2–4 dòng: (1) học sinh dùng kiến thức cũ nào, làm được đến đâu; (2) chỗ vướng; "
            "(3) **câu dẫn của giáo viên** sang bài mới (1 câu); có đáp số thì nêu (sẽ giải trọn trong bài mới).\n"
            "- Định dạng: `\\begin{bt}` <câu hỏi> `\\loigiai{...}` `\\end{bt}`\n\n"
        )

    dang_goi_y = "\n".join(
        f"  - Dạng {i}: mã `{d}` — {(id_map.get(d, {}).get('type_name') or d).strip()}"
        for i, d in enumerate(dang_chon, 1)
    )
    anh_txt = (
        "- **Nếu thầy có đính kèm ảnh SGK / tài liệu ở lượt chat này**: hãy ĐỌC KỸ ảnh SGK (hộp kiến thức, ví dụ mẫu, bài tập cơ bản) rồi biên soạn **các dạng toán cơ bản và ví dụ/bài tập TƯƠNG TỰ** (thay số liệu hoặc bối cảnh gần gũi, giữ nguyên cấu trúc và độ khó Trung bình – Khá).\n"
        if co_anh else ""
    )

    if la90:
        yc_kp_kt, yc_sau90, khung_kp90, khung_cuoi90 = P90.prompt_90(ten_bai, bool(cfg.get("mat_thu", True)), co_cg)
        phan_kt = yc_kp_kt
        so_trang_txt = "**4 trang A4** (2 tờ in 2 mặt) cho **2 tiết liền 90 phút** theo hành trình 6 chặng: Khởi động → Khám phá → Dạng toán → Thám tử bắt lỗi → Đường đua 3 chặng → Vận dụng & tổng kết"
    else:
        yc_sau90 = khung_kp90 = khung_cuoi90 = ""
        phan_kt = (f"### 2) `%%% KIEN_THUC` — Kiến thức trọng tâm bài «{ten_bai}»\n"
                   f"- Viết bằng `\\begin{{itemize}} ... \\end{{itemize}}`, từ **3 đến 5 gạch đầu dòng** cốt lõi nhất (định nghĩa, công thức, tính chất) sao cho học sinh trung bình – khá dễ nhớ và vừa gọn 1 slide.\n\n")
        so_trang_txt = "**1 phiếu chung đúng 2 trang A4**"
    p = (
        f"# NHIỆM VỤ SOẠN BỘ NỘI DUNG DẠY HỌC TRÊN LỚP (SGK KẾT NỐI TRI THỨC)\n"
        f"Bạn là giáo viên Toán THPT (chương trình GDPT 2018, sách **Kết nối tri thức với cuộc sống**).\n"
        f"Hãy soạn **trọn bộ nội dung dùng chung 1 lần** cho tiết học (vừa in {so_trang_txt} phát cho học sinh, vừa xuất **1 bộ slide** chiếu trên lớp) của bài:\n"
        f"- **Bài học mới:** Toán {inf['lop']} · {inf['ten_chuong']} · Bài {inf['so_bai']}. **{ten_bai}** (mã `{bai_moi}`)\n"
        f"- **Đối tượng học sinh:** **{dt_ten}** — {dt_mo}.\n\n"
        f"## Yêu cầu bắt buộc\n"
        f"{anh_txt}"
        f"- **Ngắn gọn – rõ ràng – súc tích**: để vừa {'4' if la90 else '2'} trang A4 cho học sinh thực hành và **mỗi nội dung gọn trọn 1 slide Beamer**. Lời giải **KHÔNG dài dòng** (chỉ 3–5 dòng trọng tâm), tính toán số đẹp.\n"
        f"- Công thức toán bọc trong `$...$`, số thập phân viết `15{{,}}25`, vectơ viết `\\overrightarrow{{AB}}` (không dùng `\\vec`), không dùng Markdown (`**`, `#`, bảng `|...|`) bên trong LaTeX.\n"
        f"- Tự giải kiểm chứng lại toàn bộ phép tính và đáp án trước khi xuất.\n"
        + (f"- **Yêu cầu thêm của giáo viên:** {ghi_chu}\n" if ghi_chu else "")
        + ("\n## Cấu trúc hành trình 6 chặng (90 phút) — học sinh tích cực, tự tìm ra kiến thức, thi đua nhóm\n" if la90 else "\n## Cấu trúc 2 phần rõ ràng\n")
        + phan_bc
        + phan_kt
        + f"### 3) Các dạng toán cơ bản của bài «{ten_bai}» ({len(dang_chon)} dạng)\n"
        f"Các dạng cơ bản cần có:\n{dang_goi_y}\n"
        f"Với **mỗi Dạng $k$** ($k = 1 \\dots {len(dang_chon)}$), dùng đúng các thẻ:\n"
        f"- `%%% DANG k: <Tên dạng ngắn gọn, rõ ràng>`\n"
        f"- `%%% PHUONG_PHAP`\n"
        f"  `\\begin{{enumerate}} \\item ... \\end{{enumerate}}` (chỉ 2–3 bước súc tích).\n"
        f"- `%%% VI_DU` (1 ví dụ mẫu cơ bản theo SGK / ảnh đính kèm, lời giải ngắn gọn 3–5 dòng):\n"
        f"  `\\begin{{bt}}%[ma_dang]`\n  <đề ví dụ>\n  `\\loigiai{{<lời giải ngắn gọn, rõ từng ý>}}`\n  `\\end{{bt}}`\n"
        f"- `%%% TUONG_TU` (1 bài tập tương tự cùng dạng & mức Trung bình – Khá cho học sinh thực hành theo, lời giải ngắn 3–5 dòng):\n"
        f"  `\\begin{{bt}}%[ma_dang]`\n  <đề bài tương tự>\n  `\\loigiai{{<lời giải ngắn gọn, nêu rõ đáp số>}}`\n  `\\end{{bt}}`\n\n"
        + ("- Phiếu 90 phút: trong `PHUONG_PHAP` có thể để **1 chỗ** `\\dien{...}` ở từ khoá quan trọng nhất; bài `TUONG_TU` in với nhãn «Em làm» (học sinh tự làm rồi cặp đôi kiểm tra chéo).\n\n" if la90 else "")
        + yc_sau90
        + ((f"### 4) `%%% PHIEU_THOAT` — Phiếu thoát cuối giờ (3 phút, in ở cuối trang 2, học sinh cắt rời nộp lại)\n"
            f"Mục tiêu: giáo viên **chấm nhanh trong 1–2 phút cả lớp** để biết em nào đã nắm bài «{ten_bai}», em nào cần giúp. Vì vậy:\n"
            "- **Đúng 3 câu**, CHỈ hỏi nội dung **bài mới hôm nay** (kiến thức trọng tâm + các dạng vừa học), mức **Nhận biết – Thông hiểu** (`N`/`H`), mỗi câu ứng với **1 mục tiêu cốt lõi** khác nhau.\n"
            "- **Câu 1, Câu 2: Trắc nghiệm 4 phương án** (`\\begin{ex}` + `\\choice`, đúng 1 `\\True`) — học sinh chỉ cần **khoanh chữ cái**; phương án nhiễu là **lỗi sai hay gặp** của chính dạng vừa học; đề ≤ 2 dòng, phương án ngắn (in được 4 phương án trên 1 dòng).\n"
            "- **Câu 3: Trả lời ngắn** (`\\begin{bt}` + `\\shortans{<đáp số>}`) — một phép tính 1–2 bước của dạng chính, **đáp số là số đẹp tối đa 4 kí tự** (vd `-2`, `0,5`, `12`) để ghi vào 4 ô.\n"
            "- Không cần hình vẽ; số liệu nhẩm được; lời giải **1 dòng** nêu đáp án và lí do (để giáo viên chữa nhanh).\n"
            "- Đáp án Câu 1 và Câu 2 **khác chữ cái nhau**.\n\n") if co_pt else "")
        + (f"## Kiến thức bài «{ten_bai}» hiện có trong kho (tham khảo)\n```latex\n{kt_bai_moi}\n```\n\n" if kt_bai_moi else "")
        + f"## Mã dạng hợp lệ của bài «{ten_bai}»\n{dm_bai_moi}\n\n"
        + "# ĐỊNH DẠNG KẾT QUẢ TRẢ VỀ\n"
        "Trả về **DUY NHẤT MỘT khối mã** ```` ```latex ... ``` ```` theo đúng khung sau (không viết lời giải thích ngoài khối mã):\n"
        "```latex\n"
        + ("%%% BAI_CU\n\\begin{ex}%[...]\n...\n\\end{ex}\n\n" if (tong_bc > 0 and nguon_bc == "ai") else "")
        + ("%%% CHUYEN_GIAO\n\\begin{bt}\n...\n\\loigiai{...}\n\\end{bt}\n\n" if co_cg else "")
        + khung_kp90
        + "%%% KIEN_THUC\n"
        + ("\\begin{itemize}\n\\item ... \\dien{...} ...\n\\end{itemize}\n\n" if la90 else "\\begin{itemize}\n\\item ...\n\\end{itemize}\n\n")
        + "%%% DANG 1: <Tên dạng 1>\n"
        "%%% PHUONG_PHAP\n"
        "\\begin{enumerate}\n\\item ...\n\\end{enumerate}\n"
        "%%% VI_DU\n"
        "\\begin{bt}%[...]\n...\n\\loigiai{...}\n\\end{bt}\n"
        "%%% TUONG_TU\n"
        "\\begin{bt}%[...]\n...\n\\loigiai{...}\n\\end{bt}\n"
        + ("\n" + khung_cuoi90 if la90 else "")
        + ("\n%%% PHIEU_THOAT\n\\begin{ex}%[...]\n...\n\\choice{...}{...}{...}{...}\n\\loigiai{...}\n\\end{ex}\n"
           "\\begin{ex}%[...]\n...\n\\end{ex}\n\\begin{bt}%[...]\n...\n\\shortans{...}\n\\loigiai{...}\n\\end{bt}\n" if co_pt else "")
        + "```"
    )
    return re.sub(r"\n{3,}", "\n\n", p)


# ------------------------------------------------------------------ PHÂN TÍCH KẾT QUẢ AI
def _tach_mot_cau(khoi, loai_uu_tien="TL"):
    from phieu_nghien_cuu import _tach, dap_an
    k = _chuan_math(khoi)
    m_ma = re.search(r"\\begin\{(?:ex|bt)\}(?:\s*%\[([^\]]+)\])?", k)
    ma_dang = m_ma.group(1).strip() if (m_ma and m_ma.group(1)) else ""
    loai = loai_uu_tien
    if "\\choiceTF" in k:
        loai = "DS"
    elif "\\choice" in k:
        loai = "TN"
    elif "\\shortans" in k:
        loai = "TLN"
    elif "\\begin{bt}" in k:
        loai = "TL"
    p = _tach({"loai": loai, "noi_dung": k}) or {}
    da = dap_an(k, loai) if loai in ("TN", "DS", "TLN") else ""
    loi = []
    if not (p.get("de") or "").strip():
        loi.append("Thiếu đề bài")
    if loai == "TN":
        if len(p.get("pa") or []) != 4:
            loi.append("Thiếu đủ 4 phương án \\choice")
        elif da not in ("A", "B", "C", "D"):
            loi.append("TN phải có đúng 1 \\True")
    if not (p.get("lg") or "").strip():
        loi.append("Thiếu \\loigiai{...}")
    return {"ma": "", "ma_dang": ma_dang, "loai": loai, "de": p.get("de") or "",
            "pa": p.get("pa") or [], "dap_an": da, "lg": p.get("lg") or "", "tex": k, "loi": loi}


def phan_tich_ket_qua(van_ban, cfg=None):
    """Đọc kết quả AI (hoặc TeX dán vào) → dict sạch gồm bai_cu, kien_thuc, cac_dang, canh_bao."""
    import don_rac_ai
    t = don_rac_ai.don((van_ban or "").strip())
    m = re.search(r"```(?:latex|tex)?\s*\n([\s\S]*?)```", t)
    if m:
        t = m.group(1).strip()
    t = re.sub(r"\r\n?", "\n", t)

    canh_bao = []
    import phieu_90_phut as P90
    t, d90 = P90.tach_90(t)                    # mục riêng phiếu 90 phút (khám phá, bắt lỗi, đường đua, …) — tách trước
    phieu_thoat = []
    m_pt = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:PHIEU_THOAT|PHIẾU THOÁT)\b.*$", t)
    if m_pt:                                   # phiếu thoát: tách riêng (đứng cuối), không lẫn vào dạng cuối
        sau = t[m_pt.end():]
        m_ke = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:KIEN_THUC|BAI_CU|CHUYEN_GIAO|DANG|DẠNG|BÀI CŨ|KIẾN THỨC|CHUYỂN GIAO)\b", sau)
        doan_pt = sau[:m_ke.start()] if m_ke else sau
        t = t[:m_pt.start()] + (sau[m_ke.start():] if m_ke else "")
        for mk in re.finditer(r"\\begin\{(ex|bt)\}[\s\S]*?\\end\{\1\}", doan_pt):
            phieu_thoat.append(_tach_mot_cau(mk.group(0), "TN"))
    chuyen_giao = None
    m_cg = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:CHUYEN_GIAO|CHUYỂN GIAO)\b.*$", t)
    if m_cg:                                   # câu hỏi chuyển giao: tách riêng, không lẫn vào bài cũ
        sau = t[m_cg.end():]
        m_ke = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:KIEN_THUC|BAI_CU|DANG|DẠNG|BÀI CŨ|KIẾN THỨC)\b", sau)
        doan_cg = sau[:m_ke.start()] if m_ke else sau
        t = t[:m_cg.start()] + (sau[m_ke.start():] if m_ke else "")
        mk = re.search(r"\\begin\{(ex|bt)\}[\s\S]*?\\end\{\1\}", doan_cg)
        if mk:
            c = _tach_mot_cau(mk.group(0), "TL")
            chuyen_giao = {"de": c.get("de") or "", "lg": c.get("lg") or ""}
        elif doan_cg.strip():
            chuyen_giao = {"de": _chuan_math(doan_cg.strip()), "lg": ""}
        if chuyen_giao and not chuyen_giao["de"].strip():
            chuyen_giao = None
    pos_kt = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:KIEN_THUC|KIẾN THỨC(?:\s+TRỌNG TÂM)?)\b.*$", t)
    pos_bc = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:BAI_CU|BÀI CŨ)\b.*$", t)
    dang_matches = list(re.finditer(r"(?mi)^[ \t]*%{2,3}\s*(?:DANG|DẠNG)\s*\d*\s*:?\s*(.*)$", t))

    bai_cu = []
    if pos_bc:
        end_bc = min([x.start() for x in ([pos_kt] + dang_matches) if x and x.start() > pos_bc.end()] or [len(t)])
        doan_bc = t[pos_bc.end():end_bc]
    elif pos_kt or dang_matches:
        dau_sau = min([x.start() for x in ([pos_kt] + dang_matches) if x])
        doan_bc = t[:dau_sau]
    else:
        doan_bc = ""
    for mk in re.finditer(r"\\begin\{(ex|bt)\}[\s\S]*?\\end\{\1\}", doan_bc):
        bai_cu.append(_tach_mot_cau(mk.group(0), "TN"))

    kien_thuc = ""
    if pos_kt:
        end_kt = min([x.start() for x in dang_matches if x.start() > pos_kt.end()] or [len(t)])
        kien_thuc = _chuan_math(t[pos_kt.end():end_kt])

    cac_dang = []
    for i, dm in enumerate(dang_matches):
        ten_d = dm.group(1).strip() or f"Dạng {i + 1}"
        end_d = dang_matches[i + 1].start() if i + 1 < len(dang_matches) else len(t)
        than = t[dm.end():end_d]
        m_pp = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:PHUONG_PHAP|PHƯƠNG PHÁP)\b.*$", than)
        m_vd = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:VI_DU|VÍ DỤ)\b.*$", than)
        m_tt = re.search(r"(?mi)^[ \t]*%{2,3}\s*(?:TUONG_TU|TƯƠNG TỰ)\b.*$", than)

        pp = ""
        if m_pp:
            end_pp = min([x.start() for x in (m_vd, m_tt) if x and x.start() > m_pp.end()] or [len(than)])
            pp = _chuan_math(than[m_pp.end():end_pp])

        def lay_cau_trong(m_bat_dau, m_ket_thuc, fallback_idx=None):
            if m_bat_dau:
                end_pos = m_ket_thuc.start() if (m_ket_thuc and m_ket_thuc.start() > m_bat_dau.end()) else len(than)
                kh = than[m_bat_dau.end():end_pos]
                mc = re.search(r"\\begin\{(ex|bt)\}[\s\S]*?\\end\{\1\}", kh)
                return _tach_mot_cau(mc.group(0), "TL") if mc else None
            if fallback_idx is not None:
                ds = list(re.finditer(r"\\begin\{(ex|bt)\}[\s\S]*?\\end\{\1\}", than))
                if fallback_idx < len(ds):
                    return _tach_mot_cau(ds[fallback_idx].group(0), "TL")
            return None

        vd = lay_cau_trong(m_vd, m_tt, 0)
        tt = lay_cau_trong(m_tt, None, 1)
        if not vd:
            canh_bao.append(f"Dạng {i + 1} («{ten_d}») chưa thấy khối \\begin{{bt}}...\\end{{bt}} của Ví dụ mẫu.")
        if not tt:
            canh_bao.append(f"Dạng {i + 1} («{ten_d}») chưa thấy khối \\begin{{bt}}...\\end{{bt}} của Bài tập tương tự.")
        cac_dang.append({"ten": ten_d, "phuong_phap": pp, "vi_du": vd, "tuong_tu": tt})

    if not kien_thuc and not cac_dang and not bai_cu:
        raise ValueError("Chưa nhận diện được cấu trúc %%% KIEN_THUC / %%% DANG trong văn bản dán vào.")
    if (cfg or {}).get("phieu_thoat", True) and not phieu_thoat:
        canh_bao.append("Chưa thấy mục %%% PHIEU_THOAT — khi tạo phiếu, máy tự rút 3 câu trắc nghiệm của bài mới trong ngân hàng làm phiếu thoát.")
    for c in phieu_thoat:
        if c.get("loi"):
            canh_bao.append("Phiếu thoát: " + "; ".join(c["loi"]))
    if (cfg or {}).get("chuyen_giao", True) and not chuyen_giao:
        canh_bao.append("Chưa thấy mục %%% CHUYEN_GIAO — phiếu sẽ không có câu hỏi chuyển giao sang bài mới (thêm vào rồi bấm Đọc lại nếu cần).")
    kq = {"bai_cu": bai_cu, "chuyen_giao": chuyen_giao, "kien_thuc": kien_thuc, "cac_dang": cac_dang,
          "phieu_thoat": phieu_thoat[:3], "canh_bao": canh_bao, **d90}
    if P90.la_90(cfg):
        canh_bao += P90.canh_bao_90(kq, cfg)
    return kq


# ------------------------------------------------------------------ 🚪 PHIẾU THOÁT (cuối phiếu, cắt rời — chấm nhanh)
def _o_tln_tex(n=4, da=None):
    o = "".join(r"\fbox{\makebox[4.2mm][c]{\rule{0pt}{3.6mm}" + (da[i] if da and i < len(da) else "") + "}}" for i in range(n))
    return r"\setlength{\fboxsep}{0.6pt}" + o


def _phieu_thoat_tex(ds, giai=False):
    """Phiếu thoát: 3 câu (TN khoanh chữ · trả lời ngắn 4 ô) + dải TRẢ LỜI một dòng để giáo viên dò đáp án cả lớp thật nhanh
    + tự đánh giá 3 mức (tích ô) + 1 dòng băn khoăn. Bản học sinh: đường cắt ✂ và ô Họ tên/Lớp; bản lời giải: đáp án + 1 dòng giải."""
    if not ds:
        return ""
    cau, dai = [], []
    for i, c in enumerate(ds, 1):
        de = _chuan_math(c.get("de") or "")
        da = (c.get("dap_an") or "").replace("{,}", ",")
        if c.get("loai") == "TN" or len(c.get("pa") or []) == 4:
            pa = [_chuan_math(x) for x in (c.get("pa") or ["", "", "", ""])]
            s = r"\noindent{\color{mauBC}\bfseries Câu " + str(i) + r".}\ " + de + "\n" + _pa_tn_hep(pa, "mauBC", da if giai else None)
            dai.append(r"\textbf{" + str(i) + r".}\," + r"\,".join(
                (r"\textcircled{\scriptsize\bfseries " + x + "}") if not (giai and x == da) else (r"\colorbox{mauBC!25}{\textcircled{\scriptsize\bfseries " + x + "}}") for x in "ABCD"))
        else:
            s = r"\noindent{\color{mauBC}\bfseries Câu " + str(i) + r".}\ " + de
            dai.append(r"\textbf{" + str(i) + r".}\," + _o_tln_tex(4, da if giai else None))
        if giai and (c.get("lg") or "").strip():
            s += r"\par\noindent{\small\color{mauBC}\bfseries Đáp án " + thoat_an_toan(da or "?") + r".}\ {\small " + _chuan_math(c["lg"]) + "}"
        cau.append(s)
    tu_dg = (r"\noindent\textbf{Em tự đánh giá:}\ \ $\square$\,\faSmileO\ Hiểu, tự làm được\quad $\square$\,\faMehO\ Làm được, chưa chắc"
             r"\quad $\square$\,\faFrownO\ Chưa hiểu, cần giảng lại\par\smallskip"
             r"\noindent Điều em còn băn khoăn: \dotfill\par")
    ten = r"\hfill\textmd{Họ tên: \makebox[3.8cm]{\dotfill}\ Lớp: \makebox[1.1cm]{\dotfill}}" if not giai else r"\hfill\textmd{— đáp án}"
    hop = (r"\begin{tcolorbox}[enhanced,colback=white,colframe=mauBC!75,boxrule=0.7pt,arc=2mm,left=2mm,right=2mm,top=1mm,bottom=1.2mm,"
           r"colbacktitle=mauBC!12,coltitle=black,fonttitle=\small,toptitle=0.6mm,bottomtitle=0.6mm,"
           r"title={\bfseries\faSignOut\ PHIẾU THOÁT \textmd{\footnotesize(3 phút cuối giờ)}" + ten + "}]\n"
           + r"\setlength{\parindent}{0pt}" + "\n\\par\\smallskip\n".join(cau)
           + r"\par\smallskip{\color{mauBC!60}\hrule}\smallskip\noindent\textbf{Trả lời:}\ \ " + r"\qquad ".join(dai) + r"\par"
           + ("" if giai else r"\smallskip" + tu_dg) + r"\end{tcolorbox}")
    if giai:
        return r"\needspace{12\baselineskip}\phanPhieu{PHIẾU THOÁT — ĐÁP ÁN}" + "\n" + hop
    return (r"\par\needspace{11\baselineskip}\medskip\noindent{\scriptsize\color{black!50}\faScissors\ \dotfill\ cắt theo đường này, nộp lại cho thầy cô trước khi ra về\ \dotfill}\par\nopagebreak"
            + "\n" + hop)


# ------------------------------------------------------------------ DỰNG LATEX PHIẾU 2 TRANG A4 & LỜI GIẢI
def _pa_tn_hep(pa, mau, dap=None):
    from phieu_nghien_cuu import _pa_tn
    return _pa_tn(pa, mau, dap, hep=True)


def _chuyen_giao_tex(cg, giai=False):
    """🔗 Câu hỏi chuyển giao: sau bài cũ, gợi nhu cầu học bài mới (HS ghi dự đoán 2 dòng; bản lời giải có gợi ý dẫn dắt)."""
    de = _chuan_math(cg.get("de") or "")
    o = (r"\par\smallskip\begin{tcolorbox}[colback=mauBC!5,colframe=mauBC!75,boxrule=0.6pt,arc=1.5mm,left=2mm,right=2mm,top=1mm,bottom=1mm,breakable,"
         r"title={\small\bfseries Bài toán mở đầu},fonttitle=\small,coltitle=white,colbacktitle=mauBC!85,toptitle=0.3mm,bottomtitle=0.3mm]"
         + r"{\setlength{\parindent}{0pt}\textit{Xét bài toán thực tế sau, em hãy thử giải quyết.}\par\smallskip " + de + r"\par}")
    if giai:
        lg = _chuan_math(cg.get("lg") or "")
        if lg:
            o += r"\par\smallskip\noindent{\small\color{mauBC}\bfseries Gợi ý dẫn dắt.}\ {\small " + lg + "}"
    else:
        o += r"\par\noindent{\small\itshape Cách giải quyết của em:}\dongKe{2}"
    return o + r"\end{tcolorbox}"


def _cau_bai_cu_tex(ds, mau="mauBC", giai=False):
    if not ds:
        return ""
    blocks = []
    for i, c in enumerate(ds, 1):
        de = _chuan_math(c.get("de") or "")
        pa = [_chuan_math(x) for x in (c.get("pa") or ["", "", "", ""])]
        da = c.get("dap_an") or ""
        s = r"\noindent{\color{" + mau + r"}\bfseries Câu " + str(i) + r".}\ " + de + "\n" + _pa_tn_hep(pa, mau, da if giai else None)
        if giai and (c.get("lg") or "").strip():
            s += r"\par\smallskip\noindent{\small\color{" + mau + r"}\bfseries Đáp án " + (da or "?") + r".}\ {\small " + _chuan_math(c["lg"]) + r"}\par\smallskip"
        blocks.append(s)
    if giai:
        return "\n".join(blocks)
    mid = (len(blocks) + 1) // 2
    trai = "\n\\par\\smallskip\n".join(blocks[:mid])
    phai = "\n\\par\\smallskip\n".join(blocks[mid:])
    if phai:
        o = (r"\setlength{\columnsep}{5mm}\begin{paracol}{2}\setlength{\parindent}{0pt}" + "\n"
             + trai + "\n\\switchcolumn\\setlength{\\parindent}{0pt}\n" + phai + "\n\\end{paracol}\n")
    else:
        o = trai + "\n"
    o += (r"\par\vspace{-1pt}\noindent{\small\bfseries Trả lời nhanh:}\ "
          + " \\quad ".join(r"\textbf{Câu " + str(i) + r":} \fbox{\rule{0pt}{3.5mm}\hspace{5mm}}" for i in range(1, len(ds) + 1))
          + r"\par")
    return o


def _dung_tex_phieu(mau_goc, tt, cfg, dl, mat_do, chen_ngat=False, them_dong=0, loi_giai=False, ty_le=1.0):
    import mau_phieu
    from phieu_bai_hoc import chuan_kien_thuc, tieu_de_ten
    from phieu_nghien_cuu import thoat

    ten_bai = (cfg.get("ten_bai") or dl.get("ten_bai") or "PHIẾU HỌC BÀI TRÊN LỚP").strip()
    gv = (tt.get("giao_vien") or "").strip()
    lop = cfg.get("lop") or ""
    chuong = (cfg.get("ten_chuong") or "").strip()
    phu = thoat((f"Toán {lop}" if lop else "Toán") + (f" · {chuong}" if chuong else "") + " · SGK Kết nối tri thức")

    co = "12" if loi_giai else mat_do["co"]
    le = "left=1.5cm,right=1.4cm,top=1.2cm,bottom=1.4cm,footskip=0.6cm" if loi_giai else mat_do["le"]
    mau = re.sub(r"\\documentclass\[\d+pt,", f"\\\\documentclass[{co}pt,", mau_goc, count=1)
    giay = "a4paper"
    if ty_le and ty_le > 1.0001 and not loi_giai:
        # trang "ảo" lớn hơn A4 theo tỉ lệ → sau khi biên dịch thu về đúng A4 (pdfpages): ép đủ nội dung vào 2 trang
        le = re.sub(r"([\d.]+)cm", lambda m: f"{float(m.group(1)) * ty_le:.3f}cm", le)
        giay = f"paperwidth={210 * ty_le:.2f}mm,paperheight={297 * ty_le:.2f}mm"
    mau = re.sub(r"\\usepackage\[a4paper,[^\]]*\]\{geometry\}", lambda m: f"\\usepackage[{giay},{le}]{{geometry}}", mau, count=1)
    mau = mau.replace("\\setlength{\\parskip}{6pt}", "\\setlength{\\parskip}{" + ("3pt" if loi_giai else mat_do["parskip"]) + "}")
    mau = mau.replace("\\setstretch{1.1}", "\\setstretch{" + ("1.1" if loi_giai else mat_do["stretch"]) + "}")

    import phieu_90_phut as P90
    la90 = P90.la_90(cfg)
    chan = thoat(f"Phiếu học bài trên lớp: {ten_bai}"[:62])
    dong_h = mat_do["dong_h"]
    them = [
        r"%==================== PHIẾU HỌC BÀI TRÊN LỚP ====================",
        r"\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\renewcommand{\footrulewidth}{0.4pt}",
        r"\fancyfoot[L]{\footnotesize " + ("GV: " + thoat(gv) if gv else "") + r"}\fancyfoot[C]{\footnotesize " + chan
        + r"}\fancyfoot[R]{\footnotesize Trang \thepage/\pageref{trangCuoiPhieu}}",
        r"\fancypagestyle{plain}{\fancyhf{}\fancyfoot[L]{\footnotesize " + ("GV: " + thoat(gv) if gv else "")
        + r"}\fancyfoot[C]{\footnotesize " + chan + r"}\fancyfoot[R]{\footnotesize Trang \thepage/\pageref{trangCuoiPhieu}}}",
        mau_phieu.mo_dau(cfg.get("mau_trinh_bay")),
        r"\definecolor{mauBC}{HTML}{4F46E5}\definecolor{mauVD}{HTML}{0284C7}\definecolor{mauTT}{HTML}{0D9488}",
        r"\usepackage{needspace}\usepackage{multicol}\setlength{\columnsep}{0.55cm}\setlength{\columnseprule}{0.3pt}",
        r"\renewcommand{\dongKe}[1]{\par\ifnum#1>0\foreach \i in {1,...,#1}{\noindent\makebox[\linewidth]{\rule{0pt}{" + dong_h + r"}{\color{black!25}\dotfill}}\par}\fi}",
        r"\renewcommand{\immini}[3][]{{\tieudehinh #2}\par\nopagebreak{\centering #3\par}}" if mat_do["cot"] == 2 else "",
        r"\AtBeginDocument{\fontsize{9}{10.5}\selectfont}" if (not loi_giai and mat_do.get("font9")) else "",
        P90.macro_tex(loi_giai) if la90 else "",
    ]
    mau = mau.replace("\\begin{document}", "\n".join(x for x in them if x) + "\n\\begin{document}", 1)

    dau = (r"\dauPhieuKhung{" + thoat(tt.get("truong") or "") + "}{" + thoat(tt.get("nam_hoc") or "") + "}{"
           + ((r"ĐÁP ÁN \& KỊCH BẢN – PHIẾU 90 PHÚT" if la90 else r"ĐÁP ÁN \& LỜI GIẢI – PHIẾU HỌC BÀI") if loi_giai
              else ("PHIẾU HỌC BÀI — HÀNH TRÌNH 90 PHÚT" if la90 else "PHIẾU HỌC BÀI TRÊN LỚP")) + "}{"
           + tieu_de_ten(ten_bai, thoat) + "}{" + phu + "}{" + ("0" if loi_giai else "1") + "}")

    phan_list = [dau]
    bc = dl.get("bai_cu") or []
    cg = dl.get("chuyen_giao") if cfg.get("chuyen_giao", True) else None
    if la90:
        phan_list += P90.than_tex(cfg, dl, mat_do, loi_giai, chen_ngat, them_dong)
        bc, cg = [], None
    if bc:
        phan_list.append(r"\phanPhieu{I. KHỞI ĐỘNG — TRẮC NGHIỆM BÀI CŨ}")
        phan_list.append(_cau_bai_cu_tex(bc, "mauBC", giai=loi_giai))
    elif cg:
        phan_list.append(r"\phanPhieu{I. KHỞI ĐỘNG}")
    if cg:
        phan_list.append(_chuyen_giao_tex(cg, giai=loi_giai))

    kt_raw = (dl.get("kien_thuc") or "").strip() if not la90 else ""
    if kt_raw and not loi_giai:
        kt_tex = chuan_kien_thuc(kt_raw)
        phan_list.append(r"\phanPhieu{II. KIẾN THỨC TRỌNG TÂM}")
        phan_list.append(r"\begin{khungKT}{\setlength{\parindent}{0pt}" + kt_tex + r"\par}\end{khungKT}")

    cac_dang = (dl.get("cac_dang") or []) if not la90 else []
    if cac_dang:
        if chen_ngat and not loi_giai:
            phan_list.append(r"\newpage")
        muc_iii = r"III. CÁC DẠNG TOÁN CƠ BẢN \& THỰC HÀNH" if not loi_giai else "II. LỜI GIẢI CÁC DẠNG TOÁN CƠ BẢN"
        phan_list.append(r"\phanPhieu{" + muc_iii + "}")
        dung_hai_cot = (not loi_giai) and (mat_do["cot"] == 2)
        if dung_hai_cot:
            phan_list.append(r"\begin{multicols}{2}")
        for idx, d in enumerate(cac_dang, 1):
            if not dung_hai_cot:
                phan_list.append(r"\needspace{5\baselineskip}")
            phan_list.append(r"\dangPhieu{" + str(idx) + "}{" + thoat(d.get("ten") or "") + "}")
            pp = _chuan_math(d.get("phuong_phap") or "")
            if pp and not loi_giai:
                phan_list.append(r"\noindent{\color{mauDang}\bfseries Phương pháp.}\ {\setlength{\parindent}{0pt}" + pp + r"\par}")
            vd = d.get("vi_du")
            if vd and (not loi_giai):
                phan_list.append(r"\par\smallskip\noindent{\color{mauVD}\bfseries Ví dụ mẫu.}\ " + _chuan_math(vd.get("de") or ""))
                if vd.get("lg"):
                    phan_list.append(r"\par\smallskip\noindent{\color{mauVD}\bfseries Lời giải.}\ {\setlength{\parindent}{0pt}" + _chuan_math(vd["lg"]) + r"\par}")
            tt_c = d.get("tuong_tu")
            if tt_c:
                if not dung_hai_cot and not loi_giai:
                    phan_list.append(r"\needspace{5\baselineskip}")
                phan_list.append(r"\par\smallskip\noindent{\color{mauTT}\bfseries Thực hành tương tự.}\ " + _chuan_math(tt_c.get("de") or ""))
                if loi_giai:
                    phan_list.append(r"\par\smallskip\noindent{\color{mauTT}\bfseries Lời giải.}\ {\setlength{\parindent}{0pt}"
                                     + (_chuan_math(tt_c.get("lg") or "") or r"\textit{(chưa có lời giải)}") + r"\par}")
                else:
                    so_d = mat_do["dong"] + (them_dong if idx == len(cac_dang) else 0)
                    if so_d > 0:
                        phan_list.append(r"\par\nopagebreak\dongKe{" + str(so_d) + "}")
            phan_list.append(r"\par\vspace{2pt}\noindent{\color{black!15}\rule{\linewidth}{0.4pt}}\par")
        if dung_hai_cot:
            phan_list.append(r"\end{multicols}")

    if not loi_giai and them_dong > 0 and not cac_dang and not la90:
        phan_list.append(r"\dongKe{" + str(them_dong) + "}")
    dong_ghi = r"\leaders\vbox to " + dong_h + r"{\vss\hbox to\linewidth{\color{black!22}\dotfill}}\vfill"
    if not loi_giai and chen_ngat and not cac_dang and not la90:   # phần chữ ngắn: kẻ dòng ghi chép kín trang 1 rồi sang trang 2
        phan_list.append(r"\par" + dong_ghi + r"\newpage")
    pt_tex = _phieu_thoat_tex(dl["phieu_thoat"], giai=loi_giai) if (cfg.get("phieu_thoat", True) and dl.get("phieu_thoat")) else ""
    if pt_tex and loi_giai:
        phan_list.append(pt_tex); pt_tex = ""

    ky = (r"\par\smallskip\noindent\hfill{\small\itshape GV: " + thoat(gv) + r"}\par" if gv else "")
    if pt_tex:        # phiếu thoát nằm sát CHÂN trang cuối → học sinh cắt rời theo đường ✂ mà không mất nội dung phiếu
        # khoảng trống còn lại phía trên phiếu thoát → dòng kẻ ghi chép / làm bài (tự giãn vừa chỗ trống)
        phan_list.append(r"\par\vspace*{0pt}" + dong_ghi          # \vspace* giữ dòng kẻ cả khi ở đầu trang mới
                         + r"\begin{center}{\small\itshape --- Hết ---}\end{center}" + ky + pt_tex + r"\label{trangCuoiPhieu}")
    else:
        phan_list.append((r"\par\smallskip" if (not loi_giai and mat_do["dong"] == 0) else r"\par\vfill")
                         + r"\begin{center}{\small\itshape --- Hết ---}\end{center}" + ky + r"\label{trangCuoiPhieu}")
    nd = mau_phieu.gan_bieu_tuong("\n".join(phan_list))
    che_do = r"\hienthiloigiai" if loi_giai else r"\anloigiai"
    return mau.replace("<<CHE_DO_LOI_GIAI>>", che_do).replace("<<NOI_DUNG>>", nd)


# ------------------------------------------------------------------ DỰNG BEAMER (MỖI NỘI DUNG 1 SLIDE)
def _dung_beamer(out_tex, tt, cfg, dl):
    from beamer_de import dau_beamer, tho, boc_hinh
    from beamer_phieu import GIAO_DIEN, bo_ky_tu_toan, MAU
    from phieu_bai_hoc import chuan_kien_thuc

    ten_bai = (cfg.get("ten_bai") or dl.get("ten_bai") or "Bài học trên lớp").strip()
    gv = (tt.get("giao_vien") or "").strip()
    lop = cfg.get("lop") or ""
    chuong = (cfg.get("ten_chuong") or "").strip()
    pause = bool(cfg.get("beamer_pause", True))

    tt2 = dict(tt, ten_ky_thi=f"GV: {gv} · {ten_bai}"[:85])
    dau = dau_beamer(out_tex, "xanh", tt2, "001", "2/3")
    import phieu_90_phut as P90
    la90 = P90.la_90(cfg)
    dau = dau.replace(r"\begin{document}", r"\usepackage{tasks}" + "\n" + GIAO_DIEN + (P90.BEAMER_MACRO if la90 else "") + r"\begin{document}", 1)
    dau = re.sub(r"\\setbeamertemplate\{footline\}\{\\hspace\*\{0\.3cm\}\{\\fontsize\{5\}\{6\}\\selectfont\\color\{xanhDam\}\\TENKY\\ -- Mã đề \\MADE\}.*?\n.*?\n",
                 "", dau, count=1, flags=re.S)
    f = [dau]
    dat = lambda i: r"\datMau{" + MAU[i % len(MAU)][0] + "}{" + MAU[i % len(MAU)][1] + "}\n"

    # Slide 1: Bìa chung bài học
    f.append(dat(0))
    f.append(r"\begin{frame}[plain]\nenTrangTri\centering\vfill" "\n"
             r"{\small " + tho(tt.get("truong") or "") + r"}\par\bigskip" "\n"
             r"\begin{tcolorbox}[enhanced,colback=mauHT,colframe=mauHT,coltext=white,arc=4mm,boxrule=0pt,"
             r"interior style={left color=mauHT,right color=mauHT!55!white},halign=center,width=0.88\linewidth,drop fuzzy shadow]"
             r"{\large\bfseries BÀI HỌC TRÊN LỚP}\par\smallskip{\LARGE\bfseries " + tho(ten_bai.upper() if len(ten_bai) <= 44 else ten_bai) + r"}\end{tcolorbox}\par\medskip" "\n"
             r"{\normalsize " + (f"Toán {lop}" if lop else "Toán") + (r" \,·\, " + tho(chuong) if chuong else "") + r" · SGK Kết nối tri thức}\par\vfill" "\n"
             r"{\small " + ("GV: " + tho(gv) if gv else "") + r"}\par\vspace*{0.5cm}\end{frame}" "\n")

    # Slide 2: Lộ trình tiết học
    bc = dl.get("bai_cu") or []
    cac_dang = dl.get("cac_dang") or []
    muc = []
    if bc:
        muc.append(r"\item[\soBuoc{1}] \textbf{Khởi động — Kiểm tra bài cũ:} " + str(len(bc)) + r" câu trắc nghiệm nhanh")
    if (dl.get("kien_thuc") or "").strip():
        muc.append(r"\item[\soBuoc{2}] \textbf{Kiến thức trọng tâm:} Công thức \& tính chất cốt lõi")
    for idx, d in enumerate(cac_dang, 1):
        muc.append(r"\item[\soBuoc{" + str(idx + 2) + r"}] \textbf{Dạng " + str(idx) + r":} " + tho(d.get("ten") or ""))
    if la90:
        muc = [r"\item[\soBuoc{" + str(so) + r"}] \textbf{" + ngan + r"} (" + str(p) + r" phút)" + {
            1: r": bài cũ \& bài toán mở đầu", 2: r": em tự rút ra kiến thức", 3: r": phương pháp, ví dụ, em làm",
            4: r": bạn An sai ở đâu?", 5: r": Đồng → Bạc → Vàng" + (r" \& mật thư" if cfg.get("mat_thu", True) else ""),
            6: r": vận dụng, sơ đồ ghi nhớ, phiếu thoát"}[so] for so, _, p, ngan in P90.CHANG]
        b90 = P90.beamer_90(cfg, dl, dat, tho, boc_hinh)
    f.append(r"\begin{frame}[t]{" + ("Hành trình 90 phút" if la90 else "Nội dung bài học") + "}{" + tho(ten_bai) + r"}\hieuung\nenTrangTri" "\n"
             r"\vuaKhung{\begin{itemize}[leftmargin=2.2em,itemsep=7pt]" + "\n".join(muc) + r"\end{itemize}}\end{frame}" "\n")

    # Phần I: Mỗi câu TN bài cũ = 1 slide
    id_map = tai_id_map()
    for idx, c in enumerate(bc, 1):
        f.append(dat(0))
        de = boc_hinh(_chuan_math(c.get("de") or ""))
        pa = [_chuan_math(x) for x in (c.get("pa") or ["", "", "", ""])]
        da = c.get("dap_an") or ""
        lg = _chuan_math(c.get("lg") or "")
        ten_bc = c.get("ten_bai") or (id_map.get(c.get("ma_dang") or "", {}).get("lesson_name") or "Ôn tập bài cũ")
        if pause:
            dong_pa = [
                (r"\item[\textbf{" + "ABCD"[j] + r".}] \only<1>{" + pa[j] + r"}\only<2->{"
                 + (r"\textbf{\color{red!80!black}" + pa[j] + r"\ \checkmark}" if da == "ABCD"[j] else r"\color{black!55}" + pa[j]) + "}")
                for j in range(4)
            ]
            goi_y = (r"\onslide<2->{\par\smallskip\begin{tcolorbox}[colback=mauHT!6,colframe=mauHT!60,boxrule=0.5pt,arc=1.5mm,left=2mm,right=2mm,top=1mm,bottom=1mm]"
                     r"{\small\bfseries\color{mauHT} Đáp án " + tho(da) + r".}\ {\small " + (lg or "") + r"}\end{tcolorbox}}")
        else:
            dong_pa = [
                (r"\item[\textbf{" + "ABCD"[j] + r".}] " + (r"\textbf{\color{red!80!black}" + pa[j] + r"\ \checkmark}" if da == "ABCD"[j] else pa[j]))
                for j in range(4)
            ]
            goi_y = (r"\par\smallskip{\small\bfseries\color{mauHT} Đáp án " + tho(da) + r".}\ {\small " + lg + "}") if lg else ""
        noi = (r"{\bfseries\color{mauHT}Câu " + str(idx) + r".}\ " + de
               + r"\begin{itemize}[leftmargin=1.6em,itemsep=2pt]" + "\n".join(dong_pa) + r"\end{itemize}" + goi_y)
        f.append(r"\begin{frame}[t]{Khởi động – Câu " + str(idx) + r"}{" + tho(ten_bc) + r"}\hieuung\nenTrangTri" "\n"
                 r"\satTren\vuaKhung{" + noi + r"}\end{frame}" "\n")

    # 🔗 Câu hỏi chuyển giao = 1 slide (bấm hiện gợi ý dẫn dắt sang bài mới)
    cg = dl.get("chuyen_giao") if cfg.get("chuyen_giao", True) else None
    if cg and (cg.get("de") or "").strip():
        lg_cg = _chuan_math(cg.get("lg") or "")
        hop_cg = (r"\begin{tcolorbox}[colback=mauHT!6,colframe=mauHT!60,boxrule=0.5pt,arc=1.5mm,left=2mm,right=2mm,top=1mm,bottom=1mm]"
                  r"{\small\bfseries\color{mauHT} Gợi ý dẫn dắt.}\ {\small " + lg_cg + r"}\end{tcolorbox}") if lg_cg else ""
        f.append(r"\begin{frame}[t]{Bài toán mở đầu}{Em hãy thử giải quyết}\hieuung\nenTrangTri" "\n"
                 r"\satTren\vuaKhung{\textit{Xét bài toán thực tế sau, em hãy thử giải quyết.}\par\smallskip " + _chuan_math(cg["de"]) + (r"\par\smallskip\onslide<2->{" + hop_cg + "}" if hop_cg else "")
                 + r"}\end{frame}" "\n")

    if la90:
        f.append(dat(4))
        f += b90["kham_pha"]
    # Phần II: Kiến thức trọng tâm = 1 slide
    kt_raw = (dl.get("kien_thuc") or "").strip()
    if kt_raw:
        f.append(dat(2))
        kt_tex = chuan_kien_thuc(kt_raw)
        f.append(r"\begin{frame}[t]{Kiến thức trọng tâm}{" + tho(ten_bai) + r"}\hieuung\nenTrangTri" "\n"
                 r"\begin{hopKT}{\setlength\caoToiDa{0.66\textheight}\vuaKhung{\kieuKT " + kt_tex + r"}}\end{hopKT}\end{frame}" "\n")

    # Phần III: Mỗi dạng = 1 slide Phương pháp + 1 slide Ví dụ mẫu + 1 slide Thực hành tương tự
    for j, d in enumerate(cac_dang, 1):
        f.append(dat(j))
        ten_d = d.get("ten") or f"Dạng {j}"
        pp = _chuan_math(d.get("phuong_phap") or "")
        noi_pp = pp or (r"\begin{enumerate}\item \textit{Bước 1:}\ \textcolor{black!35}{\dotfill}\item \textit{Bước 2:}\ \textcolor{black!35}{\dotfill}\end{enumerate}")
        f.append(r"\begin{frame}[t]{Dạng " + str(j) + r" \textendash{} Phương pháp}{" + tho(ten_d) + r"}\hieuung\nenTrangTri" "\n"
                 r"\vspace*{-0.2cm}{\centering\begin{tcolorbox}[enhanced,colback=mauHT,colframe=mauHT,coltext=white,arc=3mm,boxrule=0pt,"
                 r"interior style={left color=mauHT,right color=mauHT!55!white},halign=center,left=2mm,right=2mm,top=1mm,bottom=1mm,width=0.94\linewidth,drop fuzzy shadow=mauHT!50]"
                 r"{\footnotesize\bfseries DẠNG " + str(j) + r"}\quad{\normalsize\bfseries " + tho(ten_d) + r"}\end{tcolorbox}\par}" "\n"
                 r"\vspace*{0.05cm}\begin{hopPP}{\setlength\caoToiDa{0.48\textheight}\vuaKhung{\kieuPP " + noi_pp + r"}}\end{hopPP}\end{frame}" "\n")

        vd = d.get("vi_du")
        if vd:
            de_vd = boc_hinh(_chuan_math(vd.get("de") or ""))
            lg_vd = _chuan_math(vd.get("lg") or "")
            lg_box = (r"\begin{tcolorbox}[colback=mauHT!5,colframe=mauHT!65,boxrule=0.6pt,arc=2mm,left=2.5mm,right=2.5mm,top=1.5mm,bottom=1.5mm]"
                      r"{\small\bfseries\color{mauHT} Lời giải.}\ {\small " + (lg_vd or r"\textit{(chưa có lời giải)}") + r"}\end{tcolorbox}")
            noi_vd = r"\nhanViDu\ " + de_vd + r"\par\smallskip" + (r"\onslide<2->{" + lg_box + "}" if pause else lg_box)
            f.append(r"\begin{frame}[t]{Dạng " + str(j) + r" \textendash{} Ví dụ mẫu}{" + tho(ten_d) + r"}\hieuung\nenTrangTri" "\n"
                     r"\satTren\vuaKhung{" + noi_vd + r"}\end{frame}" "\n")

        tt_c = d.get("tuong_tu")
        if tt_c:
            de_tt = boc_hinh(_chuan_math(tt_c.get("de") or ""))
            lg_tt = _chuan_math(tt_c.get("lg") or "")
            lg_box2 = (r"\begin{tcolorbox}[colback=orange!6,colframe=orange!70,boxrule=0.6pt,arc=2mm,left=2.5mm,right=2.5mm,top=1.5mm,bottom=1.5mm]"
                       r"{\small\bfseries\color{orange!85!black} Hướng dẫn \& Đáp số.}\ {\small " + (lg_tt or r"\textit{(chưa có lời giải)}") + r"}\end{tcolorbox}")
            noi_tt = r"\nhanTuLam\ " + de_tt + r"\par\smallskip" + (r"\onslide<2->{" + lg_box2 + "}" if pause else lg_box2)
            f.append(r"\begin{frame}[t]{Dạng " + str(j) + r" \textendash{} Thực hành tương tự}{" + tho(ten_d) + r"}\hieuung\nenTrangTri" "\n"
                     r"\satTren\vuaKhung{" + noi_tt + r"}\end{frame}" "\n")

    if la90:
        f += b90["sau_dang"] + b90["cuoi"]
    # 🚪 Phiếu thoát: 1 slide (học sinh làm trên phiếu giấy, giáo viên bấm hiện đáp án để chữa nhanh)
    pt = dl.get("phieu_thoat") if cfg.get("phieu_thoat", True) else None
    if pt:
        f.append(dat(0))
        dong = []
        for i, c in enumerate(pt, 1):
            da = (c.get("dap_an") or "").replace("{,}", ",")
            if len(c.get("pa") or []) == 4:
                pa = [_chuan_math(x) for x in c["pa"]]
                dong.append(r"\item[\textbf{" + str(i) + r".}] " + _chuan_math(c.get("de") or "") + r"\\ {\small "
                            + r"\quad ".join(r"\textbf{" + "ABCD"[j] + ".} " + pa[j] for j in range(4)) + "}"
                            + r"\onslide<2->{\ \ {\color{red!75!black}\bfseries$\Rightarrow$ " + tho(da) + "}}")
            else:
                dong.append(r"\item[\textbf{" + str(i) + r".}] " + _chuan_math(c.get("de") or "")
                            + r"\onslide<2->{\ \ {\color{red!75!black}\bfseries$\Rightarrow$ " + tho(da) + "}}")
        f.append(r"\begin{frame}[t]{Phiếu thoát \textendash{} 3 phút cuối giờ}{Làm trên phiếu, cắt rời nộp lại}\hieuung\nenTrangTri" "\n"
                 r"\satTren\vuaKhung{\begin{itemize}[leftmargin=1.8em,itemsep=6pt]" + "\n".join(dong) + r"\end{itemize}"
                 r"\par\smallskip{\small\color{mauHT}Tự đánh giá: \faSmileO\ hiểu, tự làm được \quad \faMehO\ chưa chắc \quad \faFrownO\ cần giảng lại}}\end{frame}" "\n")

    # Slide kết
    f.append(dat(0))
    f.append(r"\begin{frame}[plain]\hieuung\nenTrangTri\centering\vfill" "\n"
             r"{\Large\bfseries\color{mauHT} TỔNG KẾT TIẾT HỌC}\par\bigskip" "\n"
             r"\begin{tcolorbox}[colback=white,colframe=mauHT,boxrule=0.7pt,arc=3mm,width=0.82\linewidth,left=5mm,right=5mm,top=4mm,bottom=4mm]"
             r"\kieuPP\begin{itemize}"
             r"\item Ôn lại các công thức và phương pháp của từng dạng toán cơ bản vừa học."
             r"\item Hoàn thành phần bài tập tương tự trên phiếu học bài trên lớp."
             r"\item Chuẩn bị trước nội dung bài học tiếp theo."
             r"\end{itemize}\end{tcolorbox}\vfill\end{frame}" "\n" r"\end{document}" "\n")
    return bo_ky_tu_toan("".join(f))


# ------------------------------------------------------------------ TRÌNH CHIẾU WEB (1 NỘI DUNG / 1 SLIDE)
def _render_tikz_png_map(cac_doan, thu_muc_tex=None):
    """Chuyển tất cả \\begin{tikzpicture}...\\end{tikzpicture} trong các đoạn (nếu có) thành <img> PNG base64."""
    import base64, io, tempfile
    pdfl = tim_pdflatex()
    if not pdfl:
        return {}
    tikz_pat = re.compile(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", re.S)
    khoi = []
    for k, txt in cac_doan:
        for idx, m in enumerate(tikz_pat.finditer(txt or "")):
            khoi.append((f"{k}:{idx}", m.group(0)))
    if not khoi:
        return {}
    try:
        import pypdfium2 as pdfium
    except Exception:
        return {}
    src = thu_muc_tex if (thu_muc_tex and os.path.isdir(os.path.join(thu_muc_tex, "Khaibao"))) else os.path.join(GOC, "khung", "DeThiChinhThuc")
    mau = doc_tep(os.path.join(GOC, "khung", "DeThiChinhThuc", "mau_de.tex"))
    mau = mau.replace("\\begin{document}", "\\usepackage[active,tightpage]{preview}\\PreviewEnvironment{tikzpicture}\n\\begin{document}", 1)
    body = "\n".join(x[1] for x in khoi)
    tex_src = mau.replace("<<CHE_DO_LOI_GIAI>>", "").replace("<<NOI_DUNG>>", body)
    ra = {}
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(src, tmp, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.pdf", "*.log", "*.aux", "Phieu*", "Beamer*"))
        open(os.path.join(tmp, "hinh_tikz.tex"), "w", encoding="utf-8").write(tex_src)
        p = subprocess.run([pdfl, "-interaction=nonstopmode", "hinh_tikz.tex"], cwd=tmp,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        pdf = os.path.join(tmp, "hinh_tikz.pdf")
        if p.returncode == 0 and os.path.exists(pdf):
            doc = pdfium.PdfDocument(pdf)
            for i, (key, _) in enumerate(khoi):
                if i < len(doc):
                    buf = io.BytesIO()
                    doc[i].render(scale=2.2).to_pil().save(buf, format="PNG")
                    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                    ra[key] = f'<img src="data:image/png;base64,{b64}" alt="Hình minh hoạ" style="max-width:100%;max-height:42vh;height:auto;border-radius:8px">'
    return ra


def _html_doan(s, hinh_map, truong):
    import phieu_web
    if not (s or "").strip():
        return ""
    s = _chuan_math(s)
    s = re.sub(r"\\begin\{tasks\}(?:\[[^\]]*\])?(?:\(\d+\))?", r"\\begin{enumerate}[a)]", s)
    s = s.replace(r"\end{tasks}", r"\end{enumerate}")
    s = re.sub(r"\\task(?:\*?)\b", r"\\item ", s)
    s = s.replace("\\loigiai", "")
    out = phieu_web.chu(s, hinh_map, truong)
    return out


def dung_trinh_chieu_web(cfg, dl, thu_muc_tex=None):
    """Tạo trang HTML trình chiếu 16:9 độc lập cho Phiếu học bài trên lớp — mỗi nội dung đúng 1 slide."""
    import html as _html
    cfg = cfg or {}
    dl = dl or {}
    tt = {**cau_hinh().get("thong_tin_de", {}), **{k: v for k, v in cfg.items() if v not in (None, "")}}
    ten_bai = (cfg.get("ten_bai") or dl.get("ten_bai") or "Bài học trên lớp").strip()
    gv = (tt.get("giao_vien") or "").strip()
    truong = (tt.get("truong") or "").strip()
    lop = cfg.get("lop") or ""
    chuong = (cfg.get("ten_chuong") or "").strip()
    bc = dl.get("bai_cu") or []
    kt_raw = (dl.get("kien_thuc") or "").strip()
    cac_dang = dl.get("cac_dang") or []

    # Thu thập mọi đoạn có thể chứa tikzpicture để render ảnh 1 lần
    doan_tikz = [("kt", kt_raw)]
    for i, c in enumerate(bc):
        doan_tikz.append((f"bc_de_{i}", c.get("de") or ""))
        doan_tikz.append((f"bc_lg_{i}", c.get("lg") or ""))
    for i, d in enumerate(cac_dang):
        doan_tikz.append((f"pp_{i}", d.get("phuong_phap") or ""))
        if d.get("vi_du"):
            doan_tikz.append((f"vd_de_{i}", d["vi_du"].get("de") or ""))
            doan_tikz.append((f"vd_lg_{i}", d["vi_du"].get("lg") or ""))
        if d.get("tuong_tu"):
            doan_tikz.append((f"tt_de_{i}", d["tuong_tu"].get("de") or ""))
            doan_tikz.append((f"tt_lg_{i}", d["tuong_tu"].get("lg") or ""))
    hinh_map = _render_tikz_png_map(doan_tikz, thu_muc_tex)

    slides = []
    # 1. Slide bìa
    slides.append({
        "kieu": "bia",
        "tieu": "Bìa bài học",
        "phu": f"Toán {lop} · {chuong}" if lop else chuong,
        "html": (
            f'<div class="bia">'
            f'<div class="bia-truong">{_html.escape(truong)}</div>'
            f'<div class="bia-nhan">BÀI HỌC TRÊN LỚP · SGK KẾT NỐI TRI THỨC</div>'
            f'<h1>{_html.escape(ten_bai)}</h1>'
            f'<div class="bia-phu">{_html.escape((f"Toán {lop}" if lop else "Toán") + (f" · {chuong}" if chuong else ""))} · Đối tượng: Trung bình – Khá</div>'
            + (f'<div class="bia-gv">Giáo viên: <b>{_html.escape(gv)}</b></div>' if gv else "")
            + '<button class="btn-start" onclick="goSlide(1)">▶ Bắt đầu trình chiếu</button></div>'
        ),
    })

    # 2. Slide lộ trình (tính index động)
    muc_lt = []
    idx_slide = 2
    cg = dl.get("chuyen_giao") if cfg.get("chuyen_giao", True) else None
    cg = cg if (cg and (cg.get("de") or "").strip()) else None
    if bc or cg:
        muc_lt.append((idx_slide, "1", (f"Khởi động — Ôn tập bài cũ ({len(bc)} câu trắc nghiệm)" if bc else "Khởi động")
                       + (" & bài toán mở đầu" if cg else "")))
        idx_slide += len(bc) + (1 if cg else 0)
    if kt_raw:
        muc_lt.append((idx_slide, "2", "Kiến thức trọng tâm bài mới"))
        idx_slide += 1
    for j, d in enumerate(cac_dang, 1):
        muc_lt.append((idx_slide, str(j + 2), f"Dạng {j}: {d.get('ten') or ''}"))
        idx_slide += 1 + (1 if d.get("vi_du") else 0) + (1 if d.get("tuong_tu") else 0)
    slides.append({
        "kieu": "lotrinh",
        "tieu": "Nội dung tiết học",
        "phu": ten_bai,
        "html": '<div class="lt-list">' + "".join(
            f'<button class="lt-item" onclick="goSlide({target})"><span class="lt-so">{_html.escape(so)}</span><span>{_html.escape(ten)}</span></button>'
            for target, so, ten in muc_lt
        ) + "</div>",
    })

    # 3. Các slide Bài cũ (mỗi câu TN 1 slide, bấm chọn đáp án chấm ngay hoặc bấm Hiện đáp án)
    id_map = tai_id_map()
    for i, c in enumerate(bc):
        ten_bc = c.get("ten_bai") or (id_map.get(c.get("ma_dang") or "", {}).get("lesson_name") or "Ôn tập bài cũ")
        de_h = _html_doan(c.get("de") or "", hinh_map, f"bc_de_{i}")
        lg_h = _html_doan(c.get("lg") or "", hinh_map, f"bc_lg_{i}")
        da = (c.get("dap_an") or "").strip()
        pa_btns = "".join(
            f'<button class="pa-btn" data-da="{_html.escape(da)}" data-ch="{"ABCD"[j]}" onclick="chonPA(this)">'
            f'<span class="pa-nhan">{"ABCD"[j]}</span><span>{_html_doan(x, hinh_map, f"bc_pa_{i}_{j}")}</span></button>'
            for j, x in enumerate(c.get("pa") or ["", "", "", ""])
        )
        slides.append({
            "kieu": "baicu",
            "tieu": f"Khởi động – Câu {i + 1}",
            "phu": ten_bc,
            "co_giai": True,
            "html": (
                f'<div class="cau-de"><span class="tag tag-bc">BÀI CŨ · CÂU {i + 1}</span> {de_h}</div>'
                f'<div class="pa-grid">{pa_btns}</div>'
                f'<div class="giai-box" data-da="{_html.escape(da)}">'
                f'<div class="giai-tieu">✓ Đáp án đúng: <b>{_html.escape(da)}</b></div>'
                + (f'<div class="giai-nd">{lg_h}</div>' if lg_h else "")
                + '</div>'
            ),
        })

    # 3b. 🔗 Câu hỏi chuyển giao (học sinh suy nghĩ → GV bấm hiện gợi ý dẫn dắt sang bài mới)
    if cg:
        lg_h = _html_doan(cg.get("lg") or "", hinh_map, "cg_lg")
        slides.append({
            "kieu": "chuyengiao", "tieu": "Bài toán mở đầu", "phu": "Xét bài toán thực tế sau, em hãy thử giải quyết", "co_giai": bool(lg_h),
            "html": (f'<div class="cau-de"><span class="tag tag-cg">BÀI TOÁN MỞ ĐẦU</span> {_html_doan(cg.get("de") or "", hinh_map, "cg_de")}</div>'
                     + (f'<div class="giai-box"><div class="giai-tieu">💡 Gợi ý dẫn dắt sang bài mới</div><div class="giai-nd">{lg_h}</div></div>' if lg_h else "")),
        })

    import phieu_90_phut as P90
    la90 = P90.la_90(cfg)
    w90 = P90.web_90(cfg, dl, hinh_map, _html_doan, _html.escape) if la90 else None
    if la90:
        for x in slides[2:]:
            x["chang"] = 1
        for x in w90["kham_pha"]:
            x["chang"] = 2
        slides += w90["kham_pha"]
    # 4. Slide Kiến thức trọng tâm (1 slide)
    if la90 and w90["kien_thuc"]:
        slides.append(dict(w90["kien_thuc"], chang=2))
    elif kt_raw:
        slides.append({
            "kieu": "kienthuc",
            "tieu": "Kiến thức trọng tâm",
            "phu": ten_bai,
            "html": f'<div class="kt-box">{_html_doan(kt_raw, hinh_map, "kt")}</div>',
        })

    # 5. Các dạng toán cơ bản (mỗi phần 1 slide)
    for i, d in enumerate(cac_dang):
        ten_d = d.get("ten") or f"Dạng {i + 1}"
        pp_h = _html_doan(d.get("phuong_phap") or "", hinh_map, f"pp_{i}")
        slides.append({
            "kieu": "phuongphap",
            "tieu": f"Dạng {i + 1} — Phương pháp giải",
            "phu": ten_d,
            "html": f'<div class="pp-box"><div class="pp-nhan">DẠNG {i + 1}: {_html.escape(ten_d)}</div>'
                    + (pp_h or "<p><i>Ghi tóm tắt các bước giải lên bảng.</i></p>") + "</div>",
        })
        if d.get("vi_du"):
            vd = d["vi_du"]
            de_h = _html_doan(vd.get("de") or "", hinh_map, f"vd_de_{i}")
            lg_h = _html_doan(vd.get("lg") or "", hinh_map, f"vd_lg_{i}")
            slides.append({
                "kieu": "vidu",
                "tieu": f"Dạng {i + 1} — Ví dụ mẫu",
                "phu": ten_d,
                "co_giai": True,
                "html": (
                    f'<div class="cau-de"><span class="tag tag-vd">VÍ DỤ MẪU</span> {de_h}</div>'
                    f'<div class="giai-box"><div class="giai-tieu">Lời giải ngắn gọn</div>'
                    f'<div class="giai-nd">{lg_h or "<i>(Chưa có lời giải)</i>"}</div></div>'
                ),
            })
        if d.get("tuong_tu"):
            tt_c = d["tuong_tu"]
            de_h = _html_doan(tt_c.get("de") or "", hinh_map, f"tt_de_{i}")
            lg_h = _html_doan(tt_c.get("lg") or "", hinh_map, f"tt_lg_{i}")
            slides.append({
                "kieu": "tuongtu",
                "tieu": f"Dạng {i + 1} — Thực hành tương tự",
                "phu": ten_d,
                "co_giai": True,
                "timer": True,
                "html": (
                    f'<div class="cau-de"><span class="tag tag-tt">THỰC HÀNH TƯƠNG TỰ</span> {de_h}</div>'
                    f'<div class="giai-box giai-cam"><div class="giai-tieu">Hướng dẫn &amp; Đáp số</div>'
                    f'<div class="giai-nd">{lg_h or "<i>(Chưa có hướng dẫn)</i>"}</div></div>'
                ),
            })

    if la90:
        for x in slides:
            x.setdefault("chang", 3 if x.get("kieu") in ("phuongphap", "vidu", "tuongtu") else None)
        for x in w90["sau_dang"]:
            x["chang"] = 4 if x["kieu"] == "batloi" else 5
        for x in w90["cuoi"]:
            x["chang"] = 6
        slides += w90["sau_dang"] + w90["cuoi"]
    # 6. 🚪 Phiếu thoát (bấm chọn → chấm ngay; nút Hiện đáp án để chữa cả lớp)
    pt = dl.get("phieu_thoat") if cfg.get("phieu_thoat", True) else None
    for i, c in enumerate(pt or []):
        de_h = _html_doan(c.get("de") or "", hinh_map, f"pt_de_{i}")
        lg_h = _html_doan(c.get("lg") or "", hinh_map, f"pt_lg_{i}")
        da = (c.get("dap_an") or "").replace("{,}", ",").strip()
        if len(c.get("pa") or []) == 4:
            than = (f'<div class="pa-grid">' + "".join(
                f'<button class="pa-btn" data-da="{_html.escape(da)}" data-ch="{"ABCD"[j]}" onclick="chonPA(this)">'
                f'<span class="pa-nhan">{"ABCD"[j]}</span><span>{_html_doan(x, hinh_map, f"pt_pa_{i}_{j}")}</span></button>'
                for j, x in enumerate(c["pa"])) + "</div>")
        else:
            than = '<p style="color:var(--sub)">Ghi đáp số vào 4 ô trên phiếu.</p>'
        slides.append({
            "kieu": "phieuthoat", "tieu": f"🚪 Phiếu thoát – Câu {i + 1}/{len(pt)}", "phu": "3 phút cuối giờ · làm trên phiếu giấy", "co_giai": True,
            "html": (f'<div class="cau-de"><span class="tag tag-pt">PHIẾU THOÁT · CÂU {i + 1}</span> {de_h}</div>' + than
                     + f'<div class="giai-box" data-da="{_html.escape(da)}"><div class="giai-tieu">✓ Đáp án: <b>{_html.escape(da)}</b></div>'
                     + (f'<div class="giai-nd">{lg_h}</div>' if lg_h else "") + "</div>"),
        })

    # 7. Slide kết
    slides.append({
        "kieu": "ket",
        "tieu": "Tổng kết tiết học",
        "phu": ten_bai,
        "html": (
            '<div class="bia">'
            '<div class="bia-nhan">TỔNG KẾT TIẾT HỌC</div>'
            f'<h1>{_html.escape(ten_bai)}</h1>'
            '<div class="ket-box">'
            '<p>• Ghi nhớ kiến thức trọng tâm và phương pháp giải từng dạng cơ bản.</p>'
            '<p>• Hoàn thành phần bài tập thực hành tương tự trên phiếu học bài.</p>'
            '<p>• Ôn tập bài vừa học và chuẩn bị bài tiếp theo.</p>'
            '</div></div>'
        ),
    })

    if la90:                       # lộ trình 6 chặng: nhảy tới slide đầu tiên của từng chặng
        for x in slides:
            if x.get("kieu") == "phieuthoat":
                x["chang"] = 6
        dau_chang = {}
        for i, x in enumerate(slides):
            if x.get("chang") and x["chang"] not in dau_chang:
                dau_chang[x["chang"]] = i
        slides[1]["tieu"] = "Hành trình 90 phút"
        slides[1]["html"] = '<div class="lt-list">' + "".join(
            f'<button class="lt-item" onclick="goSlide({dau_chang.get(so, 1)})"><span class="lt-so">{so}</span>'
            f'<span><b>{_html.escape(ngan)}</b> · {p} phút</span></button>' for so, _, p, ngan in P90.CHANG) + "</div>"
    slides_json = json.dumps(slides, ensure_ascii=False)
    css90 = P90.WEB_CSS if la90 else ""
    co90 = "true" if la90 else "false"
    tieu_de_html = _html.escape(f"{ten_bai} — Trình chiếu bài học")
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tieu_de_html}</title>
<script>
window.MathJax = {{
  tex: {{
    inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
    displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']],
    macros: {{
      heva: ['\\\\left\\\\{{\\\\begin{{aligned}}#1\\\\end{{aligned}}\\\\right.', 1],
      hoac: ['\\\\left[\\\\begin{{aligned}}#1\\\\end{{aligned}}\\\\right.', 1],
      vec: ['\\\\overrightarrow{{#1}}', 1]
    }}
  }},
  options: {{ skipHtmlTags: ['script','noscript','style','textarea','pre'] }}
}};
</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml-full.js"></script>
<style>
:root{{--bg:#f0f6ff;--card:#ffffff;--txt:#0f172a;--sub:#475569;--acc:#1d4ed8;--acc2:#0d9488;--vien:#dbeafe;--sz:24px}}
body.dark{{--bg:#0f172a;--card:#1e293b;--txt:#f8fafc;--sub:#cbd5e1;--acc:#60a5fa;--acc2:#2dd4bf;--vien:#334155}}
*{{box-sizing:border-box}}
html,body{{margin:0;height:100%;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--txt);overflow:hidden}}
.app{{display:flex;flex-direction:column;height:100vh}}
.top{{background:linear-gradient(90deg,#1e40af,#0284c7);color:#fff;padding:7px 18px;display:flex;align-items:center;gap:14px;box-shadow:0 2px 10px rgba(0,0,0,.12)}}
body.dark .top{{background:linear-gradient(90deg,#1e293b,#0f172a);border-bottom:1px solid #334155}}
.top h2{{margin:0;font-size:clamp(18px,1.7vw,26px);font-weight:700}}
.top .phu{{margin-left:auto;font-size:15px;opacity:.92}}
.stage{{position:relative;flex:1;padding:10px 14px;display:flex;align-items:stretch;justify-content:center;min-height:0}}
.slide{{background:var(--card);border:1px solid var(--vien);border-radius:14px;box-shadow:0 8px 24px rgba(15,23,42,.07);width:100%;padding:2.2vh 2.6vw;overflow:auto;font-size:var(--sz);line-height:1.5;display:flex;flex-direction:column;justify-content:flex-start}}
.slide p{{margin:.35em 0}}.slide ol,.slide ul{{margin:.3em 0;padding-left:1.6em}}.slide li{{margin:.15em 0}}
.cau-de>.tag+p{{display:inline}}.cau-de>.tag{{font-size:.62em}}
.cau-de ol[type="1"],.cau-de ol[type="a"],.giai-nd ol[type="1"],.giai-nd ol[type="a"]{{list-style:none;counter-reset:cau;padding-left:2.1em}}
.cau-de ol[type="1"]>li,.cau-de ol[type="a"]>li,.giai-nd ol[type="1"]>li,.giai-nd ol[type="a"]>li{{counter-increment:cau;position:relative}}
.cau-de ol[type="1"]>li::before,.cau-de ol[type="a"]>li::before,.giai-nd ol[type="1"]>li::before,.giai-nd ol[type="a"]>li::before{{content:counter(cau,lower-alpha) ")";position:absolute;left:-1.6em;font-weight:700;color:var(--acc)}}
.slide img{{max-height:42vh;max-width:100%;height:auto}}
#draw{{position:absolute;inset:10px 14px;pointer-events:none;z-index:5;border-radius:14px}}
#draw.on{{pointer-events:auto;cursor:crosshair}}
.bia{{text-align:center;margin:auto;max-width:960px}}
.bia-truong{{font-size:.55em;letter-spacing:.06em;text-transform:uppercase;color:var(--sub);margin-bottom:10px}}
.bia-nhan{{display:inline-block;padding:.25em .8em;border-radius:999px;background:#dbeafe;color:#1e40af;font-weight:700;font-size:.55em;margin-bottom:14px}}
.bia h1{{margin:.3em 0 .4em;font-size:1.9em;color:var(--acc);line-height:1.2}}
.bia-phu{{font-size:.7em;color:var(--sub)}}
.bia-gv{{margin-top:.7em;font-size:.65em;color:var(--txt)}}
.btn-start{{margin-top:1em;padding:.45em 1.2em;font-size:.7em;font-weight:700;border:0;border-radius:999px;background:var(--acc);color:#fff;cursor:pointer;box-shadow:0 8px 20px rgba(29,78,216,.28)}}
.lt-list{{display:flex;flex-direction:column;gap:12px;max-width:960px;margin:auto;width:100%}}
.lt-item{{display:flex;align-items:center;gap:14px;padding:14px 18px;border:1px solid var(--vien);border-radius:14px;background:var(--card);color:var(--txt);font:inherit;text-align:left;cursor:pointer;transition:.15s}}
.lt-item:hover{{border-color:var(--acc);transform:translateX(4px)}}
.lt-so{{width:38px;height:38px;border-radius:10px;background:var(--acc);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-weight:800;flex:none}}
.tag{{display:inline-block;padding:3px 10px;border-radius:8px;font-size:.7em;font-weight:800;color:#fff;vertical-align:middle;margin-right:8px}}
.tag-bc{{background:#4f46e5}}.tag-cg{{background:#7c3aed}}.tag-pt{{background:#be185d}}.tag-vd{{background:#0284c7}}.tag-tt{{background:#ea580c}}
.cau-de{{margin-bottom:16px}}
.pa-grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px 16px}}
@media(max-width:800px){{.pa-grid{{grid-template-columns:1fr}}}}
.pa-btn{{display:flex;align-items:center;gap:12px;padding:12px 16px;border:2px solid var(--vien);border-radius:13px;background:var(--card);color:var(--txt);font:inherit;text-align:left;cursor:pointer;transition:.15s}}
.pa-btn:hover{{border-color:var(--acc)}}
.pa-nhan{{width:34px;height:34px;border-radius:50%;border:2px solid var(--acc);color:var(--acc);display:inline-flex;align-items:center;justify-content:center;font-weight:800;flex:none}}
.pa-btn.dung{{background:#dcfce7;border-color:#16a34a;color:#14532d}}.pa-btn.dung .pa-nhan{{background:#16a34a;border-color:#16a34a;color:#fff}}
.pa-btn.sai{{background:#fee2e2;border-color:#dc2626;color:#7f1d1d}}.pa-btn.sai .pa-nhan{{background:#dc2626;border-color:#dc2626;color:#fff}}
.giai-box{{display:none;margin-top:16px;padding:14px 18px;border-radius:13px;border-left:5px solid var(--acc);background:#eff6ff;color:#0f172a}}
.giai-box.giai-cam{{border-left-color:#ea580c;background:#fff7ed}}
body.dark .giai-box{{background:#0f172a;color:#f8fafc}}
.giai-box.hien{{display:block;animation:fadeIn .2s ease}}
.giai-tieu{{font-weight:800;color:var(--acc);margin-bottom:6px;font-size:.9em}}
.giai-cam .giai-tieu{{color:#c2410c}}
.kt-box,.pp-box{{border:2px solid var(--vien);border-left:6px solid var(--acc2);border-radius:14px;padding:18px 24px;background:var(--card)}}
.pp-nhan{{font-weight:800;color:var(--acc2);margin-bottom:10px;font-size:.95em}}
.ket-box{{text-align:left;margin:18px auto 0;border:2px solid var(--vien);border-radius:14px;padding:16px 24px;max-width:780px}}
.hinh{{text-align:center;margin:8px 0}}
.bar{{background:var(--card);border-top:1px solid var(--vien);padding:8px 16px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
.bar button,.bar select{{padding:6px 11px;border:1px solid var(--vien);border-radius:9px;background:var(--card);color:var(--txt);font:600 13.5px system-ui,sans-serif;cursor:pointer}}
.bar button.chinh{{background:var(--acc);border-color:var(--acc);color:#fff}}
.bar button.on{{background:#fef08a;border-color:#eab308;color:#713f12}}
.timer{{font-variant-numeric:tabular-nums;font-weight:800;color:#ea580c;min-width:56px;text-align:center}}
@keyframes fadeIn{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
{css90}
</style>
</head>
<body>
<div class="app">
  <div class="top"><h2 id="s-tieu"></h2><span class="phu" id="s-phu"></span></div>
  <div class="stage">
    <div class="slide" id="s-noi"></div>
    <canvas id="draw"></canvas>
  </div>
  <div id="bang-diem"></div><div id="dh-lon"></div>
  <div class="bar">
    <button onclick="prevSlide()" title="Slide trước (←)">◀ Trước</button>
    <select id="s-sel" onchange="goSlide(+this.value)" title="Nhảy nhanh tới slide"></select>
    <button onclick="nextSlide()" class="chinh" title="Slide sau (→)">Sau ▶</button>
    <button id="btn-giai" onclick="toggleGiai()" style="display:none" title="Hiện / ẩn đáp án và lời giải (Space)">👁 Hiện đáp án / lời giải</button>
    <span id="timer-wrap" style="display:none;align-items:center;gap:4px">
      <button onclick="startTimer(120)">⏱ 2p</button>
      <button onclick="startTimer(180)">⏱ 3p</button>
      <button id="timer-rieng" onclick="startTimer(+this.dataset.s)" style="display:none"></button>
      <button onclick="dungTimer()" title="Dừng đồng hồ">⏹</button>
      <span class="timer" id="timer-txt"></span>
    </span>
    <button id="btn-diem" onclick="moBangDiem()" style="display:none" title="Bảng điểm thi đua các nhóm (G)">🏆 Điểm nhóm</button>
    <span style="margin-left:auto;display:flex;gap:6px;align-items:center">
      <button onclick="zoomFont(-2)" title="Giảm cỡ chữ">A-</button>
      <button onclick="zoomFont(2)" title="Tăng cỡ chữ">A+</button>
      <button id="btn-pen" onclick="togglePen()" title="Bật bút vẽ chú thích lên slide (B)">✏ Bút vẽ</button>
      <button id="btn-clear" onclick="clearPen()" style="display:none">🧹 Xoá nét</button>
      <button onclick="document.body.classList.toggle('dark')" title="Nền sáng / tối (D)">🌙 Nền</button>
      <button onclick="toggleFull()" title="Toàn màn hình (F)">⛶ Toàn màn hình</button>
    </span>
  </div>
</div>
<script>
const SLIDES = {slides_json};
let cur = 0, fontSz = 24, zoom = 1, penOn = false, drawing = false, timerId = null;
const cv = document.getElementById('draw'), ctx = cv.getContext('2d');
function resizeCanvas(){{const r=cv.parentElement.getBoundingClientRect();cv.width=Math.max(1,r.width-28);cv.height=Math.max(1,r.height-20)}}
// chữ tự co giãn cho đầy khung slide: bắt đầu từ cỡ lớn theo kích thước màn hình, nhỏ dần tới khi vừa (không phải cuộn)
function fitSlide(){{const el=document.getElementById('s-noi');let sz=Math.round(Math.min(innerHeight/19,innerWidth/34)*zoom);sz=Math.max(18,Math.min(64,sz));
  el.style.fontSize=sz+'px';let n=0;while(el.scrollHeight>el.clientHeight+2&&sz>16&&n++<60){{sz-=1;el.style.fontSize=sz+'px'}}fontSz=sz}}
window.addEventListener('resize',()=>{{resizeCanvas();fitSlide()}});
window.addEventListener('resize', resizeCanvas);
function clearPen(){{ctx.clearRect(0,0,cv.width,cv.height)}}
function togglePen(){{penOn=!penOn;cv.classList.toggle('on',penOn);document.getElementById('btn-pen').classList.toggle('on',penOn);document.getElementById('btn-clear').style.display=penOn?'':'none'}}
cv.addEventListener('pointerdown',e=>{{if(!penOn)return;drawing=true;const b=cv.getBoundingClientRect();ctx.beginPath();ctx.moveTo(e.clientX-b.left,e.clientY-b.top);ctx.strokeStyle='#ef4444';ctx.lineWidth=3.5;ctx.lineCap='round'}});
cv.addEventListener('pointermove',e=>{{if(!drawing)return;const b=cv.getBoundingClientRect();ctx.lineTo(e.clientX-b.left,e.clientY-b.top);ctx.stroke()}});
window.addEventListener('pointerup',()=>drawing=false);

function chonPA(btn){{
  const da=btn.dataset.da, ch=btn.dataset.ch, wrap=btn.closest('.pa-grid');
  wrap.querySelectorAll('.pa-btn').forEach(b=>{{b.classList.remove('dung','sai');if(b.dataset.ch===da)b.classList.add('dung')}});
  if(ch!==da) btn.classList.add('sai');
  const g=document.querySelector('#s-noi .giai-box'); if(g) g.classList.add('hien');
  fitSlide();
}}
function toggleGiai(){{
  const dien=[...document.querySelectorAll('#s-noi .dien,#s-noi .mt-o')];
  const g=document.querySelector('#s-noi .giai-box');
  if(!g){{const mo=dien.some(x=>!x.classList.contains('mo'));dien.forEach(x=>x.classList.toggle('mo',mo));fitSlide();return}}
  const open=g.classList.toggle('hien');
  dien.forEach(x=>x.classList.toggle('mo',open));
  if(open && g.dataset.da){{
    document.querySelectorAll('#s-noi .pa-btn').forEach(b=>{{if(b.dataset.ch===g.dataset.da)b.classList.add('dung')}});
  }}
  fitSlide();
}}
function startTimer(sec){{
  clearInterval(timerId); let left=sec;
  const el=document.getElementById('timer-txt'), lon=document.getElementById('dh-lon');
  const fmt=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0');
  el.textContent=fmt(left); if(lon){{lon.textContent=fmt(left);lon.className='hien'}}
  timerId=setInterval(()=>{{left--;const t=left>0?fmt(left):'Hết giờ!';el.textContent=t;if(lon){{lon.textContent=t;if(left<=0)lon.classList.add('het')}}if(left<=0)clearInterval(timerId)}},1000);
}}
function dungTimer(){{clearInterval(timerId);document.getElementById('timer-txt').textContent='';const l=document.getElementById('dh-lon');if(l)l.className=''}}
// 🏆 Bảng điểm thi đua nhóm (lưu trên máy chiếu theo bài)
const CO90={co90}, KHOA_DIEM='diem_nhom:'+document.title;
let NHOM=(()=>{{try{{return JSON.parse(localStorage.getItem(KHOA_DIEM))||null}}catch(_){{return null}}}})()||[1,2,3,4].map(i=>({{ten:'Nhóm '+i,d:0}}));
function luuDiem(){{try{{localStorage.setItem(KHOA_DIEM,JSON.stringify(NHOM))}}catch(_){{}}}}
function veBangDiem(){{
  const b=document.getElementById('bang-diem'); const max=Math.max(...NHOM.map(n=>n.d),0);
  b.innerHTML='<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px"><b>🏆 Điểm thi đua</b><span style="margin-left:auto"></span>'
    +'<button onclick="themNhom(1)" title="Thêm nhóm">＋</button><button onclick="themNhom(-1)" title="Bớt nhóm">－</button>'
    +'<button onclick="veKhong()" title="Đưa điểm về 0">↺</button>'
    +'<button onclick="moBangDiem()">✕</button></div>'
    +NHOM.map((n,i)=>`<div class="dn"><input value="${{n.ten.replace(/"/g,'&quot;')}}" onchange="NHOM[${{i}}].ten=this.value;luuDiem()">`
      +`<span class="d">${{n.d}}${{n.d===max&&max>0?' 👑':''}}</span>`
      +[1,2,3].map(k=>`<button onclick="NHOM[${{i}}].d+=${{k}};luuDiem();veBangDiem()">+${{k}}</button>`).join('')
      +`<button onclick="NHOM[${{i}}].d-=1;luuDiem();veBangDiem()">−1</button></div>`).join('');
}}
function themNhom(k){{if(k>0)NHOM.push({{ten:'Nhóm '+(NHOM.length+1),d:0}});else if(NHOM.length>1)NHOM.pop();luuDiem();veBangDiem()}}
function veKhong(){{if(confirm('Đưa điểm các nhóm về 0?')){{NHOM.forEach(n=>n.d=0);luuDiem();veBangDiem()}}}}
function moBangDiem(){{const b=document.getElementById('bang-diem');b.classList.toggle('hien');if(b.classList.contains('hien'))veBangDiem()}}
function zoomFont(d){{zoom=Math.max(.5,Math.min(1.6,zoom+(d>0?.1:-.1)));fitSlide()}}
function toggleFull(){{if(!document.fullscreenElement)document.documentElement.requestFullscreen?.();else document.exitFullscreen?.()}}
function renderSlide(){{
  const s=SLIDES[cur]; clearPen(); clearInterval(timerId); document.getElementById('timer-txt').textContent='';
  document.getElementById('s-tieu').textContent=s.tieu;
  document.getElementById('s-phu').textContent=(s.phu?s.phu+' · ':'')+(cur+1)+'/'+SLIDES.length;
  document.getElementById('s-noi').innerHTML=s.html;
  document.getElementById('s-sel').value=String(cur);
  document.getElementById('btn-giai').style.display=s.co_giai?'':'none';
  document.getElementById('timer-wrap').style.display=s.timer?'inline-flex':'none';
  const tr=document.getElementById('timer-rieng'); if(typeof s.timer==='number'){{tr.dataset.s=s.timer;tr.textContent='⏱ '+Math.round(s.timer/60)+'p';tr.style.display=''}} else tr.style.display='none';
  const dl_=document.getElementById('dh-lon'); if(dl_)dl_.className='';
  document.getElementById('btn-diem').style.display=CO90?'':'none';
  resizeCanvas();
  fitSlide();
  if(window.MathJax&&MathJax.typesetPromise) MathJax.typesetPromise([document.getElementById('s-noi')]).then(fitSlide).catch(()=>{{}});
}}
function goSlide(i){{cur=Math.max(0,Math.min(SLIDES.length-1,i));renderSlide()}}
function prevSlide(){{if(cur>0)goSlide(cur-1)}}
function nextSlide(){{if(cur<SLIDES.length-1)goSlide(cur+1)}}
document.addEventListener('keydown',e=>{{
  if(e.key==='ArrowRight')nextSlide();
  else if(e.key==='ArrowLeft')prevSlide();
  else if(e.key===' '||e.key==='Enter'){{
    e.preventDefault();
    const g=document.querySelector('#s-noi .giai-box');
    const conAn=[...document.querySelectorAll('#s-noi .dien,#s-noi .mt-o')].some(x=>!x.classList.contains('mo'));
    if(g&&!g.classList.contains('hien')) toggleGiai();
    else if(!g&&conAn) toggleGiai();
    else nextSlide();
  }}
  else if(e.key.toLowerCase()==='f')toggleFull();
  else if(e.key.toLowerCase()==='d')document.body.classList.toggle('dark');
  else if(e.key.toLowerCase()==='b')togglePen();
  else if(e.key.toLowerCase()==='g'&&CO90)moBangDiem();
}});
document.getElementById('s-sel').innerHTML=SLIDES.map((s,i)=>`<option value="${{i}}">Slide ${{i+1}}: ${{s.tieu}}</option>`).join('');
renderSlide();
</script>
</body>
</html>"""


# ------------------------------------------------------------------ XUẤT CHUNG 1 LẦN & CÂN 2 TRANG A4
def tao(cfg, dl, in_ra=print):
    """Tạo thư mục xuất CHUNG 1 lần cho bài học gồm PhieuHocBai.tex (2 trang A4), PhieuHocBai_LoiGiai.tex, Beamer_HocBai.tex và TrinhChieuWeb.html."""
    import don_rac_ai
    cfg = cfg or {}
    dl = don_rac_ai.don_sau(dict(dl or {}))          # bản đọc cũ còn rác trích dẫn của AI → gỡ luôn khi tạo
    if not (dl.get("kien_thuc") or "").strip() and not (dl.get("cac_dang") or []):
        # Tự động lấy bài mới từ kho nếu người dùng mới rút câu bài cũ mà chưa lấy bài mới
        bo_sung = lay_bai_moi_tu_kho(cfg)
        dl["kien_thuc"] = bo_sung.get("kien_thuc") or ""
        dl["cac_dang"] = bo_sung.get("cac_dang") or []
        in_ra("ℹ Tự động lấy Kiến thức trọng tâm & Các dạng toán bài mới từ ngân hàng kho.")
    if not (dl.get("kien_thuc") or "").strip() and not (dl.get("cac_dang") or []):
        raise ValueError("Chưa có phần Bài học mới (Kiến thức trọng tâm & Các dạng toán). Hãy nhờ AI soạn hoặc lấy từ kho.")

    ten_bai = (cfg.get("ten_bai") or dl.get("ten_bai") or "Phiếu học bài").strip()
    tt = {**cau_hinh().get("thong_tin_de", {}), **{k: v for k, v in cfg.items() if v not in (None, "")}}
    if cfg.get("phieu_thoat", True) and not dl.get("phieu_thoat") and cfg.get("bai_moi"):
        da_dung = [c.get("ma") for c in (dl.get("bai_cu") or []) if c.get("ma")]
        dl["phieu_thoat"] = lay_cau_bai_cu([{"bai": cfg["bai_moi"], "so": 3}], 3, da_dung)
        if dl["phieu_thoat"]:
            in_ra(f"ℹ Phiếu thoát: rút {len(dl['phieu_thoat'])} câu trắc nghiệm bài mới từ ngân hàng (chưa có phần AI soạn).")

    ten_thu_muc = _thu_gon_ten_tep(f"PhieuHocBai - {ten_bai} - {time.strftime('%d-%m-%Y')}", 88)
    dang_keys = [d["ma_dang"] for d in (dl.get("bai_cu") or []) if d.get("ma_dang")]
    for d in (dl.get("cac_dang") or []):
        for k in ("vi_du", "tuong_tu"):
            if d.get(k) and d[k].get("ma_dang"):
                dang_keys.append(d[k]["ma_dang"])
    out_goc = thu_muc_xuat(ten_thu_muc, dang_keys or None, "phieu")
    out = os.path.join(out_goc, "tex")
    os.makedirs(out_goc, exist_ok=True)
    src = os.path.join(GOC, "khung", "DeThiChinhThuc")
    shutil.copytree(src, out, ignore=shutil.ignore_patterns("mau_de.tex", "*.bat"))
    mau_goc = doc_tep(os.path.join(src, "mau_de.tex"))
    for a, v in {"<<SO_GD>>": tt.get("so_gd", ""), "<<TRUONG>>": tt.get("truong", ""),
                 "<<TEN_KY_THI>>": ten_bai, "<<NAM_HOC>>": tt.get("nam_hoc", ""),
                 "<<MON>>": f"TOÁN – Lớp {cfg.get('lop') or ''}", "<<THOI_GIAN>>": "",
                 "<<CHAN_TRANG>>": ten_bai}.items():
        mau_goc = mau_goc.replace(a, thoat_an_toan(v))

    tex_phieu = _dung_tex_phieu(mau_goc, tt, cfg, dl, MUC_MAT_DO[0], chen_ngat=False, them_dong=0, loi_giai=False)
    tex_lg = _dung_tex_phieu(mau_goc, tt, cfg, dl, MUC_MAT_DO[0], loi_giai=True)
    tex_bm = _dung_beamer(out, tt, cfg, dl)
    html_web = dung_trinh_chieu_web(cfg, dl, out)

    ghi(os.path.join(out, "PhieuHocBai.tex"), tex_phieu)
    ghi(os.path.join(out, "PhieuHocBai_LoiGiai.tex"), tex_lg)
    ghi(os.path.join(out, "Beamer_HocBai.tex"), tex_bm)
    ten_out = _thu_gon_ten_tep(ten_bai, 65) or "PhieuHocBai"
    ten_html = f"{ten_out} - Trinh chieu Web.html"
    ghi(os.path.join(out, "TrinhChieuWeb.html"), html_web)
    ghi(os.path.join(out_goc, ten_html), html_web)
    ghi(os.path.join(out, "_ten_phieu.txt"), ten_out)
    json.dump({"cfg": cfg, "dl": dl, "tt": tt, "ten_out": ten_out},
              open(os.path.join(out, "cau_hinh_phbl.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    in_ra(f"📗 Đã tạo bộ Phiếu học bài & Trình chiếu chung cho «{ten_bai}»:")
    import phieu_90_phut as P90
    in_ra(f"   • In 1 lần cho HS ({'4 trang A4 — 2 tờ in 2 mặt, 90 phút' if P90.la_90(cfg) else '2 trang A4'}): {ten_out} - Phieu hoc bai.pdf")
    in_ra(f"   • Trình chiếu trên Web (mở ngay): {ten_html}")
    in_ra(f"   • Trình chiếu Beamer (16:9): {ten_out} - Beamer trinh chieu.pdf")
    in_ra(f"   • Bài cũ: {len(dl.get('bai_cu') or [])} câu TN · Các dạng cơ bản: {len(dl.get('cac_dang') or [])} dạng"
          + (f" · 🚪 Phiếu thoát cuối phiếu: {len(dl['phieu_thoat'])} câu" if cfg.get("phieu_thoat", True) and dl.get("phieu_thoat") else ""))
    return out_goc, {
        "pdf_phieu": f"{ten_out} - Phieu hoc bai.pdf",
        "pdf_beamer": f"{ten_out} - Beamer trinh chieu.pdf",
        "pdf_loigiai": f"{ten_out} - Loi giai.pdf",
        "html_slide": ten_html,
    }


def thoat_an_toan(v):
    from phieu_nghien_cuu import thoat
    return thoat(v)


def _dem_trang_pdf(pdf_path, log_path):
    if os.path.exists(log_path):
        try:
            txt = open(log_path, encoding="utf-8", errors="ignore").read()
            m = re.search(r"Output written on [^(]+\((\d+)\s+page", txt)
            if m:
                return int(m.group(1))
        except OSError:
            pass
    try:
        import pypdfium2 as pdfium
        return len(pdfium.PdfDocument(pdf_path))
    except Exception:
        return None


def _chay_pdflatex(pdfl, ten_tex, tex_dir, so_lan=2):
    ok = False
    for _ in range(so_lan):
        p = subprocess.run([pdfl, "-interaction=nonstopmode", ten_tex], cwd=tex_dir,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        ok = p.returncode == 0
    pdf = os.path.join(tex_dir, ten_tex[:-4] + ".pdf")
    return ok and os.path.exists(pdf), pdf


def bien_dich(thu_muc_de, in_ra=print):
    """Biên dịch PhieuHocBai.tex (tự cân đúng 2 trang A4), PhieuHocBai_LoiGiai.tex và Beamer_HocBai.tex."""
    pdfl = tim_pdflatex()
    if not pdfl:
        in_ra("Không tìm thấy pdflatex — mở thư mục tex/ bằng TeXstudio để biên dịch.")
        return False
    tex_dir = os.path.join(thu_muc_de, "tex")
    meta_p = os.path.join(tex_dir, "cau_hinh_phbl.json")
    if not os.path.exists(meta_p):
        in_ra("Thiếu cau_hinh_phbl.json.")
        return False
    meta = json.load(open(meta_p, encoding="utf-8"))
    cfg, dl, tt, ten_out = meta["cfg"], meta["dl"], meta["tt"], meta["ten_out"]

    src = os.path.join(GOC, "khung", "DeThiChinhThuc")
    mau_goc = doc_tep(os.path.join(src, "mau_de.tex"))
    for a, v in {"<<SO_GD>>": tt.get("so_gd", ""), "<<TRUONG>>": tt.get("truong", ""),
                 "<<TEN_KY_THI>>": cfg.get("ten_bai") or "", "<<NAM_HOC>>": tt.get("nam_hoc", ""),
                 "<<MON>>": f"TOÁN – Lớp {cfg.get('lop') or ''}", "<<THOI_GIAN>>": "",
                 "<<CHAN_TRANG>>": cfg.get("ten_bai") or ""}.items():
        mau_goc = mau_goc.replace(a, thoat_an_toan(v))

    import phieu_90_phut as P90
    dich = 4 if P90.la_90(cfg) else 2              # phiếu 90 phút: đúng 4 trang (2 tờ in 2 mặt)
    in_ra(f"Biên dịch & cân chỉnh Phiếu học bài đúng {dich} trang A4 (in 1 lần cho học sinh)…")

    def thu(muc, chen, them, k=1.0):
        tex = _dung_tex_phieu(mau_goc, tt, cfg, dl, MUC_MAT_DO[muc], chen_ngat=chen, them_dong=them, loi_giai=False, ty_le=k)
        ghi(os.path.join(tex_dir, "PhieuHocBai.tex"), tex)
        ok, pdf = _chay_pdflatex(pdfl, "PhieuHocBai.tex", tex_dir, so_lan=2)
        return ok, pdf, _dem_trang_pdf(pdf, os.path.join(tex_dir, "PhieuHocBai.log"))

    muc_idx, chen_ngat, them_dong, ty_le = 0, False, 0, 1.0
    ok_phieu, pdf_p, so_trang = thu(muc_idx, chen_ngat, them_dong)
    for _ in range(14):                                   # 1) chỉnh mật độ / dòng kẻ / ngắt trang cho đúng 2 trang
        if so_trang == dich or so_trang is None:
            break
        if so_trang > dich:
            if chen_ngat:
                chen_ngat = False
            elif them_dong > 0:
                them_dong = max(0, them_dong - 2)
            elif muc_idx < len(MUC_MAT_DO) - 1:
                muc_idx += 1
            else:
                break
        else:
            if not chen_ngat:
                chen_ngat = True
            else:
                them_dong += 4
        ok_phieu, pdf_p, so_trang = thu(muc_idx, chen_ngat, them_dong)
    if so_trang and so_trang > dich:                      # 2) vẫn dài: thu nhỏ đều cả trang (trang ảo lớn hơn → thu về A4) tới khi vừa 2 trang
        chen_ngat, them_dong = False, 0
        for k in (1.05, 1.10, 1.16, 1.22, 1.29, 1.36, 1.44, 1.53, 1.63, 1.75, 1.9, 2.1):
            ty_le = k
            ok_phieu, pdf_p, so_trang = thu(muc_idx, False, 0, k)
            if so_trang is None or so_trang <= dich:
                break
        if so_trang and so_trang < dich:
            ok_phieu, pdf_p, so_trang = thu(muc_idx, True, 0, ty_le)
        if ty_le > 1.3:
            in_ra(f"  ⚠ Nội dung dài: đã thu nhỏ còn {100 / ty_le:.0f}% để vừa {dich} trang — nên bớt số câu bài cũ / số dạng nếu chữ quá nhỏ.")
    if so_trang and so_trang < dich:                      # 3) quá ngắn: ngắt trang + thêm dòng kẻ làm bài
        ok_phieu, pdf_p, so_trang = thu(muc_idx, True, max(them_dong, 4), ty_le)
    if ty_le > 1.0001 and os.path.exists(pdf_p):          # thu trang ảo về đúng khổ A4
        shutil.copyfile(pdf_p, os.path.join(tex_dir, "PhieuHocBai_trang_lon.pdf"))
        ghi(os.path.join(tex_dir, "PhieuHocBai_A4.tex"),
            "\\documentclass[a4paper]{article}\\usepackage{pdfpages}\\begin{document}"
            "\\includepdf[pages=-,width=\\paperwidth,height=\\paperheight,keepaspectratio]{PhieuHocBai_trang_lon.pdf}\\end{document}\n")
        ok_a4, pdf_a4 = _chay_pdflatex(pdfl, "PhieuHocBai_A4.tex", tex_dir, so_lan=1)
        if ok_a4:
            shutil.copyfile(pdf_a4, pdf_p)
            in_ra(f"  ↘ Thu nhỏ đều {100 / ty_le:.0f}% để đủ nội dung trong {dich} trang A4.")
    so_trang = _dem_trang_pdf(pdf_p, os.path.join(tex_dir, "PhieuHocBai.log")) if ty_le <= 1.0001 else so_trang
    ten_pdf_hs = f"{ten_out} - Phieu hoc bai.pdf"
    if os.path.exists(pdf_p):
        shutil.copyfile(pdf_p, os.path.join(thu_muc_de, ten_pdf_hs))
        in_ra(f"  ✓ {ten_pdf_hs} ({so_trang or '?'} trang A4)")
    else:
        in_ra("  ✗ Lỗi biên dịch PhieuHocBai.tex (xem tex/PhieuHocBai.log)")

    in_ra("Biên dịch Lời giải…")
    ok_lg, pdf_lg = _chay_pdflatex(pdfl, "PhieuHocBai_LoiGiai.tex", tex_dir, so_lan=2)
    ten_pdf_lg = f"{ten_out} - Loi giai.pdf"
    if os.path.exists(pdf_lg):
        shutil.copyfile(pdf_lg, os.path.join(thu_muc_de, ten_pdf_lg))
        in_ra(f"  ✓ {ten_pdf_lg}")
    else:
        in_ra("  ✗ Lỗi biên dịch PhieuHocBai_LoiGiai.tex")

    in_ra("Biên dịch Beamer trình chiếu chung…")
    ok_bm, pdf_bm = _chay_pdflatex(pdfl, "Beamer_HocBai.tex", tex_dir, so_lan=2)
    ten_pdf_bm = f"{ten_out} - Beamer trinh chieu.pdf"
    if os.path.exists(pdf_bm):
        shutil.copyfile(pdf_bm, os.path.join(thu_muc_de, ten_pdf_bm))
        in_ra(f"  ✓ {ten_pdf_bm}")
    else:
        in_ra("  ✗ Lỗi biên dịch Beamer_HocBai.tex")

    return ok_phieu and ok_lg and ok_bm


# ------------------------------------------------------------------ LƯU VÀO NGÂN HÀNG (TUỲ CHỌN)
def luu_vao_kho(bai_moi, dl, ghi_kt="neu_trong", in_ra=print):
    """Lưu các câu mới (từ AI, chưa có mã) vào ngân hàng + kiến thức bài mới vào kho kiến thức."""
    import nhap_cau, kho_kien_thuc
    khoi = []
    for c in (dl.get("bai_cu") or []):
        if not c.get("ma") and (c.get("tex") or "").strip():
            khoi.append(c["tex"].strip())
    for d in (dl.get("cac_dang") or []):
        for k in ("vi_du", "tuong_tu"):
            c = d.get(k)
            if c and not c.get("ma") and (c.get("tex") or "").strip():
                khoi.append(c["tex"].strip())
    so_nhap = 0
    if khoi:
        os.makedirs(os.path.join(GOC, "ai-nhap", "da-nhap"), exist_ok=True)
        ten = time.strftime("%Y-%m-%d_%H%M%S") + f"_phbl_{bai_moi.replace('?', '_')}.tex"
        tep = os.path.join(GOC, "ai-nhap", ten)
        open(tep, "w", encoding="utf-8").write(f"% Phiếu học bài trên lớp — {bai_moi}\n\n" + "\n\n".join(khoi) + "\n")
        so_nhap = nhap_cau.nhap([tep], thu=False, in_ra=in_ra)
        try:
            shutil.move(tep, os.path.join(GOC, "ai-nhap", "da-nhap", ten))
        except OSError:
            pass
    da_luu_kt = False
    kt = (dl.get("kien_thuc") or "").strip()
    if kt and bai_moi and ghi_kt != "khong":
        if ghi_kt == "ghi_de" or not kho_kien_thuc.doc(bai_moi).strip():
            kho_kien_thuc.luu(bai_moi, kt)
            da_luu_kt = True
    return {"so_nhap": so_nhap, "tong_cau": len(khoi), "da_luu_kt": da_luu_kt}
