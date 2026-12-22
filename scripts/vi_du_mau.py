# -*- coding: utf-8 -*-
"""📘 PHIẾU VÍ DỤ MẪU (hai mức: trung bình – khá, khá – giỏi): kiến thức trọng tâm → mỗi dạng một hàng 2 cột song song:
cột TRÁI = ví dụ mẫu có lời giải từng bước, cột PHẢI = 3 câu tương tự có dòng chấm để làm. Ép vừa 2 trang A4.

JSON: {"ten":"…","lop":10,"bai":"…","kien_thuc":["…"],
       "dang":[{"ten":"…","vi_du":{"de":"…","hinh":"","loi_giai":["bước 1","bước 2"],"dap_so":"…"},
                "tuong_tu":[{"de":"…","hinh":"","dap_so":"…","loi_giai":"…"}, …3 câu]}]}

Chế độ "tai_lieu": mọi câu PHẢI lấy từ PDF / ảnh / đề thầy đưa; mỗi câu có "nguon" (trang, số câu) để thầy đối chiếu,
tài liệu không đủ thì để thiếu và ghi vào "ghi_chu_ai", không tự chế câu.

Cách ép trang: đo chiều cao thật của từng khối bằng một lần biên dịch, chọn cỡ chữ lớn nhất mà vừa 2 trang với chỗ viết đủ rộng,
rồi chia đều phần giấy còn lại thành dòng chấm → hai trang luôn đầy, không có hàng nào bị cắt đôi."""
import json, os, re, shutil, subprocess, tempfile, time

import tu_luan as TL

CAO, RONG, KHE = 27.2, 18.8, 0.25                       # phần in được (cm) và khe giữa hai hàng
COT = 9.1
NAC = [(12, 2.6), (11, 2.6), (11, 1.95), (10, 1.95), (10, 1.3), (9, 1.3), (8, 1.3), (8, 0.65)]   # (cỡ chữ, chỗ viết tối thiểu mỗi câu – cm)


MUC = {"tb_kha": "TRUNG BÌNH – KHÁ", "kha_gioi": "KHÁ – GIỎI"}


def _s(v):
    return TL._pt(str(v if v is not None else "").strip())


def _buoc(v):
    return [x for x in map(_s, v if isinstance(v, list) else re.split(r"\n+", str(v or ""))) if x]


def chuan(dl):
    dl = dl if isinstance(dl, dict) else {}
    ds = []
    for d in dl.get("dang") if isinstance(dl.get("dang"), list) else []:
        if not isinstance(d, dict):
            continue
        v = d.get("vi_du") if isinstance(d.get("vi_du"), dict) else {}
        tt = [x if isinstance(x, dict) else {"de": x} for x in (d.get("tuong_tu") if isinstance(d.get("tuong_tu"), list) else [])]
        ds.append({"ten": str(d.get("ten") or "").strip(),
                   "vi_du": {"de": _s(v.get("de")), "hinh": str(v.get("hinh") or "").strip(), "loi_giai": _buoc(v.get("loi_giai")), "dap_so": _s(v.get("dap_so")), "nguon": str(v.get("nguon") or "").strip()},
                   "tuong_tu": [{"de": _s(x.get("de")), "hinh": str(x.get("hinh") or "").strip(), "dap_so": _s(x.get("dap_so")), "loi_giai": _buoc(x.get("loi_giai")), "nguon": str(x.get("nguon") or "").strip()} for x in tt if _s(x.get("de"))]})
    kt = dl.get("kien_thuc") if isinstance(dl.get("kien_thuc"), list) else []
    return {"ten": str(dl.get("ten") or "Phiếu ví dụ mẫu").strip(), "lop": dl.get("lop"), "bai": str(dl.get("bai") or "").strip(), "muc": dl.get("muc") if dl.get("muc") in MUC else "tb_kha",
            "tai_lieu": bool(dl.get("tai_lieu")), "ghi_chu_ai": str(dl.get("ghi_chu_ai") or "").strip(), "kien_thuc": [_s(x) for x in kt if _s(x)], "dang": ds}


