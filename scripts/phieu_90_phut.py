r"""📗 Phiếu học bài 90 phút (2 tiết liền) — đúng 4 trang A4, "hành trình 6 chặng".

Dùng chung luồng với phieu_hoc_bai_lop.py (cfg["thoi_luong"] == 90):
  1. Khởi động (10')        bài cũ TN + câu hỏi chuyển giao
  2. Khám phá (15')         HĐ học sinh TỰ RÚT RA kiến thức (chỗ trống \dien{...}) + khung kiến thức điền khuyết
  3. Chinh phục dạng toán (30')  phương pháp · ví dụ mẫu · Em làm · cặp đôi kiểm tra chéo
  4. Thám tử bắt lỗi (5')    lời giải "của bạn An" có 1 lỗi sai hay gặp
  5. Đường đua 3 chặng (20') Đồng → Bạc → Vàng (trả lời ngắn) + 🔐 mật thư (tuỳ chọn)
  6. Vận dụng & tổng kết (10')  giải trọn câu hỏi chuyển giao · sơ đồ ghi nhớ · về nhà + QR · phiếu thoát
"""
import random
import re
import unicodedata
import zlib

CHANG = [
    (1, "KHỞI ĐỘNG", 10, "Khởi động"),
    (2, "KHÁM PHÁ — EM TỰ RÚT RA KIẾN THỨC", 15, "Khám phá"),
    (3, "CHINH PHỤC DẠNG TOÁN", 30, "Dạng toán"),
    (4, "THÁM TỬ BẮT LỖI", 5, "Bắt lỗi"),
    (5, "ĐƯỜNG ĐUA 3 CHẶNG", 20, "Đường đua"),
    (6, "VẬN DỤNG \\& TỔNG KẾT", 10, "Vận dụng"),
]

# Kịch bản tổ chức cho giáo viên (in trong bản Lời giải, đầu mỗi chặng)
KICH_BAN = {
    1: "Chiếu từng câu bài cũ, học sinh giơ thẻ A/B/C/D sau 20 giây; mời 1–2 em giải thích câu nhiều bạn sai. "
       "Nêu câu hỏi chuyển giao, học sinh ghi dự đoán 1 phút; nghe 2–3 dự đoán, chưa chốt — để dành cho Chặng 6.",
    2: "Cặp đôi làm hoạt động khám phá (7–8 phút), thầy đi vòng gợi ý nhóm bí. Mời 1 cặp trình bày, cả lớp bổ sung. "
       "Học sinh tự điền khung kiến thức rồi đối chiếu: trên slide Web bấm vào từng chỗ trống để lật đáp án.",
    3: "Mỗi dạng khoảng 7 phút: chốt phương pháp (2'), phân tích ví dụ mẫu (2'), học sinh tự làm bài «Em làm» (3'). "
       "Cặp đôi đổi phiếu kiểm tra chéo, bạn kí xác nhận; chữa nhanh trên slide, hỏi «ai sai ở bước nào?».",
    4: "Học sinh đọc lời giải của bạn An, tự tìm lỗi 2 phút rồi thống nhất với bạn bên cạnh. "
       "Mời học sinh chỉ ra bước sai và sửa; nhấn mạnh đây là lỗi hay gặp trong bài kiểm tra.",
    5: "Chia nhóm (bảng điểm trên slide Web). Nhóm làm lần lượt Đồng → Bạc → Vàng; báo đáp số đúng mới được sang chặng sau. "
       "Gợi ý chấm: Đồng 1 điểm/câu, Bạc 2, Vàng 3; nhóm giải được mật thư đầu tiên +3 điểm. Hết giờ chữa câu Vàng.",
    6: "Quay lại câu hỏi chuyển giao: học sinh giải trọn bằng kiến thức mới (4'). Cả lớp điền sơ đồ ghi nhớ (2'). "
       "Phiếu thoát 3 phút, thu lại và dò nhanh bằng dải TRẢ LỜI; giao bài về nhà, học sinh quét QR xem lại bài.",
}

TU_DU_PHONG = {4: "GIOI", 5: "TUYET", 6: "HOCTOT", 7: "XUATSAC", 8: "TUYETVOI", 9: "THANHCONG"}

THE_90 = r"KHAM_PHA|KHÁM PHÁ|BAT_LOI|BẮT LỖI|DUONG_DUA|ĐƯỜNG ĐUA|MAT_THU|MẬT THƯ|VAN_DUNG|VẬN DỤNG|TONG_KET|TỔNG KẾT|VE_NHA|VỀ NHÀ"
THE_DUNG = (r"(?:BAI_CU|BÀI CŨ|CHUYEN_GIAO|CHUYỂN GIAO|KIEN_THUC|KIẾN THỨC|DANG|DẠNG|PHIEU_THOAT|PHIẾU THOÁT|"
            + THE_90 + r")\b")


def la_90(cfg):
    return str((cfg or {}).get("thoi_luong") or "").strip() == "90"


