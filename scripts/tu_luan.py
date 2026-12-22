# -*- coding: utf-8 -*-
"""✍️ LUYỆN TẬP TỰ LUẬN — AI sinh / gõ lại đề (kèm TikZ, ảnh, PDF) → xem trước, xoá câu → PDF có dòng kẻ theo mức học sinh
→ lưu vào kho riêng (du-lieu/tu_luan/kho.json) để lấy lại.

Định dạng AI trả về (JSON):
{"ten":"…","lop":10,"bai":"…","muc":"yeu|tb|kha|gioi",
 "cau":[{"de":"nội dung LaTeX","hinh":"\\begin{tikzpicture}…\\end{tikzpicture}" (có thể rỗng),
         "so_buoc":3,"dap_so":"…","loi_giai":"…"}]}
"""
import hashlib, json, os, re, shutil, subprocess, tempfile, time

MUC = {"yeu": ("Yếu", 2.2, 0.85), "tb": ("Trung bình", 1.6, 0.75), "kha": ("Khá", 1.2, 0.70), "gioi": ("Giỏi", 0.8, 0.65)}
#         tên hiển thị, hệ số dòng kẻ / bước giải, khoảng cách dòng (cm)


PHAN = {"co_ban": ("CƠ BẢN", "nhận biết, thông hiểu"), "van_dung": ("VẬN DỤNG", "áp dụng kiến thức vào bài toán"),
        "thuc_te": ("TOÁN THỰC TẾ", "vận dụng mô hình hoá tình huống đời sống"), "nang_cao": ("NÂNG CAO", "vận dụng cao")}
LA_MA = ["I", "II", "III", "IV", "V", "VI"]


def _goc():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _so_dollar_le(t):
    return len(re.findall(r"(?<!\\)\$", t or "")) % 2


def kiem_tra(dl):
    """→ (loi, canh_bao); lỗi chỉ ra đúng số câu."""
    loi, cb = [], []
    cs = dl.get("cau") if isinstance(dl, dict) else None
    if not isinstance(cs, list) or not cs:
        return ["Chưa có câu nào (khoá \"cau\" phải là danh sách)."], cb
    for i, c in enumerate(cs, 1):
        if not isinstance(c, dict) or not str(c.get("de") or "").strip():
            loi.append(f"Câu {i}: thiếu nội dung \"de\"."); continue
        if _so_dollar_le(c["de"]):
            loi.append(f"Câu {i}: số dấu $ trong đề bị lẻ (thiếu hoặc thừa một dấu $).")
        h = str(c.get("hinh") or "")
        if h.strip():
            if h.count("\\begin{tikzpicture}") != h.count("\\end{tikzpicture}") or "\\begin{tikzpicture}" not in h:
                loi.append(f"Câu {i}: mã hình phải là một khối \\begin{{tikzpicture}} … \\end{{tikzpicture}} đầy đủ.")
            if h.count("{") != h.count("}"):
                loi.append(f"Câu {i}: mã hình có số dấu {{ }} không khớp.")
        if c.get("so_buoc") not in (None, "") and not str(c["so_buoc"]).isdigit():
            cb.append(f"Câu {i}: so_buoc nên là số nguyên (tạm dùng 3).")
        if _so_dollar_le(" ".join(map(str, c.get("goi_y") or [])) if isinstance(c.get("goi_y"), list) else ""):
            loi.append(f"Câu {i}: số dấu $ trong gợi ý bị lẻ.")
        g = _chuan_gv(c)
        for nhan, ds in (("lời giải ghi tắt", g["giai_tat"]), ("nhận xét", [g["nhan_xet"]]), ("mở rộng", g["mo_rong"]), ("câu hỏi khác", [y for x in g["cau_khac"] for y in (x["de"], x["dap_so"])])):
            if any(_so_dollar_le(x) for x in ds):
                cb.append(f"Câu {i}: số dấu $ trong phần {nhan} bị lẻ (PDF giáo viên / Beamer có thể lỗi).")
        if len(str(c["de"])) < 12:
            cb.append(f"Câu {i}: đề rất ngắn, thầy xem lại.")
    for j, k in enumerate(dl.get("kien_thuc") or [], 1) if isinstance(dl, dict) and isinstance(dl.get("kien_thuc"), list) else []:
        if _so_dollar_le(str(k)):
            loi.append(f"Kiến thức {j}: số dấu $ bị lẻ.")
    return loi, cb


def _pt(s):
    """Dấu % chưa thoát trong câu chữ AI viết sẽ nuốt mất phần còn lại của dòng → thoát."""
    return re.sub(r"(?<!\\)%", r"\\%", s or "")


def chuan(dl):
    ra = {"ten": str(dl.get("ten") or "Luyện tập tự luận").strip(), "lop": dl.get("lop"), "bai": str(dl.get("bai") or "").strip(),
          "muc": dl.get("muc") if dl.get("muc") in MUC else "tb", "cau": [],
          "kien_thuc": [_pt(str(x).strip()) for x in (dl.get("kien_thuc") or []) if str(x).strip()][:10] if isinstance(dl.get("kien_thuc"), list) else []}
    for c in dl.get("cau") or []:
        sb = str(c.get("so_buoc") or "").strip()
        ra["cau"].append({"de": _pt(str(c.get("de") or "").strip()), "hinh": str(c.get("hinh") or "").strip(),
                          "phan": str(c.get("phan") or "").strip() if str(c.get("phan") or "").strip() in PHAN else "",
                          "dong": int(c.get("dong")) if str(c.get("dong") if c.get("dong") is not None else "").strip().isdigit() and 0 <= int(c.get("dong")) <= 40 else "",
                          "do_kho": int(c.get("do_kho")) if str(c.get("do_kho") or "").isdigit() and 1 <= int(c.get("do_kho")) <= 5 else 0,
                          "so_buoc": int(sb) if sb.isdigit() and 1 <= int(sb) <= 12 else 3,
                          "dap_so": _pt(str(c.get("dap_so") or "").strip()), "loi_giai": _pt(str(c.get("loi_giai") or "").strip()),
                          "goi_y": [_pt(str(x).strip()) for x in (c.get("goi_y") or []) if str(x).strip()][:3] if isinstance(c.get("goi_y"), list) else [],
                          "loi_sai": _pt(str(c.get("loi_sai") or "").strip()), "rubric": str(c.get("rubric") or "").strip(), **_chuan_gv(c)})
    return ra


def _ds_chu(v, toi_da):
    """Chuỗi hoặc danh sách → danh sách chuỗi đã gọn."""
    v = v if isinstance(v, list) else [v] if isinstance(v, str) else []
    return [str(x).strip() for x in v if isinstance(x, (str, int, float)) and str(x).strip()][:toi_da]


def _chuan_gv(c):
    """Phần dành cho giáo viên (PDF giảng dạy) + lời giải ghi tắt (Beamer)."""
    khac = []
    for x in (c.get("cau_khac") if isinstance(c.get("cau_khac"), list) else []):
        x = x if isinstance(x, dict) else {"de": x}
        if str(x.get("de") or "").strip():
            khac.append({"de": str(x["de"]).strip(), "dap_so": str(x.get("dap_so") or "").strip()})
    return {"giai_tat": _ds_chu(c.get("giai_tat"), 10), "nhan_xet": str(c.get("nhan_xet") or "").strip(),
            "mo_rong": _ds_chu(c.get("mo_rong"), 4), "cau_khac": khac[:5]}


def co_phan_gv(c):
    return bool(c.get("nhan_xet") or c.get("mo_rong") or c.get("cau_khac"))


def tron_bo_sung(dl, bs):
    """Ghép {"bo_sung":[{"cau":1,"giai_tat":[…],"nhan_xet":"…","mo_rong":[…],"cau_khac":[…]}]} vào đúng câu; không đụng đề / lời giải."""
    dl = chuan(dl); n = 0
    for x in (bs.get("bo_sung") if isinstance(bs.get("bo_sung"), list) else []):
        k = str(x.get("cau") or "") if isinstance(x, dict) else ""
        if not k.isdigit() or not 1 <= int(k) <= len(dl["cau"]):
            continue
        moi = {a: b for a, b in _chuan_gv(x).items() if b}
        dl["cau"][int(k) - 1].update(moi); n += bool(moi)
    if not n:
        raise ValueError("Khối bo_sung không khớp câu nào trong phiếu đang mở.")
    return dl


_NH = {"he": 1.0, "ep": False}      # hệ số nhân số dòng kẻ (dùng để tự lấp đầy đúng số trang)


def co_ghi_de(c):
    return str(c.get("dong") if c.get("dong") is not None else "").strip().isdigit()


def so_dong(c, muc, kieu="auto", n_co_dinh=6):
    if co_ghi_de(c):                       # thầy đã nhập số dòng riêng cho câu này
        n = max(0, min(40, int(c["dong"])))
        return min(n, max(2, round(n * _NH["he"]))) if _NH["ep"] else n      # chỉ co số dòng thầy nhập ở nấc ép cuối cùng
    if kieu == "khong":
        return 0
    if kieu == "co_dinh":
        return max(0, min(30, round(int(n_co_dinh) * min(1.0, _NH["he"]))))
    k = {"yeu": 3.0, "tb": 2.4, "kha": 2.0, "gioi": 1.6}.get(muc, 2.4)
    sb = int(c.get("so_buoc") or 3)
    de = c.get("de") or ""
    them = de.count("\\item") * 1.5 + (1 if len(de) > 220 else 0) + (1 if len(de) > 400 else 0)
    return max(2, min(34, round((sb * k + them) * _NH["he"])))


