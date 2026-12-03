r"""🧾 Phiếu trả lời trắc nghiệm chấm bằng camera (app Chấm Phiếu VTL) in sẵn ở nửa trên trang 1 của đề.

Vẽ lại đúng mẫu "phiếu ngang 20 · 6 · 6" của app (scanvtl2026, OMR_T: khung 1290 × 909 đơn vị, in rộng 210 mm,
4 ô vuông đen ở góc + vạch định hướng) bằng TikZ, đặt tuyệt đối ở mép trên trang 1 (eso-pic) — vì thế app nhận
4 ô vuông và vị trí các ô tròn giống hệt phiếu in từ app. Mã đề được ghi + tô sẵn; tên bài in vào phiếu.
Phần đề bắt đầu cách mép dưới phiếu một khoảng trắng để camera nhận đúng 4 ô vuông.
"""
import re

# ---- toạ độ gốc của app (đơn vị canvas; trục y hướng xuống) — KHÔNG sửa: máy chấm đọc theo đúng các số này
W, H = 1290, 909
C = [(49, 46), (1240, 46), (1240, 860), (49, 860)]
BAR = (160, 37, 86, 19)
ID_Y = [162.8, 187.7, 211.9, 236.3, 261.2, 285.5, 310.4, 334.8, 359.7, 383.9]
SBD_X = [577, 603.7, 629.7, 656.3, 682.3, 709]
MD_X = [761.3, 787.5, 814.1]
P1_X = [[908.8, 937, 965.2, 993.4], [1074.6, 1102.8, 1131.1, 1159.2]]
P1_Y = [150.6, 176.9, 203.2, 229.8, 256.2, 282.8, 309.1, 335.4, 361.9, 388.2]
P2_X = [[125.4, 154.9], [228.7, 258.1], [331.9, 361.3]]
P2_Y = [[512.3, 537.6, 562.8, 587.8], [675.1, 700.3, 725.6, 750.8]]
P3_X0 = [466.4, 595.4, 724.4, 853.4, 982.4, 1111.4]
P3_DX = 27.03
P3_Y = [537.2, 562.9, 587.9, 613.2, 638.2, 663.5, 688.7, 713.8, 739.1, 764.1, 789.5]
SUC_CHUA = (20, 6, 6)            # phiếu có tối đa 20 câu TN · 6 câu Đúng/Sai · 6 câu trả lời ngắn

DV_MM = 210 / W                  # 1 đơn vị = 0,16279 mm (phiếu in rộng đúng 210 mm như app in)
CAO_MM = H * DV_MM               # ≈ 148 mm
KHOANG_TRANG_MM = 160            # phần đề bắt đầu từ 160 mm (≈ 17 mm trắng dưới hai ô vuông đáy)


def _pt(px):
    return f"{px * DV_MM * 72.27 / 25.4:.2f}pt"


def _thoat(s):
    s = str(s or "")
    s = s.replace("\\", "/")
    s = re.sub(r"([&%#_$])", r"\\\1", s)
    return s.replace("{", "(").replace("}", ")").replace("~", "-").replace("^", "")


def vua_suc_chua(n1, n2, n3):
    return n1 <= SUC_CHUA[0] and n2 <= SUC_CHUA[1] and n3 <= SUC_CHUA[2] and (n1 + n2 + n3) > 0


def preamble():
    """Gói + lệnh dùng chung (chèn trước \\begin{document} của mẫu đề)."""
    return (
        "%==================== PHIẾU TRẢ LỜI CHẤM CAMERA (Chấm Phiếu VTL) ====================\n"
        "\\usepackage{eso-pic}\n"
        "\\makeatletter\\newcommand{\\omrVua}[2]{\\sbox\\z@{#2}\\ifdim\\wd\\z@>#1\\resizebox{#1}{!}{\\usebox\\z@}\\else\\usebox\\z@\\fi}\\makeatother\n"
        f"\\newcommand{{\\omrChoTrong}}{{\\vspace*{{\\dimexpr {KHOANG_TRANG_MM}mm-1in-\\voffset-\\topmargin-\\headheight-\\headsep\\relax}}}}\n"
    )


