# -*- coding: utf-8 -*-
"""
BƯỚC 3: trộn đề theo ma trận → xuất đề LaTeX nhiều mã đề.

Cách chạy:
  python3 scripts/tron_de.py ma-tran/GHK1_12.json          # ma trận dạng JSON
  python3 scripts/tron_de.py ma-tran/GHK1_12.csv           # ma trận dạng bảng (sinh mẫu bằng tao_mau_ma_tran.py)
Tuỳ chọn:
  --thu          chỉ chọn câu, in danh sách, không ghi file
  --bien-dich    gọi pdflatex biên dịch luôn (cần LaTeX có gói vietnam)
  --so-ma-de 4   --ten GHK1_12A   (ghi đè giá trị trong ma trận)

Kết quả: thư mục de-da-ra/Lớp N/<chương | Đề kiểm tra – Ôn thi/<kỳ>>/<yyyy-mm-dd> <Tên kỳ thi>/ gồm
  De_101.pdf…  LoiGiai_101.pdf…   (khi có --bien-dich và máy có pdflatex)
  TatCa_De.pdf, TatCa_LoiGiai.pdf  gộp mọi mã đề thành 1 file (+ bản _In2Mat chèn trang trắng khi đề lẻ trang)
  DapAn.xlsx                      đáp án mọi mã đề theo mẫu Chấm Phiếu AI (sheet "Đáp án")
  DapAn_UNT.xlsx                  đáp án dạng phần mềm chấm UNT (Câu 1…n liên tục, TLN dấu chấm)
  tex/                            De_101.tex, De_101_LoiGiai.tex, TatCa_De.tex, khung LaTeX, dap_an.csv
"""
import os, sys, json, re, random, shutil, csv, argparse, subprocess, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nh_core import *

ap = argparse.ArgumentParser()
ap.add_argument("ma_tran", nargs="?", default="", help="ma trận .json/.csv (bỏ trống khi trộn từ file đề)")
ap.add_argument("--tu-file", nargs="+", help="TRỘN ĐỀ CÓ SẴN: file đề .tex/.txt/.json (đúng cấu trúc ex/bt) → nhiều mã đề")
ap.add_argument("--word-de", action="store_true", help="xuất Word bố cục đề thi chuẩn (như PDF) cho mỗi mã đề")
ap.add_argument("--thu", action="store_true")
ap.add_argument("--bien-dich", action="store_true")
ap.add_argument("--word", action="store_true", help="xuất thêm Word theo mẫu K12Online (công thức Equation)")
ap.add_argument("--k12-giu-thu-tu", action="store_true",
                help="Word K12Online: 1 file giữ đúng thứ tự câu đã chọn (ma trận/file), không đảo câu và phương án")
ap.add_argument("--word-svg", action="store_true", help="xuất Word K12Online với công thức là ảnh SVG thẳng dòng")
ap.add_argument("--so-ma-de", type=int)
ap.add_argument("--co-chu", type=int, help="cỡ chữ đề PDF (10/11 = tiết kiệm giấy, 12 thường) và Word")
ap.add_argument("--ten")
a = ap.parse_args()

CH = cau_hinh()
THONG_TIN_MAC_DINH = {
    "so_gd": "SỞ GD&ĐT TP. HỒ CHÍ MINH", "truong": "TRƯỜNG THPT NGUYỄN HỮU CẢNH",
    "ten_ky_thi": "ĐỀ KIỂM TRA", "nam_hoc": "NĂM HỌC 2026 -- 2027", "mon": "TOÁN -- Lớp 12",
    "thoi_gian": "90 phút", "giao_vien": "Vũ Tiến Lực", "de_cuong": True, "khung": "DeThiChinhThuc", "so_ma_de": 4, "ma_de_bat_dau": 101,
    "xao_cau": True, "xao_phuong_an": True, "xao_y_dung_sai": True,
    "tiet_kiem": False, "co_chu": 12, "hai_cot": False, "sap_xep": "ngau_nhien", "kem_phieu_omr": False,
    "moi_ma_de_cau_khac_nhau": False, "tranh_cau_da_dung": True, "bu_cung_nhom": True, "mo_rong_dang_khac": True,
}
CAC_LOAI = ["TN", "DS", "TLN", "TL"]
CAC_MUC = ["N", "H", "V", "C"]

def doc_ma_tran_csv(p):
    """Bảng ma trận: mỗi dòng một dạng; cột TN_N…TL_C là số câu cần lấy."""
    phan = collections.OrderedDict((l, []) for l in CAC_LOAI)
    with open(p, encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096); f.seek(0)
        dl = csv.Sniffer().sniff(sample, delimiters=",;\t") if sample else csv.excel
        for r in csv.DictReader(f, dialect=dl):
            dang = (r.get("ma_dang") or "").strip()
            if not dang or dang.startswith("#"):
                continue
            for l in CAC_LOAI:
                for m in CAC_MUC:
                    v = (r.get(f"{l}_{m}") or "").strip()
                    if v and v not in ("0", "-"):
                        phan[l].append({"dang": dang, "muc": m, "so": int(float(v))})
    return [{"loai": l, "yeu_cau": yc} for l, yc in phan.items() if yc]

if not a.ma_tran:
    mt = {"ten": "tron_file"}
elif a.ma_tran.lower().endswith(".csv"):
    mt = {"ten": os.path.splitext(os.path.basename(a.ma_tran))[0], "phan": doc_ma_tran_csv(a.ma_tran)}
else:
    mt = json.load(open(a.ma_tran, encoding="utf-8"))
    if "ma_tran_csv" in mt:
        p = mt["ma_tran_csv"]
        p = p if os.path.isabs(p) else os.path.join(GOC, p)
        mt["phan"] = doc_ma_tran_csv(p)
mt = {**THONG_TIN_MAC_DINH, **CH.get("thong_tin_de", {}), **mt}
if a.so_ma_de: mt["so_ma_de"] = a.so_ma_de
if a.co_chu:
    mt["co_chu"] = a.co_chu; mt["tiet_kiem"] = a.co_chu < 12
if a.ten: mt["ten"] = a.ten
ten = mt["ten"]
rng = random.Random(mt.get("seed", int(time.time())))

p_cm = os.path.join(GOC, "du-lieu", "chi_muc.jsonl")
if not os.path.exists(p_cm):
    sys.exit("Chưa có chỉ mục. Chạy: python3 scripts/lap_chi_muc.py")
TAT_CA_THO = [c for c in map(json.loads, open(p_cm, encoding="utf-8")) if c.get("ma")]   # nguyên kho: tra câu đã chọn sẵn, so trùng nội dung với đề cũ
tat_ca = [c for c in TAT_CA_THO if c["dang_key"]]
TRANH_MA = set(mt.get("tranh_ma") or [])          # bộ đề nhiều lần: câu đã dùng ở các lần trước → không lấy lại
if TRANH_MA:
    tat_ca = [c for c in tat_ca if c["ma"] not in TRANH_MA]
p_ls = os.path.join(GOC, "du-lieu", "lich_su_dung.json")
lich_su = json.load(open(p_ls, encoding="utf-8")) if os.path.exists(p_ls) else {}
lich_su_nd = mo_rong_lich_su(lich_su, TAT_CA_THO)    # chỉ để ĐỌC (câu cùng nội dung với câu đã ra cũng tính là đã dùng); ghi file vẫn dùng lich_su

