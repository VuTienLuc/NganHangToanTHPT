# -*- coding: utf-8 -*-
"""
BẢN TRÌNH CHIẾU SỬA BÀI (Beamer 16:9) và BẢN LEFTNOTE (chừa lề ghi chú) cho từng mã đề — như bộ 4 file của phần mềm cũ:
  tex/BeamerTrang_101.tex : nền trắng chữ đen, mỗi slide 1 câu, chữ to — chiếu lên bảng để viết/sửa trực tiếp
  tex/BeamerXanh_101.tex  : nền xanh nhạt, thanh tiêu đề xanh, hiệu ứng chuyển slide — thao giảng, ôn tập
      mỗi câu: slide đề (bấm tiếp → tô đáp án đúng / hiện Đ-S / đáp số) rồi slide(s) lời giải
  tex/Leftnote_101.tex    : đề in 0,7 bề rộng trang, 0,3 bên phải là cột "Ghi chú" có dòng kẻ
Biên dịch bằng nh_core.bien_dich_thu_muc (cùng lúc với De_*.tex).
"""
import os, re, json
from k12word import tach_cau, BoChuyen

PHAN = [("TN", "PHẦN I. Trắc nghiệm nhiều phương án lựa chọn"), ("DS", "PHẦN II. Trắc nghiệm đúng sai"),
        ("TLN", "PHẦN III. Trả lời ngắn"), ("TL", "PHẦN IV. Tự luận")]

def tho(s):
    """Chuỗi thường → an toàn trong LaTeX."""
    return re.sub(r"(?<!\\)([&%#_])", r"\\\1", s or "")

def _pre_toan():
    pre = r"""\usepackage[utf8]{vietnam}
\input{Khaibao/KhaibaoToan}
\input{Khaibao/Khaibao}
\colorlet{mausection}{blue!70!black}\colorlet{mauchuong}{blue!70!black}\colorlet{mausubsection}{teal}
\usepackage{tkz-euclide,tkz-tab}
\usetikzlibrary{angles,intersections,shapes.geometric,arrows,decorations.markings,arrows.meta,patterns.meta}
\usetikzlibrary{shadows.blur,patterns,quotes,bending,matrix,positioning,calc}
\tikzset{>=stealth,line join=round,line cap=round}
\newcommand{\khungct}[1]{\tcboxmath[colback=mausection!5,colframe=mausection,boxsep=1pt,boxrule=1pt,arc is angular]{#1}}
\newcommand{\khung}[1]{\tcbox[colback=mausection!5,colframe=mausection,boxsep=1pt,boxrule=1pt,arc is angular]{#1}}
\def\chongbang{\rule[-14pt]{0pt}{33pt}}
\usepackage{bm}
\usepackage{casio580x}
\def\xuongdong{\break}
\IfFileExists{Image/GImage.tex}{\input{Image/GImage.tex}}{}
\usepackage{tikz-3dplot}
"""
    if os.environ.get("NH_THAY_VIETNAM"):
        pre = pre.replace("\\usepackage[utf8]{vietnam}", os.environ["NH_THAY_VIETNAM"])
    return pre