def tikz_phieu(ma_de, tieu_de, n1, n2, n3):
    """Mã TikZ của phiếu (gốc toạ độ = góc trên trái trang)."""
    L = []
    a = L.append
    f = lambda px, dam=False: (r"\fontsize{" + _pt(px) + "}{" + _pt(px * 1.2) + r"}\selectfont\sffamily" + (r"\bfseries" if dam else ""))
    chu = lambda x, y, s, px, dam=False, neo="base west": a(f"\\node[anchor={neo},inner sep=0pt] at ({x},{y}) {{{f(px, dam)} {s}}};")
    tron = lambda x, y, r, to=False: a(f"\\draw[line width={1.5 * DV_MM:.3f}mm{',fill=black' if to else ''}] ({x},{y}) circle[radius={r}];")
    o_vuong = lambda x, y, n, w, h: [a(f"\\draw[line width={1.6 * DV_MM:.3f}mm] ({x + i * w},{y}) rectangle ++({w},{h});") for i in range(n)]

    a(f"\\begin{{tikzpicture}}[overlay,x={DV_MM:.5f}mm,y=-{DV_MM:.5f}mm,line cap=butt]")
    for (x, y) in C:
        a(f"\\fill ({x - 18.5},{y - 18.5}) rectangle ++(37,37);")
    bx, by, bw, bh = BAR
    a(f"\\fill ({bx},{by}) rectangle ++({bw},{bh});")
    chu(86, 152, "PHIẾU TRẢ LỜI TRẮC NGHIỆM", 25, True)
    a(f"\\node[anchor=base west,inner sep=0pt] at (86,192) {{{f(15.5, True)} \\omrVua{{{455 * DV_MM:.2f}mm}}{{{_thoat(tieu_de)}}}}};")
    gach = f"line width={DV_MM:.3f}mm,dash pattern=on {4 * DV_MM:.3f}mm off {4 * DV_MM:.3f}mm,black!80"
    chu(86, 238, "Họ và tên:", 16.5); a(f"\\draw[{gach}] (178,240) -- (541,240);")
    chu(86, 282, "Lớp:", 16.5); a(f"\\draw[{gach}] (135,284) -- (268,284);")
    chu(294, 282, "Ngày:", 16.5); a(f"\\draw[{gach}] (356,284) -- (541,284);")
    a(f"\\draw[line width={1.5 * DV_MM:.3f}mm,rounded corners={9 * DV_MM:.3f}mm] (86,307) rectangle ++(455,93);")
    for i, s in enumerate(["• Tô kín ô tròn bằng bút chì đen hoặc bút mực đen.", "• Không viết vào 4 ô vuông đen ở góc phiếu.",
                           "• Phần III: viết đáp án vào ô, rồi tô số bên dưới."]):
        chu(98, 338 + i * 25, s, 13.5)
    # Số báo danh, mã đề (mã đề ghi + tô sẵn)
    chu(628, 98, "SỐ BÁO DANH", 13.5, True, "base"); o_vuong(564, 109, 6, 26.5, 34)
    chu(787, 98, "MÃ ĐỀ", 13.5, True, "base"); o_vuong(748, 109, 3, 26.7, 34)
    so = ma_de if re.fullmatch(r"\d{3}", str(ma_de or "")) else ""
    for i, ch in enumerate(so):
        chu(748 + i * 26.7 + 13.35, 135, ch, 19, True, "base")
    for d, y in enumerate(ID_Y):
        chu(555, y + 4.5, str(d), 11.5, False, "base"); chu(740, y + 4.5, str(d), 11.5, False, "base")
        for x in SBD_X:
            tron(x, y, 10.6)
        for i, x in enumerate(MD_X):
            tron(x, y, 10.6, bool(so) and int(so[i]) == d)
    # Phần I
    chu(860, 98, f"I. TRẮC NGHIỆM ({n1} câu, chọn 1)", 14.5, True)
    for b, xs in enumerate(P1_X):
        for i, x in enumerate(xs):
            chu(x, 129, "ABCD"[i], 12.5, True, "base")
        for q, y in enumerate(P1_Y):
            chu(xs[0] - 17, y + 5, str(b * 10 + q + 1), 14.5, True, "base east")
            for x in xs:
                tron(x, y, 11.85)
    # Phần II
    chu(86, 437, f"II. ĐÚNG – SAI ({n2} câu)", 14.5, True)
    for k in range(6):
        xs, ys = P2_X[k % 3], P2_Y[0 if k < 3 else 1]
        chu(xs[0] - 39, ys[0] - 45, f"Câu {k + 1}", 14.5, True)
        chu(xs[0], ys[0] - 22, "Đ", 12.5, True, "base"); chu(xs[1], ys[0] - 22, "S", 12.5, True, "base")
        for j, y in enumerate(ys):
            chu(xs[0] - 25, y + 5, "abcd"[j] + ")", 13, False, "base")
            for x in xs:
                tron(x, y, 11.25)
    # Phần III
    chu(430, 437, f"III. TRẢ LỜI NGẮN ({n3} câu, tối đa 4 ký tự: viết vào ô rồi tô từng cột)", 14.5, True)
    for k, x0 in enumerate(P3_X0):
        chu(x0 + 1, 467, f"Câu {k + 1}", 14.5, True)
        o_vuong(x0 - 13.4, 474, 4, 27.25, 31)
        a(f"\\draw[line width={2 * DV_MM:.3f}mm] ({x0 - 5},520) -- ({x0 + 5},520);")
        for c in range(1, 4):
            x = x0 + c * P3_DX
            a(f"\\draw[line width={1.6 * DV_MM:.3f}mm] ({x + 1},518) -- ({x - 1.5},526);")
        for o, y in enumerate(P3_Y):
            if o:
                chu(x0 - 24, y + 4.5, str(o - 1), 11.5, False, "base")
            for c in range(4):
                tron(x0 + c * P3_DX, y, 11.25)
    chu(86, 826, "Phiếu chấm bằng camera: giữ phiếu phẳng, đủ sáng, thấy rõ 4 ô vuông đen ở góc. Mã đề đã tô sẵn — không tô thêm.", 12.5)
    a("\\end{tikzpicture}")
    return "\n".join(L)