# ---------------------------------------------------------------- chọn câu
def tach_gop(m):
    """Dòng ma trận GỘP BÀI: "0D1?1+0D1?2+0H5?3" (hoặc danh sách) → các phần; dòng thường → [m]."""
    ds = m if isinstance(m, (list, tuple)) else re.split(r"\s*[+,;]\s*", str(m))
    return [x.strip() for x in ds if str(x).strip()]

def ten_dang_yc(m):
    return " + ".join(tach_gop(m))

def mau_dang(m):
    phan = []
    for x in tach_gop(m):
        phan.append(re.escape(x).replace(r"\?", ".").replace(r"\*", ".*") + r"(?:[?\-].*)?")
    return re.compile("^(?:" + "|".join(phan or ["$^"]) + ")$")

def hop_le(c, loai):
    if loai == "TN":
        return bool(c["dap_an"]) and len(c["dap_an"]) == 1
    if loai == "DS":
        return bool(c["dap_an"]) and len(c["dap_an"]) == 4
    if loai == "TLN":
        return bool(c["dap_an"])
    return True

NHOM_MUC = {"N": "NH", "H": "NH", "V": "VC", "C": "VC"}      # nhóm 1: nhận biết + thông hiểu; nhóm 2: vận dụng + VDC
CHE_DO_DA_DUNG = mt.get("cau_da_dung") or ("uu_tien" if mt.get("tranh_cau_da_dung", True) else "khong")

def so_lan_dung(c):
    return len(lich_su_nd.get(c["ma"], []))

def ung_vien(loai, yc):
    """Các tầng câu ứng viên theo thứ tự ưu tiên: (danh sách, ghi chú bù)."""
    rx = mau_dang(yc["dang"])
    muc = yc.get("muc"); muc = [muc] if isinstance(muc, str) else list(muc or [])
    co_ban = [c for c in tat_ca if c["loai"] == loai and hop_le(c, loai)
              and (CHE_DO_DA_DUNG != "loai_bo" or not so_lan_dung(c))]
    tang = []
    gop = len(tach_gop(yc["dang"])) > 1
    def xen_ke(ds, khoa):
        nhom = collections.OrderedDict()
        for c in ds:
            nhom.setdefault(khoa(c), []).append(c)
        hang = list(nhom.values()); rng.shuffle(hang)
        out = []
        while any(hang):
            for h in hang:
                if h:
                    out.append(h.pop(0))
        return out
    def xen_ke_dang(ds):
        """Xếp xen kẽ theo dạng (dạng A, dạng B, dạng C, dạng A…) để chọn theo bài/chương được nhiều dạng khác nhau.
        Dòng GỘP BÀI: xen kẽ theo bài trước (bài 1, bài 2, bài 3, bài 1…) rồi mới theo dạng trong bài
        → câu rải ngẫu nhiên đều cho các bài gộp, bài nhiều dạng không lấn bài ít dạng."""
        ds = xen_ke(ds, lambda c: c["dang_key"])
        return xen_ke(ds, lambda c: c["dang_key"].split("-")[0]) if gop else ds
    def them(ds, ghi_chu):
        ds = list(ds); rng.shuffle(ds)
        if CHE_DO_DA_DUNG == "uu_tien":
            ds = xen_ke_dang([c for c in ds if not so_lan_dung(c)]) + \
                 sorted(xen_ke_dang([c for c in ds if so_lan_dung(c)]), key=so_lan_dung)
        else:
            ds = xen_ke_dang(ds)
        tang.append((ds, ghi_chu))
    khop = [c for c in co_ban if rx.match(c["dang_key"])]
    if mt.get("thuc_te_vd") and set(muc) & {"V", "C"} and rng.random() < 0.5:
        # ưu tiên toán thực tế: ~một nửa số dòng Vận dụng lấy trước từ các dạng "Toán thực tế" của đúng chương
        ch_k = tuple({m.group(1) + "?" for m in (re.match(r"(\d[A-Z]\d+)", k) for k in tach_gop(yc["dang"])) if m})
        tt = [c for c in co_ban if ch_k and c["dang_key"].startswith(ch_k) and c["muc_chuan"] in muc
              and "thực tế" in (c.get("ten_dang") or "").lower()]
        if tt:
            them(tt, "toán thực tế cùng chương")
    them([c for c in khop if not muc or c["muc_chuan"] in muc], None)
    nhom = ({x for m in muc for x in NHOM_MUC.get(m, "")} - set(muc)) if muc else set()
    if mt.get("bu_cung_nhom", True) and nhom:
        them([c for c in khop if c["muc_chuan"] in nhom], "mức cùng nhóm (N↔H / V↔C)")
    if mt.get("mo_rong_dang_khac", True):
        mm = set(muc) | (nhom if mt.get("bu_cung_nhom", True) else set())
        tt_bai, tt_chuong = set(), set()
        for k in tach_gop(yc["dang"]):
            mb = re.match(r"(\d[A-Z]\d+)[?A-Z](\d+)-", k)
            mc = re.match(r"(\d[A-Z]\d+)", k)
            if mb: tt_bai.add(f"{mb.group(1)}?{mb.group(2)}-")
            if mc: tt_chuong.add(mc.group(1) + "?")
        tt_bai, tt_chuong = tuple(tt_bai), tuple(tt_chuong)
        if tt_bai:
            them([c for c in co_ban if c["dang_key"].startswith(tt_bai) and not rx.match(c["dang_key"])
                  and (not mm or c["muc_chuan"] in mm)], "dạng khác cùng bài")
        if tt_chuong:
            them([c for c in co_ban if c["dang_key"].startswith(tt_chuong) and not rx.match(c["dang_key"])
                  and not (tt_bai and c["dang_key"].startswith(tt_bai))
                  and (not mm or c["muc_chuan"] in mm)], "bài khác cùng chương")
    if mt.get("bu_khac_muc") and muc:
        # vẫn thiếu (thường khi nhiều đề không trùng câu): lấy câu cùng nhóm bài/chương ở MỨC GẦN NHẤT
        da_xet = set(muc) | (nhom if mt.get("bu_cung_nhom", True) else set())
        bai_k, chuong_k = set(), set()
        for k in tach_gop(yc["dang"]):
            mb = re.match(r"(\d[A-Z]\d+)[?A-Z](\d+)", k); mc = re.match(r"(\d[A-Z]\d+)", k)
            if mb: bai_k.add(f"{mb.group(1)}?{mb.group(2)}-")
            if mc: chuong_k.add(mc.group(1) + "?")
        bai_k, chuong_k = tuple(bai_k), tuple(chuong_k)
        vi = {m: THU_MUC_BU[m] for m in "NHVC"}
        for d in (1, 2, 3):
            muc_d = {m for m in "NHVC" if m not in da_xet and min(abs(vi[m] - vi[x]) for x in muc if x in vi) == d}
            if not muc_d:
                continue
            ten_muc = "/".join(TEN_MUC_BU[m] for m in sorted(muc_d, key=vi.get))
            if bai_k:
                them([c for c in co_ban if c["dang_key"].startswith(bai_k) and c["muc_chuan"] in muc_d],
                     f"cùng bài, mức {ten_muc}")
            if chuong_k:
                them([c for c in co_ban if c["dang_key"].startswith(chuong_k) and not (bai_k and c["dang_key"].startswith(bai_k))
                      and c["muc_chuan"] in muc_d], f"cùng chương, mức {ten_muc}")
    return tang

THU_MUC_BU = {"N": 0, "H": 1, "V": 2, "C": 3}
TEN_MUC_BU = {"N": "NB", "H": "TH", "V": "VD", "C": "VDC"}