def so_dong_tu_dong(dl, muc, kieu="auto", n_co_dinh=6):
    """Số dòng app tự tính cho từng câu (bỏ qua số thầy đã nhập) — để giao diện hiện làm mặc định."""
    dl = chuan(dl); _NH.update(he=1.0, ep=False)
    return [so_dong({**c, "dong": ""}, muc if muc in MUC else dl["muc"], kieu, n_co_dinh) for c in dl["cau"]]


def _uoc_cao(c):
    """Ước chiều cao (cm) khối đề của một câu đặt trong nửa cột — để giữ chỗ trước khi ngắt trang."""
    de = re.sub(r"\\[a-zA-Z]+|[$\\{}]", "", c.get("de") or "")
    d = (len(de) / 40 + 1 + (c.get("de") or "").count("\\item")) * 0.5
    if c.get("hinh"):
        d += 3.2
    return d + (0.45 * len(c.get("goi_y") or []) if False else 0.5)


def _goi(h):
    g = ""
    if "tkz" in h:
        g += "\\usepackage{tkz-euclide}\n"
    if "axis" in h or "addplot" in h:
        g += "\\usepackage{pgfplots}\\pgfplotsset{compat=1.15}\n"
    return g


def _tx(s):
    return re.sub(r"(?<!\\)([&%#])", r"\\\1", s or "")


def _tien_to(cs, pt=11):
    tat = "\n".join(c.get("hinh") or "" for c in cs)
    return (f"\\documentclass[{pt}pt,a4paper]{{extarticle}}\n\\usepackage[utf8]{{inputenc}}\\usepackage[T5]{{fontenc}}\\usepackage{{lmodern,pifont,qrcode}}\n"
            "\\usepackage{amsmath,amssymb,mathtools,xcolor,multicol,needspace,adjustbox}\\usepackage[shortlabels]{{enumitem}}\\setlist{{itemsep=0pt,topsep=2pt,parsep=0pt,leftmargin=1.6em}}\n"
            "\\usepackage{tikz}\\usetikzlibrary{calc,arrows.meta,angles,quotes,intersections,patterns,positioning,decorations.markings}\n"
            + _goi(tat) + "\\usepackage{fancyhdr}\n")


_SAO = {"bat": False}


def _sao(c, muc):
    """Độ khó bằng ký hiệu ★ (1–5): filled = độ khó, còn lại viền mờ."""
    if not _SAO["bat"]:
        return ""
    k = int(c.get("do_kho") or 0) or {"yeu": 1, "tb": 2, "kha": 3, "gioi": 4}.get(muc, 2)
    k = max(1, min(5, k))
    return ("\\,{\\footnotesize\\textcolor{orange!85!black}{" + "\\ding{72}" * k + "}" + (f"\\textcolor{{black!28}}{{{'\\ding{73}' * (5 - k)}}}" if k < 5 else "") + "}")


def _cau_tex(i, c, muc, kieu, n_co_dinh, khoang, goi_y=True):
    hinh = c.get("hinh") or ""
    de = c["de"]
    if hinh:
        khoi = (f"\\noindent\\begin{{minipage}}[t]{{0.60\\linewidth}}\\vspace{{0pt}}\\textbf{{Câu {i}.}}{_sao(c, muc)} {de}\\end{{minipage}}\\hfill"
                f"\\begin{{minipage}}[t]{{0.37\\linewidth}}\\vspace{{0pt}}\\centering\\begin{{adjustbox}}{{max width=\\linewidth,max height={2.6 if _NH['ep'] else 4.2}cm}}{hinh}\\end{{adjustbox}}\\end{{minipage}}\\par\n")
    else:
        khoi = f"\\noindent\\textbf{{Câu {i}.}}{_sao(c, muc)} {de}\\par\n"
    gy = c.get("goi_y") or []
    gy = gy if (goi_y and muc == "yeu") else gy[:1] if (goi_y and muc == "tb") else []
    if gy:
        khoi += "{\\footnotesize\\itshape\\textcolor{black!70}{" + " \\quad ".join(f"\\textbf{{Gợi ý {j}:}} {g}" for j, g in enumerate(gy, 1)) + "}}\\par\n"
    n = so_dong(c, muc, kieu, n_co_dinh)
    dong = (f"\\vspace{{3pt}}\\nopagebreak\n\\rulesLines{{{n}}}\n") if n else "\\vspace{4pt}\n"
    return "\\Needspace{5\\baselineskip}\n" + khoi + dong + "\\vspace{5pt}\n"


def _o_cap(i, c, muc, goi_y):
    hinh = c.get("hinh") or ""
    t = f"\\textbf{{Câu {i}.}}{_sao(c, muc)} {c['de']}\\par\n"
    if hinh:
        t += f"\\centering\\begin{{adjustbox}}{{max width=0.9\\linewidth,max height=3.4cm}}{hinh}\\end{{adjustbox}}\\par\n"
    gy = c.get("goi_y") or []
    gy = gy if (goi_y and muc == "yeu") else gy[:1] if (goi_y and muc == "tb") else []
    if gy:
        t += "{\\footnotesize\\itshape\\textcolor{black!70}{" + " \\quad ".join(f"\\textbf{{Gợi ý {j}:}} {g}" for j, g in enumerate(gy, 1)) + "}}\\par\n"
    return t


def _cap_tex(i, c1, c2, muc, kieu, n_co_dinh, khoang, goi_y=True):
    """Hai câu cùng dạng: đề đặt cạnh nhau, bên dưới là hai cột dòng kẻ làm bài."""
    n1, n2 = so_dong(c1, muc, kieu, n_co_dinh), so_dong(c2, muc, kieu, n_co_dinh)
    if not co_ghi_de(c1) and not co_ghi_de(c2):
        n1 = n2 = max(n1, n2)
    elif not co_ghi_de(c1):
        n1 = max(n1, n2) if False else n1
    n = max(n1, n2)
    cao = n * khoang + max(_uoc_cao(c1), _uoc_cao(c2)) + 0.3
    ve = lambda a: f"\\begin{{minipage}}[t]{{0.485\\linewidth}}\\vspace{{0pt}}\\raggedright\n{a}\\end{{minipage}}"
    t = f"\\Needspace{{{cao:.1f}cm}}\n\\noindent" + ve(_o_cap(i, c1, muc, goi_y)) + "\\hfill" + ve(_o_cap(i + 1, c2, muc, goi_y)) + "\\par\n"
    if n:
        t += ("\\vspace{3pt}\\nopagebreak\n\\noindent\\begin{minipage}[t]{0.485\\linewidth}\\vspace{0pt}" + (f"\\rulesLines{{{n1}}}" if n1 else "")
              + "\\end{minipage}\\hfill\\begin{minipage}[t]{0.485\\linewidth}\\vspace{0pt}" + (f"\\rulesLines{{{n2}}}" if n2 else "") + "\\end{minipage}\\par\n")
    return t + "\\vspace{5pt}\n"