# ------------------------------------------------------------------ PROMPT
def prompt_90(ten_bai, co_mat_thu=True, co_cg=True):
    """Các mục bổ sung cho prompt 90 phút → (yeu_cau, khung_ket_qua_sau_bai_cu, khung_ket_qua_cuoi)."""
    yc_kp = (
        f"### 2a) `%%% KHAM_PHA` — Chặng 2: Khám phá, học sinh **TỰ RÚT RA** kiến thức bài «{ten_bai}» (15 phút, làm theo cặp)\n"
        "- **1–2 hoạt động (HĐ)** bám theo hoạt động khám phá trong SGK của bài; mỗi HĐ gồm **3–5 bước nhỏ** có số liệu cụ thể "
        "(tính, quan sát, so sánh) dẫn học sinh tới chỗ **tự phát biểu** định nghĩa / công thức / tính chất.\n"
        "- Chỗ học sinh phải tự viết ghi bằng `\\dien{<đáp án>}` — đáp án **ngắn**: 1 số, 1 công thức hoặc tối đa 6 chữ. Mỗi HĐ 2–4 chỗ `\\dien`.\n"
        "- Bước cuối mỗi HĐ: «Em rút ra: … `\\dien{...}` …».\n"
        "- `\\loigiai{...}` dành cho giáo viên, 1–2 dòng: điều cần chốt + gợi ý khi học sinh bí.\n"
        "- Định dạng mỗi HĐ: `\\begin{bt}` <nội dung HĐ có \\dien> `\\loigiai{...}` `\\end{bt}`. Các bước nhỏ viết bằng `\\begin{enumerate} \\item ... \\end{enumerate}`.\n\n"
    )
    yc_kt = (
        f"### 2b) `%%% KIEN_THUC` — Khung kiến thức trọng tâm **điền khuyết** (học sinh điền sau khi khám phá)\n"
        "- `\\begin{itemize} ... \\end{itemize}`, **3–5 gạch đầu dòng** cốt lõi; mỗi dòng có **1–2 chỗ** `\\dien{...}` cho từ khoá / công thức then chốt, phần còn lại viết đầy đủ.\n"
        "- Nội dung các chỗ `\\dien` phải khớp với điều học sinh vừa rút ra ở `KHAM_PHA`.\n\n"
    )
    yc_sau = (
        f"### 4) `%%% BAT_LOI` — Chặng 4: Thám tử bắt lỗi (5 phút)\n"
        "- **1 bài** thuộc dạng chính của bài, kèm `\\baigiaisai{...}`: lời giải «của bạn An» **3–5 bước** (viết bằng `\\begin{enumerate}`), "
        "trông hợp lí nhưng có **ĐÚNG 1 lỗi sai hay gặp** (sai dấu, nhầm công thức, quên điều kiện, kết luận vội…).\n"
        "- `\\loigiai{Lỗi ở bước k: <vì sao sai>. Sửa: <bước đúng>. Đáp số đúng: <...>}`.\n"
        "- Định dạng: `\\begin{bt}` <đề> `\\baigiaisai{...}` `\\loigiai{...}` `\\end{bt}`\n\n"
        "### 5) `%%% DUONG_DUA` — Chặng 5: Đường đua 3 chặng (20 phút, thi đua nhóm), **đúng 6 câu Trả lời ngắn**\n"
        "- `%%% DONG`: 2 câu Nhận biết – Thông hiểu · `%%% BAC`: 2 câu Thông hiểu – Vận dụng · `%%% VANG`: 2 câu Vận dụng (thực tế hoặc nâng cao vừa sức).\n"
        "- Mỗi câu `\\begin{bt}` <đề ≤ 3 dòng> `\\shortans{<đáp số>}` `\\loigiai{<1–2 dòng>}` `\\end{bt}`; "
        "**đáp số là số, tối đa 4 kí tự** (vd `-2`, `0,5`, `12`), **6 đáp số khác nhau**.\n"
        + ("- Sau đó dòng `%%% MAT_THU: <TỪ KHOÁ>` — mật thư: **đúng 6 chữ cái in hoa không dấu** liên quan bài học hoặc lời động viên "
           "(vd `VECTOR`, `TAPHOP`, `HOCTOT`). Chữ thứ k ứng với đáp số câu k.\n" if co_mat_thu else "")
        + "\n"
        f"### 6) `%%% VAN_DUNG` — Chặng 6: Vận dụng (giải trọn vấn đề đầu giờ)\n"
        + ("- **1 bài**: dùng kiến thức bài mới **giải trọn câu hỏi chuyển giao** đã nêu ở Khởi động (cùng bối cảnh, số liệu), chia 2–3 ý nhỏ a), b).\n"
           if co_cg else "- **1 bài toán thực tế** gần gũi dùng kiến thức bài mới, chia 2–3 ý nhỏ a), b).\n")
        + "- Lời giải 3–5 dòng. Định dạng `\\begin{bt}` … `\\loigiai{...}` `\\end{bt}`.\n\n"
        "### 7) `%%% TONG_KET` — Sơ đồ ghi nhớ\n"
        "- `\\begin{itemize}` **4–6 nhánh**, mỗi nhánh 1 dòng ngắn (định nghĩa, công thức, các bước của từng dạng, lỗi cần tránh), mỗi nhánh **1 chỗ** `\\dien{...}`.\n\n"
        "### 8) `%%% VE_NHA` — Bài tập về nhà\n"
        "- **2–3 bài ngắn** từ dễ đến khó (`\\begin{bt}` … `\\loigiai{<đáp số + 1 dòng>}` `\\end{bt}`), có thể ghi «(SGK tr. …)» nếu lấy từ SGK.\n\n"
    )
    khung_kp = "%%% KHAM_PHA\n\\begin{bt}\n... \\dien{...} ...\n\\loigiai{...}\n\\end{bt}\n\n"
    khung_cuoi = (
        "%%% BAT_LOI\n\\begin{bt}\n...\n\\baigiaisai{\\begin{enumerate}\\item ...\\end{enumerate}}\n\\loigiai{...}\n\\end{bt}\n\n"
        "%%% DUONG_DUA\n%%% DONG\n\\begin{bt}\n...\n\\shortans{...}\n\\loigiai{...}\n\\end{bt}\n\\begin{bt}...\\end{bt}\n"
        "%%% BAC\n\\begin{bt}...\\end{bt}\n\\begin{bt}...\\end{bt}\n%%% VANG\n\\begin{bt}...\\end{bt}\n\\begin{bt}...\\end{bt}\n"
        + ("%%% MAT_THU: XXXXXX\n" if co_mat_thu else "") + "\n"
        "%%% VAN_DUNG\n\\begin{bt}\n...\n\\loigiai{...}\n\\end{bt}\n\n"
        "%%% TONG_KET\n\\begin{itemize}\n\\item ... \\dien{...}\n\\end{itemize}\n\n"
        "%%% VE_NHA\n\\begin{bt}\n...\n\\loigiai{...}\n\\end{bt}\n\n"
    )
    return yc_kp + yc_kt, yc_sau, khung_kp, khung_cuoi


# ------------------------------------------------------------------ ĐỌC KẾT QUẢ AI
def _ngoac(s, i):
    """s[i] == '{' → (nội dung, vị trí sau '}')."""
    sau, j = 0, i
    while j < len(s):
        ch = s[j]
        if ch == "\\":
            j += 2; continue
        if ch == "{":
            sau += 1
        elif ch == "}":
            sau -= 1
            if sau == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def tach_lenh(s, ten):
    """Bỏ \\ten{...} khỏi s → (s_con_lai, nội dung)."""
    m = re.search(r"\\" + ten + r"\s*\{", s)
    if not m:
        return s, ""
    nd, het = _ngoac(s, m.end() - 1)
    return s[:m.start()] + s[het:], nd.strip()


def _khoi(s):
    return [m.group(0) for m in re.finditer(r"\\begin\{(ex|bt)\}[\s\S]*?\\end\{\1\}", s)]


