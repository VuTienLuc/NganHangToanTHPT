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
     "parskip": "0.5pt", "stretch": "0.92", "dong": 1, "cot": 2, "dong_h": "5mm"},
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


# ------------------------------------------------------------------ PROMPT AI
def _kt_ngan(bai):
    import kho_kien_thuc
    g = kho_kien_thuc.doc(bai).strip()
    if not g:
        return ""
    g = re.split(r"^\s*%%\s*DANG\b", g, maxsplit=1, flags=re.M)[0]
    return re.sub(r"(?<!\\)%[^\n]*", "", g).strip()[:1400]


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

    if nguon_bc == "ai" and so_bc_tong > 0 and not bc_items:
        raise ValueError("Hãy chọn ít nhất 1 bài cũ cần ra câu trắc nghiệm (hoặc chỉnh số câu bài cũ = 0).")

    so_dang = max(1, min(4, int(cfg.get("so_dang") or min(3, max(1, len(inf["dang"]))))))
    dang_chon = [d for d in (cfg.get("dang_chon") or []) if d in inf["dang"]] or inf["dang"][:so_dang]
    dt_key = cfg.get("doi_tuong") or "tbk"
    dt_ten, dt_mo = DOI_TUONG.get(dt_key, DOI_TUONG["tbk"])
    co_anh = bool(cfg.get("co_anh_sgk", True))
    ghi_chu = (cfg.get("ghi_chu") or "").strip()

    dm_bai_moi = "\n".join(f"- `{d}`: {(id_map.get(d, {}).get('type_name') or d).strip()}" for d in inf["dang"])
    kt_bai_moi = _kt_ngan(bai_moi)

    if tong_bc > 0 and nguon_bc == "ai":
        dong_bc, kt_bc = [], []
        for it in bc_items:
            b = it["bai"]; v = cac[b]
            dms = ", ".join(f"`{d}` ({(id_map.get(d, {}).get('type_name') or d).strip()})" for d in v["dang"][:6])
            dong_bc.append(f"| Toán {v['lop']} — Bài {v['so_bai']}. {v['ten_bai']} (`{b}`) | **{it['so']} câu** | {dms} |")
            k_b = _kt_ngan(b)
            if k_b:
                kt_bc.append(f"#### `{b}` — Bài {v['so_bai']}. {v['ten_bai']}\n{k_b}")
        phan_bc = (
            f"### 1) `%%% BAI_CU` — ĐÚNG {tong_bc} câu Trắc nghiệm 4 phương án (CHỈ ra đúng các bài cũ dưới đây)\n"
            "| Bài cũ cần kiểm tra | Số câu | Mã dạng hợp lệ của bài cũ |\n"
            "|---|---|---|\n"
            + "\n".join(dong_bc) + "\n\n"
            "- Mức độ: **Nhận biết – Thông hiểu** (mức `N`/`H`), hỏi trực tiếp công thức, định nghĩa, tính chất hoặc tính 1–2 bước từ các bài cũ trên (KHÔNG lấy nội dung của bài mới).\n"
            "- Ghi chú rõ tên bài ở mỗi câu nếu cần; lời giải **1–2 dòng ngắn gọn**, nêu rõ đáp số.\n"
            "- Định dạng mỗi câu:\n"
            "  `\\begin{ex}%[ma_dang]`\n  <đề bài>\n  `\\choice{PA1}{PA2}{PA3}{PA4}` (đặt `\\True` trước đúng 1 phương án đúng; không ghi A./B./C./D.)\n"
            "  `\\loigiai{<1–2 dòng ngắn gọn, không viết 'Chọn A'>}`\n  `\\end{ex}`\n\n"
            + (("**Kiến thức các bài cũ (để ra câu bám sát):**\n" + "\n".join(kt_bc) + "\n\n") if kt_bc else "")
        )
    else:
        phan_bc = "### 1) Phần trắc nghiệm bài cũ: giáo viên đã chọn lấy sẵn từ ngân hàng → **KHÔNG cần viết mục `%%% BAI_CU`**.\n\n"

    dang_goi_y = "\n".join(
        f"  - Dạng {i}: mã `{d}` — {(id_map.get(d, {}).get('type_name') or d).strip()}"
        for i, d in enumerate(dang_chon, 1)
    )
    anh_txt = (
        "- **Nếu thầy có đính kèm ảnh SGK / tài liệu ở lượt chat này**: hãy ĐỌC KỸ ảnh SGK (hộp kiến thức, ví dụ mẫu, bài tập cơ bản) rồi biên soạn **các dạng toán cơ bản và ví dụ/bài tập TƯƠNG TỰ** (thay số liệu hoặc bối cảnh gần gũi, giữ nguyên cấu trúc và độ khó Trung bình – Khá).\n"
        if co_anh else ""
    )

    p = (
        f"# NHIỆM VỤ SOẠN BỘ NỘI DUNG DẠY HỌC TRÊN LỚP (SGK KẾT NỐI TRI THỨC)\n"
        f"Bạn là giáo viên Toán THPT (chương trình GDPT 2018, sách **Kết nối tri thức với cuộc sống**).\n"
        f"Hãy soạn **trọn bộ nội dung dùng chung 1 lần** cho tiết học (vừa in **1 phiếu chung đúng 2 trang A4** phát cho học sinh, vừa xuất **1 bộ slide Beamer** chiếu trên lớp) của bài:\n"
        f"- **Bài học mới:** Toán {inf['lop']} · {inf['ten_chuong']} · Bài {inf['so_bai']}. **{ten_bai}** (mã `{bai_moi}`)\n"
        f"- **Đối tượng học sinh:** **{dt_ten}** — {dt_mo}.\n\n"
        f"## Yêu cầu bắt buộc\n"
        f"{anh_txt}"
        f"- **Ngắn gọn – rõ ràng – súc tích**: để vừa **2 trang A4** cho học sinh thực hành và **mỗi nội dung gọn trọn 1 slide Beamer**. Lời giải **KHÔNG dài dòng** (chỉ 3–5 dòng trọng tâm), tính toán số đẹp.\n"
        f"- Công thức toán bọc trong `$...$`, số thập phân viết `15{{,}}25`, vectơ viết `\\overrightarrow{{AB}}` (không dùng `\\vec`), không dùng Markdown (`**`, `#`, bảng `|...|`) bên trong LaTeX.\n"
        f"- Tự giải kiểm chứng lại toàn bộ phép tính và đáp án trước khi xuất.\n"
        + (f"- **Yêu cầu thêm của giáo viên:** {ghi_chu}\n" if ghi_chu else "")
        + "\n## Cấu trúc 2 phần rõ ràng\n"
        + phan_bc
        + f"### 2) `%%% KIEN_THUC` — Kiến thức trọng tâm bài «{ten_bai}»\n"
        f"- Viết bằng `\\begin{{itemize}} ... \\end{{itemize}}`, từ **3 đến 5 gạch đầu dòng** cốt lõi nhất (định nghĩa, công thức, tính chất) sao cho học sinh trung bình – khá dễ nhớ và vừa gọn 1 slide.\n\n"
        f"### 3) Các dạng toán cơ bản của bài «{ten_bai}» ({len(dang_chon)} dạng)\n"
        f"Các dạng cơ bản cần có:\n{dang_goi_y}\n"
        f"Với **mỗi Dạng $k$** ($k = 1 \\dots {len(dang_chon)}$), dùng đúng các thẻ:\n"
        f"- `%%% DANG k: <Tên dạng ngắn gọn, rõ ràng>`\n"
        f"- `%%% PHUONG_PHAP`\n"
        f"  `\\begin{{enumerate}} \\item ... \\end{{enumerate}}` (chỉ 2–3 bước súc tích).\n"
        f"- `%%% VI_DU` (1 ví dụ mẫu cơ bản theo SGK / ảnh đính kèm, lời giải ngắn gọn 3–5 dòng):\n"
        f"  `\\begin{{bt}}%[ma_dang]`\n  <đề ví dụ>\n  `\\loigiai{{<lời giải ngắn gọn, rõ từng ý>}}`\n  `\\end{{bt}}`\n"
        f"- `%%% TUONG_TU` (1 bài tập tương tự cùng dạng & mức Trung bình – Khá cho học sinh thực hành theo, lời giải ngắn 3–5 dòng):\n"
        f"  `\\begin{{bt}}%[ma_dang]`\n  <đề bài tương tự>\n  `\\loigiai{{<lời giải ngắn gọn, nêu rõ đáp số>}}`\n  `\\end{{bt}}`\n\n"
        + (f"## Kiến thức bài «{ten_bai}» hiện có trong kho (tham khảo)\n```latex\n{kt_bai_moi}\n```\n\n" if kt_bai_moi else "")
        + f"## Mã dạng hợp lệ của bài «{ten_bai}»\n{dm_bai_moi}\n\n"
        + "# ĐỊNH DẠNG KẾT QUẢ TRẢ VỀ\n"
        "Trả về **DUY NHẤT MỘT khối mã** ```` ```latex ... ``` ```` theo đúng khung sau (không viết lời giải thích ngoài khối mã):\n"
        "```latex\n"
        + ("%%% BAI_CU\n\\begin{ex}%[...]\n...\n\\end{ex}\n\n" if (tong_bc > 0 and nguon_bc == "ai") else "")
        + "%%% KIEN_THUC\n"
        "\\begin{itemize}\n\\item ...\n\\end{itemize}\n\n"
        "%%% DANG 1: <Tên dạng 1>\n"
        "%%% PHUONG_PHAP\n"
        "\\begin{enumerate}\n\\item ...\n\\end{enumerate}\n"
        "%%% VI_DU\n"
        "\\begin{bt}%[...]\n...\n\\loigiai{...}\n\\end{bt}\n"
        "%%% TUONG_TU\n"
        "\\begin{bt}%[...]\n...\n\\loigiai{...}\n\\end{bt}\n"
        "```"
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
    t = (van_ban or "").strip()
    m = re.search(r"```(?:latex|tex)?\s*\n([\s\S]*?)```", t)
    if m:
        t = m.group(1).strip()
    t = re.sub(r"\r\n?", "\n", t)

    canh_bao = []
    pos_kt = re.search(r"(?m)^[ \t]*%%%\s*KIEN_THUC\b.*$", t)
    pos_bc = re.search(r"(?m)^[ \t]*%%%\s*BAI_CU\b.*$", t)
    dang_matches = list(re.finditer(r"(?m)^[ \t]*%%%\s*DANG\s+\d+\s*:?\s*(.*)$", t))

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
        m_pp = re.search(r"(?m)^[ \t]*%%%\s*PHUONG_PHAP\b.*$", than)
        m_vd = re.search(r"(?m)^[ \t]*%%%\s*VI_DU\b.*$", than)
        m_tt = re.search(r"(?m)^[ \t]*%%%\s*TUONG_TU\b.*$", than)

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
    return {"bai_cu": bai_cu, "kien_thuc": kien_thuc, "cac_dang": cac_dang, "canh_bao": canh_bao}


# ------------------------------------------------------------------ DỰNG LATEX PHIẾU 2 TRANG A4 & LỜI GIẢI
def _pa_tn_hep(pa, mau, dap=None):
    from phieu_nghien_cuu import _pa_tn
    return _pa_tn(pa, mau, dap, hep=True)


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


def _dung_tex_phieu(mau_goc, tt, cfg, dl, mat_do, chen_ngat=False, them_dong=0, loi_giai=False):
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
    mau = re.sub(r"\\usepackage\[a4paper,[^\]]*\]\{geometry\}", lambda m: f"\\usepackage[a4paper,{le}]{{geometry}}", mau, count=1)
    mau = mau.replace("\\setlength{\\parskip}{6pt}", "\\setlength{\\parskip}{" + ("3pt" if loi_giai else mat_do["parskip"]) + "}")
    mau = mau.replace("\\setstretch{1.1}", "\\setstretch{" + ("1.1" if loi_giai else mat_do["stretch"]) + "}")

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
    ]
    mau = mau.replace("\\begin{document}", "\n".join(x for x in them if x) + "\n\\begin{document}", 1)

    dau = (r"\dauPhieuKhung{" + thoat(tt.get("truong") or "") + "}{" + thoat(tt.get("nam_hoc") or "") + "}{"
           + (r"ĐÁP ÁN \& LỜI GIẢI – PHIẾU HỌC BÀI" if loi_giai else "PHIẾU HỌC BÀI TRÊN LỚP") + "}{"
           + tieu_de_ten(ten_bai, thoat) + "}{" + phu + "}{" + ("0" if loi_giai else "1") + "}")

    phan_list = [dau]
    bc = dl.get("bai_cu") or []
    if bc:
        phan_list.append(r"\phanPhieu{I. KHỞI ĐỘNG — TRẮC NGHIỆM BÀI CŨ}")
        phan_list.append(_cau_bai_cu_tex(bc, "mauBC", giai=loi_giai))

    kt_raw = (dl.get("kien_thuc") or "").strip()
    if kt_raw and not loi_giai:
        kt_tex = chuan_kien_thuc(kt_raw)
        phan_list.append(r"\phanPhieu{II. KIẾN THỨC TRỌNG TÂM}")
        phan_list.append(r"\begin{khungKT}{\setlength{\parindent}{0pt}" + kt_tex + r"\par}\end{khungKT}")

    cac_dang = dl.get("cac_dang") or []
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

    if not loi_giai and them_dong > 0 and not cac_dang:
        phan_list.append(r"\dongKe{" + str(them_dong) + "}")

    ky = (r"\par\smallskip\noindent\hfill{\small\itshape GV: " + thoat(gv) + r"}\par" if gv else "")
    phan_list.append(r"\par\vfill\begin{center}{\small\itshape --- Hết ---}\end{center}" + ky + r"\label{trangCuoiPhieu}")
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
    dau = dau.replace(r"\begin{document}", GIAO_DIEN + r"\begin{document}", 1)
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
    f.append(r"\begin{frame}[t]{Nội dung bài học}{" + tho(ten_bai) + r"}\hieuung\nenTrangTri" "\n"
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


# ------------------------------------------------------------------ XUẤT CHUNG 1 LẦN & CÂN 2 TRANG A4
def tao(cfg, dl, in_ra=print):
    """Tạo thư mục xuất CHUNG 1 lần cho bài học gồm PhieuHocBai.tex (2 trang A4), PhieuHocBai_LoiGiai.tex, Beamer_HocBai.tex."""
    cfg = cfg or {}
    dl = dl or {}
    ten_bai = (cfg.get("ten_bai") or dl.get("ten_bai") or "Phiếu học bài").strip()
    tt = {**cau_hinh().get("thong_tin_de", {}), **{k: v for k, v in cfg.items() if v not in (None, "")}}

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

    ghi(os.path.join(out, "PhieuHocBai.tex"), tex_phieu)
    ghi(os.path.join(out, "PhieuHocBai_LoiGiai.tex"), tex_lg)
    ghi(os.path.join(out, "Beamer_HocBai.tex"), tex_bm)
    ten_out = _thu_gon_ten_tep(ten_bai, 65) or "PhieuHocBai"
    ghi(os.path.join(out, "_ten_phieu.txt"), ten_out)
    json.dump({"cfg": cfg, "dl": dl, "tt": tt, "ten_out": ten_out},
              open(os.path.join(out, "cau_hinh_phbl.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    in_ra(f"📗 Đã tạo bộ Phiếu học bài & Trình chiếu chung cho «{ten_bai}»:")
    in_ra(f"   • In 1 lần cho HS (2 trang A4): {ten_out} - Phieu hoc bai.pdf")
    in_ra(f"   • Trình chiếu chung (16:9): {ten_out} - Beamer trinh chieu.pdf")
    in_ra(f"   • Bài cũ: {len(dl.get('bai_cu') or [])} câu TN · Các dạng cơ bản: {len(dl.get('cac_dang') or [])} dạng")
    return out_goc, {
        "pdf_phieu": f"{ten_out} - Phieu hoc bai.pdf",
        "pdf_beamer": f"{ten_out} - Beamer trinh chieu.pdf",
        "pdf_loigiai": f"{ten_out} - Loi giai.pdf",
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

    in_ra("Biên dịch & cân chỉnh Phiếu học bài đúng 2 trang A4 (in 1 lần cho học sinh)…")
    muc_idx, chen_ngat, them_dong, so_trang = 0, False, 0, None
    ok_phieu = False
    for _ in range(10):
        tex = _dung_tex_phieu(mau_goc, tt, cfg, dl, MUC_MAT_DO[muc_idx],
                              chen_ngat=chen_ngat, them_dong=them_dong, loi_giai=False)
        ghi(os.path.join(tex_dir, "PhieuHocBai.tex"), tex)
        ok_p, pdf_p = _chay_pdflatex(pdfl, "PhieuHocBai.tex", tex_dir, so_lan=2)
        so_trang = _dem_trang_pdf(pdf_p, os.path.join(tex_dir, "PhieuHocBai.log"))
        if so_trang == 2 or so_trang is None:
            ok_phieu = ok_p
            break
        if so_trang > 2:
            if chen_ngat:
                chen_ngat = False
            elif them_dong > 0:
                them_dong = max(0, them_dong - 2)
            elif muc_idx < len(MUC_MAT_DO) - 1:
                muc_idx += 1
            else:
                break
        elif so_trang < 2:
            if not chen_ngat and dl.get("cac_dang"):
                chen_ngat = True
            else:
                them_dong += 4

    ok_p, pdf_p = _chay_pdflatex(pdfl, "PhieuHocBai.tex", tex_dir, so_lan=1)
    so_trang = _dem_trang_pdf(pdf_p, os.path.join(tex_dir, "PhieuHocBai.log"))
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