def tex_hoc_sinh(dl, kieu="auto", n_co_dinh=6, gv="", truong="", tiet_kiem=True, muc=None, goi_y=True, nhan_muc=False, co_dong="nho", dong_giua=False, dien_cuoi=True, song_song=False,
                 co_chu=11, he_so_dong=1.0, kien_thuc=True, them_trang=0, do_kho=False, tieu_de_phan=True, qr_url="", he_n=1.0, khong_chan=False, ep=False):
    _NH.update(he=he_n, ep=ep)
    _SAO["bat"] = bool(do_kho)
    muc = muc or dl["muc"]
    khoang = ({"rong": 1.0, "vua": 0.8, "nho": 0.62}.get(co_dong, 0.62) + (0.06 if muc == "yeu" else 0)) * he_so_dong
    cs = dl["cau"]
    le = "1.3cm" if tiet_kiem else "2.2cm"
    ten = _tx(dl["ten"])
    chan = f"\\fancyfoot[L]{{\\scriptsize Giáo viên: {_tx(gv)}}}" if gv.strip() and not khong_chan else ""
    t = _tien_to(cs, co_chu) + f"\\usepackage[top={'1.3cm' if tiet_kiem else '2cm'},bottom=2.4cm,footskip=0.95cm,left={le},right={le}]{{geometry}}\n"
    t += ("\\pagestyle{fancy}\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}" + chan + ("" if khong_chan else "\\fancyfoot[R]{\\scriptsize Trang \\thepage}") + "\n"
          "\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{2pt}\n"
          f"\\newlength{{\\gapL}}\\setlength{{\\gapL}}{{{khoang:.2f}cm}}\\newcount\\nR\n"
          + ("\\newcommand{\\oneRule}{\\nointerlineskip\\vbox to \\gapL{\\vskip0pt plus 1fil\\hbox to\\linewidth{\\color{black!22}\\leaders\\hbox to 3pt{\\rule{1.4pt}{0.3pt}\\hss}\\hfill}\\vskip0pt plus 1fil{\\color{black!50}\\hrule width\\linewidth height 0.35pt}}\\penalty0}\n"
             if dong_giua else
             "\\newcommand{\\oneRule}{\\nointerlineskip\\vbox to \\gapL{\\vskip0pt plus 1fil{\\color{black!50}\\hrule width\\linewidth height 0.35pt}}\\penalty0}\n")
          + "\\newcommand{\\rulesLines}[1]{\\foreach \\k in {1,...,#1}{\\oneRule}}\n"
          + ("\\newcommand{\\fillRules}{\\par\\ifdim\\pagetotal>2.5cm\\vspace{4pt}{\\footnotesize\\itshape\\color{black!55} Phần viết thêm / nháp\\par}\\nopagebreak\\nR=\\numexpr\\dimexpr\\textheight-\\pagetotal\\relax/\\dimexpr\\gapL\\relax\\relax\\advance\\nR by -2 \\ifnum\\nR>1 " + ("\\noindent\\begin{minipage}[t]{0.485\\linewidth}\\vspace{0pt}\\expandafter\\rulesLines\\expandafter{\\number\\nR}\\end{minipage}\\hfill\\begin{minipage}[t]{0.485\\linewidth}\\vspace{0pt}\\expandafter\\rulesLines\\expandafter{\\number\\nR}\\end{minipage}" if song_song else "\\expandafter\\rulesLines\\expandafter{\\number\\nR}") + "\\fi\\fi}\n" if dien_cuoi else "\\newcommand{\\fillRules}{}\n")
          + "\\begin{document}\n")
    tieu = ((f"{{\\small\\bfseries {_tx(truong)}}}\\\\[1pt]" if truong.strip() else "") + f"{{\\large\\bfseries {ten.upper()}}}")
    if qr_url.strip():
        t += ("\\noindent\\begin{minipage}[c]{0.8\\linewidth}\\centering " + tieu + "\\end{minipage}\\hfill\\begin{minipage}[c]{0.17\\linewidth}\\raggedleft"
              "\\qrcode[height=1.4cm,level=L]{" + qr_url.strip() + "}\\\\[2pt]{\\tiny Quét xem lời giải}\\end{minipage}\\par\\vspace{5pt}\n")
    else:
        t += "\\begin{center}" + tieu + "\\end{center}\\vspace{-4pt}\n"
    t += ("\\noindent Họ và tên: \\dotfill\\ Lớp: \\makebox[2cm]{\\dotfill}\\ Ngày: \\makebox[2.5cm]{\\dotfill}\\par\\vspace{3pt}\\hrule\\vspace{6pt}\n")
    kt = dl.get("kien_thuc") or []
    if kien_thuc and kt:
        t += ("\\noindent\\fcolorbox{blue!35}{blue!4}{\\parbox{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}{\\small\\textbf{KIẾN THỨC TRỌNG TÂM}\\par\\vspace{1pt}"
              "\\begin{itemize}[leftmargin=1.3em,itemsep=0pt,topsep=1pt,parsep=0pt]\n" + "\n".join("\\item " + k for k in kt) + "\n\\end{itemize}}}\\par\\vspace{6pt}\n")
    i = 1
    phan_cu, so_phan = "", 0
    while i <= len(cs):
        ph = cs[i - 1].get("phan") or ""
        if song_song and i < len(cs):
            khoi = _cap_tex(i, cs[i - 1], cs[i], muc, kieu, n_co_dinh, khoang, goi_y); buoc = 2
        else:
            khoi = _cau_tex(i, cs[i - 1], muc, kieu, n_co_dinh, khoang, goi_y); buoc = 1
        if tieu_de_phan and ph and ph != phan_cu:
            ten_p, mo_ta = PHAN[ph]
            dau, _, ruot = khoi.partition("\n")             # dòng \Needspace của khối: đặt TRƯỚC tiêu đề để tiêu đề không bị bỏ lại cuối trang
            tieu = ("\\vspace{2pt}\\noindent\\colorbox{black!8}{\\parbox{\\dimexpr\\linewidth-2\\fboxsep\\relax}{\\small\\textbf{PHẦN " + LA_MA[min(so_phan, 5)] + f". {ten_p}}} \\footnotesize\\textit{{({mo_ta})}}}}}}\\par\\nopagebreak\\vspace{{3pt}}\n")
            mcm = re.search(r"\{([\d.]+)cm\}", dau)
            khoi = "\\Needspace{" + (f"{float(mcm.group(1)) + 1.2:.1f}" if mcm else "3.8") + "cm}\n" + tieu + ruot
            phan_cu, so_phan = ph, so_phan + 1
        t += khoi; i += buoc
    t += "\\fillRules\n"
    for _ in range(max(0, them_trang)):          # độn thêm trang dòng kẻ cho đủ số trang
        cot = ("\\noindent\\begin{minipage}[t]{0.485\\linewidth}\\vspace{0pt}\\expandafter\\rulesLines\\expandafter{\\number\\nR}\\end{minipage}\\hfill\\begin{minipage}[t]{0.485\\linewidth}\\vspace{0pt}\\expandafter\\rulesLines\\expandafter{\\number\\nR}\\end{minipage}"
               if song_song else "\\expandafter\\rulesLines\\expandafter{\\number\\nR}")
        t += ("\\clearpage{\\footnotesize\\itshape\\color{black!55} Phần viết thêm / nháp\\par}\\nopagebreak\\nR=\\numexpr\\dimexpr\\textheight\\relax/\\dimexpr\\gapL\\relax\\relax\\advance\\nR by -3 " + cot + "\n")
    t += "\\end{document}\n"
    return t


def rubric_tu_dong(c):
    n = int(c.get("so_buoc") or 3)
    d = round(1.0 / n, 2)
    return f"Mỗi bước đúng {str(d).replace('.', ',')} đ ({n} bước); sai kết quả cuối nhưng đúng hướng giữ điểm các bước trước."


def tex_dap_an(dl, gv=""):
    cs = dl["cau"]
    t = _tien_to(cs) + "\\usepackage[top=1.3cm,bottom=2.4cm,footskip=0.95cm,left=1.4cm,right=1.4cm]{geometry}\n\\setlength{\\parindent}{0pt}\n\\begin{document}\n"
    t += f"\\begin{{center}}{{\\large\\bfseries ĐÁP ÁN – {_tx(dl['ten']).upper()}}}\\end{{center}}\n\\footnotesize\\begin{{multicols}}{{2}}\n"
    for i, c in enumerate(cs, 1):
        t += f"\\textbf{{Câu {i}.}} " + (f"\\textit{{Đáp số:}} {c['dap_so']}. " if c.get("dap_so") else "") + (c.get("loi_giai") or "") + "\\par\n"
        t += f"{{\\color{{blue!60!black}}\\textit{{Chấm:}} {_tx(c.get('rubric') or rubric_tu_dong(c))}}}\\par\n"
        if c.get("loi_sai"):
            t += f"{{\\color{{red!70!black}}\\textit{{Lỗi hay gặp:}} {c['loi_sai']}}}\\par\n"
        t += "\\smallskip\n"
    t += "\\end{multicols}\n" + (f"\\vfill{{\\scriptsize Giáo viên: {_tx(gv)}}}\n" if gv.strip() else "") + "\\end{document}\n"
    return t


def tex_loi_giai(dl, gv="", ten_phieu=None, khong_chan=False):
    """Bản lời giải cho HỌC SINH xem ở nhà: đề rút gọn + đáp số + lời giải + lưu ý lỗi hay gặp (không có thang chấm)."""
    cs = dl["cau"]
    t = _tien_to(cs) + "\\usepackage[top=1.3cm,bottom=2.4cm,footskip=0.95cm,left=1.5cm,right=1.5cm]{geometry}\n\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{3pt}\n"
    t += ("\\usepackage{fancyhdr}\\pagestyle{fancy}\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}" + (f"\\fancyfoot[L]{{\\scriptsize Giáo viên: {_tx(gv)}}}" if gv.strip() and not khong_chan else "")
          + ("" if khong_chan else "\\fancyfoot[R]{\\scriptsize Trang \\thepage}") + "\n\\begin{document}\n")
    t += f"\\begin{{center}}{{\\large\\bfseries LỜI GIẢI – {_tx(ten_phieu or dl['ten']).upper()}}}\\end{{center}}\\vspace{{-2pt}}\\hrule\\vspace{{6pt}}\n"
    kt = dl.get("kien_thuc") or []
    for i, c in enumerate(cs, 1):
        t += "\\Needspace{6\\baselineskip}\\noindent\\textbf{Câu " + str(i) + ".}" + _sao(c, dl["muc"]) + " " + c["de"] + "\\par\n"
        if c.get("hinh"):
            t += "\\begin{adjustbox}{max width=0.45\\linewidth,max height=3.6cm}" + c["hinh"] + "\\end{adjustbox}\\par\n"
        if c.get("dap_so"):
            t += "{\\color{green!40!black}\\textbf{Đáp số:}} " + c["dap_so"] + "\\par\n"
        t += "\\textit{Lời giải.} " + (c.get("loi_giai") or "(chưa có lời giải)") + "\\par\n"
        if c.get("loi_sai"):
            t += "{\\color{red!70!black}\\textit{Lưu ý – lỗi hay gặp:}} " + c["loi_sai"] + "\\par\n"
        t += "\\vspace{4pt}\\hrule\\vspace{4pt}\n"
    t += "\\end{document}\n"
    return t


