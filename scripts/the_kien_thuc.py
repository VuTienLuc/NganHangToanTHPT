# -*- coding: utf-8 -*-
"""THẺ ẢNH KIẾN THỨC TRỌNG TÂM & MẸO NHỚ VỪA MÀN HÌNH ĐIỆN THOẠI + SỔ TAY WEB TỰ CẬP NHẬT.

Từ kho kiến thức (du-lieu/kien_thuc/<bài>.tex), biên dịch từng bài thành thẻ ảnh dọc (.png) đóng khung đẹp mắt
tỉ lệ vừa khít màn hình điện thoại (9:16 linh hoạt theo độ dài bài, độ nét Retina ~1000px) để thầy/học sinh
tải về máy hoặc gửi trực tiếp qua Zalo/Messenger theo từng bài.
Đồng thời xuất trang web /so-tay/ (kèm du-lieu.json + thư mục ảnh) trong thi-truc-tuyen/site/ để tự động
cập nhật lên Cloudflare Pages mỗi khi sửa kiến thức hoặc đăng web.
"""
import os, re, json, shutil, hashlib, tempfile, subprocess, datetime, zipfile, io
from nh_core import GOC, cau_hinh, tai_id_map, tim_pdflatex

THU_SITE_SOTAY = os.path.join(GOC, "thi-truc-tuyen", "site", "so-tay")
THU_ANH = os.path.join(THU_SITE_SOTAY, "anh")
TEP_HASH = os.path.join(GOC, "du-lieu", "the_kien_thuc_hash.json")
PHIEN_BAN_MAU = "v3-mobile-card"

# Bảng màu nhận diện theo khối lớp & phân môn (màu đậm chính, màu phụ gradient, nền nhạt)
BANG_MAU = {
    (10, "D"): ("1E3A8A", "2563EB", "EFF6FF", "0284C7"),   # Toán 10 Đại số - Thống kê: Xanh Hoàng gia
    (10, "C"): ("1E3A8A", "3B82F6", "EFF6FF", "0284C7"),
    (10, "H"): ("0F766E", "0D9488", "F0FDFA", "059669"),   # Toán 10 Hình học: Xanh Ngọc lục bảo
    (11, "D"): ("5B21B6", "7C3AED", "F5F3FF", "9333EA"),   # Toán 11 Đại số - Giải tích: Tím Violet
    (11, "C"): ("6D28D9", "8B5CF6", "F5F3FF", "7C3AED"),
    (11, "H"): ("0369A1", "0284C7", "F0F9FF", "0D9488"),   # Toán 11 Hình không gian: Xanh Đại dương
    (12, "D"): ("9F1239", "E11D48", "FFF1F2", "EA580C"),   # Toán 12 Giải tích - Xác suất: Đỏ Ruby
    (12, "C"): ("9F1239", "E11D48", "FFF1F2", "EA580C"),
    (12, "H"): ("065F46", "059669", "ECFDF5", "0D9488"),   # Toán 12 Hình Oxyz: Xanh Rừng thông
}


# Tên chương chuẩn SGK Kết nối tri thức cho một số mã chương bị viết tắt / lệch trong id_map cũ
TEN_CHUONG_CHUAN = {
    "0C1": "Chuyên đề 1. Hệ phương trình bậc nhất ba ẩn",
    "0C2": "Chuyên đề 2. Phương pháp quy nạp toán học. Nhị thức Newton",
    "0C3": "Chuyên đề 3. Ba đường conic và ứng dụng",
    "0D2": "Bất phương trình và hệ bất phương trình bậc nhất hai ẩn",
    "0D7": "Bất phương trình bậc hai một ẩn",
    "0H9": "Phương pháp tọa độ trong mặt phẳng Oxy",
    "1D5": "Các số đặc trưng đo xu thế trung tâm của mẫu số liệu ghép nhóm",
    "1H4": "Quan hệ song song trong không gian",
    "1C1": "Chuyên đề 1. Phép biến hình trong mặt phẳng",
    "1C2": "Chuyên đề 2. Làm quen với một vài khái niệm của lí thuyết đồ thị",
    "1C3": "Chuyên đề 3. Một số yếu tố vẽ kĩ thuật",
    "2D1": "Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số",
    "2D3": "Các số đặc trưng đo mức độ phân tán của mẫu số liệu ghép nhóm",
    "2D4": "Nguyên hàm và tích phân",
    "2D6": "Xác suất có điều kiện",
    "2H2": "Vectơ và hệ trục tọa độ trong không gian",
    "2H5": "Phương trình mặt phẳng, đường thẳng, mặt cầu trong không gian",
}


def _thu_tu_dang(ma_dang):
    so = int(ma_dang.split("-")[1])
    return 10 if so == 0 else so


def ma_tep(bai):
    return re.sub(r"[^0-9A-Za-z]+", "_", str(bai).strip())


def _lam_sach_tex(t):
    import beamer_phieu
    t = beamer_phieu.bo_ky_tu_toan(t or "")
    t = re.sub(r"\[cite:[^\]]*\]", "", t)
    t = re.sub(r"^[ \t]*%%%[ \t]*BAI[ \t]+\S+[ \t]*\n?", "", t, flags=re.M)
    # Chuẩn hoá công thức display \[ ... \] thành công thức giữa dòng gọn gàng trên màn hình hẹp
    def _doi_display(m):
        nd = m.group(1).strip()
        return "\n\\par\\smallskip{\\centering$\\displaystyle " + nd + "$\\par}\\smallskip\n"
    t = re.sub(r"\\\[(.*?)\\\]", _doi_display, t, flags=re.S)
    return t.strip()


def _bo_tieu_de_dau(t, mau):
    t = (t or "").strip()
    t = re.sub(mau, "", t, count=1, flags=re.I | re.M).strip()
    return t