def kiem_tra(dl):
    loi, cb = [], []
    if not dl["dang"]:
        return ["Chưa có dạng nào (khoá \"dang\" phải là danh sách)."], cb
    if len(dl["dang"]) > 6:
        loi.append("Tối đa 6 dạng cho một phiếu 2 trang.")
    if not dl["kien_thuc"]:
        cb.append("chưa có kiến thức trọng tâm")
    def soat(noi, c):
        chu = [c["de"], c["dap_so"]] + (c["loi_giai"] if isinstance(c["loi_giai"], list) else [c["loi_giai"]])
        if any(TL._so_dollar_le(x) for x in chu):
            loi.append(f"{noi}: số dấu $ bị lẻ.")
        h = c["hinh"]
        if h and ("\\begin{tikzpicture}" not in h or h.count("\\begin{tikzpicture}") != h.count("\\end{tikzpicture}") or h.count("{") != h.count("}")):
            loi.append(f"{noi}: mã hình TikZ chưa đầy đủ.")
    for j, k in enumerate(dl["kien_thuc"], 1):
        if TL._so_dollar_le(k):
            loi.append(f"Kiến thức {j}: số dấu $ bị lẻ.")
    for i, d in enumerate(dl["dang"], 1):
        if not d["vi_du"]["de"]:
            loi.append(f"Dạng {i}: thiếu đề ví dụ mẫu.")
        if not d["vi_du"]["loi_giai"]:
            loi.append(f"Dạng {i}: ví dụ mẫu chưa có lời giải.")
        soat(f"Dạng {i}, ví dụ mẫu", d["vi_du"])
        if not d["tuong_tu"]:
            loi.append(f"Dạng {i}: chưa có câu tương tự.")
        elif len(d["tuong_tu"]) != 3:
            cb.append(f"dạng {i} có {len(d['tuong_tu'])} câu tương tự (mẫu là 3)")
        for k, c in enumerate(d["tuong_tu"], 1):
            soat(f"Dạng {i}, câu {i}.{k}", c)
    if dl["tai_lieu"]:
        thieu = [t for i, d in enumerate(dl["dang"], 1) for t, c in [(f"ví dụ {i}", d["vi_du"])] + [(f"{i}.{k}", c) for k, c in enumerate(d["tuong_tu"], 1)] if not c["nguon"]]
        if thieu:
            cb.append("chưa rõ lấy từ đâu trong tài liệu: " + ", ".join(thieu) + " — thầy đối chiếu lại")
    return loi, cb


# ---------------------------------------------------------------- LaTeX
def _hinh(c, cao):
    return "\\par\\vspace{2pt}{\\centering\\adjustbox{max width=0.8\\hsize,max totalheight=" + str(cao) + "cm}{" + c["hinh"] + "}\\par}" if c["hinh"] else ""


def _trai(i, d):
    v = d["vi_du"]
    t = f"\\textbf{{\\color{{xanhDam}}Ví dụ {i}.}} {v['de']}{_hinh(v, 3)}\\par\\vspace{{3pt}}\\textbf{{\\color{{green!40!black}}Lời giải}}\\par\n"
    for k, b in enumerate(v["loi_giai"], 1):
        t += f"\\hangindent=2.1em\\hangafter=1\\noindent\\makebox[2.1em][l]{{\\small\\textbf{{B{k}.}}}}{b}\\par\\vspace{{1.5pt}}\n"
    return t + (f"\\noindent\\textbf{{Đáp số:}} {v['dap_so']}\\par\n" if v["dap_so"] else "")


def _phai(i, d, viet=0.0):
    t = ""
    for k, c in enumerate(d["tuong_tu"], 1):
        t += f"\\noindent\\textbf{{{i}.{k}.}} {c['de']}{_hinh(c, 2.4)}\\par" + (f"\\cham{{{viet:.3f}cm}}" if viet else "") + "\\vspace{3pt}\n"
    return t


def _dau(dl, pt):
    cs = [d["vi_du"] for d in dl["dang"]] + [c for d in dl["dang"] for c in d["tuong_tu"]]
    return (TL._tien_to(cs, pt) + "\\usepackage[a4paper,top=1cm,left=1.1cm,right=1.1cm,textheight=" + str(CAO) + "cm,footskip=0.75cm,headheight=0pt,headsep=0pt]{geometry}\n"
            "\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{0pt}\\setlength{\\topskip}{0pt}\\setlength{\\fboxsep}{4pt}\\raggedbottom\\emergencystretch=2em\n"
            "\\definecolor{xanhDam}{RGB}{13,71,161}\n"
            "\\newcommand{\\cham}[1]{\\nointerlineskip\\cleaders\\vbox to 0.65cm{\\vfil\\hbox to\\hsize{\\color{black!55}\\dotfill}}\\vskip#1\\relax\\nointerlineskip\\hbox{}}\n")


def _qr(url):
    return "\\qrcode[height=1.8cm,level=L]{" + re.sub(r"([%#])", r"\\\1", url) + "}"


def _dap_so_nguoc(dl):
    """Dải đáp số in ngược ở cuối phiếu: làm xong mới xoay tờ giấy để dò."""
    ds = [f"\\mbox{{\\textbf{{{i}.{k}.}}~{c['dap_so']}}}" for i, d in enumerate(dl["dang"], 1) for k, c in enumerate(d["tuong_tu"], 1) if c["dap_so"]]
    if not ds:
        return ""
    return ("\\rotatebox{180}{\\begin{minipage}{\\textwidth}\\footnotesize\\raggedright{\\color{black!45}\\hrule}\\vspace{2pt}\\textbf{Đáp số} \\textit{(làm xong mới xoay tờ giấy để dò)}:\\quad "
            + " \\quad\n".join(ds) + "\\end{minipage}}")