# --------------------------------------------------------------------------- phần đầu Beamer
def dau_beamer(thu_muc_tex, kieu, tt, ma_de, khung_de="2/3"):
    """Lấy các gói/macro toán từ file đề (KhaibaoToan, Khaibao, tkz…) nhưng bỏ những gì chỉ dành cho sách in."""
    pre = _pre_toan()
    ten = tho(tt.get("ten_ky_thi") or "")
    mon = tho(tt.get("mon") or "")
    if kieu == "xanh":
        giao_dien = r"""
\definecolor{xanhDam}{RGB}{13,71,161}\definecolor{xanhNhat}{RGB}{232,242,253}
\setbeamertemplate{background canvas}{\begin{tikzpicture}[remember picture,overlay]
  \shade[top color=xanhNhat,bottom color=white] (current page.south west) rectangle (current page.north east);
  \fill[xanhDam!10] (current page.south west) rectangle ([yshift=0.28cm]current page.south east);\end{tikzpicture}}
\setbeamercolor{frametitle}{fg=white,bg=xanhDam}
\setbeamertemplate{frametitle}{\nointerlineskip\begin{beamercolorbox}[wd=\paperwidth,ht=0.42cm,dp=0.14cm,leftskip=0.3cm]{frametitle}%
  {\small\bfseries\insertframetitle}\hfill{\scriptsize\insertframesubtitle}\hspace*{0.3cm}\end{beamercolorbox}\vspace*{0.05cm}}
\setbeamercolor{normal text}{fg=black!90}
\setbeamertemplate{footline}{\hspace*{0.3cm}{\fontsize{5}{6}\selectfont\color{xanhDam}\TENKY\ -- Mã đề \MADE}\hfill
  {\fontsize{5}{6}\selectfont\color{xanhDam}\insertframenumber/\inserttotalframenumber}\hspace*{0.3cm}\vspace*{0.06cm}}
\newcommand{\hieuung}{\transfade[duration=0.3]}
\newcommand{\coChu}{\normalsize}
\colorlet{mauDung}{red!80!black}
"""
    else:
        giao_dien = r"""
\setbeamercolor{frametitle}{fg=black,bg=white}
\setbeamertemplate{frametitle}{\nointerlineskip\vspace*{0.06cm}{\small\bfseries\insertframetitle}\hfill
  {\scriptsize\insertframesubtitle}\par\vspace*{-0.18cm}\rule{\textwidth}{0.4pt}\vspace*{-0.05cm}}
\setbeamercolor{normal text}{fg=black}
\setbeamertemplate{footline}{\hspace*{0.3cm}{\fontsize{5}{6}\selectfont\color{black!50}\TENKY\ -- Mã đề \MADE}\hfill
  {\fontsize{5}{6}\selectfont\color{black!50}\insertframenumber/\inserttotalframenumber}\hspace*{0.3cm}\vspace*{0.04cm}}
\newcommand{\hieuung}{}
\newcommand{\coChu}{\normalsize}
\colorlet{mauDung}{red!80!black}
"""
    ti_le = {"1/2": "0.47", "2/3": "0.62", "day": "0.865"}.get(khung_de, "0.62")
    return (r"\documentclass[aspectratio=169,12pt,noamsthm]{beamer}" + "\n" + pre + r"""
\usepackage[shortlabels]{enumitem}
\setlist[itemize]{label=\textbullet}
\setlist[enumerate,1]{label=\arabic*.}\setlist[enumerate,2]{label=\alph*)}\setlist[enumerate,3]{label=\roman*.}
\usepackage{multicol}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{frametitle continuation}{}
\setbeamersize{text margin left=0.3cm,text margin right=0.3cm}
\setbeamertemplate{headline}{}
\def\TENKY{""" + ten + "}\\def\\MADE{" + ma_de + "}\\def\\MON{" + mon + r"""}
""" + giao_dien + r"""
% ---------- macro thay cho ex_test (đề trong kho dùng các lệnh này)
\providecommand{\immini}{}\renewcommand{\immini}[3][]{\par\noindent\begin{minipage}[t]{0.6\linewidth}\vspace{0pt}#2\end{minipage}\hfill
  \begin{minipage}[t]{0.37\linewidth}\vspace{0pt}\centering #3\end{minipage}\par}
\newenvironment{itemchoice}{\begin{enumerate}[label=\alph*),leftmargin=1.6em,itemsep=2pt]\let\itemch\item}{\end{enumerate}}
\NewDocumentEnvironment{listEX}{O{1}}{\ifnum#1>1 \begin{multicols}{#1}\fi\begin{itemize}[leftmargin=1.2em]}%
  {\end{itemize}\ifnum#1>1 \end{multicols}\fi}
\ExplSyntaxOn
\NewDocumentEnvironment{enumEX}{O{1)} m}{
  \tl_set:Nn \l_tmpa_tl {#1}
  \regex_replace_once:nnN {a} {\c{alph}*} \l_tmpa_tl \regex_replace_once:nnN {A} {\c{Alph}*} \l_tmpa_tl
  \regex_replace_once:nnN {1} {\c{arabic}*} \l_tmpa_tl \regex_replace_once:nnN {I} {\c{Roman}*} \l_tmpa_tl
  \int_compare:nT {#2>1} {\begin{multicols}{#2}}
  \exp_args:NV \enumEXbatdau \l_tmpa_tl
}{\end{enumerate}\int_compare:nT {#2>1} {\end{multicols}}}
\ExplSyntaxOff
\newcommand{\enumEXbatdau}[1]{\begin{enumerate}[label={#1},leftmargin=1.8em]}
\providecommand{\True}{}\providecommand{\loigiai}[1]{}\providecommand{\dapso}[1]{}
% ---------- co nội dung vừa khung: quá cao thì thu nhỏ
\newsavebox\hopCau
% cỡ chữ cân đối cho máy chiếu: soạn ở khổ hẹp (bề rộng / k) rồi phóng k lần cho đầy bề ngang,
% k tối đa 1,3 (≈ 8–10 dòng/slide, đọc rõ từ cuối lớp); không vừa thì thu nhỏ dần tới 1,0 rồi thu theo chiều cao
% chữ hơi đậm (viền nét 0,25pt) để nhìn rõ trên máy chiếu: \damNhe … \heDam
\providecommand{\damNhe}{\pdfliteral direct{2 Tr 0.25 w}}\providecommand{\heDam}{\pdfliteral direct{0 Tr 1 w}}
\newlength\rongTam\newlength\caoToiDa\setlength\caoToiDa{0.865\textheight}
% phần ĐỀ BÀI chỉ chiếm phần trên màn hình (1/2, 2/3…) — phía dưới để trống cho giáo viên viết, vẽ khi giảng
\newlength\caoDe\setlength\caoDe{TI_LE_DE\textheight}
% kéo đề bài sát ngay dưới thanh tiêu đề (bỏ khoảng trống mặc định của beamer)
\newcommand{\satTren}{\vspace*{-0.56cm}}
\newif\ifvuaKhung
\newcommand{\vuaKhung}[1]{\vuaKhungfalse
  \def\thuCo##1{\ifvuaKhung\else\setlength\rongTam{\dimexpr\linewidth*100/##1\relax}%
    \sbox\hopCau{\begin{minipage}[t]{\rongTam}\vspace{0pt}\coChu\damNhe\raggedright\parindent=0pt #1\heDam\end{minipage}}%
    \ifdim\dimexpr(\ht\hopCau+\dp\hopCau)*##1/100\relax<\caoToiDa\vuaKhungtrue\fi\fi}%
  \thuCo{130}\thuCo{122}\thuCo{114}\thuCo{107}\thuCo{100}%
  \ifvuaKhung\resizebox{\linewidth}{!}{\usebox\hopCau}\else\resizebox*{!}{\caoToiDa}{\usebox\hopCau}\fi}
% hình/bảng rộng hơn khung chữ thì thu cho vừa bề ngang
\newsavebox\hopHinh
\newcommand{\vuaRong}[1]{\sbox\hopHinh{#1}\ifdim\wd\hopHinh>\linewidth\resizebox{\linewidth}{!}{\usebox\hopHinh}\else\usebox\hopHinh\fi}
% câu hỏi: thử 1 cột (phóng to nhất có thể); quá cao thì đề bên trái – phương án bên phải
\newcommand{\vuaKhungCau}[2]{\vuaKhungfalse
  \def\thuCo##1{\ifvuaKhung\else\setlength\rongTam{\dimexpr\linewidth*100/##1\relax}%
    \sbox\hopCau{\begin{minipage}[t]{\rongTam}\vspace{0pt}\coChu\damNhe\raggedright\parindent=0pt #1\par #2\heDam\end{minipage}}%
    \ifdim\dimexpr(\ht\hopCau+\dp\hopCau)*##1/100\relax<\caoDe\vuaKhungtrue\fi\fi}%
  \thuCo{130}\thuCo{122}\thuCo{114}\thuCo{107}\thuCo{100}%
  \def\thuCo##1{\ifvuaKhung\else\setlength\rongTam{\dimexpr\linewidth*100/##1\relax}%
    \sbox\hopCau{\begin{minipage}[t]{\rongTam}\vspace{0pt}\coChu\damNhe\raggedright\parindent=0pt
      \begin{minipage}[t]{0.56\linewidth}\vspace{0pt}#1\end{minipage}\hfill
      \begin{minipage}[t]{0.41\linewidth}\vspace{0pt}\let\phuongAn\phuongAnDoc #2\end{minipage}\heDam\end{minipage}}%
    \ifdim\dimexpr(\ht\hopCau+\dp\hopCau)*##1/100\relax<\caoDe\vuaKhungtrue\fi\fi}%
  \thuCo{125}\thuCo{112}\thuCo{100}%
  \ifvuaKhung\resizebox{\linewidth}{!}{\usebox\hopCau}\else\resizebox*{!}{\caoDe}{\usebox\hopCau}\fi}
% ---------- phương án: tự xếp 4 / 2 / 1 cột; slide 2 tô đáp án đúng
\newlength\rongPA\newlength\tamPA
\newcommand{\nhanPA}[2]{\alt<2->{\ifnum#2=1 \tikz[baseline=(n.base)]\node[circle,fill=mauDung,text=white,inner sep=1.2pt,font=\bfseries\small](n){#1};\else\textbf{#1.}\fi}{\textbf{#1.}}}
\newcommand{\phuongAn}[8]{\par\medskip
  \settowidth\rongPA{#1}\settowidth\tamPA{#3}\ifdim\tamPA>\rongPA\rongPA=\tamPA\fi
  \settowidth\tamPA{#5}\ifdim\tamPA>\rongPA\rongPA=\tamPA\fi\settowidth\tamPA{#7}\ifdim\tamPA>\rongPA\rongPA=\tamPA\fi
  \ifdim\rongPA<0.2\linewidth
    \noindent\makebox[0.25\linewidth][l]{\nhanPA{A}{#2}~#1}\makebox[0.25\linewidth][l]{\nhanPA{B}{#4}~#3}%
    \makebox[0.25\linewidth][l]{\nhanPA{C}{#6}~#5}\makebox[0.25\linewidth][l]{\nhanPA{D}{#8}~#7}\par
  \else\ifdim\rongPA<0.44\linewidth
    \noindent\makebox[0.5\linewidth][l]{\nhanPA{A}{#2}~#1}\makebox[0.5\linewidth][l]{\nhanPA{B}{#4}~#3}\par\smallskip
    \noindent\makebox[0.5\linewidth][l]{\nhanPA{C}{#6}~#5}\makebox[0.5\linewidth][l]{\nhanPA{D}{#8}~#7}\par
  \else
    \begin{itemize}[leftmargin=1.6em,label={},itemsep=2pt]\item[\nhanPA{A}{#2}] #1\item[\nhanPA{B}{#4}] #3
    \item[\nhanPA{C}{#6}] #5\item[\nhanPA{D}{#8}] #7\end{itemize}
  \fi\fi}
\newcommand{\phuongAnDoc}[8]{\begin{itemize}[leftmargin=1.6em,label={},itemsep=3pt,topsep=0pt]\item[\nhanPA{A}{#2}] #1\item[\nhanPA{B}{#4}] #3
    \item[\nhanPA{C}{#6}] #5\item[\nhanPA{D}{#8}] #7\end{itemize}}
\newcommand{\yDS}[3]{\item[\textbf{#1)}] #3\only<2->{\hfill\textbf{\textcolor{mauDung}{#2}}}}
\begin{document}
""").replace("TI_LE_DE", ti_le)