def tach_noi_dung_bai(bai, id_map=None):
    """Đọc kho kiến thức của 1 bài → {kien_thuc, meo_nho, phuong_phap: [{ma, ten, nd}], co_nd}."""
    import kho_kien_thuc, beamer_phieu
    id_map = id_map or tai_id_map()
    ds = kho_kien_thuc.cac_bai(id_map)
    x = ds.get(bai)
    if not x:
        return {"co_nd": False}
    raw = kho_kien_thuc.doc(bai)
    if not raw.strip():
        return {"co_nd": False}
    raw = _lam_sach_tex(raw)
    cac_dang = sorted(x["dang"], key=_thu_tu_dang)
    chung, pp_map = beamer_phieu.tach_phuong_phap(raw, cac_dang)
    # Tách phần %% MEO_NHO trong chung
    phan_meo = re.split(r"^[ \t]*%%[ \t]*MEO_NHO[ \t]*$", chung, maxsplit=1, flags=re.M | re.I)
    kt_tex = phan_meo[0].strip()
    meo_tex = phan_meo[1].strip() if len(phan_meo) > 1 else ""
    # Trường hợp viết tiêu đề Mẹo nhớ mà không có dòng %% MEO_NHO
    if not meo_tex:
        m = re.search(r"^[ \t]*\\textbf\{\s*(?:\d+\.\s*)?(?:Mẹo nhớ|Mẹo nhanh|Bẫy hay sai)[^}]*\}", kt_tex, flags=re.M | re.I)
        if m:
            meo_tex = kt_tex[m.start():].strip()
            kt_tex = kt_tex[:m.start()].strip()
    kt_tex = beamer_phieu.can_bang(_bo_tieu_de_dau(
        kt_tex, r"^\s*\\textbf\{\s*(?:1\.?\s*)?(?:Kiến thức cần nhớ|Kiến thức trọng tâm|Tóm tắt kiến thức)[^}]*\}\s*"))
    meo_tex = beamer_phieu.can_bang(_bo_tieu_de_dau(
        meo_tex, r"^\s*\\textbf\{\s*(?:\d+\.?\s*)?(?:Mẹo nhớ|Mẹo nhanh|Cẩm nang|Lưu ý)[^}]*\}\s*"))
    # Đọc phương pháp các dạng (ưu tiên từ pp_map vừa tách, sau đó từ kho phuong_phap)
    ds_pp = []
    luu_y_gom = []
    for d in cac_dang:
        ten_d = beamer_phieu.bo_ky_tu_toan((id_map.get(d, {}).get("type_name") or d).strip())
        nd_pp = (pp_map.get(d) or beamer_phieu.doc_pp(d) or "").strip()
        nd_pp = _lam_sach_tex(nd_pp)
        if nd_pp:
            for ly in re.finditer(r"(?:\\textit\{Lưu ý:\}|\\textbf\{Lưu ý:\}|Lưu ý:)\s*(.+)", nd_pp):
                s = ly.group(1).strip()
                if s and len(luu_y_gom) < 4:
                    luu_y_gom.append(s)
        ds_pp.append({"ma": d, "so": _thu_tu_dang(d), "ten": ten_d, "nd": nd_pp})
    if not meo_tex and luu_y_gom:
        meo_tex = "\\begin{itemize}\n" + "\n".join(r"\item " + s for s in luu_y_gom[:3]) + "\n\\end{itemize}"
    ten_ch = TEN_CHUONG_CHUAN.get(x["chuong"]) or beamer_phieu.bo_ky_tu_toan(x["ten_chuong"])
    return {
        "co_nd": bool(kt_tex),
        "bai": bai,
        "lop": int(x["lop"]),
        "phan_mon": bai[1:2] if len(bai) > 1 else "D",
        "chuong": x["chuong"],
        "ten_chuong": ten_ch,
        "so_bai": int(x["so_bai"]),
        "ten_bai": beamer_phieu.bo_ky_tu_toan(x["ten_bai"]),
        "kien_thuc": kt_tex,
        "meo_nho": meo_tex,
        "phuong_phap": ds_pp,
    }


def _thoat_tex_text(s):
    import beamer_phieu
    s = beamer_phieu.bo_ky_tu_toan(str(s or ""))
    s = re.sub(r"^\s*\[Giảm\]\s*", "", s, flags=re.I)
    s = s.replace("Harmilton", "Hamilton")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")):
        s = s.replace(a, b)
    # Ký hiệu toán Unicode còn sót trong tên bài/dạng của id_map cũ
    for a, b in (("−", "--"), ("–", "--"), ("∘", r"$^\circ$"), ("°", r"$^\circ$"),
                 ("′", "'"), ("″", "''"), ("‴", "'''"),
                 ("₀", "$_0$"), ("₁", "$_1$"), ("₂", "$_2$"), ("₃", "$_3$"),
                 ("<->", r"$\leftrightarrow$"), ("↔", r"$\leftrightarrow$"), ("→", r"$\to$"),
                 ("≤", r"$\le$"), ("≥", r"$\ge$"), ("≠", r"$\ne$"), ("∈", r"$\in$")):
        s = s.replace(a, b)
    return s