def _khoi_dau(dl, truong, qr=""):
    rong = "\\dimexpr\\textwidth-2.5cm\\relax" if qr else "\\textwidth"
    t = "\\begin{minipage}{\\textwidth}\\begin{minipage}[c]{" + rong + "}{\\centering" + (f"{{\\small\\bfseries {TL._tx(truong)}}}\\par" if (truong or "").strip() else "")
    t += f"{{\\large\\bfseries\\color{{xanhDam}} {TL._tx(dl['ten'])}}}\\par" + (f"{{\\small {TL._tx(dl['bai'])}}}\\par" if dl["bai"] and dl["bai"].lower() not in dl["ten"].lower() else "") + "}\n"
    t += "\\vspace{4pt}{\\small Họ và tên: \\dotfill\\ Lớp: \\makebox[2.2cm]{\\dotfill}}\\end{minipage}"
    t += ("\\hfill\\begin{minipage}[c]{2.2cm}\\centering " + _qr(qr) + "\\\\[1pt]{\\tiny Quét xem lời giải}\\end{minipage}" if qr else "") + "\\par\n"
    if dl["kien_thuc"]:
        t += ("\\vspace{4pt}\\fcolorbox{xanhDam!60}{xanhDam!5}{\\begin{minipage}{\\dimexpr\\textwidth-9pt\\relax}\\textbf{\\color{xanhDam}KIẾN THỨC TRỌNG TÂM}"
              + ("\\setlength{\\multicolsep}{1pt}\\begin{multicols}{2}\\raggedcolumns" if len(dl["kien_thuc"]) >= 4 else "") + "\\begin{itemize}\n" + "\n".join("\\item " + k for k in dl["kien_thuc"]) + "\n\\end{itemize}"
              + ("\\end{multicols}" if len(dl["kien_thuc"]) >= 4 else "") + "\\par\\vspace{4pt}\\hbox{}\\vspace{-\\baselineskip}\\vspace{4pt}\\end{minipage}}\\par\n")
    return t + "\\end{minipage}"


def _thanh(i, d):
    return ("\\colorbox{xanhDam}{\\begin{minipage}{\\dimexpr\\textwidth-8pt\\relax}\\color{white}\\textbf{Dạng " + f"{i}. {TL._tx(d['ten'])}" + "}\\hfill{\\small Ví dụ mẫu \\textbar\\ Luyện tập tương tự}\\end{minipage}}")


def tex_do(dl, pt, truong, qr="", cuoi=""):
    """Tài liệu chỉ để ĐO: in ra log chiều cao (pt) của từng khối."""
    t = _dau(dl, pt) + "\\newsavebox\\hop\\newcommand{\\doCao}[1]{\\typeout{CAO #1 \\the\\dimexpr\\ht\\hop+\\dp\\hop\\relax}}\n\\begin{document}\n"
    def do(ten, nd):
        return f"\\typeout{{KHOI {ten}}}\\sbox\\hop{{{nd}}}\\doCao{{{ten}}}\n"
    mp = lambda nd: f"\\begin{{minipage}}[t]{{{COT}cm}}\\vspace{{0pt}}{nd}\\end{{minipage}}"
    t += do("dau", _khoi_dau(dl, truong, qr)) + (do("cuoi", cuoi) if cuoi else "")
    for i, d in enumerate(dl["dang"], 1):
        t += do(f"thanh{i}", _thanh(i, d)) + do(f"trai{i}", mp(_trai(i, d))) + do(f"phai{i}", mp(_phai(i, d)))
    return t + "x\\end{document}\n"


def tex_phieu(dl, pt, truong, gv, trang, dong_ke=True, qr="", cuoi=""):
    """trang = [[(i, cao_hang, cho_viet, thua_trai)…] mỗi trang]"""
    tat = "" if dong_ke else "\\renewcommand{\\cham}[1]{\\vskip#1\\relax\\nointerlineskip\\hbox{}}\n"      # tắt dòng kẻ: vẫn chừa đúng chỗ trống để viết
    t = _dau(dl, pt) + tat + ("\\pagestyle{fancy}\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}" + (f"\\fancyfoot[L]{{\\scriptsize Giáo viên: {TL._tx(gv)}}}" if (gv or "").strip() else "")
         + "\\fancyfoot[R]{\\scriptsize Trang \\thepage}\n\\begin{document}\n")
    for p, hang in enumerate(trang):
        t += "\\newpage\n" if p else _khoi_dau(dl, truong, qr) + f"\\par\\nointerlineskip\\vspace{{{KHE}cm}}\n"
        for i, H, viet, thua in hang:
            d = dl["dang"][i - 1]
            trai = _trai(i, d)
            if thua > 2.2 and dong_ke:                              # lời giải mẫu ngắn hơn cột phải → phần dưới để ghi chú
                trai += f"\\vspace{{0.2cm}}{{\\small\\itshape\\color{{black!60}}Ghi nhớ của em:}}\\par\\cham{{{int((thua - 0.8) / 0.65) * 0.65:.3f}cm}}"
            cot = lambda nd: f"\\begin{{minipage}}[t][{H:.3f}cm][t]{{{COT}cm}}\\vspace{{0pt}}{nd}\\end{{minipage}}"
            t += ("\\nointerlineskip" + _thanh(i, d) + "\\par\\nointerlineskip\\vspace{3pt}\n\\hbox to\\textwidth{" + cot(trai) + "\\hfil{\\color{xanhDam!50}\\vrule width 0.5pt}\\hfil "
                  + cot(_phai(i, d, viet)) + f"}}\\par\\nointerlineskip\\vspace{{{KHE}cm}}\n")
    return t + (cuoi + "\\par\n" if cuoi else "") + "\\end{document}\n"