def tex_giao_vien(dl, gv=""):
    """Bản GIÁO VIÊN GIẢNG DẠY: mỗi câu có đề, lời giải, nhận xét bài, lỗi hay gặp, hướng mở rộng, các câu hỏi khác cùng dạng (có đáp số)."""
    cs = dl["cau"]
    muc = lambda mau, ten, nd: f"\\par\\vspace{{2pt}}\\noindent{{\\color{{{mau}}}\\textbf{{{ten}}}}} {nd}\\par\n"
    def liet(ds, nhan):
        return f"\\begin{{enumerate}}[label={nhan},leftmargin=2em,itemsep=1pt,topsep=1pt]\n" + "\n".join("\\item " + x for x in ds) + "\n\\end{enumerate}\n"
    t = _tien_to(cs) + "\\usepackage[top=1.4cm,bottom=1.8cm,footskip=0.9cm,left=1.6cm,right=1.6cm]{geometry}\n\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{2pt}\n"
    t += ("\\pagestyle{fancy}\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}" + (f"\\fancyfoot[L]{{\\scriptsize Giáo viên: {_tx(gv)}}}" if (gv or "").strip() else "") + "\\fancyfoot[R]{\\scriptsize Trang \\thepage}\n\\begin{document}\n")
    t += f"\\begin{{center}}{{\\small\\bfseries TÀI LIỆU GIÁO VIÊN GIẢNG DẠY}}\\\\[1pt]{{\\large\\bfseries {_tx(dl['ten']).upper()}}}" + (f"\\\\[1pt]{{\\small {_tx(dl['bai'])}}}" if dl.get("bai") else "") + "\\end{center}\n"
    if dl.get("kien_thuc"):
        t += muc("blue!60!black", "Kiến thức trọng tâm", "") + "\\begin{itemize}\n" + "\n".join("\\item " + _pt(k) for k in dl["kien_thuc"]) + "\n\\end{itemize}\n"
    for i, c in enumerate(cs, 1):
        t += "\\Needspace{7\\baselineskip}\\vspace{5pt}\\noindent{\\color{black!35}\\rule{\\linewidth}{0.5pt}}\\par\\noindent\\textbf{Câu " + str(i) + ".}" + _sao(c, dl["muc"]) + " " + _pt(c["de"]) + "\\par\n"
        if c.get("hinh"):
            t += "\\begin{center}\\begin{adjustbox}{max width=0.5\\linewidth,max totalheight=4cm}" + c["hinh"] + "\\end{adjustbox}\\end{center}\n"
        if c.get("nhan_xet"):
            t += muc("blue!60!black", "Nhận xét bài.", _pt(c["nhan_xet"]))
        lg = _pt(c.get("loi_giai")) + (f" \\textbf{{Đáp số:}} {_pt(c['dap_so'])}" if c.get("dap_so") else "")
        if lg.strip():
            t += muc("green!40!black", "Lời giải.", lg)
        if c.get("loi_sai"):
            t += muc("red!70!black", "Lỗi hay gặp.", _pt(c["loi_sai"]))
        if c.get("mo_rong"):
            t += "\\Needspace{4\\baselineskip}" + muc("violet!80!black", "Hướng dẫn mở rộng bài toán", "") + "\\nopagebreak" + liet([_pt(x) for x in c["mo_rong"]], "\\textbullet")
        if c.get("cau_khac"):
            t += "\\Needspace{4\\baselineskip}" + muc("orange!70!black", "Các câu hỏi khác cho dạng toán này", "") + "\\nopagebreak" + liet(
                [_pt(x["de"]) + (f" \\textit{{(ĐS: {_pt(x['dap_so'])})}}" if x["dap_so"] else "") for x in c["cau_khac"]], f"\\textbf{{{i}.\\arabic*}}")
    return t + "\\end{document}\n"


def dua_len_drive(pdf_path, ten, script_url, mat_khau=""):
    """Gửi PDF cho Google Apps Script (xem apps_script_loi_giai.gs) → trả về link xem file."""
    import base64, urllib.request
    dl = json.dumps({"ten": ten, "mat_khau": mat_khau, "base64": base64.b64encode(open(pdf_path, "rb").read()).decode()}).encode()
    rq = urllib.request.Request(script_url, dl, {"Content-Type": "text/plain;charset=utf-8"})
    kq = json.loads(urllib.request.urlopen(rq, timeout=120).read().decode("utf-8", "ignore"))
    if not kq.get("ok"):
        raise RuntimeError(kq.get("loi") or "Apps Script báo lỗi")
    return kq["url"]


def _bien_dich(tex, ten_pdf, thu_muc, tra_trang=False, luot=2):
    from nh_core import tim_pdflatex
    pdfl = tim_pdflatex()
    if not pdfl:
        raise RuntimeError("Không tìm thấy pdflatex (cài MacTeX / MiKTeX).")
    os.makedirs(thu_muc, exist_ok=True)
    tam = tempfile.mkdtemp(prefix="tuluan_")
    try:
        f = os.path.join(tam, "t.tex"); open(f, "w", encoding="utf-8").write(tex)
        log = ""
        for _ in range(luot):
            r = subprocess.run([pdfl, "-interaction=nonstopmode", "-halt-on-error", "t.tex"], cwd=tam, capture_output=True, text=True, errors="ignore", timeout=240)
            log = r.stdout or ""
        pdf = os.path.join(tam, "t.pdf")
        if not os.path.exists(pdf):
            loi = [x for x in log.splitlines() if x.startswith("!") or "Error" in x][:4]
            raise RuntimeError("Không biên dịch được: " + " | ".join(loi or ["xem lại mã TikZ / công thức"]))
        dich = os.path.join(thu_muc, ten_pdf)
        shutil.copyfile(pdf, dich)
        if tra_trang:
            m = re.search(r"\((\d+) pages?", log)
            return dich, int(m.group(1)) if m else 1
        return dich
    finally:
        shutil.rmtree(tam, ignore_errors=True)


# --------------------------------------------------------------------------- Beamer trình chiếu
BANG = {"den": ("26,32,30", "230,230,220", "150,150,140"), "xanh": ("20,64,52", "245,245,235", "170,200,185"), "trang": ("250,250,246", "20,20,20", "110,110,110")}


def _dau_beamer(dl, gv="", truong="", co_chu=12):
    cs = dl["cau"]
    tat = "\n".join(c.get("hinh") or "" for c in cs)
    return ("\\documentclass[aspectratio=169," + str(co_chu) + "pt]{beamer}\n\\usepackage[utf8]{inputenc}\\usepackage[T5]{fontenc}\\usepackage{lmodern}\n"
            "\\usefonttheme{serif}\\usepackage{amsmath,amssymb,mathtools,xcolor,adjustbox,pifont}\n"
            "\\usepackage{tikz}\\usetikzlibrary{calc,arrows.meta,angles,quotes,intersections,patterns,positioning,decorations.markings}\n"
            + _goi(tat) + "\\setbeamertemplate{navigation symbols}{}\\setbeamertemplate{itemize items}[circle]\n"
            "\\definecolor{xanhDam}{RGB}{13,71,161}\\setbeamercolor{frametitle}{fg=white,bg=xanhDam}\\setbeamercolor{structure}{fg=xanhDam}\n"
            "\\setbeamertemplate{frametitle}{\\nointerlineskip\\begin{beamercolorbox}[wd=\\paperwidth,ht=0.7cm,dp=0.2cm,leftskip=0.4cm]{frametitle}{\\bfseries\\insertframetitle}\\end{beamercolorbox}}\n")


def _tieu_de_slide(dl, gv, truong):
    ten = _tx(dl["ten"])
    t = "\\begin{frame}[plain]\\centering\\vfill\n"
    if (truong or "").strip():
        t += "{\\large " + _tx(truong) + "}\\par\\vspace{6pt}\n"
    t += "{\\Huge\\bfseries\\color{xanhDam} " + ten + "}\\par\\vspace{10pt}\n"
    if dl.get("bai"):
        t += "{\\large " + _tx(dl["bai"]) + "}\\par\n"
    if (gv or "").strip():
        t += "\\vspace{14pt}{\\normalsize Giáo viên: " + _tx(gv) + "}\\par\n"
    return t + "\\vfill\\end{frame}\n"


def tex_beamer_kt(dl, gv="", truong=""):
    """Kiến thức trọng tâm: mỗi slide ≤ 5 ý, hiện từng ý một khi bấm."""
    return _dau_beamer(dl, gv, truong) + "\\begin{document}\n" + _tieu_de_slide(dl, gv, truong) + _frame_kt(dl) + "\\end{document}\n"