def _tex_mot_the(info, gv, truong):
    lop = info["lop"]
    pm = info["phan_mon"]
    c1, c2, nen, phu = BANG_MAU.get((lop, pm), ("1E3A8A", "2563EB", "EFF6FF", "0D9488"))
    nhan_mon = {"D": "ĐẠI SỐ \\& GIẢI TÍCH" if lop >= 11 else "ĐẠI SỐ \\& THỐNG KÊ",
                "H": "HÌNH HỌC", "C": "CHUYÊN ĐỀ HỌC TẬP"}.get(pm, "TOÁN HỌC")
    if lop == 10 and info["chuong"] in ("0D0", "0D6"):
        nhan_mon = "THỐNG KÊ \\& XÁC SUẤT"
    elif lop == 11 and info["chuong"] in ("1D5", "1D9"):
        nhan_mon = "THỐNG KÊ \\& XÁC SUẤT"
    elif lop == 12 and info["chuong"] in ("2D3", "2D6"):
        nhan_mon = "THỐNG KÊ \\& XÁC SUẤT"

    ten_bai = info["ten_bai"]
    if not re.match(r"(?i)^(bài|chủ đề)\s*\d", ten_bai):
        tieu_bai = f"Bài {info['so_bai']}. {_thoat_tex_text(ten_bai)}"
    else:
        tieu_bai = _thoat_tex_text(ten_bai)
    ten_chuong = _thoat_tex_text(info["ten_chuong"])

    # Danh sách tên các dạng toán gọn ở cuối thẻ (nhãn Dạng dùng tcbox, tên dạng tự xuống dòng không bao giờ tràn khung)
    dang_dong = []
    for d in info["phuong_phap"][:8]:
        ten_ngan = _thoat_tex_text(d["ten"]).rstrip(",; ")
        dang_dong.append(
            r"\noindent\tcbox[on line,boxsep=0.8pt,left=2.5pt,right=2.5pt,top=0.8pt,bottom=0.8pt,arc=1.2mm,"
            r"colback=cNen,colframe=cChinh!35,boxrule=0.4pt]"
            r"{\sanS\scriptsize\bfseries\color{cChinh}Dạng " + str(d["so"]) + r"}\hspace{1.2mm}"
            r"{\scriptsize\color{black!84}" + ten_ngan + r"}\par"
        )
    if len(info["phuong_phap"]) > 8:
        dang_dong.append(r"\noindent{\scriptsize\itshape\color{black!55}(+" + str(len(info["phuong_phap"]) - 8) + r" dạng nâng cao khác)}\par")
    khoi_dang = ""
    if dang_dong:
        khoi_dang = (
            r"\vspace{1.8mm}" + "\n"
            r"\begin{tcolorbox}[enhanced,colback=white,colframe=cChinh!22,boxrule=0.5pt,arc=2.4mm,"
            r"left=2.8mm,right=2.8mm,top=1.8mm,bottom=1.8mm]" + "\n"
            r"{\sanS\scriptsize\bfseries\color{cChinh}\faListUl\ \ CÁC DẠNG TOÁN TRỌNG TÂM TRONG BÀI}\par\vspace{1.2mm}" + "\n"
            r"{\raggedright\setlength{\parskip}{1.6pt}" + "\n".join(dang_dong) + r"}" + "\n"
            r"\end{tcolorbox}"
        )

    khoi_meo = ""
    if info["meo_nho"]:
        khoi_meo = (
            r"\vspace{2mm}" + "\n"
            r"\begin{tcolorbox}[enhanced,colback=mauMeoNen,colframe=mauMeoVien,boxrule=0.75pt,arc=2.8mm,"
            r"borderline west={3.2pt}{0pt}{mauMeoDam},left=3.2mm,right=2.8mm,top=2.2mm,bottom=2.0mm]" + "\n"
            r"{\sanS\footnotesize\bfseries\color{mauMeoChu}\faLightbulbO\ \ MẸO NHỚ NHANH \& TRÁNH BẪY HAY SAI}\par\vspace{1.2mm}" + "\n"
            r"{\small\raggedright\emergencystretch=1.5em\setlist[itemize,1]{label=\textcolor{mauMeoDam}{\faBolt},leftmargin=4.2mm,itemsep=1.5pt,topsep=1pt}" + "\n"
            + info["meo_nho"] + "\n"
            r"\par}" + "\n"
            r"\end{tcolorbox}"
        )

    if gv and not re.match(r"(?i)^(thầy|cô|gv)\b", gv):
        gv = "Thầy " + gv
    chan_trai = _thoat_tex_text(f"{gv} · {truong}".strip(" ·")) if (gv or truong) else "Sổ tay Toán THPT – Kết nối tri thức"
    return rf"""
\begin{{theCard}}
\definecolor{{cChinh}}{{HTML}}{{{c1}}}
\definecolor{{cPhu}}{{HTML}}{{{c2}}}
\definecolor{{cNen}}{{HTML}}{{{nen}}}
\definecolor{{cNhan}}{{HTML}}{{{phu}}}
\renewcommand{{\boxed}}[1]{{\tcboxmath[colback=white,colframe=cChinh!75,boxrule=0.75pt,arc=1.4mm,boxsep=1pt,left=2.2pt,right=2.2pt,top=1pt,bottom=1pt]{{#1}}}}
\noindent\begin{{minipage}}{{10.2cm}}
\begin{{tcolorbox}}[enhanced,colback=nenNgoai,colframe=cChinh!35,boxrule=0.9pt,arc=4.2mm,
  left=2.4mm,right=2.4mm,top=2.4mm,bottom=2.0mm]
  % --- HEADER BANNER ---
  \begin{{tcolorbox}}[enhanced,interior style={{left color=cChinh,right color=cPhu}},
    frame hidden,boxrule=0pt,arc=3.2mm,left=3.4mm,right=3.4mm,top=2.8mm,bottom=2.8mm]
    {{\sanS\scriptsize\bfseries\color{{white!92}}
      \tcbox[on line,boxsep=1pt,left=2.5pt,right=2.5pt,top=0.8pt,bottom=0.8pt,arc=1.2mm,colback=white!18!cChinh,colframe=white!45,boxrule=0.4pt]{{\color{{white}}TOÁN {lop} $\cdot$ KNTT}}%
      \hfill \color{{white!88}}{nhan_mon}}}\par\vspace{{1.8mm}}
    {{\sanS\bfseries\large\color{{white}}\raggedright {tieu_bai}\par}}\vspace{{1mm}}
    {{\sanS\scriptsize\color{{white!88}}\faFolderOpenO\ \ {ten_chuong}\par}}
  \end{{tcolorbox}}
  \vspace{{2mm}}
  % --- KIEN THUC TRONG TAM ---
  \begin{{tcolorbox}}[enhanced,colback=white,colframe=cChinh!28,boxrule=0.65pt,arc=2.8mm,
    borderline west={{3.2pt}}{{0pt}}{{cChinh}},left=3.2mm,right=2.8mm,top=2.2mm,bottom=2.2mm]
    {{\sanS\footnotesize\bfseries\color{{cChinh}}\faBook\ \ KIẾN THỨC TRỌNG TÂM CẦN NHỚ}}\par\vspace{{1.3mm}}
    {{\small\raggedright\emergencystretch=1.5em\setlist[itemize,1]{{label=\textcolor{{cChinh}}{{\small$\blacktriangleright$}},leftmargin=4.2mm,itemsep=2pt,topsep=1pt}}
     \setlist[itemize,2]{{label=\textcolor{{cNhan}}{{\scriptsize$\bullet$}},leftmargin=3.8mm,itemsep=1pt,topsep=0.5pt}}
{info["kien_thuc"]}
    \par}}
  \end{{tcolorbox}}
{khoi_meo}
{khoi_dang}
  \vspace{{1.6mm}}
  % --- FOOTER ---
  \noindent{{\sanS\scriptsize\color{{black!62}}\faGraduationCap\ \textbf{{{chan_trai}}}\hfill\color{{cChinh!85!black}}\textbf{{Sổ tay \& Mẹo nhớ}}}}
\end{{tcolorbox}}
\end{{minipage}}
\end{{theCard}}
"""


DAU_TEX = r"""\documentclass[11pt]{article}
\usepackage[utf8]{vietnam}
\usepackage{xcolor}
\usepackage[shortlabels]{enumitem}
\usepackage[paperwidth=11.0cm,paperheight=45cm,left=0.2cm,right=0.2cm,top=0.2cm,bottom=0.2cm]{geometry}
\usepackage{setspace}
\usepackage{fontawesome}
\input{Khaibao/KhaibaoToan}
\input{Khaibao/Khaibao}
\usepackage{bm}
\usepackage[active,tightpage]{preview}
\newenvironment{theCard}{}{}
\PreviewEnvironment{theCard}
\setlength\PreviewBorder{4pt}
\providecommand{\sanS}{\fontfamily{phv}\selectfont}
\definecolor{nenNgoai}{HTML}{F8FAFC}
\definecolor{mauMeoNen}{HTML}{FFFBEB}
\definecolor{mauMeoVien}{HTML}{F59E0B}
\definecolor{mauMeoDam}{HTML}{D97706}
\definecolor{mauMeoChu}{HTML}{92400E}
\definecolor{mausubsection}{HTML}{1E3A8A}
\definecolor{mausection}{HTML}{1E3A8A}
\setstretch{1.12}
\setlength{\parskip}{2pt}
\pagestyle{empty}
\begin{document}
"""


def _doc_hash():
    try:
        return json.load(open(TEP_HASH, encoding="utf-8"))
    except Exception:
        return {}