def lap_ke_hoach(so_ma, khac_cau):
    """Chọn câu cho mọi mã đề một lượt. Thiếu câu đúng mức thì bù mức cùng nhóm (N↔H, V↔C),
    rồi dạng khác cùng bài, rồi bài khác cùng chương. Nhiều mã đề khác câu: rải đều câu bù cho các mã."""
    da_lay, da_nd = set(), set()                  # da_nd: khoá nội dung — câu khác mã nhưng cùng đề cũng tính là trùng
    nd = lambda c: c.setdefault("_nd", khoa_trung(c.get("noi_dung")) or "#" + c["ma"])
    tuyet_doi = bool(mt.get("khong_trung_cau")) and khac_cau     # không bao giờ dùng lại câu giữa các mã đề
    bo = [collections.OrderedDict() for _ in range(so_ma)]
    ghi_chu, thieu = [], []
    for phan in mt["phan"]:
        loai = phan["loai"]
        for b in bo:
            b.setdefault(loai, [])
        for yc in phan["yeu_cau"]:
            k = int(yc["so"]); can = k * so_ma if khac_cau else k
            lay, co = [], set()
            for ds, gc in ung_vien(loai, yc):
                for c in ds:
                    if len(lay) >= can:
                        break
                    if c["ma"] in da_lay or c["ma"] in co or nd(c) in da_nd:
                        continue
                    lay.append((c, gc)); co.add(c["ma"]); da_nd.add(nd(c))
                if len(lay) >= can:
                    break
            da_lay |= co
            nhan = f"{LOAI_TEN[loai]} {ten_dang_yc(yc['dang'])} mức {yc.get('muc') or '*'}"
            bu = collections.Counter(gc for _, gc in lay if gc)
            if bu:
                ghi_chu.append(f"{nhan}: thiếu câu đúng mức → đã bù " + ", ".join(f"{v} câu {g}" for g, v in bu.items()))
            if len(lay) < k:
                thieu.append(f"{nhan}: cần {k}, kho (kể cả bù) chỉ có {len(lay)}")
            elif khac_cau and len(lay) < can:
                if tuyet_doi:
                    thieu.append(f"{nhan}: chế độ không trùng cần {can} câu ({so_ma} đề × {k}), kho chỉ có {len(lay)} "
                                 f"→ vài đề thiếu câu; giảm số đề hoặc bổ sung câu cho dạng này")
                else:
                    ghi_chu.append(f"{nhan}: có {len(lay)} câu cho {so_ma} mã đề × {k} → vài câu dùng chung giữa các mã")
            dong = [c for c, _ in lay]
            if not khac_cau:
                for b in bo:
                    b[loai].extend(dong[:k])
                continue
            # Chia câu cho các mã đề: mỗi lượt mỗi mã nhận 1 câu; ưu tiên dạng mà mã đó CHƯA có
            # và dạng ít được chia nhất → mỗi mã đề phủ nhiều dạng, các mã đề khác nhau về dạng.
            con = list(dong)                      # câu chưa chia (theo thứ tự ưu tiên)
            dem_dang = collections.Counter()
            rieng = [set() for _ in range(so_ma)]; dang_de = [collections.Counter() for _ in range(so_ma)]
            bai_de = [collections.Counter() for _ in range(so_ma)]     # dòng gộp bài: mỗi mã chia đều các bài
            gop = len(tach_gop(yc["dang"])) > 1
            for _ in range(min(k, len(dong))):
                for s_ in range(so_ma):
                    nguon = con                     # ưu tiên câu chưa chia cho mã nào
                    ung = [c for c in nguon if c["ma"] not in rieng[s_]]
                    if not ung and tuyet_doi:       # chế độ không trùng: không dùng lại câu của mã khác
                        continue
                    if not ung:                     # hết câu riêng → dùng lại câu đã chia (không trùng trong mã)
                        nguon = dong
                        ung = [c for c in nguon if c["ma"] not in rieng[s_]]
                    if not ung:
                        continue
                    thu_tu = {id(c): i for i, c in enumerate(nguon)}
                    c = min(ung, key=lambda c: (bai_de[s_][c["dang_key"].split("-")[0]] if gop else 0,
                                                 dang_de[s_][c["dang_key"]], dem_dang[c["dang_key"]], thu_tu[id(c)]))
                    rieng[s_].add(c["ma"]); dang_de[s_][c["dang_key"]] += 1; dem_dang[c["dang_key"]] += 1
                    bai_de[s_][c["dang_key"].split("-")[0]] += 1
                    bo[s_][loai].append(c)
                    if c in con:
                        con.remove(c)
    return bo, ghi_chu, thieu

THU_MUC = {"N": 0, "H": 1, "V": 2, "C": 3}
THU_MON = {"D": 0, "H": 1, "C": 2}
def khoa_noi_dung(c):
    return (c["lop"] or 0, THU_MON.get(c["mon"], 9), c["chuong"] or 0, c["bai"] or 0, c["dang"] or 0)

def sap_xep(ds, giu=False):
    """giu=True: bộ câu thầy đã xem trước — không xáo trước khi xếp, nên đề ra đúng thứ tự đã xem
    (các câu cùng mức / cùng bài giữ nguyên thứ tự như màn hình xem trước)."""
    ds = list(ds)
    if mt.get("sap_xep") == "giu_nguyen":
        return ds
    if mt.get("xao_cau", True) and not (giu and mt.get("sap_xep", "ngau_nhien") != "ngau_nhien"):
        rng.shuffle(ds)
    kieu = mt.get("sap_xep", "ngau_nhien")
    if kieu == "do_kho":
        ds.sort(key=lambda c: THU_MUC.get(c["muc_chuan"], 9))
    elif kieu == "noi_dung":
        ds.sort(key=khoa_noi_dung)
    elif kieu == "noi_dung_do_kho":
        ds.sort(key=lambda c: (khoa_noi_dung(c)[:3], THU_MUC.get(c["muc_chuan"], 9)))
    return ds

# ---------------------------------------------------------------- xáo phương án
GOI_Y_DAP_AN = re.compile(r"([Cc]họn|[Đđ]áp án|[Pp]hương án)\s*(đúng\s*)?(là\s*)?\(?\s*(\\\w+\{)?[A-D]\b")
THAM_CHIEU_PA = re.compile(r"Cả|cả hai|Tất cả|tất cả|đáp án|phương án|\b[A-D] và [A-D]\b|\b[A-D], [A-D]\b")
def xao_phuong_an(k):
    m = tim_lenh(k, "choice")
    if not m:
        return k, None
    ds, _ = doc_tham_so(k, m.end(), 4)
    if not ds:
        return k, None
    dung0 = [i for i, x in enumerate(ds) if re.search(r"\\True(?![A-Za-z])", x[2])]
    if GOI_Y_DAP_AN.search(k[m.end():]) or any(THAM_CHIEU_PA.search(x[2]) for x in ds):
        return k, ("ABCD"[dung0[0]] if dung0 else None)
    hv = list(range(4)); rng.shuffle(hv)
    moi = [ds[i][2] for i in hv]
    out = k
    for (dau, cuoi, _), nd in sorted(zip(ds, moi), key=lambda x: -x[0][0]):
        out = out[:dau] + "{" + nd + "}" + out[cuoi:]
    dung = [i for i, nd in enumerate(moi) if re.search(r"\\True(?![A-Za-z])", nd)]
    return out, ("ABCD"[dung[0]] if dung else None)