def _frame_kt(dl):
    kt = dl.get("kien_thuc") or []
    t = ""
    nhom, cur, dem = [], [], 0
    for k in kt:
        if cur and (len(cur) >= 5 or dem + len(k) > 380):
            nhom.append(cur); cur, dem = [], 0
        cur.append(k); dem += len(k)
    if cur:
        nhom.append(cur)
    for j, g in enumerate(nhom, 1):
        n = sum(len(x) for x in g)
        co = "\\LARGE" if n <= 170 else "\\Large" if n <= 300 else "\\large"
        t += (f"\\begin{{frame}}[t]{{Kiến thức trọng tâm" + (f" ({j}/{len(nhom)})" if len(nhom) > 1 else "") + "}\n\\vspace{4pt}{" + co + "\n"
              "\\begin{itemize}[<+->]\\setlength{\\itemsep}{10pt}\n" + "\n".join("\\item " + x for x in g) + "\n\\end{itemize}}\n\\end{frame}\n")
    if not nhom:
        t += "\\begin{frame}{Kiến thức trọng tâm}Phiếu này chưa có khung kiến thức.\\end{frame}\n"
    return t


def _o_de(i, n, c, ten):
    """Đề câu i nằm trong 1/3 phía trên, tự thu nhỏ cho vừa khung; hình (nếu có) đặt bên phải."""
    hinh = c.get("hinh") or ""
    if hinh:
        ruot = (f"\\begin{{minipage}}[c]{{0.64\\linewidth}}\\textbf{{\\color{{xanhDam}}Câu {i}.}} {c['de']}\\end{{minipage}}\\hfill"
                f"\\begin{{minipage}}[c]{{0.34\\linewidth}}\\centering\\adjustbox{{max width=\\linewidth,max totalheight=4cm}}{{{hinh}}}\\end{{minipage}}")
    else:
        ruot = f"\\textbf{{\\color{{xanhDam}}Câu {i}.}} {c['de']}"
    return "\\adjustbox{max width=15.2cm,max totalheight=2.55cm}{\\begin{minipage}{15.2cm}\\Large\\raggedright " + ruot + "\\end{minipage}}"


def tex_beamer_cau(dl, gv="", truong="", bang="den", loi_giai=False, ty_le_de=0.333, kien_thuc=False, cau=True):
    """Mỗi câu một slide: 1/3 trên là đề (tự co cho vừa), 2/3 dưới là bảng để viết phấn. Tuỳ chọn thêm slide lời giải."""
    bg, chu, nhat = BANG.get(bang, BANG["den"])
    cs, n = dl["cau"], len(dl["cau"])
    cao = 9.0 * ty_le_de                                   # trang beamer 16:9 cao 9 cm
    ten = _tx(dl["ten"])
    t = _dau_beamer(dl, gv, truong) + "\\begin{document}\n" + _tieu_de_slide(dl, gv, truong) + (_frame_kt(dl) if kien_thuc else "")
    t += f"\\definecolor{{bangNen}}{{RGB}}{{{bg}}}\\definecolor{{bangChu}}{{RGB}}{{{chu}}}\\definecolor{{bangNhat}}{{RGB}}{{{nhat}}}\\definecolor{{go}}{{RGB}}{{120,85,50}}\n"
    khung = ("\\begin{tikzpicture}[remember picture,overlay]\n"
             f"\\draw[line width=3pt,go,rounded corners=5pt,fill=bangNen] ([xshift=0.15cm,yshift=-{cao + 0.25:.2f}cm]current page.north west) rectangle ([xshift=-0.15cm,yshift=0.15cm]current page.south east);\n"
             "\\node[anchor=south east,inner sep=0,text=bangNhat] at ([xshift=-0.45cm,yshift=0.3cm]current page.south east){\\tiny %s \\textbullet\\ Câu %s/%d};\n"
             "\\node[anchor=north west,inner sep=0] at ([xshift=0.4cm,yshift=-0.2cm]current page.north west){%s};\n")
    for i, c in (enumerate(cs, 1) if cau else []):
        t += "\\begin{frame}[plain]\n" + khung % (ten[:60], i, n, _o_de(i, n, c, ten)) + "\\end{tikzpicture}\n\\end{frame}\n"
        if loi_giai and (c.get("giai_tat") or c.get("loi_giai") or c.get("dap_so")):
            # lời giải GHI TẮT như viết bảng (mỗi bước một dòng); phiếu cũ chưa có thì đành dùng lời giải thường
            lg = "\\\\[4pt]\n".join("{}" + _pt(x) for x in c["giai_tat"]) if c.get("giai_tat") else _pt(c.get("loi_giai"))
            ds = f"\\par\\smallskip\\textbf{{ĐS:}} {_pt(c['dap_so'])}" if c.get("dap_so") else ""
            t += ("\\begin{frame}[plain]\n" + khung % (ten[:60], i, n, _o_de(i, n, c, ten)) +
                  f"\\node[anchor=north west,inner sep=0,text=bangChu] at ([xshift=0.5cm,yshift=-{cao + 0.5:.2f}cm]current page.north west){{\\adjustbox{{max width=14.8cm,max totalheight={9 - cao - 1.0:.2f}cm}}{{\\begin{{minipage}}{{14.8cm}}\\Large\\raggedright {lg}{ds}\\end{{minipage}}}}}};\n"
                  "\\end{tikzpicture}\n\\end{frame}\n")
    return t + "\\end{document}\n"


def _ten_tep(s):
    return re.sub(r"[^\w\-. ()]", "", s, flags=re.U).strip()[:60] or "Luyen tap"


def thu_muc_ra():
    return os.path.join(_goc(), "de-da-ra", "Luyện tập tự luận")