def tex_loi_giai(dl, gv=""):
    """Lời giải đầy đủ các câu tương tự cho HỌC SINH xem trên điện thoại (qua mã QR): khổ hẹp, một cột, chữ to."""
    cs = [c for d in dl["dang"] for c in d["tuong_tu"]]
    t = TL._tien_to(cs, 12) + ("\\usepackage[paperwidth=10.5cm,paperheight=18.5cm,margin=0.6cm,bottom=1.1cm,footskip=0.6cm]{geometry}\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{3pt}\\emergencystretch=3em\n"
         "\\definecolor{xanhDam}{RGB}{13,71,161}\\pagestyle{fancy}\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}" + (f"\\fancyfoot[L]{{\\scriptsize Giáo viên: {TL._tx(gv)}}}" if (gv or "").strip() else "")
         + "\\fancyfoot[R]{\\scriptsize\\thepage}\n\\begin{document}\\raggedright\n")
    t += f"{{\\centering\\textbf{{\\color{{xanhDam}}LỜI GIẢI}}\\par\\textbf{{{TL._tx(dl['ten'])}}}\\par}}\\vspace{{4pt}}\n"
    for i, d in enumerate(dl["dang"], 1):
        t += f"\\Needspace{{6\\baselineskip}}\\colorbox{{xanhDam}}{{\\begin{{minipage}}{{\\dimexpr\\textwidth-2\\fboxsep\\relax}}\\color{{white}}\\textbf{{Dạng {i}. {TL._tx(d['ten'])}}}\\end{{minipage}}}}\\par\n"
        for k, c in enumerate(d["tuong_tu"], 1):
            t += f"\\Needspace{{4\\baselineskip}}\\textbf{{\\color{{xanhDam}}Câu {i}.{k}.}} {c['de']}{_hinh(c, 4)}\\par\\textit{{\\color{{green!40!black}}Lời giải.}}\\par\\nopagebreak\n"
            t += "".join(f"{b}\\par\n" for b in c["loi_giai"]) or "(chưa có lời giải)\\par\n"
            t += (f"\\textbf{{Đáp số:}} {c['dap_so']}\\par\n" if c["dap_so"] else "") + "\\vspace{2pt}{\\color{black!25}\\hrule}\\vspace{4pt}\n"
    return t + "\\end{document}\n"


def tex_dap_an(dl, gv=""):
    cs = [c for d in dl["dang"] for c in d["tuong_tu"]]
    t = TL._tien_to(cs) + "\\usepackage[margin=1.5cm]{geometry}\\pagestyle{empty}\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{3pt}\n\\begin{document}\n"
    t += f"\\begin{{center}}{{\\large\\bfseries ĐÁP ÁN – {TL._tx(dl['ten'])}}}\\end{{center}}\\begin{{multicols}}{{2}}\n"
    for i, d in enumerate(dl["dang"], 1):
        t += f"\\Needspace{{3\\baselineskip}}\\textbf{{\\color{{blue!60!black}}Dạng {i}. {TL._tx(d['ten'])}}}\\par\n"
        for k, c in enumerate(d["tuong_tu"], 1):
            t += f"\\textbf{{{i}.{k}.}} {' '.join(c['loi_giai'])}" + (f" \\textbf{{ĐS:}} {c['dap_so']}" if c["dap_so"] else "") + "\\par\n"
    return t + "\\end{multicols}" + (f"{{\\scriptsize Giáo viên: {TL._tx(gv)}}}" if (gv or "").strip() else "") + "\\end{document}\n"