def boc_hinh(t):
    """Bọc tikzpicture / tabular ở mức ngoài cùng bằng \\vuaRong{…} để không tràn khung khi chữ được phóng to."""
    ra, i = [], 0
    while True:
        m = re.search(r"\\begin\{(tikzpicture|tabular|tabularx|longtable)\}", t[i:])
        if not m:
            ra.append(t[i:]); break
        a = i + m.start(); env = m.group(1)
        b = BoChuyen.tim_end(t, env, i + m.end())
        b = min(len(t), b + len(f"\\end{{{env}}}"))
        ra.append(t[i:a] + "\\vuaRong{" + t[a:b] + "}")
        i = b
    return "".join(ra)

def khung_cau(so, loai, tieu_phan, p, dap_an, xanh):
    p = dict(p, de=boc_hinh(p["de"]), lg=boc_hinh(p["lg"] or ""),
             y_giai=tuple(boc_hinh(x) if isinstance(x, str) else [boc_hinh(y) for y in x] for x in p["y_giai"]) if p["y_giai"] else None)
    de = p["de"].strip()
    than = ""
    if loai == "TN" and p["pa"] and len(p["pa"]) == 4:
        args = "".join(f"{{{x}}}{{{1 if 'ABCD'[j] == dap_an else 0}}}" for j, x in enumerate(p["pa"]))
        than += "\\phuongAn" + args
    elif loai == "DS" and p["pa"] and len(p["pa"]) == 4:
        than += "\\begin{itemize}[leftmargin=1.8em,label={},itemsep=3pt]\n" + "\n".join(
            f"\\yDS{{{'abcd'[j]}}}{{{'Đúng' if j < len(dap_an) and dap_an[j] == 'Đ' else 'Sai'}}}{{{x}}}"
            for j, x in enumerate(p["pa"])) + "\n\\end{itemize}"
    elif loai == "TLN":
        than += f"\\par\\medskip\\only<2->{{\\textbf{{\\textcolor{{mauDung}}{{Đáp số: {tho(dap_an)}}}}}}}"
    hai_slide = "<1-2>" if loai in ("TN", "DS", "TLN") else ""
    hu = "\\hieuung" if xanh else ""
    fr = (f"\\begin{{frame}}{hai_slide}[t]{{Câu {so}}}{{{tieu_phan}}}{hu}\n\\satTren\\vuaKhungCau{{{de}}}{{{than}}}\n\\end{{frame}}\n")
    # lời giải
    if p["y_giai"]:
        dau, ys, cuoi = p["y_giai"]
        lg = dau + "\n\\begin{itemchoice}\n" + "\n".join("\\itemch " + y for y in ys) + "\n\\end{itemchoice}\n" + cuoi
    else:
        lg = p["lg"] or ""
    if lg.strip():
        dap = (f"Đáp án: {dap_an}" if loai == "TN" else
               "Đáp án: " + " ".join(f"{'abcd'[j]}) {x}" for j, x in enumerate(dap_an[:4])) if loai == "DS" else
               f"Đáp số: {tho(dap_an)}" if loai == "TLN" else "")
        if p["y_giai"]:                      # Đúng/Sai: mỗi ý một slide lời giải → chữ to
            dau, ys, cuoi = p["y_giai"]
            for j, y in enumerate(ys):
                nd = ((dau.strip() + "\n\\par\\medskip\n") if j == 0 and dau.strip() else "") + \
                     f"\\textbf{{{'abcd'[j]})}} {y}" + (("\n\\par\\medskip\n" + cuoi) if j == 3 and cuoi.strip() else "")
                fr += (f"\\begin{{frame}}[t]{{Lời giải câu {so} -- ý {'abcd'[j]})}}{{{dap}}}{hu}\n"
                       f"\\vuaKhung{{{nd}}}\n\\end{{frame}}\n")
        elif len(lg) <= 1400:
            fr += (f"\\begin{{frame}}[t]{{Lời giải câu {so}}}{{{dap}}}{hu}\n\\vuaKhung{{{lg}}}\n\\end{{frame}}\n")
        else:                                # lời giải rất dài: tự sang nhiều slide, chữ lớn
            fr += (f"\\begin{{frame}}[t,allowframebreaks]{{Lời giải câu {so}}}{{{dap}}}{hu}\n\\large\n{lg}\n\\end{{frame}}\n")
    return fr