def _cau(khoi, loai="TL"):
    from phieu_hoc_bai_lop import _tach_mot_cau
    c = _tach_mot_cau(khoi, loai)
    return {"de": c.get("de") or "", "lg": c.get("lg") or "", "dap_an": (c.get("dap_an") or "").replace("{,}", ","),
            "loai": c.get("loai"), "ma_dang": c.get("ma_dang") or ""}


def tach_90(t):
    """Tách các mục riêng của phiếu 90 phút ra khỏi văn bản AI → (văn bản còn lại, dict)."""
    from phieu_hoc_bai_lop import _chuan_math
    kq = {}
    pat = re.compile(r"(?mi)^[ \t]*%{2,3}\s*(" + THE_90 + r")\b[ \t:]*(.*)$")
    while True:
        m = pat.search(t)
        if not m:
            break
        the = unicodedata.normalize("NFC", m.group(1)).upper()
        sau = t[m.end():]
        m_ke = re.search(r"(?mi)^[ \t]*%{2,3}\s*" + THE_DUNG, sau)
        khoi = sau[:m_ke.start()] if m_ke else sau
        t = t[:m.start()] + (sau[m_ke.start():] if m_ke else "")
        if the in ("KHAM_PHA", "KHÁM PHÁ"):
            kq["kham_pha"] = [_cau(k) for k in _khoi(khoi)][:2]
        elif the in ("BAT_LOI", "BẮT LỖI"):
            ks = _khoi(khoi)
            if ks:
                k2, sai = tach_lenh(ks[0], "baigiaisai")
                c = _cau(k2)
                c["sai"] = _chuan_math(sai)
                kq["bat_loi"] = c
        elif the in ("DUONG_DUA", "ĐƯỜNG ĐUA"):
            dd = {"dong": [], "bac": [], "vang": []}
            phan = list(re.finditer(r"(?mi)^[ \t]*%{2,3}\s*(DONG|ĐỒNG|BAC|BẠC|VANG|VÀNG)\b.*$", khoi))
            if phan:
                for i, p in enumerate(phan):
                    k = unicodedata.normalize("NFD", p.group(1)).encode("ascii", "ignore").decode().lower().replace("d", "d")
                    k = {"dong": "dong", "bac": "bac", "vang": "vang"}.get(k, k)
                    het = phan[i + 1].start() if i + 1 < len(phan) else len(khoi)
                    dd[k] = [_cau(x, "TLN") for x in _khoi(khoi[p.end():het])]
            else:
                ds = [_cau(x, "TLN") for x in _khoi(khoi)]
                dd = {"dong": ds[0:2], "bac": ds[2:4], "vang": ds[4:6]}
            kq["duong_dua"] = dd
        elif the in ("MAT_THU", "MẬT THƯ"):
            tu = m.group(2) or khoi
            tu = unicodedata.normalize("NFD", tu).encode("ascii", "ignore").decode()
            tu = re.sub(r"[^A-Za-z]", "", tu.split("\n")[0] if m.group(2) else tu).upper()
            kq["mat_thu"] = tu
        elif the in ("VAN_DUNG", "VẬN DỤNG"):
            ks = _khoi(khoi)
            if ks:
                kq["van_dung"] = _cau(ks[0])
        elif the in ("TONG_KET", "TỔNG KẾT"):
            kq["tong_ket"] = _chuan_math(khoi.strip())
        elif the in ("VE_NHA", "VỀ NHÀ"):
            kq["ve_nha"] = [_cau(k) for k in _khoi(khoi)][:3]
    return t, kq


def canh_bao_90(dl, cfg):
    cb = []
    if not dl.get("kham_pha"):
        cb.append("Phiếu 90 phút: chưa thấy %%% KHAM_PHA (hoạt động học sinh tự rút ra kiến thức).")
    if "\\dien" not in (dl.get("kien_thuc") or ""):
        cb.append("Phiếu 90 phút: khung %%% KIEN_THUC chưa có chỗ trống \\dien{...} để học sinh điền.")
    if not dl.get("bat_loi") or not (dl["bat_loi"].get("sai") or "").strip():
        cb.append("Phiếu 90 phút: chưa thấy %%% BAT_LOI kèm \\baigiaisai{...}.")
    dd = dl.get("duong_dua") or {}
    n = sum(len(dd.get(k) or []) for k in ("dong", "bac", "vang"))
    if n < 3:
        cb.append("Phiếu 90 phút: %%% DUONG_DUA cần 6 câu trả lời ngắn (DONG / BAC / VANG).")
    if (cfg or {}).get("mat_thu", True) and n:
        _, loi = bang_mat_thu(dl, (cfg or {}).get("ten_bai") or "")
        cb += loi
    for k, ten in (("van_dung", "VAN_DUNG"), ("tong_ket", "TONG_KET"), ("ve_nha", "VE_NHA")):
        if not dl.get(k):
            cb.append(f"Phiếu 90 phút: chưa thấy %%% {ten}.")
    return cb


# ------------------------------------------------------------------ 🔐 MẬT THƯ
def _so(s):
    try:
        return float(str(s).replace(",", ".").replace("−", "-").strip())
    except ValueError:
        return None


def _vn(x):
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def cau_duong_dua(dl):
    dd = dl.get("duong_dua") or {}
    return [("dong", c) for c in dd.get("dong") or []] + [("bac", c) for c in dd.get("bac") or []] + [("vang", c) for c in dd.get("vang") or []]