def _chay(tex, luot=1):
    """→ (đường dẫn pdf tạm hoặc None, log, thư mục tạm)"""
    from nh_core import tim_pdflatex
    pdfl = tim_pdflatex()
    if not pdfl:
        raise RuntimeError("Không tìm thấy pdflatex (cài MacTeX / MiKTeX).")
    tam = tempfile.mkdtemp(prefix="vdm_")
    open(os.path.join(tam, "t.tex"), "w", encoding="utf-8").write(tex)
    log = ""
    for _ in range(luot):
        r = subprocess.run([pdfl, "-interaction=nonstopmode", "-halt-on-error", "t.tex"], cwd=tam, capture_output=True, text=True, errors="ignore", timeout=240)
        log = r.stdout or ""
    p = os.path.join(tam, "t.pdf")
    return (p if os.path.exists(p) else None), log, tam


def _do(dl, pt, truong, qr="", cuoi=""):
    p, log, tam = _chay(tex_do(dl, pt, truong, qr, cuoi))
    shutil.rmtree(tam, ignore_errors=True)
    if not p:
        khoi = re.findall(r"KHOI (\w+)", log)
        k = khoi[-1] if khoi else ""
        so = re.sub(r"\D", "", k)
        noi = "phần đầu / kiến thức trọng tâm" if k == "dau" else "đáp số các câu tương tự" if k == "cuoi" else f"dạng {so}, " + ("ví dụ mẫu" if k.startswith("trai") else "câu tương tự" if k.startswith("phai") else "tên dạng") if so else "phần khai báo"
        loi = [x for x in log.splitlines() if x.startswith("!")][:2]
        raise RuntimeError(f"Lỗi LaTeX ở {noi}: " + " | ".join(loi or ["xem lại công thức / hình"]))
    return {a: float(b) / 28.4528 for a, b in re.findall(r"CAO (\w+) ([\d.]+)pt", log)}


def _xep(dl, h, viet_min, so_trang=2):
    """Chia hàng vào 2 trang; → danh sách trang hoặc None nếu không vừa."""
    n = len(dl["dang"])
    can = []
    for i, d in enumerate(dl["dang"], 1):
        can.append((h[f"thanh{i}"] + 0.11 + KHE, max(h[f"trai{i}"], h[f"phai{i}"] + viet_min * len(d["tuong_tu"])) + 0.1))
    tot = None
    for c in range(1, n + 1):
        nhom = [list(range(c)), list(range(c, n))]
        cho = [CAO - h["dau"] - KHE - 0.15, CAO - 0.15]
        if "cuoi" in h:
            cho[1 if nhom[1] else 0] -= h["cuoi"] + 0.05          # chừa chỗ cho dải đáp số ở cuối phiếu
        du = [cho[p] - sum(sum(can[i]) for i in g) for p, g in enumerate(nhom)]
        if min(du) < 0:
            continue
        diem = min(du[p] / len(g) for p, g in enumerate(nhom) if g) if n > 1 and nhom[1] else -1      # -1: chỉ một trang, dùng khi không còn cách nào
        if tot is None or diem > tot[0]:
            tot = (diem, nhom, du)
    if not tot:
        return None
    trang = []
    for g, du in zip(tot[1], tot[2]):
        if g:
            hang = []
            for i in g:
                H = can[i][1] + du / len(g)
                hang.append((i + 1, H, (H - 0.1 - h[f"phai{i + 1}"]) / len(dl["dang"][i]["tuong_tu"]), H - h[f"trai{i + 1}"]))
            trang.append(hang)
    return trang


def _lam_loi_giai(dl, gv, out, ten, xem_truoc, qr_url, luu_drive, mat_khau, thu_muc_drive, cb):
    """Tạo file lời giải cho học sinh, đưa lên Drive nếu có cấu hình → (link cho mã QR, [file])."""
    if qr_url and not re.match(r"https?://\S+$", qr_url):
        raise ValueError("Link lời giải cho mã QR phải bắt đầu bằng http:// hoặc https:// và không có khoảng trắng.")
    if xem_truoc:                                           # xem trước: không đẩy file lên Drive, chỉ giữ đúng chỗ mã QR
        return qr_url or "https://drive.google.com/", []
    thieu = [f"{i}.{k}" for i, d in enumerate(dl["dang"], 1) for k, c in enumerate(d["tuong_tu"], 1) if not c["loi_giai"]]
    if thieu:
        cb.append("câu " + ", ".join(thieu) + " chưa có lời giải trong file quét QR")
    p, log, tam = _chay(tex_loi_giai(dl, gv), 2)
    try:
        if not p:
            raise RuntimeError("File lời giải bị lỗi LaTeX: " + " | ".join([x for x in log.splitlines() if x.startswith("!")][:2]))
        f = os.path.join(out, ten + " - Lời giải.pdf"); shutil.copyfile(p, f)
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    da_len = False
    if luu_drive:
        try:
            qr_url = TL.dua_len_drive(f, os.path.basename(f), luu_drive, mat_khau); da_len = True
        except Exception as e:
            cb.append(f"không đẩy được lời giải lên Drive ({e})" + ("; mã QR dùng link dự phòng" if qr_url else ""))
    if thu_muc_drive:
        if os.path.isdir(os.path.expanduser(thu_muc_drive)):
            shutil.copyfile(f, os.path.join(os.path.expanduser(thu_muc_drive), os.path.basename(f))); da_len = True
        else:
            cb.append("không thấy thư mục Drive trên máy: " + thu_muc_drive)
    if not qr_url:
        cb.append("chưa có link lời giải nên phiếu KHÔNG in mã QR")
    elif not da_len:
        cb.append("nhớ tải file “Lời giải” lên đúng link của mã QR thì học sinh mới xem được")
    return qr_url, [f]