THAM_CHIEU_Y = re.compile(r"(ý|Ý|câu|Câu|mệnh đề|khẳng định)\s*[abcd]\b|\b[abcd]\)")
def xao_y_dung_sai(k, da):
    """Câu Đúng/Sai: đảo thứ tự ý a, b, c (giữ ý d — ý khó — ở cuối); lời giải \\itemch đảo theo.
    Bỏ qua câu mà lời giải không chia đúng 4 \\itemch hoặc nội dung có nhắc "ý a", "b)"…"""
    m = tim_lenh(k, "choiceTF")
    if not m or THAM_CHIEU_Y.search(k):
        return k, da
    ds, _ = doc_tham_so(k, m.end(), 4)
    ml = tim_lenh(k, "loigiai")
    if not ds or not ml or ml.start() < ds[-1][1]:
        return k, da
    lg, _ = doc_tham_so(k, ml.end(), 1)
    if not lg:
        return k, da
    lg_dau, lg_cuoi, lg_nd = lg[0]
    mi = re.search(r"\\begin\{itemchoice\}(.*)\\end\{itemchoice\}", lg_nd, re.S)
    if not mi:
        return k, da
    phan = re.split(r"\\itemch(?![A-Za-z])", mi.group(1))
    if len(phan) != 5:
        return k, da
    hv = [0, 1, 2]; rng.shuffle(hv); hv.append(3)
    lg_moi = lg_nd[:mi.start(1)] + phan[0] + "".join("\\itemch" + phan[1 + i] for i in hv) + lg_nd[mi.end(1):]
    out = k[:lg_dau] + "{" + lg_moi + "}" + k[lg_cuoi:]
    moi = [ds[i][2] for i in hv]
    for (dau, cuoi, _), nd in sorted(zip(ds, moi), key=lambda x: -x[0][0]):
        out = out[:dau] + "{" + nd + "}" + out[cuoi:]
    da_moi = "".join("Đ" if re.search(r"\\True(?![A-Za-z])", nd) else "S" for nd in moi)
    return out, da_moi

# ---------------------------------------------------------------- soạn thân đề
SO_LA_MA = ["I", "II", "III", "IV"]
PHAN = {
    "TN": ("Câu trắc nghiệm nhiều phương án lựa chọn.", "Thí sinh trả lời từ câu 1 đến câu {n}. Mỗi câu hỏi thí sinh chỉ chọn một phương án.", "ex", "ans", "Ans"),
    "DS": ("Câu trắc nghiệm đúng sai.", "Thí sinh trả lời từ câu 1 đến câu {n}. Trong mỗi ý a), b), c), d) ở mỗi câu, thí sinh chọn đúng hoặc sai.", "ex", "ansbook", "Ansbook"),
    "TLN": ("Câu trắc nghiệm trả lời ngắn.", "Thí sinh trả lời từ câu 1 đến câu {n}.", "bt", "ansbt", "Ansbook"),
    "TL": ("Tự luận.", "Thí sinh trình bày lời giải từ câu 1 đến câu {n}.", "bt", None, None),
}
CHINH_THUC = mt.get("khung", "DeThiChinhThuc") == "DeThiChinhThuc"
TIET_KIEM = bool(mt.get("tiet_kiem")) and CHINH_THUC
HAI_COT = TIET_KIEM and bool(mt.get("hai_cot"))

CAU_THEO_DE = {}          # mã đề → danh sách câu (đã xáo) cho bản Word K12Online

def chuan_moi_truong(k, mt_dich):
    """Đồng bộ vỏ \\begin{ex|bt}…\\end{ex|bt} về đúng môi trường của phần (ex cho TN/DS, bt cho TLN/TL)
    để đánh số Câu 1, 2, 3… liên tục và bảng đáp án (ansbt) không bị nhảy số."""
    k = re.sub(r"^(\s*)\\begin\{(ex|bt)\}", lambda m: f"{m.group(1)}\\begin{{{mt_dich}}}", k, count=1)
    k = re.sub(r"\\end\{(ex|bt)\}(\s*)$", lambda m: f"\\end{{{mt_dich}}}{m.group(2)}", k, count=1)
    return k

def soan_ma_de(bo, ma_de):
    """Trả (thân đề, phần đáp án cuối, các dòng đáp án)."""
    khoi, dap_an_rows, bang = [], [], []
    stt = 0
    if CHINH_THUC:
        khoi.append(f"\\dauDe{{{ma_de}}}")
        if HAI_COT:
            khoi.append("\\begin{multicols}{2}")
    else:
        khoi.append(f"\\section{{{mt.get('ten_ky_thi', ten)} -- Mã đề {ma_de}}}")
    mot_phan = bool(mt.get("k12_khong_phan")) and sum(1 for l in CAC_LOAI if bo.get(l)) == 1   # chỉ một phần → không ghi "PHẦN I."
    for loai in CAC_LOAI:
        ds = bo.get(loai) or []
        if not ds:
            continue
        ds = sap_xep(ds, giu=ma_de in GIU_THU_TU)
        tieu, loi, ct, sf, tm = PHAN[loai]
        tep = f"{ten}_{ma_de}_{loai}"
        so_la_ma = SO_LA_MA[stt]; stt += 1
        if CHINH_THUC:
            khoi.append(f"\\phanDe{{\\textbf{{{'' if mot_phan else f'PHẦN {so_la_ma}. '}{tieu}}} {loi.format(n=len(ds))}}}")
        else:
            khoi.append(f"\\subsection{{Phần {so_la_ma}. {tieu[:-1]}}}\n{loi.format(n=len(ds))}")
        khoi.append(f"\\setcounter{{{ct}}}{{0}}")
        if sf:
            khoi.append(f"\\Opensolutionfile{{{sf}}}[{tm}/{tep}]")
        for i, c in enumerate(ds, 1):
            k, da = chuan_moi_truong(chuan_vecto(c["noi_dung"])[0], ct), c["dap_an"]
            if loai == "TN" and mt.get("xao_phuong_an", True):
                k, da = xao_phuong_an(k)
            if loai == "DS" and mt.get("xao_y_dung_sai", True):
                k, da = xao_y_dung_sai(k, da)
            khoi.append(k)
            dap_an_rows.append([ma_de, loai, i, da or "", c["ma"], c["id"]])
            CAU_THEO_DE.setdefault(ma_de, []).append({"loai": loai, "noi_dung": k, "dap_an": da or "", "muc": c["muc_chuan"]})
        if sf:
            khoi.append(f"\\Closesolutionfile{{{sf}}}")
            bang.append(("" if mot_phan else f"\\par\\noindent\\textbf{{PHẦN {so_la_ma}.}}\\par\n") + f"\\begin{{flushleft}}\n\\input{{{tm}/{tep}}}\n\\end{{flushleft}}")
    if CHINH_THUC:
        if HAI_COT:
            khoi.append("\\end{multicols}")
        khoi.append(f"\\hetDe{{{ma_de}}}")
    cuoi = ""
    if bang:
        tieu_da = (f"\\phanDapAn{{{ma_de}}}\n" if CHINH_THUC else
                   f"\\newpage\n\\begin{{center}}{{\\large\\bfseries ĐÁP ÁN -- MÃ ĐỀ {ma_de}}}\\end{{center}}\n")
        cuoi = tieu_da + "\n".join(bang)
    return "\n\n".join(khoi), cuoi, dap_an_rows

# ---------------------------------------------------------------- chạy
so_ma = int(mt["so_ma_de"]); bat_dau = int(mt["ma_de_bat_dau"])
TU_FILE = a.tu_file or mt.get("tu_file")
if isinstance(TU_FILE, str):
    TU_FILE = [TU_FILE]