def bang_mat_thu(dl, ten_bai=""):
    """→ (mt, cảnh_báo). mt = {"tu": từ khoá, "o": [(stt, đáp số, chữ)], "bang": [(đáp số, chữ)] gồm đáp số thật + nhiễu}."""
    cau = [c for _, c in cau_duong_dua(dl)]
    n = len(cau)
    if not n:
        return None, []
    da = [re.sub(r"[\s$]", "", (c.get("dap_an") or "")).replace("{,}", ",").replace(".", ",") for c in cau]
    if any(not d for d in da):
        return None, ["Mật thư: có câu Đường đua chưa có đáp số \\shortans{...} — tạm bỏ mật thư."]
    cb = []
    tu = re.sub(r"[^A-Z]", "", (dl.get("mat_thu") or "").upper())
    if len(tu) != n:
        if tu:
            cb.append(f"Mật thư: từ khoá «{tu}» có {len(tu)} chữ, cần đúng {n} chữ — dùng từ dự phòng.")
        tu = TU_DU_PHONG.get(n) or ("HOCTOTQUAVUI" * 2)[:n]
    gan = {}
    for d, ch in zip(da, tu):
        if d in gan and gan[d] != ch:
            return None, cb + [f"Mật thư: hai câu cùng đáp số {d} nhưng khác chữ — tạm bỏ mật thư (sửa đáp số cho khác nhau)."]
        gan[d] = ch
    rng = random.Random(zlib.crc32((ten_bai + tu).encode("utf-8")))
    nhieu = {}
    chu_cai = "ABCDEGHIKLMNOPQRSTUVXY"
    for d in list(gan):
        x = _so(d)
        ung = []
        if x is not None:
            ung = [x + 1, x - 1, -x, x * 2, x + 2, x / 2 if x else 3]
            ung = [_vn(v) for v in ung]
        ung += [d + "1", "1" + d] if x is None else []
        rng.shuffle(ung)
        for v in ung:
            if v not in gan and v not in nhieu and len(v.replace("-", "").replace(",", "")) <= 4 and len(v) <= 5:
                nhieu[v] = rng.choice([c for c in chu_cai if c != gan[d]])
                break
    bang = list(gan.items()) + list(nhieu.items())
    bang.sort(key=lambda kv: (_so(kv[0]) is None, _so(kv[0]) if _so(kv[0]) is not None else 0, kv[0]))
    return {"tu": tu, "o": [(i + 1, d, ch) for i, (d, ch) in enumerate(zip(da, tu))], "bang": bang}, cb


# ------------------------------------------------------------------ PDF (HỌC SINH / LỜI GIẢI)
def macro_tex(giai):
    an = r"{\color{red!70!black}\underline{#1}}" if giai else r"\underline{\phantom{#1}\hspace{1.8em}}"
    return (r"\providecommand{\dien}[1]{}\renewcommand{\dien}[1]{" + an + "}"
            r"\usepackage{pifont}\IfFileExists{qrcode.sty}{\usepackage{qrcode}}{}"
            r"\definecolor{mauDong}{HTML}{B45309}\definecolor{mauBac}{HTML}{64748B}\definecolor{mauVang}{HTML}{CA8A04}"
            r"\definecolor{mauBL}{HTML}{DC2626}\definecolor{mauKP}{HTML}{059669}")


def _tieu_chang(k, giai):
    so, ten, phut, _ = CHANG[k - 1]
    o = r"\needspace{9\baselineskip}\phanPhieu{CHẶNG " + str(so) + " · " + ten + r"\ {\normalfont\normalsize(" + str(phut) + " phút)}}"
    if giai:
        o += (r"\par\noindent{\small\color{black!70}\textbf{Tổ chức:} " + KICH_BAN[so] + r"}\par\smallskip")
    return o


def _ban_do(cfg):
    o = [r"{\color{mauBC}\ding{73}}\,\textbf{" + str(s) + r".}\," + ngan + r"\,{\scriptsize(" + str(p) + "')}"
         for s, _, p, ngan in CHANG]
    return (r"\par\smallskip\begin{tcolorbox}[colback=mauBC!4,colframe=mauBC!45,boxrule=0.5pt,arc=1.5mm,left=1.5mm,right=1.5mm,top=0.6mm,bottom=0.6mm]"
            r"{\small\textbf{Hành trình của em} \textit{(xong chặng nào, tô sao chặng đó)}:}\par{\small " + r"\hfill ".join(o)
            + r"}\par{\small Nhóm: \makebox[1.6cm]{\dotfill}\quad Điểm nhóm: \makebox[1.4cm]{\dotfill}\quad Thầy cô xác nhận: \makebox[2.4cm]{\dotfill}}\end{tcolorbox}")


def _hop(mau, tieu, noi, tach=True):
    return (r"\par\smallskip\begin{tcolorbox}[enhanced,breakable,colback=" + mau + r"!4,colframe=" + mau + r"!70,boxrule=0.6pt,arc=1.5mm,"
            r"left=2mm,right=2mm,top=1mm,bottom=1mm,title={\small\bfseries " + tieu + r"},fonttitle=\small,coltitle=white,colbacktitle="
            + mau + r"!85,toptitle=0.3mm,bottomtitle=0.3mm]{\setlength{\parindent}{0pt}" + noi + r"\par}\end{tcolorbox}")


def _url_online(cfg):
    try:
        import thi_truc_tuyen as T
        if (cfg.get("dang_web") or "") != "hs":      # chỉ in QR khi học sinh khối đó mở được bằng tài khoản HS
            return ""
        lop = int(re.sub(r"\D", "", str(cfg.get("lop") or "")) or 10)
        return f"{T.goc_url()}/bai-giang/bai-hoc-{lop}-{T.lam_slug((cfg.get('ten_bai') or 'Bài học').strip())}/"
    except Exception:
        return ""