def _luu_hash(h):
    os.makedirs(os.path.dirname(TEP_HASH), exist_ok=True)
    json.dump(h, open(TEP_HASH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _ma_bam_bai(info, gv, truong):
    chuoi = json.dumps([PHIEN_BAN_MAU, gv, truong, info["bai"], info["ten_bai"], info["ten_chuong"],
                        info["kien_thuc"], info["meo_nho"], [(d["ma"], d["ten"]) for d in info["phuong_phap"]]],
                       ensure_ascii=False)
    return hashlib.sha1(chuoi.encode("utf-8")).hexdigest()[:16]


def _bien_dich_lo(ds_info, gv, truong, pdflatex_bin, in_ra=print):
    """Biên dịch một lô các bài thành PNG trong THU_ANH. Trả dict {bai: (w, h, kb)}."""
    import pypdfium2 as pdfium
    if not ds_info:
        return {}
    os.makedirs(THU_ANH, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="the_kt_") as tmp:
        shutil.copytree(os.path.join(GOC, "khung", "DeThiChinhThuc", "Khaibao"), os.path.join(tmp, "Khaibao"))
        than = "\n".join(_tex_mot_the(inf, gv, truong) for inf in ds_info)
        tex_path = os.path.join(tmp, "cards.tex")
        open(tex_path, "w", encoding="utf-8").write(DAU_TEX + than + "\n\\end{document}\n")
        env = dict(os.environ)
        env["PATH"] = os.pathsep.join(["/Library/TeX/texbin", "/usr/texbin", "/opt/homebrew/bin", env.get("PATH", "")])
        p = subprocess.run([pdflatex_bin, "-interaction=nonstopmode", "-halt-on-error", "cards.tex"],
                           cwd=tmp, env=env, capture_output=True, text=True, errors="ignore", timeout=180)
        pdf_path = os.path.join(tmp, "cards.pdf")
        if p.returncode != 0 or not os.path.exists(pdf_path):
            if len(ds_info) == 1:
                loi = "\n".join([l for l in p.stdout.splitlines() if l.startswith("!") or "Error" in l][:6])
                in_ra(f"  ✗ Lỗi LaTeX ở bài {ds_info[0]['bai']} ({ds_info[0]['ten_bai']}): {loi}")
                return {}
            # Chia đôi để cô lập bài lỗi mà vẫn biên dịch hết các bài đúng
            mid = len(ds_info) // 2
            kq = {}
            kq.update(_bien_dich_lo(ds_info[:mid], gv, truong, pdflatex_bin, in_ra))
            kq.update(_bien_dich_lo(ds_info[mid:], gv, truong, pdflatex_bin, in_ra))
            return kq
        doc = pdfium.PdfDocument(pdf_path)
        if len(doc) != len(ds_info):
            doc.close()
            if len(ds_info) > 1:
                mid = len(ds_info) // 2
                kq = {}
                kq.update(_bien_dich_lo(ds_info[:mid], gv, truong, pdflatex_bin, in_ra))
                kq.update(_bien_dich_lo(ds_info[mid:], gv, truong, pdflatex_bin, in_ra))
                return kq
            return {}
        kq = {}
        for i, inf in enumerate(ds_info):
            page = doc[i]
            bmp = page.render(scale=2.6)
            pil_img = bmp.to_pil()
            w, h = pil_img.size
            ten_f = ma_tep(inf["bai"]) + ".png"
            out_png = os.path.join(THU_ANH, ten_f)
            pil_q = pil_img.quantize(colors=256)
            pil_q.save(out_png, format="PNG", optimize=True)
            kb = max(1, round(os.path.getsize(out_png) / 1024))
            kq[inf["bai"]] = (w, h, kb)
        doc.close()
        return kq


def tao_the_anh(cac_bai=None, lop=None, ep_tao_lai=False, in_ra=print):
    """Tạo / cập nhật ảnh thẻ điện thoại cho các bài được chỉ định (mặc định: toàn bộ lớp 10, 11, 12 có kiến thức)."""
    import kho_kien_thuc
    pdflatex_bin = tim_pdflatex()
    if not pdflatex_bin:
        raise RuntimeError("Không tìm thấy pdflatex để xuất thẻ ảnh kiến thức.")
    id_map = tai_id_map()
    ds_all = kho_kien_thuc.cac_bai(id_map)
    if cac_bai:
        muc_tieu = [b for b in cac_bai if b in ds_all]
    elif lop:
        muc_tieu = [b for b, x in ds_all.items() if int(x["lop"]) == int(lop)]
    else:
        muc_tieu = [b for b, x in ds_all.items() if int(x["lop"]) in (10, 11, 12)]

    tt = cau_hinh().get("thong_tin_de", {})
    gv = (tt.get("giao_vien") or "Thầy Vũ Tiến Lực").strip()
    truong = (tt.get("truong") or "THPT Nguyễn Hữu Cảnh").strip()
    truong = re.sub(r"(?i)^trường\s+", "", truong).strip()

    bang_hash = _doc_hash()
    can_lam = []
    da_co = 0
    for b in muc_tieu:
        inf = tach_noi_dung_bai(b, id_map)
        if not inf.get("co_nd"):
            continue
        h = _ma_bam_bai(inf, gv, truong)
        p_png = os.path.join(THU_ANH, ma_tep(b) + ".png")
        cu = bang_hash.get(b) or {}
        if not ep_tao_lai and cu.get("hash") == h and os.path.exists(p_png):
            da_co += 1
            continue
        inf["_hash"] = h
        can_lam.append(inf)

    moi = 0
    if can_lam:
        in_ra(f"📱 Đang kết xuất {len(can_lam)} thẻ ảnh điện thoại (đã có sẵn {da_co} thẻ không đổi)…")
        # Chạy theo từng lô 25 bài để nhanh & ổn định bộ nhớ
        for idx in range(0, len(can_lam), 25):
            lo = can_lam[idx:idx + 25]
            kq = _bien_dich_lo(lo, gv, truong, pdflatex_bin, in_ra)
            for inf in lo:
                b = inf["bai"]
                if b in kq:
                    w, h_px, kb = kq[b]
                    bang_hash[b] = {"hash": inf["_hash"], "w": w, "h": h_px, "kb": kb,
                                    "cap_nhat": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
                    moi += 1
        _luu_hash(bang_hash)
        in_ra(f"   ✓ Đã xuất xong {moi}/{len(can_lam)} thẻ ảnh mới vào site/so-tay/anh/.")
    return {"moi": moi, "giu_nguyen": da_co, "tong": moi + da_co}


def _tex_sang_html_nhanh(s):
    """Chuyển cấu trúc danh sách/in đậm cơ bản của LaTeX sang HTML để MathJax hiển thị phần công thức $...$."""
    s = (s or "").strip()
    if not s:
        return ""
    # Bảo vệ công thức $...$ khỏi thay thế HTML
    kho_math = []
    def _cat_math(m):
        kho_math.append(m.group(0))
        return f"@@MATH_{len(kho_math) - 1}@@"
    s = re.sub(r"\$\$.*?\$\$|\$[^$]+\$", _cat_math, s, flags=re.S)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = s.replace(r"\&amp;", "&amp;").replace(r"\%", "%")
    # Xử lý \textbf, \textit, \underline
    for _ in range(3):
        s = re.sub(r"\\textbf\{([^{}]*)\}", r"<strong>\1</strong>", s)
        s = re.sub(r"\\textit\{([^{}]*)\}", r"<em>\1</em>", s)
        s = re.sub(r"\\emph\{([^{}]*)\}", r"<em>\1</em>", s)
    s = s.replace(r"\begin{itemize}", "<ul>").replace(r"\end{itemize}", "</ul>")
    s = s.replace(r"\begin{enumerate}", "<ol>").replace(r"\end{enumerate}", "</ol>")
    # Đổi \item thành <li>
    lines = []
    in_li = False
    for dong in s.splitlines():
        d = dong.strip()
        if not d:
            continue
        if d in ("<ul>", "<ol>"):
            lines.append(d)
        elif d in ("</ul>", "</ol>"):
            if in_li:
                lines.append("</li>")
                in_li = False
            lines.append(d)
        elif d.startswith(r"\item"):
            if in_li:
                lines.append("</li>")
            nd_item = re.sub(r"^\\item\s*(?:\[[^\]]*\])?\s*", "", d)
            lines.append("<li>" + nd_item)
            in_li = True
        else:
            lines.append(d + "<br>")
    if in_li:
        lines.append("</li>")
    kq = "\n".join(lines)
    kq = re.sub(r"\\par\b|\\smallskip\b|\\medskip\b|\\bigskip\b|\\noindent\b|\\centering\b", " ", kq)
    kq = re.sub(r"\\\\(?:\[[^\]]*\])?", "<br>", kq)
    kq = re.sub(r"\\quad\b|\\qquad\b", " &nbsp; ", kq)
    def _tra_math(m):
        raw_m = kho_math[int(m.group(1))]
        # MathJax hỗ trợ \boxed, \dfrac, \overrightarrow; đổi \vv của esvect sang \overrightarrow
        raw_m = re.sub(r"\\vv\b", r"\\overrightarrow", raw_m)
        return raw_m
    kq = re.sub(r"@@MATH_(\d+)@@", _tra_math, kq)
    return kq


TRANG_SO_TAY_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Sổ tay Kiến thức trọng tâm &amp; Mẹo nhớ Toán 10 · 11 · 12 — Thầy Vũ Tiến Lực</title>
<style>
:root {
  --bg: #f1f5f9;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --text: #0f172a;
  --muted: #64748b;
  --border: #e2e8f0;
  --primary: #1e40af;
  --primary-2: #2563eb;
  --primary-soft: #dbeafe;
  --amber-bg: #fffbeb;
  --amber-border: #f59e0b;
  --amber-text: #92400e;
  --ok: #059669;
  --shadow: 0 2px 8px rgb(15 23 42 / .06), 0 8px 24px rgb(15 23 42 / .06);
  --target-size: 36px;
}
@media (pointer: coarse) {
  :root { --target-size: 44px; }
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1e293b;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --border: #334155;
    --primary: #60a5fa;
    --primary-2: #3b82f6;
    --primary-soft: #1e3a8a66;
    --amber-bg: #451a0366;
    --amber-border: #d97706;
    --amber-text: #fde68a;
    --shadow: 0 4px 20px rgb(0 0 0 / .4);
  }
}
* { box-sizing: border-box; }
html { scroll-padding-bottom: calc(4.5rem + env(safe-area-inset-bottom, 0px)); }
body {
  margin: 0;
  font: 15.5px/1.55 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  overflow-wrap: break-word;
}
h1, h2, h3 { text-wrap: balance; margin: 0; }
img { max-inline-size: 100%; block-size: auto; display: block; }
:where(button, select, input, a.btn) {
  min-block-size: var(--target-size);
  font: inherit;
}
.hero {
  background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 55%, #0d9488 100%);
  color: #fff;
  padding: max(18px, env(safe-area-inset-top, 0px)) 16px 22px;
}
.hero-in {
  max-width: 1180px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.hero-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}
.back-home {
  color: #fff;
  text-decoration: none;
  font-weight: 600;
  font-size: 14px;
  background: rgb(255 255 255 / .16);
  padding: 7px 13px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.back-home:hover { background: rgb(255 255 255 / .26); }
.hero h1 { font-size: clamp(20px, 4.5vw, 28px); font-weight: 800; letter-spacing: -0.01em; }
.hero p { margin: 0; color: rgb(255 255 255 / .9); font-size: 14.5px; }
.toolbar-wrap {
  position: sticky;
  top: 0;
  z-index: 20;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  box-shadow: 0 4px 12px rgb(15 23 42 / .05);
}
.toolbar {
  max-width: 1180px;
  margin: 0 auto;
  padding: 10px 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.row-lop {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
}
.tab-lop {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-weight: 700;
  padding: 7px 16px;
  border-radius: 999px;
  cursor: pointer;
  transition: background .15s, color .15s, border-color .15s;
}
.tab-lop[aria-pressed="true"] {
  background: var(--primary-2);
  border-color: var(--primary-2);
  color: #fff;
}
.search-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.search-box {
  flex: 1 1 230px;
  position: relative;
  min-inline-size: 0;
}
.search-box input {
  width: 100%;
  padding: 9px 14px 9px 38px;
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
  color: var(--text);
  font-size: 15px;
}
.search-box .ico {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
}
.sel-chuong {
  flex: 0 1 280px;
  min-inline-size: 0;
  max-width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
  color: var(--text);
  font-weight: 600;
}
.main {
  max-width: 1180px;
  margin: 0 auto;
  padding: 18px 16px 64px;
}
.chuong-block { margin-bottom: 28px; }
.chuong-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  margin: 0 0 12px;
  padding-bottom: 6px;
  border-bottom: 2px solid var(--border);
}
.chuong-head h2 { font-size: 18px; color: var(--primary); }
.chuong-head span { font-size: 13px; color: var(--muted); font-weight: 600; }
.grid-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 310px), 1fr));
  gap: 16px;
}
article.k-card {
  container-type: inline-size;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: transform .15s ease, box-shadow .15s ease;
}
article.k-card:hover { transform: translateY(-2px); }
.k-thumb {
  background: var(--surface-2);
  padding: 10px 10px 4px;
  cursor: pointer;
  position: relative;
}
.k-thumb img {
  width: 100%;
  border-radius: 12px;
  border: 1px solid var(--border);
  box-shadow: 0 2px 10px rgb(0 0 0 / .06);
}
.k-zoom {
  position: absolute;
  right: 18px;
  top: 18px;
  background: rgb(15 23 42 / .75);
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  padding: 4px 9px;
  border-radius: 999px;
  backdrop-filter: blur(4px);
}
.k-head { padding: 10px 14px 4px; }
.k-head .badge {
  display: inline-block;
  font-size: 11.5px;
  font-weight: 800;
  color: var(--primary);
  background: var(--primary-soft);
  padding: 2px 8px;
  border-radius: 6px;
  margin-bottom: 4px;
}
.k-head h3 { font-size: 16px; line-height: 1.35; }
.k-meta {
  padding: 2px 14px 10px;
  font-size: 13px;
  color: var(--muted);
}
article.k-card footer {
  margin-top: auto;
  padding: 10px 14px 14px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  border-top: 1px solid var(--border);
}
.btn {
  flex: 1 1 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 12px;
  border-radius: 11px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-weight: 700;
  font-size: 13.5px;
  text-decoration: none;
  cursor: pointer;
}
.btn.pri {
  background: var(--primary-2);
  border-color: var(--primary-2);
  color: #fff;
}
.btn.share {
  background: #0d9488;
  border-color: #0d9488;
  color: #fff;
}
/* Modal xem thẻ điện thoại toàn màn hình */
dialog#dlg {
  border: 0;
  padding: 0;
  margin: auto;
  max-width: min(96vw, 540px);
  max-height: 94dvh;
  width: 100%;
  border-radius: 20px;
  background: var(--surface);
  color: var(--text);
  box-shadow: 0 24px 70px rgb(0 0 0 / .45);
}
dialog#dlg::backdrop {
  background: rgb(15 23 42 / .72);
  backdrop-filter: blur(4px);
}
.dlg-in {
  display: flex;
  flex-direction: column;
  max-height: 94dvh;
}
.dlg-top {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 14px;
  border-bottom: 1px solid var(--border);
}
.dlg-top h3 { flex: 1; font-size: 15.5px; min-inline-size: 0; }
.dlg-close {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  border-radius: 10px;
  padding: 6px 12px;
  font-weight: 700;
  cursor: pointer;
}
.dlg-body {
  overflow-y: auto;
  padding: 12px;
  flex: 1;
}
.dlg-body img {
  width: 100%;
  border-radius: 14px;
  border: 1px solid var(--border);
}
.pp-box {
  margin-top: 14px;
  border-top: 1px dashed var(--border);
  padding-top: 12px;
}
.pp-box summary {
  cursor: pointer;
  font-weight: 800;
  color: var(--primary);
  padding: 6px 0;
}
.pp-item {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 10px 12px;
  margin-top: 8px;
  font-size: 14.5px;
}
.pp-item h4 { margin: 0 0 4px; color: var(--primary); font-size: 14.5px; }
.pp-item ol, .pp-item ul { margin: 4px 0; padding-left: 20px; }
.dlg-foot {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  padding: 10px 14px max(12px, env(safe-area-inset-bottom, 0px));
  border-top: 1px solid var(--border);
  background: var(--surface);
}
.toast {
  position: fixed;
  left: 50%;
  bottom: max(20px, env(safe-area-inset-bottom, 0px));
  transform: translateX(-50%);
  background: #0f172a;
  color: #fff;
  padding: 10px 16px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 600;
  opacity: 0;
  pointer-events: none;
  transition: opacity .2s;
  z-index: 999;
}
.toast.on { opacity: 1; }
.empty { text-align: center; padding: 48px 16px; color: var(--muted); }
</style>
<script>
window.MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\(', '\\)']], displayMath: [['$$', '$$'], ['\\[', '\\]']] },
  svg: { fontCache: 'global' },
  startup: { typeset: false }
};
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
</head>
<body>
<header class="hero">
  <div class="hero-in">
    <div class="hero-top">
      <a class="back-home" href="/">← Trang chủ học tập</a>
      <span style="font-size:13px;opacity:.9" id="cap-nhat-luc">Bộ sách Kết nối tri thức với cuộc sống</span>
    </div>
    <h1>📱 Sổ tay Kiến thức trọng tâm &amp; Mẹo nhớ Toán THPT</h1>
    <p>Thẻ công thức đóng khung vừa khít màn hình điện thoại — bấm <b>Tải ảnh</b> hoặc <b>Gửi Zalo</b> để lưu ôn bài mọi lúc mọi nơi.</p>
  </div>