def tao_beamer(thu_muc_de, kieu="trang", khung_de="2/3", tat_ca=False):
    tex = os.path.join(thu_muc_de, "tex")
    du_lieu = json.load(open(os.path.join(tex, "_k12_cau.json"), encoding="utf-8"))
    try:
        tt = json.load(open(os.path.join(tex, "_thong_tin_de.json"), encoding="utf-8"))
    except OSError:
        tt = {}
    ra = []
    cac_ma = list(du_lieu.items())
    if not tat_ca:                      # mặc định chỉ xuất Beamer cho mã đề đầu tiên (vd 101) cho gọn
        cac_ma = cac_ma[:1]
    for ma_de, ds in cac_ma:
        than = [dau_beamer(tex, kieu, tt, ma_de, khung_de)]
        than.append(r"""\begin{frame}[plain]\centering\vspace*{1.2cm}
{\large """ + tho(tt.get("truong") or "") + r"""}\par\bigskip
{\LARGE\bfseries """ + tho(tt.get("ten_ky_thi") or "") + r"""}\par\medskip
{\Large """ + tho(tt.get("mon") or "") + r"""}\par\bigskip
{\Large\bfseries Mã đề """ + ma_de + r"""}\par\vfill
{\normalsize SỬA BÀI -- ĐÁP ÁN VÀ LỜI GIẢI CHI TIẾT}\par\medskip
{\small GV: """ + tho(tt.get("giao_vien") or "") + r"""}\par\vspace*{0.8cm}
\end{frame}
""")
        for loai, tieu in PHAN:
            cac = [c for c in ds if c["loai"] == loai]
            if not cac:
                continue
            than.append(f"\\begin{{frame}}[plain]\\centering\\vfill{{\\LARGE\\bfseries {tieu}}}\\par\\medskip"
                        f"{{\\large {len(cac)} câu}}\\vfill\\end{{frame}}\n")
            for so, c in enumerate(cac, 1):
                than.append(khung_cau(so, loai, tieu.split(".")[0], tach_cau(c), c.get("dap_an") or "", kieu == "xanh"))
        than.append("\\end{document}\n")
        ten = f"Beamer{'Xanh' if kieu == 'xanh' else 'Trang'}_{ma_de}.tex"
        open(os.path.join(tex, ten), "w", encoding="utf-8").write("".join(than))
        ra.append(ten)
    return ra