def lenh_trang_dau(ma_de, tieu_de, n1, n2, n3):
    """Chèn ở đầu thân đề (trước \\dauDe): vẽ phiếu ở nửa trên trang 1 và đẩy phần đề xuống dưới."""
    return ("%<<PHIEU_OMR\n\\AddToShipoutPictureFG*{\\AtPageUpperLeft{%\n" + tikz_phieu(ma_de, tieu_de, n1, n2, n3) + "\n}}%\n"
            "\\omrChoTrong\n" + DAU_DE_GON + "%PHIEU_OMR>>\n")


# Đề kèm phiếu: thông tin thí sinh / mã đề đã nằm trên phiếu → bỏ khối đầu đề (Sở, Trường, họ tên, SBD, ô mã đề),
# chỉ giữ đánh số trang + chân trang "Trang x/y – Mã đề …"; phần dưới phiếu chỉ còn các phần câu hỏi.
DAU_DE_GON = ("\\makeatletter\\@ifundefined{dauDe}{}{\\renewcommand{\\dauDe}[1]{\\setcounter{page}{1}\\gdef\\madehientai{#1}%\n"
              "  \\fancyfoot[C]{\\small Trang \\thepage/\\pageref{cuoide\\madehientai} -- Mã đề \\madehientai}}}\\makeatother\n")


def bo_phieu(tex):
    """Bỏ phiếu khỏi mã đề (bản Leftnote / Beamer dựng lại từ De_xxx.tex không cần phiếu)."""
    return re.sub(r"%<<PHIEU_OMR\n[\s\S]*?%PHIEU_OMR>>\n", "", tex)