def xuat_pdf(dl, **opt):
    """→ {"pdf": đường dẫn (bản đầu), "ds": [đường dẫn các bản], "dap_an": đường dẫn|None}
    opt["phien_ban"]: danh sách mức (vd ["yeu","kha"]) → mỗi mức một file, gợi ý + số dòng kẻ khác nhau."""
    dl = chuan(dl)
    loi, _ = kiem_tra(dl)
    if loi:
        raise ValueError("; ".join(loi[:4]))
    ten = _ten_tep(f"{time.strftime('%d-%m-%Y')} {dl['ten']}")
    xt = bool(opt.get("xem_truoc"))
    if xt:
        ten = opt.get("ten_tep") or "xem_truoc"
    out = opt.get("thu_muc_ra") or (os.path.join(tempfile.gettempdir(), "tuluan_xem_phieu") if xt else thu_muc_ra())
    muc = opt.get("muc") if opt.get("muc") in MUC else dl["muc"]
    pb = [m for m in (opt.get("phien_ban") or []) if m in MUC] or [muc]
    ds, tin = [], []
    lg_pdf, qr_url, canh_bao_chung = None, (opt.get("qr_url") or "").strip(), []
    if (opt.get("loi_giai") or opt.get("luu_drive")) and not xt:
        lg_pdf = _bien_dich(tex_loi_giai(dl, opt.get("gv", "")), ten + " - Lời giải.pdf", out)
        if opt.get("luu_drive"):
            try:
                qr_url = dua_len_drive(lg_pdf, os.path.basename(lg_pdf), opt["luu_drive"], opt.get("mat_khau", ""))
            except Exception as e:
                canh_bao_chung.append(f"Không đẩy được lên Drive ({e}); mã QR dùng link dự phòng." if qr_url else f"Không đẩy được lên Drive ({e}).")
        if opt.get("thu_muc_drive") and os.path.isdir(os.path.expanduser(opt["thu_muc_drive"])):
            shutil.copyfile(lg_pdf, os.path.join(os.path.expanduser(opt["thu_muc_drive"]), os.path.basename(lg_pdf)))
    so_trang = int(opt.get("so_trang") or 0)
    cs_opt = str(opt.get("co_chu") or "auto")
    for m in pb:
        hau = f" - {MUC[m][0]}" if len(pb) > 1 else ""
        def dung(pt, hs, them=0, he=1.0, ep=False):
            return tex_hoc_sinh(dl, opt.get("kieu", "auto"), opt.get("n_co_dinh", 6), opt.get("gv", ""), opt.get("truong", ""),
                                opt.get("tiet_kiem", True) or ep, m, opt.get("goi_y", True) and not ep, len(pb) > 1,
                                opt.get("co_dong", "nho"), bool(opt.get("dong_giua")), opt.get("dien_cuoi", True), bool(opt.get("song_song")),
                                pt, hs, bool(opt.get("kien_thuc", True)), them, bool(opt.get("do_kho", True)), bool(opt.get("tieu_de_phan", True)), qr_url if opt.get("in_qr", True) else "", he, bool(opt.get("khong_chan")), ep)
        # các nấc thu nhỏ (cỡ chữ, cỡ dòng kẻ, hệ số số dòng, ép): bớt dòng kẻ trước, giảm cỡ chữ sau; nấc "ép" bỏ gợi ý và co cả số dòng thầy tự nhập
        if not so_trang:
            bac = [(int(cs_opt) if cs_opt.isdigit() else 11, 1.0, 1.0, False)]
        elif cs_opt.isdigit():
            bac = [(int(cs_opt), h, he, False) for h, he in ((1.0, 1.0), (1.0, 0.8), (1.0, 0.65), (0.85, 0.65), (0.85, 0.5), (0.72, 0.5), (0.6, 0.4))] + [(int(cs_opt), 0.6, 0.25, True)]
        else:
            bac = [(11, 1.0, 1.0, False), (11, 1.0, 0.8, False), (11, 1.0, 0.65, False), (11, 0.85, 0.6, False), (10, 1.0, 0.65, False), (10, 0.85, 0.6, False), (10, 0.85, 0.45, False),
                   (9, 0.85, 0.5, False), (9, 0.72, 0.4, False), (10, 0.72, 0.4, True), (9, 0.72, 0.35, True), (8, 0.6, 0.4, True), (8, 0.6, 0.25, True)]
        chon, cb = None, ""
        for pt, hs, he, ep in bac:
            dich, n = _bien_dich(dung(pt, hs, 0, he, ep), ten + hau + ".pdf", out, True, 1)
            chon = (pt, hs, n, he)
            if not so_trang or n <= so_trang:
                break
        pt, hs, n, he = chon
        if so_trang and n <= so_trang and opt.get("kieu", "auto") == "auto":
            lo, hi = he, 2.2                      # tăng dần số dòng kẻ để lấp đầy ĐÚNG số trang yêu cầu (không thừa trang, không trống)
            for _ in range(6):
                mid = (lo + hi) / 2
                _, nm = _bien_dich(dung(pt, hs, 0, mid, ep), ten + hau + ".pdf", out, True, 1)
                if nm <= so_trang:
                    lo = mid
                else:
                    hi = mid
            he = lo
            dich, n = _bien_dich(dung(pt, hs, 0, he, ep), ten + hau + ".pdf", out, True)
            if n > so_trang:
                he = max(1.0, he * 0.93); dich, n = _bien_dich(dung(pt, hs, 0, he, ep), ten + hau + ".pdf", out, True)
        elif so_trang:
            dich, n = _bien_dich(dung(pt, hs, 0, he, ep), ten + hau + ".pdf", out, True)
        if so_trang and n > so_trang:
            cb = f"Nội dung cần {n} trang, vượt {so_trang} trang dù đã thu nhỏ hết mức — thầy bớt câu hoặc bỏ khung kiến thức."
        elif so_trang and n < so_trang and opt.get("dien_cuoi", True):
            dich, n = _bien_dich(dung(pt, hs, so_trang - n, he, ep), ten + hau + ".pdf", out, True)
            if n != so_trang:
                cb = f"Đã thêm trang dòng kẻ nhưng PDF có {n} trang."
        if ep and not cb:
            cb = f"Nhiều nội dung: để vừa {so_trang} trang đã bỏ gợi ý và bớt dòng kẻ (kể cả số dòng thầy nhập)."
        ds.append(dich)
        tin.append({"muc": m, "trang": n, "chu": pt, "canh_bao": cb})
    beamer, gv_pdf = [], None
    if not xt and (opt.get("beamer_kt") or opt.get("beamer_cau")):
        gv_, tr_ = opt.get("gv", ""), opt.get("truong", "")
        co_kt = bool(opt.get("beamer_kt"))
        if co_kt and not dl.get("kien_thuc"):
            canh_bao_chung.append("Phiếu chưa có khung kiến thức nên Beamer không có phần kiến thức trọng tâm.")
            co_kt = False
        if co_kt or opt.get("beamer_cau"):
            thieu = [str(i) for i, c in enumerate(dl["cau"], 1) if not c["giai_tat"] and c["loi_giai"]] if opt.get("beamer_cau") and opt.get("beamer_lg") else []
            if thieu:
                canh_bao_chung.append(f"Beamer: câu {', '.join(thieu)} chưa có lời giải ghi tắt nên dùng lời giải thường (bấm “🤖 AI bổ sung phần giáo viên + lời giải ghi tắt”).")
            beamer.append(_bien_dich(tex_beamer_cau(dl, gv_, tr_, opt.get("bang") or "den", bool(opt.get("beamer_lg")), kien_thuc=co_kt, cau=bool(opt.get("beamer_cau"))), ten + " - Beamer trình chiếu.pdf", out))
    if opt.get("pdf_gv") and not xt:
        if any(co_phan_gv(c) for c in dl["cau"]):
            try:
                gv_pdf = _bien_dich(tex_giao_vien(dl, opt.get("gv", "")), ten + " - Giáo viên.pdf", out)
            except RuntimeError as e:
                canh_bao_chung.append(f"PDF giáo viên lỗi ({e}).")
        else:
            canh_bao_chung.append("Phiếu chưa có nhận xét / mở rộng nên chưa tạo PDF giáo viên (bấm “🤖 AI bổ sung phần giáo viên + lời giải ghi tắt”).")
    da = None
    if opt.get("dap_an") and not xt and any(c["dap_so"] or c["loi_giai"] or c["loi_sai"] for c in dl["cau"]):
        da = _bien_dich(tex_dap_an(dl, opt.get("gv", "")), ten + " - Đáp án.pdf", out)
    return {"pdf": ds[0], "ds": ds, "dap_an": da, "beamer": beamer, "giao_vien": gv_pdf, "thong_tin": tin, "loi_giai": lg_pdf, "qr_url": qr_url, "canh_bao": canh_bao_chung}


def xem_mot_cau(c, muc="tb"):
    dl = chuan({"ten": "Xem thử một câu", "muc": muc, "cau": [c]})
    loi, _ = kiem_tra(dl)
    if loi:
        raise ValueError("; ".join(loi))
    return _bien_dich(tex_hoc_sinh(dl, "co_dinh", 3, "", "", True, dl["muc"]), "xem_thu.pdf", os.path.join(tempfile.gettempdir(), "tuluan_xem"))


# ---------------------------------------------------------------- prompt cho AI
YC_GV = ('''   - "nhan_xet": 2–3 câu nhận xét bài cho giáo viên: thuộc dạng nào, kiến thức then chốt, dấu hiệu nhận ra cách làm, chỗ học sinh dễ vướng.
   - "mo_rong": danh sách 2–3 hướng mở rộng CHÍNH bài toán đó (tổng quát hoá, đổi giả thiết, thêm tham số, bài toán ngược, gắn thực tế); mỗi hướng nói rõ đổi gì và gợi cách giải ngắn.
   - "cau_khac": danh sách 3–4 câu hỏi KHÁC NHAU về cách hỏi cho cùng dạng toán (không chỉ thay số), từ dễ đến khó, dạng {"de":"…","dap_so":"…"}; đề đủ dữ kiện để giải được, tự giải lại để đáp số đúng.''')
YC_TAT = ('''"giai_tat": lời giải VẮN TẮT, GHI TẮT như viết trên bảng, là danh sách 2–6 dòng, mỗi dòng một bước, tối đa khoảng 60 ký tự; chủ yếu là biểu thức và kí hiệu ($\\\\Rightarrow$, $\\\\Leftrightarrow$, "ĐK:", "Vậy"), bỏ lời giải thích; vẫn đủ bước chính để học sinh theo được. Không ghi lại đáp số ở dòng riêng (app tự in).''')


def prompt_bo_sung(dl):
    """Phiếu đã có đề → nhờ AI viết thêm phần giáo viên + lời giải ghi tắt (không đổi đề)."""
    dl = chuan(dl)
    cs = [{"cau": i, "de": c["de"], "hinh": c["hinh"], "dap_so": c["dap_so"], "loi_giai": c["loi_giai"]} for i, c in enumerate(dl["cau"], 1)]
    return ("Bạn là giáo viên Toán giàu kinh nghiệm (GDPT 2018, Kết nối tri thức). Dưới đây là phiếu luyện tập tự luận" + (f" lớp {dl['lop']}" if dl.get("lop") else "") + (f", {dl['bai']}" if dl.get("bai") else "")
            + ". KHÔNG đổi đề; với TỪNG câu hãy viết thêm:\n   - " + YC_TAT + "\n" + YC_GV +
            "\nChỉ trả về MỘT khối JSON hợp lệ. Công thức LaTeX trong $...$ (số dấu $ chẵn), dấu gạch chéo ngược viết đôi (\\\\frac). Nếu thấy lời giải / đáp số đã cho bị sai, ghi rõ ở đầu \"nhan_xet\".\n"
            '{"bo_sung":[{"cau":1,"giai_tat":["…","…"],"nhan_xet":"…","mo_rong":["…","…"],"cau_khac":[{"de":"…","dap_so":"…"}]}]}\n\nPHIẾU:\n' + json.dumps(cs, ensure_ascii=False, indent=1))