# --------------------------------------------------------------------------- LEFTNOTE
LEFTNOTE_BG = r"""
%==================== LEFTNOTE: đề 0,7 trang, cột ghi chú 0,3 bên phải ====================
\usepackage{eso-pic}
\AddToShipoutPictureBG{\begin{tikzpicture}[remember picture,overlay]
  \coordinate (G) at ([xshift=-0.3\paperwidth-0.25cm]current page.north east);
  \draw[gray!60,line width=0.6pt] ([yshift=-1.4cm]G) -- ([yshift=1.5cm]G |- current page.south);
  \node[anchor=north west,font=\small\bfseries\color{gray}] at ([xshift=0.25cm,yshift=-1.35cm]G) {\faPencil\ GHI CHÚ};
  \foreach \i in {1,...,34} \draw[gray!35,dotted,line width=0.5pt]
     ([xshift=0.25cm,yshift=-1.55cm-\i*0.72cm]G) -- ([xshift=-0.8cm,yshift=-1.55cm-\i*0.72cm]G -| current page.east);
\end{tikzpicture}}
"""

def tao_leftnote(thu_muc_de):
    tex = os.path.join(thu_muc_de, "tex")
    ra = []
    for f in sorted(os.listdir(tex)):
        m = re.match(r"De_(\d+)\.tex$", f)
        if not m:
            continue
        t = open(os.path.join(tex, f), encoding="utf-8").read()
        t = re.sub(r"%<<PHIEU_OMR\n[\s\S]*?%PHIEU_OMR>>\n", "", t)      # bản Leftnote không kèm phiếu trả lời
        t = re.sub(r"\\usepackage\[[^\]]*\]\{geometry\}",
                   lambda _: "\\usepackage[a4paper,left=1.5cm,right=7.2cm,top=1.5cm,bottom=1.6cm]{geometry}", t, 1)
        t = t.replace("\\begin{multicols}{2}", "").replace("\\end{multicols}", "")
        t = t.replace("\\begin{document}", LEFTNOTE_BG + "\\begin{document}", 1)
        ten = f"Leftnote_{m.group(1)}.tex"
        open(os.path.join(tex, ten), "w", encoding="utf-8").write(t)
        ra.append(ten)
    return ra