</header>

<div class="toolbar-wrap">
  <div class="toolbar">
    <div class="row-lop" id="tabs-lop" role="group" aria-label="Chọn khối lớp"></div>
    <div class="search-row">
      <div class="search-box">
        <span class="ico" aria-hidden="true">🔍</span>
        <input id="q" type="search" placeholder="Tìm nhanh bài học, công thức, mẹo nhớ (vd: elip, đạo hàm, xác suất, bayes…)" aria-label="Tìm bài học">
      </div>
      <select id="chon-chuong" class="sel-chuong" aria-label="Lọc theo chương">
        <option value="">Tất cả các chương</option>
      </select>
    </div>
  </div>
</div>

<main class="main" id="ds-ung"></main>

<dialog id="dlg" aria-labelledby="dlg-title">
  <div class="dlg-in">
    <div class="dlg-top">
      <button class="dlg-close" id="dlg-prev" aria-label="Bài trước" title="Bài trước">◀</button>
      <h3 id="dlg-title">Chi tiết bài học</h3>
      <button class="dlg-close" id="dlg-next" aria-label="Bài tiếp theo" title="Bài tiếp theo">▶</button>
      <button class="dlg-close" id="dlg-dong" aria-label="Đóng">✕</button>
    </div>
    <div class="dlg-body" id="dlg-body"></div>
    <div class="dlg-foot" id="dlg-foot"></div>
  </div>