def xuat(dl, gv="", truong="", co_chu="auto", dap_an=True, xem_truoc=False, dong_ke=True, dap_so=True, in_qr=False, qr_url="", luu_drive="", mat_khau="", thu_muc_drive=""):
    dl = chuan(dl)
    loi, _ = kiem_tra(dl)
    if loi:
        raise ValueError("; ".join(loi[:5]))
    nac = [x for x in NAC if co_chu == "auto" or x[0] == int(co_chu)]
    if co_chu != "auto":
        nac = [(int(co_chu), v) for v in (2.6, 1.95, 1.3, 0.65)]
    out = os.path.join(tempfile.gettempdir(), "vdm_xem") if xem_truoc else os.path.join(os.path.dirname(TL.thu_muc_ra()), "Phiếu ví dụ mẫu")
    os.makedirs(out, exist_ok=True)
    ten = TL._ten_tep(time.strftime("%d-%m-%Y ") + dl["ten"].replace("–", "-"))
    cuoi, ds, cb = _dap_so_nguoc(dl) if dap_so else "", [], []
    qr, ds_lg = _lam_loi_giai(dl, gv, out, ten, xem_truoc, (qr_url or "").strip(), (luu_drive or "").strip(), mat_khau, (thu_muc_drive or "").strip(), cb) if in_qr else ("", [])
    do, trang = {}, None
    for pt, v in nac:
        if pt not in do:
            do[pt] = _do(dl, pt, truong, qr, cuoi)
        trang = _xep(dl, do[pt], v)
        if trang:
            break
    if not trang:
        raise ValueError("Nội dung quá dài, không ép vừa 2 trang A4 được: thầy bớt một dạng, rút gọn lời giải mẫu" + ("" if co_chu == "auto" else ", hoặc chọn cỡ chữ Tự chọn") + ".")
    p, log, tam = _chay(tex_phieu(dl, pt, truong, gv, trang, dong_ke, qr, cuoi), 2)
    try:
        if not p:
            raise RuntimeError("Không biên dịch được: " + " | ".join([x for x in log.splitlines() if x.startswith("!")][:2]))
        m = re.search(r"\((\d+) pages?", log); so = int(m.group(1)) if m else 0
        dich = os.path.join(out, ten + ".pdf"); shutil.copyfile(p, dich)
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    ds = [dich] + ds_lg
    if pt <= 9:
        cb.append(f"nhiều nội dung nên chữ chỉ còn {pt}pt; bớt một dạng thì chữ to hơn")
    if len(trang) == 1:
        cb.append("chỉ có 1 dạng nên phiếu gọn trong 1 trang")
    if so != len(trang):
        cb.append(f"phiếu ra {so} trang, thầy xem lại")
    if dap_an and not xem_truoc:
        q, log, tam = _chay(tex_dap_an(dl, gv), 2)
        if q:
            f = os.path.join(out, ten + " - Đáp án.pdf"); shutil.copyfile(q, f); ds.append(f)
        else:
            cb.append("file đáp án bị lỗi LaTeX (phiếu học sinh vẫn dùng được)")
        shutil.rmtree(tam, ignore_errors=True)
    return {"pdf": dich, "ds": ds, "trang": so, "chu": pt, "canh_bao": cb}


# ---------------------------------------------------------------- prompt + mẫu đã lưu
YC_MUC = {
    "tb_kha": {"dang": "mức thông hiểu đến vận dụng vừa sức", "buoc": "3–5 bước, mỗi bước 1–2 dòng, nêu rõ dùng công thức nào; không nhảy bước",
               "kt": "4–6 ý NGẮN (định nghĩa, công thức, điều kiện, chỗ hay nhầm)", "vd": "một ví dụ mẫu tiêu biểu, số đẹp",
               "tt": "câu 1 chỉ đổi số liệu; câu 2 đổi cách hỏi hoặc dấu / hệ số; câu 3 nhích thêm một bước hoặc gắn thực tế đơn giản"},
    "kha_gioi": {"dang": "mức vận dụng đến vận dụng cao, có ít nhất một dạng phối hợp nhiều kiến thức hoặc chứa tham số", "buoc": "4–6 bước, mỗi bước 1–2 dòng; nêu ý tưởng then chốt (vì sao đặt / biến đổi như vậy), bỏ qua phép tính vụn vặt",
                 "kt": "4–6 ý NGẮN (công thức, kết quả mở rộng hay dùng, dấu hiệu nhận dạng, bẫy điều kiện)", "vd": "một ví dụ mẫu có chiều sâu, cần suy luận chứ không chỉ thay công thức",
                 "tt": "câu 1 cùng độ khó với ví dụ; câu 2 đổi giả thiết, thêm tham số hoặc hỏi ngược; câu 3 vận dụng cao hoặc bài toán thực tế cần lập mô hình"}}