def doc_cau_tu_file(cac_tep):
    """Đọc đề có sẵn (đã gõ đúng cấu trúc) → danh sách câu như trong chỉ mục (giữ thứ tự trong file)."""
    import doc_nhap
    from nhap_cau import sua_thap_phan
    qd = CH.get("quy_doi_muc", {})
    ra = []
    for f in cac_tep:
        f = f if os.path.isabs(f) else os.path.join(GOC, f)
        for k in tach_khoi(doc_nhap.doc_tep(f)):
            k, _ = sua_thap_phan(k)                 # 15,25 → 15{,}25 trong công thức
            k, _ = chuan_vecto(k)                   # \vec{...} → \overrightarrow{...}
            info = phan_tich_cau(k)
            muc = info["muc"] or ""
            info.update(ma=ma_bam(k), muc_chuan=qd.get(muc, muc if muc in CAC_MUC else None), noi_dung=k,
                        ten_dang="", ten_chuong="", ten_bai="", file=os.path.basename(f), dang_key=info["dang_key"] or "",
                        id=info["id"] or "")
            ra.append(info)
    return ra

if TU_FILE:
    # ---- TRỘN ĐỀ CÓ SẴN: mọi mã đề dùng đúng các câu của file, chỉ đảo thứ tự câu / phương án / ý a,b,c
    cau_file = doc_cau_tu_file(TU_FILE)
    if not cau_file:
        sys.exit("File đề không có khối \\begin{ex}…\\end{ex} / \\begin{bt}…\\end{bt} nào.")
    if not mt.get("ten") or mt.get("ten") == "tron_file":
        mt["ten"] = ten = os.path.splitext(os.path.basename(TU_FILE[0]))[0]
    loi = [c for c in cau_file if not hop_le(c, c["loai"])]
    for c in loi:
        print(f"  ⚠ câu {c['loai']} thiếu/sai đáp án (\\True hoặc \\shortans): {c['noi_dung'][:70]!r}")
    mt["phan"] = [{"loai": l, "yeu_cau": [{"dang": "(từ file)", "muc": "", "so": sum(1 for c in cau_file if c["loai"] == l)}]}
                  for l in CAC_LOAI if any(c["loai"] == l for c in cau_file)]

elif not any(p["yeu_cau"] for p in mt.get("phan", [])):
    sys.exit("Ma trận chưa có số câu nào. Mở file ma trận (CSV) bằng Numbers/Excel, điền số câu vào các cột "
             "TN_N, TN_H, DS_H, TLN_V… ở dòng dạng toán cần lấy, lưu lại dạng CSV rồi chạy lại.")
khac_cau = bool(mt.get("moi_ma_de_cau_khac_nhau")) and not TU_FILE
if TU_FILE:
    cac_bo = [collections.OrderedDict((l, [c for c in cau_file if c["loai"] == l]) for l in CAC_LOAI
                                      if any(c["loai"] == l for c in cau_file)) for _ in range(so_ma)]
    ghi_chu_bu, thieu = [], []
elif mt.get("chon_san"):
    # Đã xem trước và xác nhận bộ câu: dùng đúng các câu này (mỗi mã đề một danh sách mã câu theo loại)
    theo_ma = {c["ma"]: c for c in TAT_CA_THO}     # tra trong NGUYÊN kho: câu thầy đã chọn không bị mất dù nằm trong "tranh_ma" / thiếu dạng
    cs = mt["chon_san"]
    cac_bo, ghi_chu_bu, thieu = [], [], []
    for s_ in range(so_ma):
        b = collections.OrderedDict()
        for l, ds in cs[s_ % len(cs)].items():
            b[l] = [theo_ma[m] for m in ds if m in theo_ma]
            if len(b[l]) < len(ds):
                thieu.append(f"{LOAI_TEN.get(l, l)}: {len(ds) - len(b[l])} câu đã chọn không còn trong kho")
        cac_bo.append(b)
    print(f"Dùng bộ câu đã xem trước và xác nhận ({len(cs)} bộ).")
else:
    cac_bo, ghi_chu_bu, thieu = lap_ke_hoach(so_ma, khac_cau)
bo_chung = cac_bo[0]
for x in thieu:
    print("  ⚠ thiếu câu:", x)
for x in ghi_chu_bu:
    print("  ↻", x)
dem = {l: len(v) for l, v in bo_chung.items() if v}
print("Đã chọn: " + ", ".join(f"{LOAI_TEN[k]} {v}" for k, v in dem.items()))
if not dem:
    sys.exit("Không chọn được câu nào (kho không có câu khớp ma trận).")
if CHINH_THUC and not TU_FILE and (dem.get("TN"), dem.get("DS"), dem.get("TLN")) != (12, 4, 6):
    print("  (lưu ý: cấu trúc đề tốt nghiệp 2025 là 12 TN – 4 Đúng/Sai – 6 Trả lời ngắn)")
if khac_cau and so_ma > 1:
    tap = [set(c["ma"] for v in b.values() for c in v) for b in cac_bo]
    chung = len(set.intersection(*tap))
    tong_rieng = len(set.union(*tap))
    print(f"  Mỗi mã đề một bộ câu: dùng {tong_rieng} câu khác nhau cho {so_ma} mã đề; số câu có mặt ở mọi mã: {chung}")
    dem_ma = collections.Counter(c["ma"] for b in cac_bo for v in b.values() for c in v)
    trung = sum(1 for v in dem_ma.values() if v > 1)
    print(f"  Câu trùng giữa các đề: {trung}" + (" ✓ không trùng câu nào" if not trung else " (kho thiếu câu)"))
if not TU_FILE:
  print(f"  Câu đã dùng ở đề trước: " + {"uu_tien": "ưu tiên câu chưa dùng", "loai_bo": "KHÔNG lấy lại",
      "khong": "không xét"}.get(CHE_DO_DA_DUNG, CHE_DO_DA_DUNG))