</dialog>

<div class="toast" id="toast" role="status"></div>

<script>
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const boDau = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[đĐ]/g, 'd').toLowerCase();
const slugFile = s => boDau(s).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const toast = msg => { const t = $('toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(toast._t); toast._t = setTimeout(() => t.classList.remove('on'), 2000); };

let DATA = { bai: [], cap_nhat: '' };
let st = { lop: 10, chuong: '', q: '' };
let curList = [], curIdx = -1;

async function chiaSeAnh(b) {
  const urlAnh = new URL(b.anh, location.href).href;
  const linkBai = `${location.origin}/so-tay/?bai=${encodeURIComponent(b.ma_tep)}`;
  const tenTep = `Toan${b.lop}-Bai${b.so_bai}-${slugFile(b.ten_bai)}.png`;
  if (navigator.canShare) {
    try {
      const r = await fetch(urlAnh);
      const blob = await r.blob();
      const file = new File([blob], tenTep, { type: 'image/png' });
      if (navigator.canShare({ files: [file] })) {
        await navigator.share({
          title: `Toán ${b.lop} – Bài ${b.so_bai}: ${b.ten_bai}`,
          text: `📱 Kiến thức trọng tâm & Mẹo nhớ Toán ${b.lop} – ${b.ten_bai}`,
          files: [file]
        });
        return;
      }
    } catch (e) {
      if (e && e.name === 'AbortError') return;
    }
  }
  try {
    await navigator.clipboard.writeText(linkBai);
    toast('✓ Đã chép link thẻ bài học để gửi Zalo / Messenger!');
  } catch (_) {
    prompt('Chép đường link thẻ bài học:', linkBai);
  }
}

function renderTabs(lops) {
  $('tabs-lop').innerHTML = lops.map(l =>
    `<button type="button" class="tab-lop" data-lop="${l}" aria-pressed="${st.lop === l}">📘 Toán ${l} (${DATA.bai.filter(x => x.lop === l).length} bài)</button>`
  ).join('') + `<button type="button" class="tab-lop" data-lop="0" aria-pressed="${st.lop === 0}">Tất cả (${DATA.bai.length})</button>`;
  $('tabs-lop').querySelectorAll('button').forEach(btn => btn.onclick = () => {
    st.lop = +btn.dataset.lop;
    st.chuong = '';
    const u = new URL(location.href);
    if (st.lop) u.searchParams.set('lop', st.lop); else u.searchParams.delete('lop');
    u.searchParams.delete('bai');
    history.replaceState(null, '', u);
    renderTabs(lops);
    renderChuongSelect();
    renderGrid();
  });
}

function renderChuongSelect() {
  const ds = DATA.bai.filter(x => !st.lop || x.lop === st.lop);
  const mapC = new Map();
  ds.forEach(x => { if (!mapC.has(x.chuong)) mapC.set(x.chuong, `Toán ${x.lop} · ${x.ten_chuong}`); });
  $('chon-chuong').innerHTML = `<option value="">Tất cả chương (${mapC.size} chương)</option>` +
    [...mapC.entries()].map(([k, v]) => `<option value="${esc(k)}" ${st.chuong === k ? 'selected' : ''}>${esc(v)}</option>`).join('');
}

function locBai() {
  const tk = boDau(st.q).split(/\s+/).filter(Boolean);
  return DATA.bai.filter(x => {
    if (st.lop && x.lop !== st.lop) return false;
    if (st.chuong && x.chuong !== st.chuong) return false;
    if (tk.length) {
      const hay = boDau(`${x.ten_bai} ${x.ten_chuong} ${x.tim_kiem || ''}`);
      if (!tk.every(w => hay.includes(w))) return false;
    }
    return true;
  });
}

function tenTepTai(b) {
  return `Toan${b.lop}-Bai${b.so_bai}-${slugFile(b.ten_bai)}.png`;
}

function renderGrid() {
  curList = locBai();
  if (!curList.length) {
    $('ds-ung').innerHTML = `<div class="empty"><h3>Không tìm thấy bài phù hợp</h3><p>Hãy thử từ khoá khác hoặc chọn "Tất cả chương".</p></div>`;
    return;
  }
  const nhom = new Map();
  curList.forEach((b, idx) => {
    b._idx = idx;
    const key = `${b.lop}|${b.chuong}`;
    if (!nhom.has(key)) nhom.set(key, { lop: b.lop, ten_chuong: b.ten_chuong, ds: [] });
    nhom.get(key).ds.push(b);
  });
  let html = '';
  for (const [, g] of nhom) {
    html += `<section class="chuong-block"><div class="chuong-head"><h2>Toán ${g.lop} — ${esc(g.ten_chuong)}</h2><span>${g.ds.length} bài học</span></div><div class="grid-cards">`;
    for (const b of g.ds) {
      const tieu = /^bài\s*\d/i.test(b.ten_bai) ? b.ten_bai : `Bài ${b.so_bai}. ${b.ten_bai}`;
      html += `<article class="k-card">
        <div class="k-thumb" data-open="${b._idx}" role="button" tabindex="0" aria-label="Phóng to thẻ ${esc(tieu)}">
          <img src="${esc(b.anh)}" alt="Thẻ kiến thức ${esc(tieu)}" loading="lazy" width="${b.w || 1000}" height="${b.h || 1600}">
          <span class="k-zoom">🔍 Chạm xem lớn</span>
        </div>
        <div class="k-head">
          <span class="badge">TOÁN ${b.lop} · KẾT NỐI TRI THỨC</span>
          <h3>${esc(tieu)}</h3>
        </div>
        <div class="k-meta">💡 Có mẹo nhớ nhanh · 🎯 ${b.so_dang} dạng toán (${b.kb || '~120'} KB)</div>
        <footer>
          <a class="btn pri" href="${esc(b.anh)}" download="${esc(tenTepTai(b))}">📥 Tải ảnh</a>
          <button type="button" class="btn share" data-share="${b._idx}">📤 Gửi Zalo</button>
          <button type="button" class="btn" data-open="${b._idx}">📖 Các dạng</button>
        </footer>
      </article>`;
    }
    html += `</div></section>`;
  }
  $('ds-ung').innerHTML = html;
  $('ds-ung').querySelectorAll('[data-open]').forEach(el => {
    el.onclick = () => moModal(+el.dataset.open);
    el.onkeydown = ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); moModal(+el.dataset.open); } };
  });
  $('ds-ung').querySelectorAll('[data-share]').forEach(el => {
    el.onclick = () => chiaSeAnh(curList[+el.dataset.share]);
  });
}