def than_tex(cfg, dl, mat_do, giai, chen_ngat, them_dong):
    """Toàn bộ thân phiếu 90 phút (sau phần đầu, trước 'Hết' + phiếu thoát)."""
    from phieu_hoc_bai_lop import _cau_bai_cu_tex, _chuyen_giao_tex, _chuan_math, _o_tln_tex
    from phieu_bai_hoc import chuan_kien_thuc
    from phieu_nghien_cuu import thoat
    cm = _chuan_math
    L = []
    dong = max(2, mat_do["dong"])
    if not giai:
        L.append(_ban_do(cfg))
    ngat = (r"\par\vspace*{0pt}\leaders\vbox to " + mat_do["dong_h"] + r"{\vss\hbox to\linewidth{\color{black!22}\dotfill}}\vfill\newpage") if (chen_ngat and not giai) else ""

    # CHẶNG 1 — Khởi động
    bc = dl.get("bai_cu") or []
    cg = dl.get("chuyen_giao") if cfg.get("chuyen_giao", True) else None
    L.append(_tieu_chang(1, giai))
    if bc:
        L.append(_cau_bai_cu_tex(bc, "mauBC", giai=giai))
    if cg:
        L.append(_chuyen_giao_tex(cg, giai=giai))

    # CHẶNG 2 — Khám phá + khung kiến thức điền khuyết
    L.append(_tieu_chang(2, giai))
    for i, h in enumerate(dl.get("kham_pha") or [], 1):
        noi = cm(h.get("de") or "")
        if giai and (h.get("lg") or "").strip():
            noi += r"\par\smallskip{\small\color{mauKP}\bfseries Chốt / gợi ý.}\ {\small " + cm(h["lg"]) + "}"
        L.append(_hop("mauKP", f"Hoạt động {i} — làm theo cặp", noi))
    kt = (dl.get("kien_thuc") or "").strip()
    if kt:
        L.append(r"\par\smallskip\noindent{\bfseries\color{mauPhieu} Kiến thức trọng tâm"
                 + (r" — em tự điền vào chỗ trống" if not giai else "") + r"}\par\nopagebreak")
        L.append(r"\begin{khungKT}{\setlength{\parindent}{0pt}" + chuan_kien_thuc(kt) + r"\par}\end{khungKT}")
    if ngat:
        L.append(ngat)

    # CHẶNG 3 — Dạng toán
    cac_dang = dl.get("cac_dang") or []
    if cac_dang:
        L.append(_tieu_chang(3, giai))
        for idx, d in enumerate(cac_dang, 1):
            L.append(r"\needspace{6\baselineskip}\dangPhieu{" + str(idx) + "}{" + thoat(d.get("ten") or "") + "}")
            pp = cm(d.get("phuong_phap") or "")
            if pp:
                L.append(r"\noindent{\color{mauDang}\bfseries Phương pháp.}\ {\setlength{\parindent}{0pt}" + pp + r"\par}")
            vd = d.get("vi_du")
            if vd:
                L.append(r"\par\smallskip\noindent{\color{mauVD}\bfseries Ví dụ mẫu.}\ " + cm(vd.get("de") or ""))
                if vd.get("lg"):
                    L.append(r"\par\smallskip\noindent{\color{mauVD}\bfseries Lời giải.}\ {\setlength{\parindent}{0pt}" + cm(vd["lg"]) + r"\par}")
            tt_c = d.get("tuong_tu")
            if tt_c:
                L.append(r"\par\smallskip\needspace{4\baselineskip}\noindent{\color{mauTT}\bfseries Em làm.}\ " + cm(tt_c.get("de") or ""))
                if giai:
                    L.append(r"\par\noindent{\color{mauTT}\bfseries Lời giải.}\ {\setlength{\parindent}{0pt}" + cm(tt_c.get("lg") or "") + r"\par}")
                else:
                    so_d = dong + (them_dong if idx == len(cac_dang) else 0)
                    L.append(r"\par\nopagebreak\dongKe{" + str(so_d) + r"}\par\noindent{\small $\square$ Bạn cùng bàn đã kiểm tra chéo — chữ kí bạn: \makebox[3cm]{\dotfill}}\par")
            L.append(r"\par\vspace{1pt}\noindent{\color{black!15}\rule{\linewidth}{0.4pt}}\par")

    # CHẶNG 4 — Thám tử bắt lỗi
    bl = dl.get("bat_loi")
    if bl and (bl.get("de") or "").strip():
        L.append(_tieu_chang(4, giai))
        noi = (cm(bl.get("de") or "") + r"\par\smallskip{\small\bfseries Lời giải của bạn An:}\par{\small " + cm(bl.get("sai") or "") + "}")
        if giai:
            noi += r"\par\smallskip{\small\color{mauBL}\bfseries Phân tích lỗi.}\ {\small " + cm(bl.get("lg") or "") + "}"
        else:
            noi += (r"\par\smallskip{\small Lỗi ở bước: \makebox[1.2cm]{\dotfill}\ \ Vì: \dotfill}\par"
                    r"{\small Sửa lại:}\dongKe{2}")
        L.append(_hop("mauBL", r"Thám tử bắt lỗi — bạn An sai ở đâu?", noi))
    if ngat:
        L.append(ngat)

    # CHẶNG 5 — Đường đua + mật thư
    dd = cau_duong_dua(dl)
    if dd:
        mt, _ = bang_mat_thu(dl, cfg.get("ten_bai") or "") if cfg.get("mat_thu", True) else (None, [])
        L.append(_tieu_chang(5, giai))
        ten_c = {"dong": (r"\ding{182} ĐỒNG", "mauDong", "cơ bản"), "bac": (r"\ding{183} BẠC", "mauBac", "thông hiểu"),
                 "vang": (r"\ding{184} VÀNG", "mauVang", "vận dụng")}
        stt = 0
        for k in ("dong", "bac", "vang"):
            ds = [c for kk, c in dd if kk == k]
            if not ds:
                continue
            nhan, mau, mo = ten_c[k]
            o = []
            for c in ds:
                stt += 1
                da = (c.get("dap_an") or "").replace("{,}", ",")
                s = r"\noindent{\color{" + mau + r"}\bfseries Câu " + str(stt) + r".}\ " + cm(c.get("de") or "")
                if giai:
                    s += (r"\par{\small\color{" + mau + r"}\bfseries Đáp số " + thoat(da) + (r" → chữ " + mt["o"][stt - 1][2] if mt else "")
                          + r".}\ {\small " + cm(c.get("lg") or "") + "}")
                else:
                    s += (r"\dongKe{" + str(max(1, dong - 1)) + r"}\par\noindent{\small Đáp số:}\ " + _o_tln_tex(4)
                          + (r"\quad{\small → Chữ:}\ " + _o_tln_tex(1) if mt else ""))
                o.append(s)
            L.append(r"\par\smallskip\noindent{\colorbox{" + mau + r"!15}{\color{" + mau + r"!80!black}\bfseries\small\ " + nhan
                     + r"\ }\ {\small\itshape " + mo + r"}}\par\nopagebreak")
            if len(o) == 2 and not giai:
                L.append(r"\setlength{\columnsep}{5mm}\begin{paracol}{2}\setlength{\parindent}{0pt}" + o[0]
                         + r"\switchcolumn\setlength{\parindent}{0pt}" + o[1] + r"\end{paracol}")
            else:
                L.append("\n\\par\\smallskip\n".join(o))
        if mt:
            bang = r"\begin{tabular}{|l|" + "c|" * len(mt["bang"]) + r"}\hline\textbf{Đáp số}&" + "&".join(thoat(d) for d, _ in mt["bang"]) \
                + r"\\\hline\textbf{Chữ}&" + "&".join(r"\textbf{" + ch + "}" for _, ch in mt["bang"]) + r"\\\hline\end{tabular}"
            o_chu = r"\ ".join(r"\begin{tabular}{c}\fbox{\makebox[5mm][c]{\rule{0pt}{4.5mm}" + (r"\bfseries " + ch if giai else "")
                               + r"}}\\[-1pt]{\scriptsize câu " + str(i) + r"}\end{tabular}" for i, _, ch in mt["o"])
            noi = (r"{\small Tìm đáp số của từng câu trong bảng mã, ghi chữ cái tương ứng vào ô. Đáp số sai sẽ ra chữ sai — mật thư không có nghĩa!}\par\smallskip"
                   r"{\centering\resizebox{\ifdim\linewidth<16cm\linewidth\else 16cm\fi}{!}{\small " + bang + r"}\par\smallskip"
                   + o_chu + (r"\quad{\bfseries\color{mauVang}= " + mt["tu"] + "}" if giai else "") + r"\par}")
            L.append(_hop("mauVang", r"\faKey\ Mật thư của nhóm", noi))
    if ngat:
        L.append(ngat)

    # CHẶNG 6 — Vận dụng, sơ đồ ghi nhớ, về nhà
    L.append(_tieu_chang(6, giai))
    vd6 = dl.get("van_dung")
    if vd6 and (vd6.get("de") or "").strip():
        L.append(r"\par\noindent{\color{mauTT}\bfseries Vận dụng" + (r" — giải trọn bài toán mở đầu" if cg else "") + r".}\ " + cm(vd6.get("de") or ""))
        if giai:
            L.append(r"\par\noindent{\color{mauTT}\bfseries Lời giải.}\ {\setlength{\parindent}{0pt}" + cm(vd6.get("lg") or "") + r"\par}")
        else:
            L.append(r"\dongKe{" + str(dong + 1) + "}")
    tk = (dl.get("tong_ket") or "").strip()
    if tk:
        L.append(_hop("mauPhieu", r"Sơ đồ ghi nhớ — " + thoat(cfg.get("ten_bai") or ""),
                      r"\begin{multicols}{2}" + chuan_kien_thuc(tk) + r"\end{multicols}"))
    vn = dl.get("ve_nha") or []
    if vn:
        url = _url_online(cfg)
        ds = r"\begin{enumerate}[leftmargin=1.5em,itemsep=1pt]" + "".join(
            r"\item " + cm(b.get("de") or "") + ((r"\par{\small\color{mauTT} Đáp số / gợi ý: " + cm(b.get("lg") or "") + "}") if giai and b.get("lg") else "")
            for b in vn) + r"\end{enumerate}"
        if url and not giai:
            qr = (r"\ifdefined\qrcode\begin{minipage}[t]{2.5cm}\centering\qrcode[height=1.7cm]{" + url.replace("%", r"\%").replace("#", r"\#")
                  + r"}\par{\tiny\baselineskip=7pt Quét mã, đăng nhập\\tài khoản HS để xem lại bài\par}\end{minipage}\fi")
            noi = r"\begin{minipage}[t]{\dimexpr\linewidth-2.8cm}\vspace{0pt}" + ds + r"\end{minipage}\hfill" + qr
        else:
            noi = ds
        L.append(_hop("mauTT", r"\faHome\ Nhiệm vụ về nhà", noi))
    return L