def prompt(che_do, lop="", bai="", muc="tb", so_cau=6, de_go="", co_tep=False, ghi_chu="", song_song=False, kien_thuc=True, tong_hop=False, giao_vien=False):
    t = open(os.path.join(_goc(), "prompt-ai", "prompt_tu_luan.md"), encoding="utf-8").read()
    ten_muc = {"yeu": "YẾU (câu ngắn, một ý, từng bước nhỏ, số đẹp)", "tb": "TRUNG BÌNH (bài cơ bản theo SGK, 2–3 bước)",
               "kha": "KHÁ (cần phối hợp 2 kiến thức, 3–4 bước)", "gioi": "GIỎI (vận dụng cao, nhiều bước, có chỗ phải suy nghĩ)"}.get(muc, "TRUNG BÌNH")
    if che_do == "go_lai":
        nguon = ("GÕ LẠI ĐỀ: đọc đúng từng câu trong ảnh / PDF đính kèm và/hoặc phần văn bản dưới đây, gõ lại bằng LaTeX, KHÔNG đổi số liệu, KHÔNG tự bịa thêm câu."
                 + (" Nếu thầy đã đưa sẵn mã TikZ thì chép nguyên vào \"hinh\" (chỉ sửa lỗi cú pháp)." if de_go else "")
                 + (" Hình trong ảnh: tự vẽ lại bằng TikZ cho đúng." if co_tep else "")
                 + ("\n---\n" + de_go.strip() + "\n---" if de_go.strip() else ""))
    else:
        nguon = (f"SINH ĐỀ MỚI theo bài: Lớp {lop or '[[LỚP]]'} – {bai or '[[BÀI]]'} (sách Kết nối tri thức với cuộc sống); {so_cau} câu tự luận, "
                 "đa dạng dạng, sắp xếp từ dễ đến khó trong phạm vi mức đã chọn" + (" (xem tài liệu đính kèm để bám đúng bài)" if co_tep else "") + ".")
    if song_song:
        nguon += ("\nCHẾ ĐỘ BÀI SONG SONG: các câu xếp THEO CẶP (câu 1 và 2, câu 3 và 4, …). Hai câu trong một cặp phải CÙNG DẠNG HOÀN TOÀN "
                  "(cùng cấu trúc, cùng độ khó, cùng số bước giải, cùng kiểu hình; chỉ đổi số liệu / tên điểm / hệ số) để học sinh làm câu thứ hai theo mẫu câu thứ nhất. "
                  "Số câu phải CHẴN; từ cặp sau đến cặp sau tăng dần độ khó trong phạm vi mức đã chọn.")
    if tong_hop:
        ten_muc = "PHÂN HOÁ — một phiếu TỔNG HỢP đi từ cơ bản đến nâng cao"
        nguon += ("\nPHIẾU TỔNG HỢP (từ cơ bản đến nâng cao). Chia các câu thành 4 PHẦN theo đúng thứ tự, mỗi câu thêm khoá \"phan\":\n"
                  "- \"co_ban\" (khoảng 35% số câu): nhận biết, thông hiểu, đúng như ví dụ SGK, số đẹp, 1–2 bước; do_kho 1–2.\n"
                  "- \"van_dung\" (khoảng 25%): áp dụng kiến thức vào bài toán quen thuộc, 3–4 bước; do_kho 2–3.\n"
                  "- \"thuc_te\" (khoảng 20%, TỐI THIỂU 2 câu nếu tổng từ 8 câu trở lên): TOÁN THỰC TẾ vận dụng — tình huống đời sống, kinh tế, kỹ thuật, đo đạc… có số liệu thực tế hợp lí, "
                  "đề nêu tình huống rồi yêu cầu lập mô hình toán học và giải; do_kho 3–4.\n"
                  "- \"nang_cao\" (khoảng 20%): vận dụng cao, nhiều bước, cần phối hợp kiến thức; do_kho 4–5.\n"
                  "Trong mỗi phần các câu xếp từ dễ đến khó; do_kho tăng dần cả phiếu. Phần nào cũng phải có ít nhất 1 câu.")
    if ghi_chu.strip():
        nguon += "\nGhi chú của thầy: " + ghi_chu.strip()
    return (t.replace("[[LỚP]]", str(lop or "")).replace("[[BÀI]]", bai or "").replace("[[MỨC]]", muc).replace("[[TÊN MỨC]]", ten_muc)
             .replace("[[GIẢI TẮT]]", YC_TAT)
             .replace("[[MẪU GV]]", '\n      "nhan_xet": "…",\n      "mo_rong": ["…", "…"],\n      "cau_khac": [{"de": "…", "dap_so": "…"}],' if giao_vien else "")
             .replace("[[GIÁO VIÊN]]", "PHẦN GIÁO VIÊN (bắt buộc cho từng câu):\n" + YC_GV if giao_vien else "Bỏ qua, không thêm khoá nhan_xet, mo_rong, cau_khac.")
             .replace("[[NGUỒN]]", nguon)
             .replace("[[KIẾN THỨC]]", "BẮT BUỘC có, gồm 3–8 gạch đầu dòng NGẮN (định nghĩa, công thức, quy tắc, lưu ý hay nhầm) đúng phạm vi bài và vừa sức mức học sinh đã chọn; công thức trong $...$. App in thành khung \"Kiến thức trọng tâm\" ngay trước các câu hỏi."
                      if kien_thuc else "để danh sách rỗng []"))


def trich_json(t):
    m = re.search(r"\{.*\}", t or "", re.S)
    if not m:
        raise ValueError("Chưa thấy khối JSON (bắt đầu bằng { và kết thúc bằng }).")
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON chưa hợp lệ (dòng {e.lineno}, cột {e.colno}): {e.msg}. Nhờ AI sửa lại và gửi lại.")


# ---------------------------------------------------------------- kho riêng
def _kho_tep():
    d = os.path.join(_goc(), "du-lieu", "tu_luan"); os.makedirs(d, exist_ok=True)
    return os.path.join(d, "kho.json")


def _doc_kho():
    try:
        return json.load(open(_kho_tep(), encoding="utf-8"))
    except (OSError, ValueError):
        return {"cau": []}