if a.thu:
    # ghi bộ câu để giao diện xem trước / đổi câu / xác nhận
    json.dump({"khac_cau": khac_cau, "bo": [{l: [c["ma"] for c in v] for l, v in b.items()} for b in (cac_bo if khac_cau else cac_bo[:1])]},
              open(os.path.join(GOC, "du-lieu", "_xem_truoc.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for loai, ds in bo_chung.items():
        for c in ds:
            dd = f" (đã dùng {so_lan_dung(c)} lần)" if so_lan_dung(c) else ""
            print(f"  {loai:<3} {c['id']:<10} {c['ma']}  {c['muc_chuan'] or '?'}  {c['ten_dang'] or ''}{dd}")
    sys.exit(0)

khung = mt["khung"]
src = os.path.join(GOC, "khung", khung)

def ten_thu_muc(s):
    s = unicodedata.normalize("NFC", s.replace("--", "–"))
    s = re.sub(r'[\\/:*?"<>|\n\r\t]+', " ", s)
    return re.sub(r"\s+", " ", s).strip(" .") or "De thi"
import unicodedata
ngay = time.strftime("%d-%m-%Y")
goc_ten = ten_thu_muc(f"{mt['ten_ky_thi']} - {ngay}")
if mt.get("thu_muc_ra"):                               # bộ đề nhiều lần: mỗi lần một thư mục con định sẵn
    out_goc = os.path.join(GOC, mt["thu_muc_ra"]); goc_ten = os.path.basename(out_goc)
    _g, i = out_goc, 2
    while os.path.exists(out_goc):
        out_goc = f"{_g} ({i})"; i += 1
else:                                                  # de-da-ra/Lớp N/<chương | Đề kiểm tra – Ôn thi/<kỳ>>/<ngày> <tên>
    out_goc = thu_muc_xuat(mt["ten_ky_thi"], [c.get("dang_key") for b in cac_bo for v in b.values() for c in v], "de")
    goc_ten = os.path.basename(out_goc)
out = os.path.join(out_goc, "tex")                        # mã nguồn LaTeX + khung
os.makedirs(out_goc)
shutil.copytree(src, out, ignore=shutil.ignore_patterns("mau_de.tex", "*.bat"))
mau = doc(os.path.join(src, "mau_de.tex"))
for k, v in {"<<SO_GD>>": mt["so_gd"], "<<TRUONG>>": mt["truong"], "<<TEN_KY_THI>>": mt["ten_ky_thi"],
             "<<NAM_HOC>>": mt["nam_hoc"], "<<MON>>": mt["mon"], "<<THOI_GIAN>>": mt["thoi_gian"],
             "<<CHAN_TRANG>>": mt.get("chan_trang", mt["ten_ky_thi"])}.items():
    mau = mau.replace(k, re.sub(r"(?<!\\)([&%#])", r"\\\1", v))   # tự thoát ký tự & % # cho LaTeX
if TIET_KIEM:
    # ĐỀ TIẾT KIỆM GIẤY: chữ 10/11pt, lề hẹp, giãn dòng sát, (tuỳ chọn) 2 cột
    co = str(int(mt.get("co_chu") or 11))
    if co not in ("10", "11", "12"):
        co = "11"
    mau = re.sub(r"\\documentclass\[\d+pt,", f"\\\\documentclass[{co}pt,", mau, count=1)
    mau = re.sub(r"\\usepackage\[a4paper,[^\]]*\]\{geometry\}",
                 lambda m: "\\usepackage[a4paper,left=1.1cm,right=1.0cm,top=0.9cm,bottom=1.1cm,footskip=0.5cm]{geometry}", mau, count=1)
    mau = mau.replace("\\setstretch{1.1}", "\\setstretch{1.0}").replace("\\setlength{\\parskip}{6pt}", "\\setlength{\\parskip}{1pt}")
    gon = ["%==================== TIẾT KIỆM GIẤY ====================",
           "\\makeatletter\\g@addto@macro\\normalsize{\\setlength{\\abovedisplayskip}{2pt}\\setlength{\\belowdisplayskip}{2pt}"
           "\\setlength{\\abovedisplayshortskip}{1pt}\\setlength{\\belowdisplayshortskip}{1pt}}\\makeatother",
           "\\renewcommand{\\phanDe}[1]{\\par\\smallskip\\noindent #1\\par}"]
    if HAI_COT:
        gon += ["\\usepackage{multicol}\\setlength{\\columnsep}{0.55cm}\\setlength{\\columnseprule}{0.3pt}",
                # thu nhỏ hình chỉ trong 2 cột (bìa đề cương, khung tcolorbox giữ nguyên khổ)
                "\\AtBeginEnvironment{multicols}{\\tikzset{every picture/.append style={scale=0.75,transform shape}}}",
                # hình cạnh đề (\\immini) quá hẹp trong 2 cột → đặt hình xuống dưới, căn giữa
                "\\renewcommand{\\immini}[3][]{{\\tieudehinh #2}\\par\\nopagebreak{\\centering #3\\par}}"]
    mau = mau.replace("\\begin{document}", "\n".join(gon) + "\n\\begin{document}", 1)

elif int(mt.get("co_chu_pdf") or mt.get("co_chu") or 12) == 14:
    # A4 CHỮ 14: lớp book chỉ có 10–12pt → dùng extbook (gói extsizes, cùng gói với bản điện thoại)
    mau = re.sub(r"\\documentclass\[\d+pt,([^\]]*)\]\{book\}", lambda m: f"\\documentclass[14pt,{m.group(1)}]{{extbook}}", mau, count=1)
    mau = mau.replace("\\setstretch{1.1}", "\\setstretch{1.05}").replace("\\setlength{\\parskip}{6pt}", "\\setlength{\\parskip}{4pt}")

KEM_PHIEU = bool(mt.get("kem_phieu_omr"))          # 🧾 in kèm phiếu trả lời chấm camera ở nửa trên trang 1 mỗi mã đề
if KEM_PHIEU:
    import phieu_omr
    mau = mau.replace("\\begin{document}", phieu_omr.preamble() + "\\begin{document}", 1)


def tai_lieu(than, loi_giai):
    return mau.replace("<<CHE_DO_LOI_GIAI>>", "\\hienthiloigiai" if loi_giai else "\\anloigiai").replace("<<NOI_DUNG>>", than)

# mã đề giữ đúng thứ tự câu như màn hình xem trước: bộ dùng chung → mã đề đầu; mỗi mã một bộ → mọi mã đã xem
GIU_THU_TU = {str(bat_dau + s).zfill(3) for s in range(min(so_ma, len(mt["chon_san"]) if len(mt["chon_san"]) > 1 else 1))} \
    if mt.get("chon_san") and not TU_FILE else set()
tat_ca_dap_an, ds_cau_dung, gop_de, gop_lg, gop_cuoi, cac_ma = [], {}, [], [], [], []
for s in range(so_ma):
    ma_de = str(bat_dau + s).zfill(3); cac_ma.append(ma_de)
    bo = cac_bo[s]
    for v in bo.values():
        for c in v:
            ds_cau_dung[c["ma"]] = c
    than, cuoi, rows = soan_ma_de(bo, ma_de)
    tat_ca_dap_an += rows
    phieu = ""
    if KEM_PHIEU:
        n1, n2, n3 = (len(bo.get(l) or []) for l in ("TN", "DS", "TLN"))
        if phieu_omr.vua_suc_chua(n1, n2, n3):
            # thông tin đúng của bài: tên kỳ thi · môn – lớp (vd "Kiểm tra giữa kì I · TOÁN – Lớp 12")
            mon = re.sub(r"\s*-{2,3}\s*", " – ", mt.get("mon") or "").strip()
            tieu = " · ".join(x for x in (mt["ten_ky_thi"].strip(), mon) if x)
            phieu = phieu_omr.lenh_trang_dau(ma_de, tieu, n1, n2, n3)
        elif s == 0:
            print(f"  ⚠ Không in kèm phiếu chấm camera: đề có {n1} TN · {n2} Đ/S · {n3} TLN, phiếu chỉ chứa tối đa "
                  f"{phieu_omr.SUC_CHUA[0]} · {phieu_omr.SUC_CHUA[1]} · {phieu_omr.SUC_CHUA[2]} câu.")
    than_de = than if (not phieu or CHINH_THUC) else re.sub(r"\\section\{[^\n]*\}\n?", "", than, count=1)   # khung ôn tập: bỏ tiêu đề mục
    ghi(os.path.join(out, f"De_{ma_de}.tex"), tai_lieu(phieu + than_de, False))
    if mt.get("loi_giai_rieng", True):     # lời giải từng đề: file riêng De_xxx_LoiGiai
        ghi(os.path.join(out, f"De_{ma_de}_LoiGiai.tex"), tai_lieu(than + "\n\n" + cuoi, True))
    gop_de.append(than); gop_lg.append(than + "\n\n" + cuoi); gop_cuoi.append(cuoi)
ghi(os.path.join(out, "TatCa_De.tex"), tai_lieu("\n\n\\newpage\n".join(gop_de), False))
ghi(os.path.join(out, "TatCa_LoiGiai.tex"), tai_lieu("\n\n\\newpage\n".join(gop_lg), True))

# ---- QUYỂN ĐỀ CƯƠNG ÔN TẬP: bìa + mục lục + tất cả mã đề + đáp án & lời giải; chân trang có tên giáo viên
def thoat(v):
    return re.sub(r"(?<!\\)([&%#])", r"\\\1", v or "")

def lam_de_cuong():
    gv, ky = thoat(mt.get("giao_vien") or "Vũ Tiến Lực"), thoat(mt["ten_ky_thi"])
    pre, _ = mau.split("\\begin{document}", 1)
    pre = pre.replace("(Đề thi có \\pageref{cuoide#1} trang)", "(Đề số \\thesoDeDC)")
    pre += (
        "%==================== QUYỂN ĐỀ CƯƠNG ====================\n"
        "\\usepackage{fancyhdr}\\newcounter{soDeDC}\n"
        "\\newcommand{\\chanTrangDC}{\\fancyhf{}\\renewcommand{\\headrulewidth}{0pt}\\renewcommand{\\footrulewidth}{0.4pt}%\n"
        f"  \\fancyfoot[L]{{\\small GV: {gv}}}\\fancyfoot[C]{{\\small {ky}}}"
        "\\fancyfoot[R]{\\small Trang \\thepage/\\pageref{trangcuoiDC}}}\n"
        "\\fancypagestyle{plain}{\\chanTrangDC}\n"
        "\\makeatletter\n"
        "\\@ifundefined{dauDe}{}{\\let\\dauDeGoc\\dauDe\n"
        "  \\renewcommand{\\dauDe}[1]{\\stepcounter{soDeDC}\\edef\\trangDC{\\the\\value{page}}\\dauDeGoc{#1}"
        "\\setcounter{page}{\\trangDC}\\chanTrangDC}}\n"
        "\\@ifundefined{phanDapAn}{}{\\let\\phanDapAnGoc\\phanDapAn"
        "\\renewcommand{\\phanDapAn}[1]{\\phanDapAnGoc{#1}\\chanTrangDC}}\n"
        "\\makeatother\n")
    hoa = lambda x: thoat((x or "").upper())
    bia = lambda phu_de, mo_ta: (
        "\\begin{titlepage}\n"
        "\\begin{tikzpicture}[remember picture,overlay]\n"
        "\\draw[line width=2pt] ([shift={(1.3cm,1.3cm)}]current page.south west) rectangle ([shift={(-1.3cm,-1.3cm)}]current page.north east);\n"
        "\\draw[line width=0.6pt] ([shift={(1.5cm,1.5cm)}]current page.south west) rectangle ([shift={(-1.5cm,-1.5cm)}]current page.north east);\n"
        "\\end{tikzpicture}\n\\centering\n"
        f"{{\\large {thoat(mt['so_gd'])}}}\\\\[4pt]{{\\large\\bfseries {thoat(mt['truong'])}}}\\\\[2pt]\\rule{{5cm}}{{0.6pt}}\n"
        "\\vspace*{5cm}\n\n"
        "{\\fontsize{34}{42}\\selectfont\\bfseries ĐỀ CƯƠNG ÔN TẬP}\\\\[18pt]\n"
        f"{{\\LARGE\\bfseries {hoa(mt['ten_ky_thi'])}}}\\\\[14pt]\n"
        f"{{\\Large\\bfseries --- {phu_de} ---}}\\\\[14pt]\n"
        f"{{\\Large Môn: {thoat(mt['mon'])}}}\\\\[8pt]{{\\large {thoat(mt['nam_hoc'])}}}\\\\[24pt]\n"
        f"{{\\large\\itshape {mo_ta}}}\n"
        "\\vfill\n"
        f"{{\\Large Giáo viên: \\textbf{{{hoa(mt.get('giao_vien') or 'Vũ Tiến Lực')}}}}}\\\\[2cm]\n"
        "\\end{titlepage}\n\\setcounter{page}{2}\\pagestyle{fancy}\\chanTrangDC\n")
    muc_luc = lambda dong: ("\\begin{center}{\\Large\\bfseries MỤC LỤC}\\end{center}\\medskip\n" + "\n".join(dong) + "\n")
    cuoi = "\n\\label{trangcuoiDC}\n\\end{document}\n"
    ten_goc = ten_thu_muc(f"Đề cương ôn tập - {mt['ten_ky_thi']}")
    # ---- quyển CÂU HỎI: bìa, mục lục, tất cả mã đề (không lời giải)
    muc = [f"\\noindent Đề số {i} -- Mã đề {m}\\dotfill\\pageref{{dcde{m}}}\\par" for i, m in enumerate(cac_ma, 1)]
    phan = [f"\\newpage\\phantomsection\\label{{dcde{m}}}\n{t}" for m, t in zip(cac_ma, gop_de)]
    ghi(os.path.join(out, "DeCuong_CauHoi.tex"),
        pre + "\\begin{document}\n\\anloigiai\n" + bia("PHẦN CÂU HỎI", f"Gồm {len(cac_ma)} đề ôn tập")
        + muc_luc(muc) + "\n\n".join(phan) + cuoi)
    # ---- quyển LỜI GIẢI: bìa, mục lục, đề kèm lời giải chi tiết + bảng đáp án từng đề
    muc = [f"\\noindent Lời giải đề số {i} -- Mã đề {m}\\dotfill\\pageref{{dclg{m}}}\\par" for i, m in enumerate(cac_ma, 1)]
    phan = []
    for i, (m, t, c) in enumerate(zip(cac_ma, gop_de, gop_cuoi), 1):
        t2 = t.replace(f"\\dauDe{{{m}}}", "").replace(f"\\hetDe{{{m}}}", "")
        t2 = re.sub(r"\\section\{[^\n]*\}", "", t2, count=1)
        phan.append(f"\\newpage\\phantomsection\\label{{dclg{m}}}\n"
                    f"\\begin{{center}}{{\\large\\bfseries LỜI GIẢI ĐỀ SỐ {i} -- MÃ ĐỀ {m}}}\\end{{center}}\n{t2}\n\n{c}")
    ghi(os.path.join(out, "DeCuong_LoiGiai.tex"),
        pre + "\\begin{document}\n\\hienthiloigiai\n"
        + bia("ĐÁP ÁN VÀ LỜI GIẢI CHI TIẾT", f"Lời giải chi tiết {len(cac_ma)} đề ôn tập")
        + muc_luc(muc) + "\n\n".join(phan) + cuoi)
    ghi(os.path.join(out, "_ten_de_cuong.txt"), ten_goc)

if mt.get("de_cuong", True):
    lam_de_cuong()

# ---- Đáp án Excel theo mẫu Chấm Phiếu AI: sheet "Đáp án", A1 = Câu, dòng 1 = mã đề, các dòng 1…, II.1…, III.1…
def chuan_tln(v):
    v = (v or "").replace("$", "").replace("{,}", ",").replace(" ", "").replace("−", "-").replace(".", ",")
    return v
tra = {(r[0], r[1], r[2]): r[3] for r in tat_ca_dap_an}
so = {l: max([r[2] for r in tat_ca_dap_an if r[1] == l] or [0]) for l in ("TN", "DS", "TLN")}
bang = [["Câu"] + cac_ma]
for i in range(1, so["TN"] + 1):
    bang.append([str(i)] + [tra.get((m, "TN", i), "") for m in cac_ma])
for i in range(1, so["DS"] + 1):
    bang.append([f"II.{i}"] + [tra.get((m, "DS", i), "") for m in cac_ma])
for i in range(1, so["TLN"] + 1):
    bang.append([f"III.{i}"] + [chuan_tln(tra.get((m, "TLN", i), "")) for m in cac_ma])
canh_bao = [f"Mã {m}: {r[0]} còn trống" for r in bang[1:] for m, v in zip(cac_ma, r[1:]) if not v]
canh_bao += [f"Mã {m}: câu {r[0]} đáp số '{v}' dài hơn 4 ô của phiếu" for r in bang[1:] if r[0].startswith("III")
             for m, v in zip(cac_ma, r[1:]) if len(v) > 4]
hd = [[f"{mt['ten_ky_thi']} · {mt['mon'].replace('--', '–')} · {ngay}"],
      [f"Cấu trúc: Phần I {so['TN']} câu · Phần II {so['DS']} câu · Phần III {so['TLN']} câu · {len(cac_ma)} mã đề: {', '.join(cac_ma)}"],
      ["Nạp vào app Chấm Phiếu AI: ô Đáp án → Nhập từ file Excel → chọn file này (app đọc sheet \"Đáp án\")."],
      ["Phần I: A/B/C/D · Phần II: 4 ký tự Đ/S theo ý a, b, c, d · Phần III: đáp số, dấu phẩy thập phân."],
      ["Ô tô vàng ở sheet Đáp án là ô còn trống."]] + [[f"⚠ {w}"] for w in canh_bao]
ghi_xlsx(os.path.join(out_goc, "DapAn.xlsx"), [("Đáp án", bang, {"do_rong": [8] + [10] * len(cac_ma)}),
                                              ("Hướng dẫn", hd, {"kieu": "van_ban", "do_rong": [110]})])
# ---- Đáp án Excel dạng UNT (phần mềm chấm UNT): Câu đánh số liên tục qua 3 phần, mã đề 3 chữ số, TLN dấu chấm
ghi_dap_an_unt(os.path.join(out_goc, "DapAn_UNT.xlsx"), cac_ma,
               {m: [(l, tra.get((m, l, i), "")) for l in ("TN", "DS", "TLN") for i in range(1, so[l] + 1)] for m in cac_ma})

with open(os.path.join(out, "dap_an.csv"), "w", encoding="utf-8-sig", newline="") as fo:
    w = csv.writer(fo); w.writerow(["ma_de", "phan", "cau", "dap_an", "ma_cau", "ma_dang"]); w.writerows(tat_ca_dap_an)
with open(os.path.join(out, "danh_sach_cau.csv"), "w", encoding="utf-8-sig", newline="") as fo:
    w = csv.writer(fo); w.writerow(["ma_cau", "loai", "ma_dang", "muc", "ten_dang", "file"])
    for c in ds_cau_dung.values():
        w.writerow([c["ma"], c["loai"], c["id"], c["muc_chuan"], c["ten_dang"], c["file"]])
json.dump(mt, open(os.path.join(out, "ma_tran_da_dung.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(CAU_THEO_DE, open(os.path.join(out, "_k12_cau.json"), "w", encoding="utf-8"), ensure_ascii=False)
# Bản K12Online giữ THỨ TỰ ĐÃ CHỌN: xếp đúng thứ tự các mục/dạng đã chọn trong ma trận (hoặc thứ tự trong file)
# ở từng phần, nội dung gốc chưa đảo phương án / ý — K12Online tự trộn khi giao bài.
# Nếu mỗi mã đề là một bộ câu khác nhau (khac_cau): xuất đủ mỗi đề 1 file giữ đúng thứ tự các mục.
if khac_cau and so_ma > 1:
    K12_GOC = {
        f"{ma}_ThuTuDaChon": [
            {"loai": l, "noi_dung": chuan_vecto(c["noi_dung"])[0], "dap_an": c["dap_an"] or "", "muc": c["muc_chuan"]}
            for l in CAC_LOAI for c in (bo.get(l) or [])
        ]
        for ma, bo in zip(cac_ma, cac_bo)
    }
else:
    K12_GOC = {
        "ThuTuDaChon": [
            {"loai": l, "noi_dung": chuan_vecto(c["noi_dung"])[0], "dap_an": c["dap_an"] or "", "muc": c["muc_chuan"]}
            for l in CAC_LOAI for c in (cac_bo[0].get(l) or [])
        ]
    }
json.dump(K12_GOC, open(os.path.join(out, "_k12_cau_goc.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({k: mt.get(k) for k in ("so_gd", "truong", "ten_ky_thi", "nam_hoc", "mon", "thoi_gian", "co_chu", "giao_vien")},
          open(os.path.join(out, "_thong_tin_de.json"), "w", encoding="utf-8"), ensure_ascii=False)

if not TU_FILE:                      # đề trộn từ file ngoài: không ghi lịch sử dùng câu của kho
    for ma in ds_cau_dung:
        lich_su.setdefault(ma, []).append(os.path.basename(out_goc))
    json.dump(lich_su, open(p_ls, "w", encoding="utf-8"), ensure_ascii=False)
json.dump(sorted(set(ds_cau_dung)), open(os.path.join(out_goc, "_ma_cau_dung.json"), "w", encoding="utf-8"))
rel = os.path.relpath(out_goc, GOC)
print(f"Đã tạo {so_ma} mã đề ({', '.join(cac_ma)}) trong {rel}/: DapAn.xlsx + thư mục tex/."
      + ("" if TU_FILE else " Lịch sử dùng câu đã cập nhật."))
for w in canh_bao:
    print("  ⚠", w)
print("THU_MUC:" + rel)

# ---- BỘ 4 FILE như phần mềm cũ: Đề/Lời giải (đã có) + Leftnote (lề ghi chú) + Beamer trắng/xanh (sửa bài)
if mt.get("xuat_leftnote", True) or mt.get("xuat_beamer", True) or mt.get("xuat_dien_thoai"):
    import beamer_de
    try:
        beamer_de.xuat(out_goc, leftnote=mt.get("xuat_leftnote", True), beamer=mt.get("xuat_beamer", True),
                       khung_de=mt.get("beamer_khung_de") or "2/3", tat_ca=bool(mt.get("beamer_tat_ca")),
                       dien_thoai=bool(mt.get("xuat_dien_thoai")), co_chu_dt=str(mt.get("dien_thoai_co_chu") or "14"))
    except Exception as e:
        print("  ✗ Không tạo được Leftnote/Beamer:", e)

if a.bien_dich:
    bien_dich_thu_muc(out_goc)
if a.word or a.k12_giu_thu_tu or mt.get("xuat_word_k12"):
    import k12word
    try:
        ct_k12 = "svg" if a.word_svg or mt.get("word_cong_thuc") == "svg" else "equation"
        thu_tu_k12 = "goc" if a.k12_giu_thu_tu else (mt.get("k12_thu_tu") or "ma_de")
        if thu_tu_k12 in ("ma_de", "ca_hai"):
            k12word.xuat(out_goc, cong_thuc=ct_k12, khong_phan=bool(mt.get("k12_khong_phan")))
        if thu_tu_k12 in ("goc", "ca_hai"):
            k12word.xuat(out_goc, cong_thuc=ct_k12, nguon="_k12_cau_goc.json", khong_phan=bool(mt.get("k12_khong_phan")))
    except Exception as e:
        print("  ✗ Không xuất được Word:", e)
if a.word_de or mt.get("xuat_word_de"):
    import word_de
    try:
        word_de.xuat(out_goc, cong_thuc="svg" if a.word_svg or mt.get("word_cong_thuc") == "svg" else "equation",
                     co_chu=int(mt.get("co_chu_word") or mt.get("co_chu") or 12))
    except Exception as e:
        import traceback; traceback.print_exc()
        print("  ✗ Không xuất được Word đề thi:", e)