# ------------------------------------------------------------------ BEAMER
def beamer_90(cfg, dl, dat, tho, boc_hinh):
    """Các frame Beamer cho phần riêng của phiếu 90 phút → dict theo vị trí chèn."""
    from phieu_hoc_bai_lop import _chuan_math
    from phieu_bai_hoc import chuan_kien_thuc
    cm = _chuan_math
    hop = lambda mau, t, n: (r"\begin{tcolorbox}[colback=" + mau + r"!6,colframe=" + mau + r"!60,boxrule=0.5pt,arc=1.5mm,left=2mm,right=2mm,top=1mm,bottom=1mm]"
                             r"{\small\bfseries\color{" + mau + "} " + t + r"}\ {\small " + n + r"}\end{tcolorbox}")
    fr = lambda tieu, phu, noi: (r"\begin{frame}[t]{" + tieu + "}{" + phu + r"}\hieuung\nenTrangTri" "\n"
                                  r"\satTren\vuaKhung{" + noi + r"}\end{frame}" "\n")
    ra = {"kham_pha": [], "sau_dang": [], "cuoi": []}
    for i, h in enumerate(dl.get("kham_pha") or [], 1):
        lg = cm(h.get("lg") or "")
        ra["kham_pha"].append(fr(f"Chặng 2 – Khám phá: Hoạt động {i}", "Làm theo cặp · tự rút ra kiến thức",
                                 boc_hinh(cm(h.get("de") or "")) + (r"\par\smallskip\onslide<2->{" + hop("mauHT", "Chốt.", lg) + "}" if lg else "")))
    bl = dl.get("bat_loi")
    if bl and (bl.get("de") or "").strip():
        ra["sau_dang"].append(dat(1) + fr("Chặng 4 – Thám tử bắt lỗi", "Bạn An sai ở bước nào?",
                                          cm(bl["de"]) + r"\par\smallskip{\small\bfseries Lời giải của bạn An:}\par{\small " + cm(bl.get("sai") or "") + "}"
                                          + r"\par\smallskip\onslide<2->{" + hop("red!70!black", "Phân tích lỗi.", cm(bl.get("lg") or "")) + "}"))
    dd = cau_duong_dua(dl)
    if dd:
        mt, _ = bang_mat_thu(dl, cfg.get("ten_bai") or "") if cfg.get("mat_thu", True) else (None, [])
        stt = 0
        ten_c = {"dong": "ĐỒNG", "bac": "BẠC", "vang": "VÀNG"}
        for k in ("dong", "bac", "vang"):
            ds = [c for kk, c in dd if kk == k]
            if not ds:
                continue
            dong = []
            for c in ds:
                stt += 1
                da = tho((c.get("dap_an") or "").replace("{,}", ","))
                dong.append(r"\item[\textbf{" + str(stt) + r".}] " + cm(c.get("de") or "")
                            + r"\onslide<2->{\ \ {\color{red!75!black}\bfseries$\Rightarrow$ " + da + (r" (chữ " + mt["o"][stt - 1][2] + ")" if mt else "") + "}}")
            ra["sau_dang"].append(dat(2) + fr("Chặng 5 – Đường đua: chặng " + ten_c[k], "Thi đua nhóm · trả lời ngắn",
                                              r"\begin{itemize}[leftmargin=1.8em,itemsep=8pt]" + "\n".join(dong) + r"\end{itemize}"))
        if mt:
            o = r"\ ".join(r"\fbox{\makebox[7mm][c]{\rule{0pt}{6mm}\Large\bfseries\only<" + str(i + 1) + r"->{" + ch + r"}}}" for i, (_, _, ch) in enumerate(mt["o"]))
            ra["sau_dang"].append(fr("Chặng 5 – Giải mật thư", "Mỗi đáp số đúng mở 1 chữ cái",
                                     r"\centering{\small Nhóm nào giải được mật thư đầu tiên: +3 điểm}\par\bigskip" + o))
    vd6 = dl.get("van_dung")
    if vd6 and (vd6.get("de") or "").strip():
        ra["cuoi"].append(dat(3) + fr("Chặng 6 – Vận dụng", "Giải trọn bài toán mở đầu",
                                      boc_hinh(cm(vd6["de"])) + r"\par\smallskip\onslide<2->{" + hop("mauHT", "Lời giải.", cm(vd6.get("lg") or "")) + "}"))
    tk = (dl.get("tong_ket") or "").strip()
    if tk:
        ra["cuoi"].append(r"\begin{frame}[t]{Chặng 6 – Sơ đồ ghi nhớ}{" + tho(cfg.get("ten_bai") or "") + r"}\hieuung\nenTrangTri" "\n"
                          r"\begin{hopKT}{\setlength\caoToiDa{0.66\textheight}\vuaKhung{\kieuKT " + chuan_kien_thuc(tk) + r"}}\end{hopKT}\end{frame}" "\n")
    vn = dl.get("ve_nha") or []
    if vn:
        ra["cuoi"].append(fr("Nhiệm vụ về nhà", "Xem lại bài trên trang học trực tuyến",
                             r"\begin{enumerate}" + "".join(r"\item " + cm(b.get("de") or "") for b in vn) + r"\end{enumerate}"))
    return ra