def luu_kho(dl):
    dl = chuan(dl)
    kho = _doc_kho(); co = {c["id"] for c in kho["cau"]}; them = 0
    for c in dl["cau"]:
        cid = hashlib.sha1((c["de"] + c["hinh"]).encode("utf-8")).hexdigest()[:10]
        if cid in co:
            continue
        kho["cau"].append({"id": cid, "lop": dl.get("lop"), "bai": dl["bai"] or dl["ten"], "muc": dl["muc"], **c, "tao": time.strftime("%Y-%m-%d %H:%M"), "sai": False, "lan_on": 0, "on_cuoi": ""})
        co.add(cid); them += 1
    json.dump(kho, open(_kho_tep(), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {"them": them, "bo_qua": len(dl["cau"]) - them, "tong": len(kho["cau"])}


def ds_kho(lop="", muc="", q=""):
    ra = []
    for c in _doc_kho()["cau"]:
        if lop and str(c.get("lop")) != str(lop):
            continue
        if muc and c.get("muc") != muc:
            continue
        if q and q.lower() not in (c.get("bai", "") + " " + c.get("de", "")).lower():
            continue
        ra.append(c)
    return ra[::-1][:300]


def xoa_kho(ids):
    kho = _doc_kho(); ids = set(ids)
    kho["cau"] = [c for c in kho["cau"] if c["id"] not in ids]
    json.dump(kho, open(_kho_tep(), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(kho["cau"])


def danh_dau(ids, sai=True):
    """Đánh dấu câu học sinh hay làm sai (để ôn cách quãng)."""
    kho = _doc_kho(); ids = set(ids); n = 0
    for c in kho["cau"]:
        if c["id"] in ids:
            c["sai"] = bool(sai); n += 1
            if sai:
                c["lan_on"] = 0; c["on_cuoi"] = ""
    json.dump(kho, open(_kho_tep(), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return n


def on_tap(so=5, lop=""):
    """Chọn câu đã đánh dấu sai: ít lần ôn nhất, lâu chưa ôn nhất (ôn cách quãng). Cập nhật lần ôn."""
    kho = _doc_kho()
    ung = [c for c in kho["cau"] if c.get("sai") and (not lop or str(c.get("lop")) == str(lop))]
    ung.sort(key=lambda c: (c.get("lan_on", 0), c.get("on_cuoi", "")))
    chon = ung[:max(1, min(20, int(so)))]
    ids = {c["id"] for c in chon}
    for c in kho["cau"]:
        if c["id"] in ids:
            c["lan_on"] = c.get("lan_on", 0) + 1; c["on_cuoi"] = time.strftime("%Y-%m-%d")
    json.dump(kho, open(_kho_tep(), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {"cau": [{k: c.get(k, "") for k in ("de", "hinh", "so_buoc", "dap_so", "loi_giai", "goi_y", "loi_sai", "rubric", "giai_tat", "nhan_xet", "mo_rong", "cau_khac")} for c in chon],
            "tong_sai": len(ung)}


# ---------------------------------------------------------------- yêu thích + gộp đề cương
def _yt_thu_muc():
    d = os.path.join(_goc(), "du-lieu", "tu_luan", "yeu_thich"); os.makedirs(d, exist_ok=True)
    return d


def yt_luu(dl, opt, ten=""):
    """Lưu phiếu đã chỉnh xong (JSON + toàn bộ lựa chọn: số dòng từng câu, cỡ chữ, số trang…) để dùng lại."""
    dl = chuan(dl)
    loi, _ = kiem_tra(dl)
    if loi:
        raise ValueError("; ".join(loi[:3]))
    ten = (ten or dl["ten"]).strip() or "Phiếu luyện tập"
    dl["ten"] = ten if not dl["ten"] else dl["ten"]
    cid = hashlib.sha1((json.dumps(dl, sort_keys=True, ensure_ascii=False) + str(time.time())).encode("utf-8")).hexdigest()[:8]
    bo = {k: v for k, v in (opt or {}).items() if k not in ("loi_giai", "luu_drive", "mat_khau", "thu_muc_drive", "dap_an", "xem_truoc", "du_lieu")}
    rec = {"id": cid, "ten": ten, "lop": dl.get("lop"), "bai": dl.get("bai"), "muc": dl["muc"], "so_cau": len(dl["cau"]), "tao": time.strftime("%Y-%m-%d %H:%M"), "du_lieu": dl, "opt": bo}
    json.dump(rec, open(os.path.join(_yt_thu_muc(), cid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return cid


def yt_ds():
    ra = []
    d = _yt_thu_muc()
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"):
            try:
                r = json.load(open(os.path.join(d, f), encoding="utf-8"))
                ra.append({k: r.get(k) for k in ("id", "ten", "lop", "bai", "muc", "so_cau", "tao")})
            except (OSError, ValueError):
                pass
    return sorted(ra, key=lambda x: x.get("tao") or "", reverse=True)


def yt_mo(cid):
    return json.load(open(os.path.join(_yt_thu_muc(), re.sub(r"\W", "", cid) + ".json"), encoding="utf-8"))


def yt_xoa(ids):
    n = 0
    for cid in ids:
        f = os.path.join(_yt_thu_muc(), re.sub(r"\W", "", cid) + ".json")
        if os.path.exists(f):
            os.remove(f); n += 1
    return n


def _bia_de_cuong(kieu, tieu_de, phu, tt):
    gv = _tx((tt.get("giao_vien") or "").upper())
    if kieu == "khong":
        return ""
    if kieu == "don_gian":
        return ("\\begin{center}\\vspace*{1.2cm}{\\Huge\\bfseries " + _tx(tieu_de).upper() + "}\\par\\medskip{\\Large " + _tx(phu) + "}\\par\\medskip"
                + (f"{{\\large Giáo viên: \\textbf{{{gv}}}}}" if gv else "") + "\\end{center}\\vspace{0.6cm}\n")
    return ("\\begin{titlepage}\n\\begin{tikzpicture}[remember picture,overlay]\n"
            "\\draw[line width=2pt] ([shift={(1.3cm,1.3cm)}]current page.south west) rectangle ([shift={(-1.3cm,-1.3cm)}]current page.north east);\n"
            "\\draw[line width=0.6pt] ([shift={(1.5cm,1.5cm)}]current page.south west) rectangle ([shift={(-1.5cm,-1.5cm)}]current page.north east);\n"
            "\\end{tikzpicture}\n\\centering\n"
            + (f"{{\\large {_tx(tt.get('so_gd'))}}}\\\\[4pt]" if tt.get("so_gd") else "")
            + (f"{{\\large\\bfseries {_tx(tt.get('truong'))}}}\\\\[2pt]" if tt.get("truong") else "") + "\\rule{5cm}{0.6pt}\n\\vspace*{4.2cm}\n\n"
            "{\\fontsize{30}{38}\\selectfont\\bfseries " + _tx(phu or "ĐỀ CƯƠNG LUYỆN TẬP").upper() + "}\\\\[16pt]\n"
            f"{{\\LARGE\\bfseries {_tx(tieu_de).upper()}}}\\\\[14pt]\n"
            + (f"{{\\Large Môn: {_tx(tt.get('mon'))}}}\\\\[8pt]" if tt.get("mon") else "")
            + (f"{{\\large {_tx(tt.get('nam_hoc'))}}}\\\\[24pt]" if tt.get("nam_hoc") else "")
            + "\\vfill\n" + (f"{{\\Large Giáo viên: \\textbf{{{gv}}}}}\\\\[2cm]\n" if gv else "") + "\\end{titlepage}\n")


def gop_de_cuong(ids, cfg):
    """Gộp các phiếu yêu thích (theo thứ tự ids) thành đề cương luyện tập có bìa, mục lục, chân trang ghi tên giáo viên + số trang.
    cfg: tieu_de, truong, so_gd, mon, nam_hoc, gv, bia (day_du|don_gian|khong), muc_luc (bool), loi_giai (bool, thêm quyển lời giải)."""
    from nh_core import tim_pdflatex
    pdfl = tim_pdflatex()
    if not pdfl:
        raise RuntimeError("Không tìm thấy pdflatex.")
    ids = [i for i in ids if i]
    if not ids:
        raise ValueError("Chưa chọn phiếu nào để gộp.")
    if len(ids) > 30:
        raise ValueError("Gộp tối đa 30 phiếu một lần.")
    tieu_de = (cfg.get("tieu_de") or "Luyện tập tự luận").strip()
    gv = (cfg.get("gv") or "").strip()
    tt = {"giao_vien": gv, "truong": cfg.get("truong") or "", "so_gd": cfg.get("so_gd") or "", "mon": cfg.get("mon") or "", "nam_hoc": cfg.get("nam_hoc") or ""}
    bia = cfg.get("bia") if cfg.get("bia") in ("day_du", "don_gian", "khong") else "day_du"
    muc_luc = bool(cfg.get("muc_luc", True))
    tam = tempfile.mkdtemp(prefix="decuong_")
    ra = os.path.join(thu_muc_ra(), "Đề cương"); os.makedirs(ra, exist_ok=True)
    try:
        dau = (1 if bia == "day_du" else 0) + (1 if (muc_luc or bia == "don_gian") else 0)
        quyen = [("Phiếu làm bài", False)] + ([("Lời giải", True)] if cfg.get("loi_giai") else [])
        kq = []
        recs = [yt_mo(i) for i in ids]
        for ten_q, la_lg in quyen:
            muc, tep, trang = [], [], dau + 1
            for k, r in enumerate(recs):
                dl = chuan(r["du_lieu"]); o = dict(r.get("opt") or {})
                if la_lg:
                    p, n = _bien_dich(tex_loi_giai(dl, "", None, True), f"p{k:02d}.pdf", tam, True)
                else:
                    for x in ("qr_url", "in_qr"):
                        o.pop(x, None)
                    o.update({"xem_truoc": True, "ten_tep": f"p{k:02d}", "thu_muc_ra": tam, "khong_chan": True, "gv": "", "phien_ban": [o.get("muc") or dl["muc"]], "loi_giai": False, "dap_an": False})
                    kqx = xuat_pdf(dl, **o); p = kqx["pdf"]; n = kqx["thong_tin"][0]["trang"]
                tep.append(p); muc.append((r["ten"], r.get("bai") or "", trang, n)); trang += n
            nd = [r"\documentclass[12pt,a4paper]{article}\usepackage[utf8]{inputenc}\usepackage[T5]{fontenc}\usepackage{lmodern,pifont}\usepackage{pdfpages,xcolor,tikz,longtable}"
                  r"\usepackage[a4paper,margin=2.2cm]{geometry}\usepackage[hidelinks]{hyperref}\pagestyle{empty}\renewcommand{\arraystretch}{1.25}",
                  r"\newcommand{\chanGV}{\begin{tikzpicture}[remember picture,overlay]" + (r"\node[anchor=south west,font=\scriptsize,text=black!70] at ([shift={(1.5cm,0.9cm)}]current page.south west) {" + _tx(f"Giáo viên: {gv}") + "};" if gv else "")
                  + r"\node[anchor=south east,font=\scriptsize,text=black!70] at ([shift={(-1.5cm,0.9cm)}]current page.south east) {Trang \thepage};\end{tikzpicture}}",
                  r"\begin{document}"]
            tl = ten_q.upper() if la_lg else ""
            nd.append(_bia_de_cuong(bia, tieu_de + (" – LỜI GIẢI" if la_lg else ""), "ĐỀ CƯƠNG LUYỆN TẬP" if bia != "don_gian" else "ĐỀ CƯƠNG LUYỆN TẬP", tt))
            if muc_luc or bia == "don_gian":
                nd.append(r"\begin{center}{\Large\bfseries MỤC LỤC}\end{center}\vspace{4pt}\noindent\begin{tabular}{@{}r@{\hspace{8pt}}p{0.5\linewidth}p{0.22\linewidth}r@{}}")
                for k, (t_, b_, tr, n_) in enumerate(muc, 1):
                    nd.append(f"{k}. & \\hyperlink{{ph{k}.1}}{{{_tx(t_)}}} & {_tx(b_)[:28]} & {tr} \\\\")
                nd.append(r"\end{tabular}\newpage")
            for k, p in enumerate(tep, 1):
                nd.append(rf"\includepdf[pages=-,pagecommand={{\chanGV}},link,linkname=ph{k}]{{{os.path.basename(p)}}}")
            nd.append(r"\end{document}")
            f = "gop_lg.tex" if la_lg else "gop.tex"
            open(os.path.join(tam, f), "w", encoding="utf-8").write("\n".join(nd))
            for _ in range(2):
                subprocess.run([pdfl, "-interaction=nonstopmode", f], cwd=tam, capture_output=True, timeout=900)
            pdf = os.path.join(tam, f[:-4] + ".pdf")
            if not os.path.exists(pdf):
                raise RuntimeError("Không gộp được đề cương (lỗi biên dịch LaTeX).")
            dich = os.path.join(ra, _ten_tep(f"{time.strftime('%d-%m-%Y')} {tieu_de}" + (" - Lời giải" if la_lg else "")) + ".pdf")
            shutil.copyfile(pdf, dich); kq.append(dich)
        return {"pdf": kq[0], "ds": kq, "thu_muc": ra, "so_phieu": len(ids)}
    finally:
        shutil.rmtree(tam, ignore_errors=True)