YC_THCS = {
    8: "KHÔNG dùng hệ phương trình, công thức nghiệm phương trình bậc hai, tỉ số lượng giác, góc nội tiếp (học ở lớp 9 trở lên).",
    9: "KHÔNG dùng kiến thức lớp 10 trở lên: vectơ, định lí côsin / sin trong tam giác thường, xét dấu tam thức bậc hai, đạo hàm, kí hiệu khoảng / đoạn cho tập nghiệm (viết $x\\ge 1$, không viết $[1;+\\infty)$).",
}


def prompt(lop="", bai="", so_dang=4, de_go="", co_tep=False, ghi_chu="", muc="tb_kha", tai_lieu=False):
    so_dang = max(1, min(6, int(so_dang or 4)))
    muc = muc if muc in MUC else "tb_kha"; y = YC_MUC[muc]
    van = "\n--- VĂN BẢN THẦY DÁN ---\n" + de_go.strip() + "\n--- HẾT ---" if de_go.strip() else ""
    if tai_lieu:
        nguon = ("CHỈ DÙNG TÀI LIỆU CỦA THẦY: " + " và ".join(([ "ảnh / PDF đính kèm"] if co_tep or not van else []) + (["văn bản dán bên dưới"] if van else [])) + "."
                 + (f" Trọng tâm cần lấy: lớp {lop}, {bai}." if bai else "") + van
                 + """

QUY TẮC BẮT BUỘC VỀ NGUỒN (ưu tiên hơn mọi yêu cầu khác)
- Đọc HẾT tài liệu trước khi chọn. Mọi đề bài (ví dụ mẫu và câu tương tự) phải là câu CÓ THẬT trong tài liệu, chép đúng số liệu, kí hiệu, yêu cầu. KHÔNG tự chế câu, KHÔNG đổi số, KHÔNG lấy câu từ nơi khác. Chỉ được bỏ số thứ tự câu, bỏ các phương án A, B, C, D (chuyển thành câu hỏi tự luận) hoặc tách lấy một ý của câu nhiều ý.
- Mỗi câu ghi "nguon": vị trí trong tài liệu, vd "trang 2, Câu 5" hoặc "ảnh 1, Bài 3b".
- Kiến thức trọng tâm lấy từ phần lí thuyết của tài liệu; tài liệu không có thì chỉ tóm tắt đúng những kiến thức các câu đã chọn cần dùng.
- Lời giải: tài liệu có lời giải thì theo cách giải đó và trình bày gọn lại; không có thì tự giải. Đáp án trong tài liệu mà sai thì ghi đáp án đúng và nói rõ trong "ghi_chu_ai".
- Tài liệu không đủ câu: lấy ít câu hơn, bớt dạng (mỗi dạng cần ít nhất 1 ví dụ và 1 câu tương tự) và ghi vào "ghi_chu_ai" còn thiếu gì. Chỗ mờ, không đọc chắc chắn thì bỏ câu đó, không đoán; ghi vào "ghi_chu_ai".
- Không mở được / không thấy tài liệu: KHÔNG soạn, chỉ trả lời "Chưa thấy tài liệu".""")
        yc_dang = f'tối đa {so_dang} dạng có trong tài liệu, gom các câu cùng dạng với nhau, xếp từ dễ đến khó; ưu tiên câu ở {y["dang"]}.'
        yc_vd = "chọn trong tài liệu câu tiêu biểu nhất của dạng (ưu tiên câu đã có lời giải)."
        yc_tt = "3 câu KHÁC cùng dạng lấy từ tài liệu (không trùng ví dụ, không trùng nhau), xếp từ dễ đến khó; không đủ 3 thì để ít hơn."
    else:
        nguon = f"Lớp {lop or '…'} – {bai or '(xác định theo tài liệu dưới đây)'}, sách Kết nối tri thức với cuộc sống (GDPT 2018)."
        if co_tep or van:
            nguon += " Tham khảo tài liệu của thầy" + (" trong ảnh / PDF đính kèm" if co_tep else "") + "; ví dụ có sẵn thì giữ nguyên số liệu, thiếu thì soạn thêm." + van
        yc_dang = f"đúng {so_dang} dạng trọng tâm của bài, xếp từ dễ đến khó, {y['dang']}."
        yc_vd = y["vd"] + "."
        yc_tt = f"ĐÚNG 3 câu cùng dạng với ví dụ: {y['tt']}. Đề ngắn, mỗi câu một yêu cầu."
    ng = ', "nguon": "trang …, câu …"' if tai_lieu else ""
    cau = f'{{"de": "…", "hinh": "", "dap_so": "…", "loi_giai": ["…", "…"]{ng}}}'
    dau = ' "tai_lieu": true, "ghi_chu_ai": "",\n' if tai_lieu else ""
    so_lop = int(lop) if str(lop).isdigit() else 0
    thcs = ("\nPHẠM VI LỚP " + str(so_lop) + " (THCS): chỉ dùng kiến thức học sinh đã học đến hết bài này. " + YC_THCS[so_lop]
            + " Câu chữ ngắn, dễ hiểu với học sinh THCS. Bài hình: vẽ hình, mỗi bước chứng minh ghi rõ căn cứ trong ngoặc; câu chỉ yêu cầu chứng minh thì để \"dap_so\" là \"\".") if so_lop in YC_THCS else ""
    cap = "THCS" if 6 <= so_lop <= 9 else "THPT"
    return f"""Bạn là giáo viên Toán {cap} giàu kinh nghiệm. Hãy soạn PHIẾU VÍ DỤ MẪU cho học sinh {MUC[muc]}: đọc ví dụ có lời giải ở cột trái rồi tự làm 3 câu tương tự ở cột phải. Phiếu in vừa 2 trang A4 nên viết gọn.

NGUỒN: {nguon}
{('GHI CHÚ CỦA THẦY: ' + ghi_chu.strip()) if ghi_chu.strip() else ''}{thcs}
YÊU CẦU
1. "kien_thuc": {y['kt']} đủ để làm các dạng bên dưới.
2. "dang": {yc_dang}
3. "vi_du": {yc_vd} "loi_giai" là danh sách {y['buoc']}; không ghi chữ "Bước 1" (app tự đánh B1, B2…).
4. "tuong_tu": {yc_tt}
5. Mỗi câu tương tự có "dap_so" và "loi_giai" là danh sách 2–4 bước ngắn, đủ để học sinh tự đối chiếu khi quét mã QR (không chỉ ghi kết quả). Tự giải lại để chắc chắn đáp số đúng.
6. Công thức viết LaTeX trong $...$ (số dấu $ chẵn). Trong JSON mọi dấu gạch chéo ngược viết đôi: \\\\frac, \\\\sqrt.
7. Cần hình thì viết TikZ đầy đủ \\\\begin{{tikzpicture}} … \\\\end{{tikzpicture}} vào "hinh" (rộng tối đa 5 cm){'; hình trong tài liệu thì vẽ lại cho đúng' if tai_lieu else ''}; không cần thì để "".
8. Chỉ trả về MỘT khối JSON hợp lệ, không giải thích thêm.

```json
{{"ten": "Phiếu ví dụ mẫu – tên bài", "lop": {lop or 10}, "bai": "{bai or 'Bài … : tên bài'}", "muc": "{muc}",
{dau} "kien_thuc": ["…", "…"],
 "dang": [
  {{"ten": "tên dạng toán ngắn",
   "vi_du": {{"de": "…", "hinh": "", "loi_giai": ["…", "…", "…"], "dap_so": "…"{ng}}},
   "tuong_tu": [{cau}, {cau}, {cau}]}}
 ]}}
```"""