BEAMER_MACRO = r"\newcommand{\dien}[1]{\alt<2->{\textcolor{red!75!black}{\underline{#1}}}{\underline{\phantom{#1}\hspace{1.5em}}}}" "\n"


# ------------------------------------------------------------------ WEB
def html_dien(s, hinh_map, truong, html_doan):
    """Đổi \\dien{X} → ô trống bấm để lật (giữ công thức cho MathJax)."""
    ds = []
    out, i = [], 0
    for m in re.finditer(r"\\dien\s*\{", s):
        if m.start() < i:
            continue
        nd, het = _ngoac(s, m.end() - 1)
        out.append(s[i:m.start()]); out.append(f"QXDIEN{len(ds)}QX"); ds.append(nd); i = het
    out.append(s[i:])
    h = html_doan("".join(out), hinh_map, truong)
    for k, nd in enumerate(ds):
        x = html_doan(nd, hinh_map, f"{truong}_d{k}")
        x = re.sub(r"^\s*<p>([\s\S]*)</p>\s*$", r"\1", x)
        h = h.replace(f"QXDIEN{k}QX", f'<span class="dien" onclick="this.classList.toggle(\'mo\')"><span class="an">{x}</span></span>')
    return h


def web_90(cfg, dl, hinh_map, html_doan, esc):
    """Slide Web cho phần riêng của phiếu 90 phút → dict theo vị trí chèn."""
    ra = {"kham_pha": [], "kien_thuc": None, "sau_dang": [], "cuoi": []}
    for i, h in enumerate(dl.get("kham_pha") or [], 1):
        lg = html_dien(h.get("lg") or "", hinh_map, f"kp_lg_{i}", html_doan)
        ra["kham_pha"].append({
            "kieu": "khampha", "tieu": f"Chặng 2 · Khám phá — Hoạt động {i}", "phu": "Làm theo cặp · tự rút ra kiến thức",
            "co_giai": True, "timer": 480,
            "html": (f'<div class="cau-de"><span class="tag tag-kp">HĐ {i}</span> {html_dien(h.get("de") or "", hinh_map, f"kp_de_{i}", html_doan)}</div>'
                     + (f'<div class="giai-box"><div class="giai-tieu">💡 Điều cần chốt</div><div class="giai-nd">{lg}</div></div>' if lg else "")),
        })
    kt = (dl.get("kien_thuc") or "").strip()
    if kt:
        ra["kien_thuc"] = {"kieu": "kienthuc", "tieu": "Kiến thức trọng tâm — em tự điền", "phu": "Bấm vào từng chỗ trống để lật đáp án",
                           "co_giai": True, "html": f'<div class="kt-box">{html_dien(kt, hinh_map, "kt", html_doan)}</div>'}
    bl = dl.get("bat_loi")
    if bl and (bl.get("de") or "").strip():
        ra["sau_dang"].append({
            "kieu": "batloi", "tieu": "Chặng 4 · Thám tử bắt lỗi", "phu": "Bạn An sai ở bước nào?", "co_giai": True, "timer": 120,
            "html": (f'<div class="cau-de"><span class="tag tag-bl">🔍 THÁM TỬ</span> {html_doan(bl["de"], hinh_map, "bl_de")}</div>'
                     f'<div class="sai-box"><div class="giai-tieu">📝 Lời giải của bạn An</div>{html_doan(bl.get("sai") or "", hinh_map, "bl_sai")}</div>'
                     f'<div class="giai-box"><div class="giai-tieu">✓ Phân tích lỗi</div><div class="giai-nd">{html_doan(bl.get("lg") or "", hinh_map, "bl_lg")}</div></div>'),
        })
    dd = cau_duong_dua(dl)
    if dd:
        mt, _ = bang_mat_thu(dl, cfg.get("ten_bai") or "") if cfg.get("mat_thu", True) else (None, [])
        ten_c = {"dong": ("🥉 ĐỒNG", "tag-dong"), "bac": ("🥈 BẠC", "tag-bac"), "vang": ("🥇 VÀNG", "tag-vang")}
        stt = 0
        for k in ("dong", "bac", "vang"):
            ds = [c for kk, c in dd if kk == k]
            if not ds:
                continue
            cau, giai = [], []
            for c in ds:
                stt += 1
                da = (c.get("dap_an") or "").replace("{,}", ",")
                cau.append(f'<div class="dd-cau"><b>Câu {stt}.</b> {html_doan(c.get("de") or "", hinh_map, f"dd_de_{stt}")}</div>')
                giai.append(f'<p><b>Câu {stt}:</b> đáp số <b>{esc(da)}</b>' + (f' → chữ <b>{esc(mt["o"][stt - 1][2])}</b>' if mt else "")
                            + f' — {html_doan(c.get("lg") or "", hinh_map, f"dd_lg_{stt}")}</p>')
            nhan, cls = ten_c[k]
            ra["sau_dang"].append({
                "kieu": "duongdua", "tieu": f"Chặng 5 · Đường đua — chặng {nhan}", "phu": "Thi đua nhóm · báo đáp số cho thầy cô",
                "co_giai": True, "timer": 360,
                "html": f'<div class="cau-de"><span class="tag {cls}">{nhan}</span></div>' + "".join(cau)
                        + f'<div class="giai-box"><div class="giai-tieu">✓ Đáp số</div><div class="giai-nd">{"".join(giai)}</div></div>',
            })
        if mt:
            o = "".join(f'<button class="mt-o" onclick="this.classList.add(\'mo\')"><span class="mt-chu">{esc(ch)}</span><small>câu {i}</small></button>'
                        for i, _, ch in mt["o"])
            bang = "".join(f"<td>{esc(d)}</td>" for d, _ in mt["bang"])
            chu = "".join(f"<td><b>{esc(ch)}</b></td>" for _, ch in mt["bang"])
            ra["sau_dang"].append({
                "kieu": "matthu", "tieu": "Chặng 5 · Giải mật thư 🔐", "phu": "Bấm từng ô để lật chữ · nhóm giải đầu tiên +3 điểm", "co_giai": True,
                "html": (f'<table class="mt-bang"><tr><th>Đáp số</th>{bang}</tr><tr><th>Chữ</th>{chu}</tr></table>'
                         f'<div class="mt-hang">{o}</div><div class="giai-box"><div class="giai-tieu">🔓 Mật thư: <b>{esc(mt["tu"])}</b></div></div>'),
            })
    vd6 = dl.get("van_dung")
    if vd6 and (vd6.get("de") or "").strip():
        ra["cuoi"].append({
            "kieu": "vandung", "tieu": "Chặng 6 · Vận dụng", "phu": "Giải trọn bài toán mở đầu", "co_giai": True, "timer": 240,
            "html": (f'<div class="cau-de"><span class="tag tag-tt">VẬN DỤNG</span> {html_doan(vd6["de"], hinh_map, "vd6_de")}</div>'
                     f'<div class="giai-box"><div class="giai-tieu">Lời giải</div><div class="giai-nd">{html_doan(vd6.get("lg") or "", hinh_map, "vd6_lg")}</div></div>'),
        })
    tk = (dl.get("tong_ket") or "").strip()
    if tk:
        ra["cuoi"].append({"kieu": "tongket", "tieu": "Chặng 6 · Sơ đồ ghi nhớ", "phu": cfg.get("ten_bai") or "", "co_giai": True,
                           "html": f'<div class="kt-box">{html_dien(tk, hinh_map, "tk", html_doan)}</div>'})
    vn = dl.get("ve_nha") or []
    if vn:
        ra["cuoi"].append({"kieu": "venha", "tieu": "Nhiệm vụ về nhà", "phu": "Làm vào vở · xem lại bài trên trang học trực tuyến",
                           "html": '<div class="kt-box"><ol>' + "".join(f"<li>{html_doan(b.get('de') or '', hinh_map, f'vn_{i}')}</li>" for i, b in enumerate(vn)) + "</ol></div>"})
    return ra