function moModal(idx) {
  if (idx < 0 || idx >= curList.length) return;
  curIdx = idx;
  const b = curList[idx];
  const tieu = /^bài\s*\d/i.test(b.ten_bai) ? b.ten_bai : `Bài ${b.so_bai}. ${b.ten_bai}`;
  $('dlg-title').textContent = `Toán ${b.lop} · ${tieu}`;
  $('dlg-prev').disabled = idx <= 0;
  $('dlg-next').disabled = idx >= curList.length - 1;

  let ppHtml = '';
  if (b.phuong_phap && b.phuong_phap.length) {
    ppHtml = `<details class="pp-box" open><summary>🎯 Phương pháp giải ${b.phuong_phap.length} dạng toán trong bài</summary>` +
      b.phuong_phap.map(d => `<div class="pp-item"><h4>Dạng ${d.so}. ${esc(d.ten)}</h4><div>${d.html || '<em>Xem trên thẻ kiến thức</em>'}</div></div>`).join('') +
      `</details>`;
  }
  $('dlg-body').innerHTML = `<img src="${esc(b.anh)}" alt="Thẻ kiến thức ${esc(tieu)}">${ppHtml}`;
  $('dlg-foot').innerHTML = `
    <a class="btn pri" href="${esc(b.anh)}" download="${esc(tenTepTai(b))}">📥 Tải ảnh về điện thoại</a>
    <button type="button" class="btn share" id="dlg-share">📤 Gửi qua Zalo / Chia sẻ</button>
  `;
  $('dlg-share').onclick = () => chiaSeAnh(b);
  const dlg = $('dlg');
  if (!dlg.open) dlg.showModal();
  $('dlg-body').scrollTop = 0;
  if (window.MathJax && MathJax.typesetPromise) {
    MathJax.typesetPromise([$('dlg-body')]).catch(() => {});
  }
  const u = new URL(location.href);
  u.searchParams.set('bai', b.ma_tep);
  history.replaceState(null, '', u);
}