def xuat(thu_muc_de, leftnote=True, beamer=True, in_ra=print, khung_de="2/3", tat_ca=False, dien_thoai=False, co_chu_dt="14"):
    ds = []
    if leftnote:
        ds += tao_leftnote(thu_muc_de)
    if beamer:
        ds += tao_beamer(thu_muc_de, "trang", khung_de, tat_ca) + tao_beamer(thu_muc_de, "xanh", khung_de, tat_ca)
    in_ra(f"Đã tạo {len(ds)} file Leftnote/Beamer trong tex/ (biên dịch cùng đề PDF).")
    if dien_thoai:      # làm SAU CÙNG (Leftnote lấy từ De_*.tex cũ): thay De_101.tex / De_101_LoiGiai.tex bằng bản điện thoại, bỏ các bản đề cũ khác
        tex = os.path.join(thu_muc_de, "tex")
        for f in os.listdir(tex):
            if re.match(r"De_\d+_(TietKiem|LamBai)\.tex$", f):
                os.remove(os.path.join(tex, f))
        ds += tao_dien_thoai(thu_muc_de, True, co_chu_dt, in_ra)
    return ds


# --------------------------------------------------------------------------- PDF cho ĐIỆN THOẠI
# Trang dọc hẹp 9,5 × 17 cm (≈ 9:16 như màn hình điện thoại), chữ 14pt, một cột, phương án xếp dọc: mở ra là vừa bề ngang, chữ rõ không cần phóng to.
CO_CHU_DT = {"12": "12pt", "14": "14pt", "16": "17pt"}