WEB_CSS = r"""
.tag-kp{background:#059669}.tag-bl{background:#dc2626}.tag-dong{background:#b45309}.tag-bac{background:#64748b}.tag-vang{background:#ca8a04}
.dien{display:inline-block;min-width:3.2em;border-bottom:3px dashed #f59e0b;cursor:pointer;padding:0 .2em;border-radius:4px;background:#fffbeb}
body.dark .dien{background:#422006}
.dien .an{visibility:hidden}.dien.mo{border-bottom-style:solid;border-bottom-color:#dc2626;background:transparent}
.dien.mo .an{visibility:visible;color:#dc2626;font-weight:700}
.sai-box{margin-top:10px;padding:10px 16px;border-radius:12px;border:2px dashed #fca5a5;background:#fff1f2;color:#0f172a}
body.dark .sai-box{background:#3f1d1d;color:#f8fafc}
.dd-cau{padding:10px 14px;border:1px solid var(--vien);border-radius:12px;margin:8px 0}
.mt-bang{border-collapse:collapse;margin:6px auto 18px;font-size:.8em}.mt-bang td,.mt-bang th{border:1px solid var(--vien);padding:4px 10px;text-align:center}
.mt-hang{display:flex;gap:14px;justify-content:center;flex-wrap:wrap}
.mt-o{width:2.6em;height:3.2em;border:3px solid #ca8a04;border-radius:12px;background:var(--card);color:var(--txt);font:inherit;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center}
.mt-o .mt-chu{font-size:1.4em;font-weight:900;color:#ca8a04;visibility:hidden}.mt-o.mo .mt-chu{visibility:visible;animation:fadeIn .3s}
.mt-o small{font-size:.4em;color:var(--sub)}
#bang-diem{position:fixed;right:16px;top:58px;z-index:20;background:var(--card);border:2px solid #f59e0b;border-radius:14px;padding:10px 12px;box-shadow:0 12px 30px rgba(0,0,0,.18);display:none;min-width:250px;font:600 15px system-ui,sans-serif}
#bang-diem.hien{display:block}#bang-diem .dn{display:flex;align-items:center;gap:6px;margin:5px 0}
#bang-diem input{width:86px;font:inherit;border:1px solid var(--vien);border-radius:6px;padding:2px 4px;background:var(--card);color:var(--txt)}
#bang-diem .d{min-width:34px;text-align:center;font-size:20px;color:#b45309}
#bang-diem button{border:1px solid var(--vien);border-radius:6px;background:var(--card);color:var(--txt);cursor:pointer;padding:2px 7px;font:inherit}
#dh-lon{position:fixed;right:20px;bottom:64px;z-index:19;font:900 44px system-ui,sans-serif;color:#ea580c;background:var(--card);border:3px solid #fb923c;border-radius:16px;padding:2px 16px;display:none;font-variant-numeric:tabular-nums}
#dh-lon.hien{display:block}#dh-lon.het{color:#dc2626;border-color:#dc2626;animation:fadeIn .4s infinite alternate}
"""