$('dlg-dong').onclick = () => { $('dlg').close(); };
$('dlg').onclick = e => { if (e.target === $('dlg')) $('dlg').close(); };
$('dlg-prev').onclick = () => moModal(curIdx - 1);
$('dlg-next').onclick = () => moModal(curIdx + 1);
document.addEventListener('keydown', e => {
  if (!$('dlg').open) return;
  if (e.key === 'ArrowLeft') moModal(curIdx - 1);
  if (e.key === 'ArrowRight') moModal(curIdx + 1);
});
$('q').oninput = e => { st.q = e.target.value.trim(); renderGrid(); };
$('chon-chuong').onchange = e => { st.chuong = e.target.value; renderGrid(); };

fetch('du-lieu.json?v=' + Date.now(), { cache: 'no-store' })
  .then(r => r.json())
  .then(d => {
    DATA = d;
    if (d.cap_nhat) $('cap-nhat-luc').textContent = 'Cập nhật: ' + d.cap_nhat;
    const lops = [...new Set(d.bai.map(x => x.lop))].sort((a, b) => a - b);
    const params = new URLSearchParams(location.search);
    const qLop = +params.get('lop');
    const qBai = params.get('bai');
    if (qLop && lops.includes(qLop)) st.lop = qLop;
    else if (lops.includes(10)) st.lop = 10;
    else if (lops.length) st.lop = lops[0];
    if (qBai) {
      const found = d.bai.find(x => x.ma_tep === qBai);
      if (found) st.lop = found.lop;
    }
    renderTabs(lops);
    renderChuongSelect();
    renderGrid();
    if (qBai) {
      const i = curList.findIndex(x => x.ma_tep === qBai);
      if (i >= 0) moModal(i);
    }
  })
  .catch(() => {
    $('ds-ung').innerHTML = '<div class="empty"><h3>Chưa tải được dữ liệu sổ tay</h3></div>';
  });
</script>
</body>
</html>
"""


def ghi_trang_so_tay(in_ra=print):
    """Sinh du-lieu.json + index.html cho trang /so-tay/ từ các bài đã có kiến thức & thẻ ảnh."""
    import kho_kien_thuc
    os.makedirs(THU_SITE_SOTAY, exist_ok=True)
    os.makedirs(THU_ANH, exist_ok=True)
    id_map = tai_id_map()
    bang_hash = _doc_hash()
    ds_bai = []
    for l in (10, 11, 12):
        for r in kho_kien_thuc.danh_sach(l):
            b = r["bai"]
            mf = ma_tep(b)
            p_png = os.path.join(THU_ANH, mf + ".png")
            if not os.path.exists(p_png):
                continue
            inf = tach_noi_dung_bai(b, id_map)
            if not inf.get("co_nd"):
                continue
            meta = bang_hash.get(b) or {}
            v_tag = (meta.get("hash") or "")[:8] or str(int(os.path.getmtime(p_png)))
            tu_khoa = re.sub(r"\\[a-zA-Z]+|[{}$_^]", " ", inf["kien_thuc"] + " " + inf["meo_nho"])
            tu_khoa = " ".join(tu_khoa.split())[:500]
            ds_bai.append({
                "bai": b,
                "ma_tep": mf,
                "lop": l,
                "chuong": inf["chuong"],
                "ten_chuong": inf["ten_chuong"],
                "so_bai": inf["so_bai"],
                "ten_bai": inf["ten_bai"],
                "anh": f"anh/{mf}.png?v={v_tag}",
                "w": meta.get("w") or 990,
                "h": meta.get("h") or 1650,
                "kb": meta.get("kb") or max(1, round(os.path.getsize(p_png) / 1024)),
                "so_dang": len(inf["phuong_phap"]),
                "tim_kiem": tu_khoa,
                "phuong_phap": [
                    {"so": d["so"], "ten": d["ten"], "html": _tex_sang_html_nhanh(d["nd"])}
                    for d in inf["phuong_phap"] if d["nd"]
                ],
            })
    du_lieu = {
        "cap_nhat": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "tong_bai": len(ds_bai),
        "bai": ds_bai,
    }
    open(os.path.join(THU_SITE_SOTAY, "du-lieu.json"), "w", encoding="utf-8").write(
        json.dumps(du_lieu, ensure_ascii=False, separators=(",", ":")))
    open(os.path.join(THU_SITE_SOTAY, "index.html"), "w", encoding="utf-8").write(TRANG_SO_TAY_HTML)
    in_ra(f"🌐 Đã cập nhật trang web /so-tay/ ({len(ds_bai)} bài có thẻ ảnh điện thoại).")
    return du_lieu


def cap_nhat_site(cac_bai=None, lop=None, ep_tao_lai=False, in_ra=print):
    """Kết xuất ảnh thẻ mới/thay đổi + ghi trang /so-tay/ hoàn chỉnh."""
    kq_anh = tao_the_anh(cac_bai=cac_bai, lop=lop, ep_tao_lai=ep_tao_lai, in_ra=in_ra)
    dl = ghi_trang_so_tay(in_ra=in_ra)
    return {"anh": kq_anh, "tong_bai_web": dl["tong_bai"]}


def dong_goi_zip(lop=None, chuong=None):
    """Đóng gói toàn bộ thẻ ảnh PNG theo lớp hoặc chương thành bytes .zip để thầy tải 1 lần gửi học sinh."""
    import kho_kien_thuc
    buf = io.BytesIO()
    lops = [int(lop)] if lop else [10, 11, 12]
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for l in lops:
            for r in kho_kien_thuc.danh_sach(l):
                if chuong and r["chuong"] != chuong:
                    continue
                mf = ma_tep(r["bai"])
                p_png = os.path.join(THU_ANH, mf + ".png")
                if not os.path.exists(p_png):
                    continue
                ten_sach = re.sub(r'[\\/:*?"<>|]+', "-", f"Toan{l}/{r['chuong']}_{r['ten_chuong']}/Bai{r['so_bai']:02d}_{r['ten_bai']}.png")
                zf.write(p_png, arcname=ten_sach)
    return buf.getvalue()


if __name__ == "__main__":
    import sys
    ep = "--lai" in sys.argv
    cap_nhat_site(ep_tao_lai=ep)