def dau_dien_thoai(tt, ma_de, co_chu="14", loi_giai=False):
    ten = tho(tt.get("ten_ky_thi") or "")
    cc = CO_CHU_DT.get(str(co_chu), "14pt")
    return (r"\documentclass[" + cc + r",noamsthm]{extarticle}" + "\n"
            + _pre_toan() + r"""
\usepackage[paperwidth=9.5cm,paperheight=17cm,left=0.5cm,right=0.5cm,top=0.6cm,bottom=0.9cm,footskip=0.45cm]{geometry}
\usepackage[shortlabels]{enumitem}\usepackage{needspace}
\usepackage{fancyhdr}\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\fontsize{7}{8}\selectfont\color{black!55}""" + ten + r""" -- Mã đề """ + ma_de + (r" -- Lời giải" if loi_giai else "") + r"""}
\fancyfoot[R]{\fontsize{7}{8}\selectfont\color{black!55}\thepage}
\setlist{itemsep=2pt,topsep=2pt,parsep=0pt,leftmargin=1.5em}
\sloppy\emergencystretch=4em\setlength{\parindent}{0pt}\setlength{\parskip}{3pt}
\providecommand{\immini}{}\renewcommand{\immini}[3][]{#2\par\centering #3\par\raggedright}
\newenvironment{itemchoice}{\begin{enumerate}[label=\alph*),leftmargin=1.6em,itemsep=2pt]\let\itemch\item}{\end{enumerate}}
\NewDocumentEnvironment{listEX}{O{1}}{\begin{itemize}[leftmargin=1.2em]}{\end{itemize}}
\ExplSyntaxOn
\NewDocumentEnvironment{enumEX}{O{1)} m}{
  \tl_set:Nn \l_tmpa_tl {#1}
  \regex_replace_once:nnN {a} {\c{alph}*} \l_tmpa_tl \regex_replace_once:nnN {A} {\c{Alph}*} \l_tmpa_tl
  \regex_replace_once:nnN {1} {\c{arabic}*} \l_tmpa_tl \regex_replace_once:nnN {I} {\c{Roman}*} \l_tmpa_tl
  \exp_args:NV \enumEXbatdau \l_tmpa_tl
}{\end{enumerate}}
\ExplSyntaxOff
\newcommand{\enumEXbatdau}[1]{\begin{enumerate}[label={#1},leftmargin=1.8em]}
\providecommand{\True}{}\providecommand{\loigiai}[1]{}\providecommand{\dapso}[1]{}
\newsavebox\hopHinh
\newcommand{\vuaRong}[1]{\sbox\hopHinh{#1}\ifdim\wd\hopHinh>\linewidth\resizebox{\linewidth}{!}{\usebox\hopHinh}\else\usebox\hopHinh\fi}
\newcommand{\paDT}[2]{\par\noindent\hangindent=1.6em\hangafter=1 \textbf{#1.}~#2\par}
\newcommand{\paDS}[2]{\par\noindent\hangindent=1.6em\hangafter=1 \textbf{#1}~#2\par}
\newcommand{\paDung}[2]{\par\noindent\hangindent=1.6em\hangafter=1 \textbf{\textcolor{red!70!black}{#1.}}~\colorbox{green!15}{#2}\par}
\begin{document}
\raggedright
""")