def _kho():
    d = os.path.join(TL._goc(), "du-lieu", "tu_luan", "vi_du_mau")
    os.makedirs(d, exist_ok=True)
    return d


def luu(dl):
    """Lưu để dùng lại; trùng tên thì cập nhật."""
    dl = chuan(dl); f = TL._ten_tep(dl["ten"].replace("–", "-")) + ".json"
    json.dump({**dl, "tao": time.strftime("%Y-%m-%d %H:%M")}, open(os.path.join(_kho(), f), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return f


def ds():
    ra = []
    for f in os.listdir(_kho()):
        if f.endswith(".json"):
            try:
                x = json.load(open(os.path.join(_kho(), f), encoding="utf-8"))
                ra.append({"tep": f, "ten": x.get("ten"), "lop": x.get("lop"), "muc": MUC.get(x.get("muc"), MUC["tb_kha"]).lower(), "so_dang": len(x.get("dang") or []), "tao": x.get("tao") or ""})
            except (OSError, ValueError):
                pass
    return sorted(ra, key=lambda x: x["tao"], reverse=True)


def mo(tep):
    return chuan(json.load(open(os.path.join(_kho(), os.path.basename(tep)), encoding="utf-8")))


def bo(tep):
    """Bỏ khỏi danh sách: dời vào _cu/, không xoá."""
    cu = os.path.join(_kho(), "_cu"); os.makedirs(cu, exist_ok=True)
    tep = os.path.basename(tep)
    shutil.move(os.path.join(_kho(), tep), os.path.join(cu, time.strftime("%Y%m%d_%H%M%S_") + tep))