def tao_dien_thoai(thu_muc_de, tat_ca=False, co_chu="14", in_ra=print):
    tex = os.path.join(thu_muc_de, "tex")
    du_lieu = json.load(open(os.path.join(tex, "_k12_cau.json"), encoding="utf-8"))
    try:
        tt = json.load(open(os.path.join(tex, "_thong_tin_de.json"), encoding="utf-8"))
    except OSError:
        tt = {}
    cac_ma = list(du_lieu.items())
    if not tat_ca:
        cac_ma = cac_ma[:1]
    ra = []
    for ma_de, ds in cac_ma:
        for lg_ in (False, True):
            than = [dau_dien_thoai(tt, ma_de, co_chu, lg_)]
            than.append(r"{\centering{\bfseries\large " + tho(tt.get("ten_ky_thi") or "") + r"}\par{\small " + tho(tt.get("mon") or "")
                        + r" -- Mã đề " + ma_de + (r" -- LỜI GIẢI" if lg_ else "") + r"}\par}\vspace{2pt}\hrule\vspace{4pt}" + "\n")
            if not lg_:
                than.append(r"{\small Họ và tên: \dotfill\ Lớp: \dotfill}\par\vspace{4pt}" + "\n")
            so = 0
            for loai, tieu in PHAN:
                cac = [c for c in ds if c["loai"] == loai]
                if not cac:
                    continue
                if len({c["loai"] for c in ds}) > 1:
                    than.append(f"\\par\\medskip{{\\bfseries {tho(tieu)}}}\\par\\smallskip\n")
                for c in cac:
                    so += 1
                    p = tach_cau(c)
                    de = boc_hinh(p["de"]).strip()
                    dap = c.get("dap_an") or ""
                    than.append(f"\\needspace{{5\\baselineskip}}\\noindent\\textbf{{Câu {so}.}} {de}\\par\n")
                    if loai == "TN" and p["pa"] and len(p["pa"]) == 4:
                        for j, x in enumerate(p["pa"]):
                            ten_pa = "ABCD"[j]
                            than.append(f"\\{'paDung' if lg_ and dap == ten_pa else 'paDT'}{{{ten_pa}}}{{{x}}}\n")
                    elif loai == "DS" and p["pa"] and len(p["pa"]) == 4:
                        for j, x in enumerate(p["pa"]):
                            kq = (" \\textbf{\\textcolor{red!70!black}{[" + ("Đúng" if j < len(dap) and dap[j] == "Đ" else "Sai") + "]}}") if lg_ else ""
                            than.append(f"\\paDS{{{'abcd'[j]})}}{{{x}{kq}}}\n")
                    elif loai == "TLN" and lg_:
                        than.append(f"\\par\\textbf{{\\textcolor{{red!70!black}}{{Đáp số: {tho(dap)}}}}}\\par\n")
                    if lg_:
                        lg = boc_hinh(p["lg"] or "")
                        if p["y_giai"]:
                            dau, ys, cuoi = p["y_giai"]
                            lg = boc_hinh(dau) + "\n\\begin{itemchoice}\n" + "\n".join("\\itemch " + boc_hinh(y) for y in ys) + "\n\\end{itemchoice}\n" + boc_hinh(cuoi)
                        if lg.strip():
                            dap_t = f" (đáp án {dap})" if loai == "TN" else ""
                            than.append(f"\\par\\noindent{{\\small\\color{{blue!50!black}}\\textbf{{Lời giải{dap_t}:}}}} {{\\small {lg}}}\\par\n")
                    than.append("\\medskip\\hrule\\medskip\n")
            than.append("\\end{document}\n")
            ten = f"De_{ma_de}_LoiGiai.tex" if lg_ else f"De_{ma_de}.tex"          # cùng cách đánh số như đề thường → ra De_101.pdf, LoiGiai_101.pdf
            open(os.path.join(tex, ten), "w", encoding="utf-8").write("".join(than))
            ra.append(ten)
    in_ra(f"Đã tạo {len(ra)} file đề + lời giải bản điện thoại (De_*, De_*_LoiGiai trong tex/; trang 9,5×17 cm, chữ {co_chu}pt) — thay bản đề thường.")
    return ra
