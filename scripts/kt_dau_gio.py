# -*- coding: utf-8 -*-
"""⏱ KIỂM TRA ĐẦU GIỜ  và  ✅ CỦNG CỐ BÀI HỌC — soạn prompt cho AI (trắc nghiệm 4 phương án), đọc – soát – trộn mã đề
giống menu «Ôn thi lý thuyết» (dùng chung hộp #hop-ot, chung bước Đọc kết quả → Trộn đề → PDF đề, Beamer, đáp án Excel).

  • Kiểm tra đầu giờ (10–15 phút, học sinh đại trà): BÀI CŨ  = kiến thức trọng tâm (công thức, định nghĩa, tính chất)
    + bài tập vận dụng THỰC TẾ vừa sức;  BÀI MỚI = 2 câu để học sinh TÌM HIỂU bài (tình huống, khám phá, dự đoán).
  • Củng cố bài học (10–40 câu, một bài hoặc gộp nhiều bài): lý thuyết trọng tâm → thực hành các dạng → vận dụng.
"""
import os, re, json, time
import kho_kien_thuc
from nh_core import GOC, tai_id_map, ten_khong_dau

TEP_MAU = {"dg": os.path.join(GOC, "du-lieu", "dg_mau.json"), "cc": os.path.join(GOC, "du-lieu", "cc_mau.json")}
THU_MUC_PROMPT = {"dg": os.path.join(GOC, "prompt-ai", "dau_gio"), "cc": os.path.join(GOC, "prompt-ai", "cung_co")}
GIOI_HAN_KT = 2200            # độ dài tối đa phần kiến thức tham khảo mỗi bài trong prompt
SO_CAU_MAX = {10: 8, 15: 12}  # gợi ý số câu tối đa đại trà làm kịp 10 / 15 phút


def _kt_gon(bai):
    t = kho_kien_thuc.doc(bai)
    if not t.strip():
        return ""
    t = re.split(r"^\s*%%\s*DANG\b", t, maxsplit=1, flags=re.M)[0]
    t = re.sub(r"(?<!\\)%[^\n]*", "", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t[:GIOI_HAN_KT] + ("\n…" if len(t) > GIOI_HAN_KT else "")


def _int(v, mac=0, lo=0, hi=60):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return mac


def chia_cung_co(n):
    """Số câu (lý thuyết, thực hành, vận dụng) mặc định cho n câu củng cố."""
    return {10: (3, 4, 3), 15: (4, 6, 5)}.get(n) or (round(n * .3), round(n * .4), n - round(n * .3) - round(n * .4))


def _khoi_dot(cfg):
    dot = (cfg.get("dot") or "").strip()
    if not (dot or cfg.get("khac_dot", True)):
        return ""
    nhan = f"**{dot}**" if dot else "**đợt sinh đề mới**"
    return ("## Đợt sinh đề & yêu cầu tạo đề KHÁC các đợt trước\n"
            f"- Đây là {nhan}. **BẮT BUỘC đổi mới** so với các đợt trước: đổi cách đặt câu hỏi, đổi tình huống thực tế / số liệu / ngữ cảnh,"
            " đổi phương án nhiễu và vị trí đáp án đúng — KHÔNG lặp lại câu hay khuôn bài y hệt.\n")


def _chung(bai_ds):
    import de_ngoai
    return de_ngoai._phan_chung(bai_ds)


QUY_TAC_PA = """## Phương án nhiễu — DỄ CHỌN SAI, có BẪY
- Mỗi phương án nhiễu là **một lỗi sai thật sự hay gặp** của học sinh (sai dấu, nhầm công thức gần giống, quên điều kiện, nhầm đơn vị, tính thiếu một bước…).
- 4 phương án **cùng hình thức, độ dài tương đương**; phương án đúng không “nổi bật”. KHÔNG dùng “Cả A và B đều đúng”, “Tất cả đều sai”.
- Đáp án đúng **rải đều A, B, C, D** (không lặp một chữ quá 3 câu liền).
- Lời giải `\\loigiai{…}` ngắn gọn: nêu cách làm / công thức đúng, sau đó dòng **“Bẫy:”** chỉ vì sao các phương án nhiễu sai. Mỗi ý một dòng, cuối dòng `\\\\`."""

DINH_DANG = """## Định dạng riêng của lần này
- **Mọi câu** là `\\begin{ex}%[mã dạng có chữ mức] … \\choice{…}{…}{…}{…} \\loigiai{…} \\end{ex}` với **đúng một** `\\True`.
- KHÔNG dùng `\\choiceTF`, KHÔNG `\\shortans`, KHÔNG tự luận.
- Mã dạng lấy trong DANH MỤC DẠNG ở cuối, của **đúng bài** câu hỏi thuộc về (chọn dạng gần nhất), thay `?` bằng chữ mức N / H / V.
- Hình vẽ (nếu thật cần) dùng TikZ nhỏ ngay trong câu; ưu tiên câu không cần hình."""


def _mo_dau(ten, tong, mo_ta):
    return f"""# NHIỆM VỤ
Bạn là giáo viên Toán THPT giỏi (chương trình GDPT 2018, sách Kết nối tri thức). Soạn **{tong} câu trắc nghiệm 4 phương án**
cho **{ten}**: {mo_ta}
"""


def prompt_dau_gio(cfg):
    cfg = cfg or {}
    cac = kho_kien_thuc.cac_bai(tai_id_map())
    cu, moi = [], None
    for x in cfg.get("bai") or []:
        b = x.get("bai")
        if not b:
            continue
        if b not in cac:
            raise ValueError(f"Không tìm thấy bài {b}.")
        if x.get("vai") == "moi":
            if moi:
                raise ValueError("Chỉ chọn MỘT bài mới (các bài còn lại là bài cũ).")
            moi = (b, _int(x.get("so"), 2, 1, 6))
        else:
            lt, vd = _int(x.get("lt"), 0), _int(x.get("vd"), 0)
            if lt + vd:
                cu.append((b, lt, vd))
    if not cu and not moi:
        raise ValueError("Chọn ít nhất một bài cũ (hoặc một bài mới).")
    tg = 15 if _int(cfg.get("tg"), 10) >= 15 else 10
    tong = sum(l + v for _, l, v in cu) + (moi[1] if moi else 0)
    ten = (cfg.get("ten") or "").strip() or f"KIỂM TRA ĐẦU GIỜ ({tg} PHÚT)"
    hang, kt = [], []
    for b, lt, vd in cu:
        x = cac[b]
        hang.append(f"| **BÀI CŨ** — Toán {x['lop']} · Bài {x['so_bai']}. {x['ten_bai']} | `{b}` | {lt} (N/H) | {vd} (H/V thực tế) | **{lt + vd}** |")
        g = _kt_gon(b) if cfg.get("kem_kt", True) else ""
        if g:
            kt.append(f"### [BÀI CŨ] `{b}` — {x['ten_bai']}\n{g}")
    if moi:
        b, n = moi
        x = cac[b]
        hang.append(f"| **BÀI MỚI** — Toán {x['lop']} · Bài {x['so_bai']}. {x['ten_bai']} | `{b}` | {n} câu tìm hiểu bài (N/H) | — | **{n}** |")
        g = _kt_gon(b) if cfg.get("kem_kt", True) else ""
        if g:
            kt.append(f"### [BÀI MỚI] `{b}` — {x['ten_bai']}\n{g}")
    pv = [b for b, _, _ in cu] + ([moi[0]] if moi else [])
    chung, dm, so_dm = _chung(pv)
    ghi = (cfg.get("ghi_chu") or "").strip()
    canh_bao = ""
    if tong > SO_CAU_MAX[tg]:
        canh_bao = f"\n> Lưu ý của thầy: {tong} câu hơi nhiều cho {tg} phút với học sinh đại trà (nên ≤ {SO_CAU_MAX[tg]} câu) — mỗi câu phải **làm nhẩm hoặc nháp dưới 1 phút**.\n"
    bai_moi = ""
    if moi:
        x = cac[moi[0]]
        bai_moi = f"""
## 2 câu BÀI MỚI — «tìm hiểu bài» (Bài {x['so_bai']}. {x['ten_bai']})
- Mục đích: học sinh **chưa học** bài này; đọc SGK (mục Khởi động / Khám phá) hoặc **suy luận từ kiến thức đã có** là trả lời được, để **tò mò và định hướng** cho bài học hôm nay.
- Dạng câu: (a) tình huống / bài toán thực tế mở đầu của bài, hỏi nhận xét hoặc dự đoán hợp lý; (b) nhận biết khái niệm, kí hiệu, ý nghĩa vừa nêu trong SGK (đọc hiểu), hoặc ghép với kiến thức bài cũ.
- **KHÔNG** hỏi công thức hay kỹ thuật mà học sinh cần được dạy mới biết; không tính toán phức tạp. Mức N hoặc H.
- `\\loigiai{{…}}` thêm một dòng **“Ý nghĩa:”** nói bài học hôm nay sẽ làm rõ điều gì (để giáo viên dẫn vào bài).
"""
    p = _mo_dau(ten, tong, f"kiểm tra đầu giờ **{tg} phút** cho học sinh **đại trà** (đề vừa sức, ai chăm chỉ cũng làm kịp).") + f"""
## Số câu từng bài (đúng bảng)
| Bài | Mã bài | Kiến thức trọng tâm | Vận dụng thực tế | Cộng |
|---|---|---|---|---|
{chr(10).join(hang)}
{canh_bao}
## Yêu cầu nội dung
1. **BÀI CŨ — kiến thức trọng tâm**: chỉ hỏi công thức, định nghĩa, tính chất, điều kiện, nhận dạng (mức Nhận biết / Thông hiểu); không tính toán nhiều bước.
2. **BÀI CŨ — vận dụng thực tế**: bài toán gắn **tình huống đời sống gần gũi** (mua sắm, quãng đường, chiều cao, tiền lãi, đo đạc, thể thao, điện thoại…), đề **ngắn (≤ 3 dòng)**,
   số liệu đẹp, **tối đa 1–2 bước** (mức Thông hiểu / Vận dụng thấp). Đại trà làm được trong khoảng 1 phút.
3. Thứ tự trong đề: **các câu bài cũ trước** (kiến thức trọng tâm rồi vận dụng thực tế, theo thứ tự bài như bảng), **các câu bài mới ở cuối**.
4. Phủ đều các ý quan trọng, không lặp ý giữa các câu; đa dạng cách hỏi (đúng / **sai** / điền khuyết / chọn kết quả).
{bai_moi}
{QUY_TAC_PA}
{_khoi_dot(cfg)}{('## Yêu cầu thêm của giáo viên' + chr(10) + ghi + chr(10)) if ghi else ''}
{DINH_DANG}

""" + chung + (("# KIẾN THỨC CÁC BÀI (tham khảo — bám sát, có thể bổ sung theo SGK)\n" + "\n\n".join(kt) + "\n\n") if kt else "") + f"""# KẾT QUẢ TRẢ VỀ
Một khối mã duy nhất ```latex … ``` chứa đúng {tong} câu, xếp theo thứ tự như bảng. Dòng đầu khối: `% nguồn: {ten}`. Không lời dẫn ngoài khối mã.
Trước khi trả lời, tự giải lại từng câu: đúng một `\\True`, các phương án nhiễu thật sự sai, đủ số câu từng bài.

# DANH MỤC DẠNG ({so_dm} dạng) — chỉ dùng các mã dưới đây
{dm}"""
    return re.sub(r"\n{3,}", "\n\n", p.replace("Đủ số câu như đề", "Đủ số câu từng bài như bảng"))


def chia_o(hang, cot):
    """Chia bảng bài × phần: tổng mỗi hàng = số câu của bài, tổng mỗi cột = số câu của phần, các ô gần tỉ lệ nhất."""
    n = sum(hang)
    o = [[h * c // n for c in cot] for h in hang]
    rh = [h - sum(d) for h, d in zip(hang, o)]
    rc = [c - sum(d[k] for d in o) for k, c in enumerate(cot)]
    thu_tu = sorted(((-(h * c % n), i, k) for i, h in enumerate(hang) for k, c in enumerate(cot)))
    while sum(rh):
        for _, i, k in thu_tu:
            if rh[i] and rc[k]:
                o[i][k] += 1; rh[i] -= 1; rc[k] -= 1
    return o


def prompt_cung_co(cfg):
    """Củng cố MỘT bài hoặc GỘP NHIỀU BÀI (mỗi bài một số câu) trong cùng một đề."""
    cfg = cfg or {}
    im = tai_id_map(); cac = kho_kien_thuc.cac_bai(im)
    chon = {}
    for x in cfg.get("bai") or []:
        if x.get("bai"):
            if x["bai"] not in cac:
                raise ValueError(f"Không tìm thấy bài {x['bai']}.")
            chon[x["bai"]] = _int(x.get("so"), 0)
    if not chon:
        raise ValueError("Củng cố bài học: chọn ít nhất một bài.")
    if len(chon) > 12:
        raise ValueError("Gộp tối đa 12 bài trong một đề củng cố.")
    n = _int(cfg.get("tong"), 10, 5, 40)
    ds = list(chon)
    if len(ds) == 1:
        chon[ds[0]] = n
    if any(v < 1 for v in chon.values()):
        raise ValueError("Mỗi bài cần ít nhất 1 câu: tăng tổng số câu hoặc bớt bài.")
    if sum(chon.values()) != n:
        raise ValueError(f"Số câu các bài cộng lại là {sum(chon.values())}, phải đủ {n} câu.")
    lt, th, vd = (_int(cfg.get(k), m, 0, n) for k, m in zip(("lt", "th", "vd"), chia_cung_co(n)))
    if lt + th + vd != n:
        raise ValueError(f"Lý thuyết {lt} + thực hành {th} + vận dụng {vd} = {lt + th + vd}, phải đủ {n} câu.")
    gop = len(ds) > 1
    ten_bai = lambda b: f"Toán {cac[b]['lop']} — Bài {cac[b]['so_bai']}. {cac[b]['ten_bai']}"
    x = cac[ds[0]]
    ten = (cfg.get("ten") or "").strip() or (f"CỦNG CỐ {len(ds)} BÀI HỌC" if gop else f"CỦNG CỐ BÀI {x['so_bai']}. {x['ten_bai'].upper()}")
    chung, dm, so_dm = _chung(ds)
    kt = [(b, _kt_gon(b)) for b in ds] if cfg.get("kem_kt", True) else []
    kt = [(b, g) for b, g in kt if g]
    ghi = (cfg.get("ghi_chu") or "").strip()
    dang_cua = lambda b: "\n".join(f"  - `{d}` {(im.get(d) or {}).get('type_name', '').strip()}" for d in cac[b]["dang"])
    if gop:
        mo_ta = f"**củng cố gộp {len(ds)} bài** đã học, giúp học sinh **nắm chắc lý thuyết → làm thạo các dạng → biết vận dụng và nối kiến thức giữa các bài**."
        o = chia_o([chon[b] for b in ds], [lt, th, vd])
        bang_bai = f"""
## Số câu từng bài (đúng bảng)
| Bài | Mã bài | A. Lý thuyết | B. Thực hành | C. Vận dụng | Cộng |
|---|---|---|---|---|---|
""" + "\n".join(f"| {ten_bai(b)} | `{b}` | {d[0]} | {d[1]} | {d[2]} | **{sum(d)}** |" for b, d in zip(ds, o)) + f"\n| **Cộng** | | **{lt}** | **{th}** | **{vd}** | **{n}** |\n"
        yc_ab = f"""1. Phần A hỏi công thức / định nghĩa / tính chất quan trọng nhất của **từng bài**; chú ý các khái niệm, công thức **dễ nhầm giữa các bài**; không lặp ý.
2. Phần B rải trên các dạng khác nhau của mỗi bài (không dồn vào một dạng). Các dạng của từng bài:
""" + "\n".join(f"- {ten_bai(b)}\n{dang_cua(b)}" for b in ds)
        yc_c = "\n   Khi hợp lý, câu vận dụng **phối hợp kiến thức của hai bài trong bảng** (tính vào bài chính, mã dạng theo bài chính); không gượng ép, không dùng kiến thức ngoài các bài này và bài trước đó."
        thu_tu = f"A → B → C; trong mỗi phần xếp lần lượt theo thứ tự bài như bảng"
        cua, dem = "các bài", f"đủ {lt} + {th} + {vd} câu và đủ số câu từng bài"
    else:
        mo_ta = f"**củng cố bài học** «{ten_bai(ds[0])}» ({x['ten_chuong']}) sau khi học xong, giúp học sinh **nắm chắc lý thuyết → làm thạo các dạng → biết vận dụng**."
        bang_bai = ""
        yc_ab = f"""1. Phần A phủ đều các công thức / định nghĩa / tính chất quan trọng nhất của bài; không lặp ý.
2. Phần B **phủ đều các dạng bài** (mỗi dạng chính có ít nhất một câu; dạng quan trọng có thể 2 câu): các dạng của bài này là
{dang_cua(ds[0])}"""
        yc_c, thu_tu, cua, dem = "", "A → B → C", "bài", f"đủ {lt} + {th} + {vd} câu"
    p = _mo_dau(ten, n, mo_ta) + f"""
## Cấu trúc {n} câu (đúng bảng, xếp theo thứ tự này)
| Phần | Số câu | Mức | Nội dung |
|---|---|---|---|
| A. Lý thuyết trọng tâm | **{lt}** | N, H | công thức, định nghĩa, tính chất, điều kiện, nhận dạng; phương án nhiễu là cách nhớ sai hay gặp |
| B. Thực hành | **{th}** | H (một số V) | bài tập chuẩn của **từng dạng** trong {cua}, tăng dần độ khó, 1–3 bước, số liệu đẹp |
| C. Vận dụng | **{vd}** | V | bài toán **thực tế / liên môn** (đời sống, vật lí, kinh tế, đo đạc…) cần mô hình hoá rồi dùng kiến thức của {cua}, 2–4 bước |
{bang_bai}
## Yêu cầu nội dung
{yc_ab}
3. Phần C đề gắn tình huống thật, **đủ dữ kiện**, số liệu hợp lý, ngắn gọn; lời giải có bước “mô hình hoá”.{yc_c}
4. Trong mỗi phần, câu **dễ → khó**{' trong từng bài' if gop else ''}. Tổng thể học sinh trung bình làm tốt A, B; khá giỏi làm tốt C.
5. Lời giải có thêm **“Mẹo / lỗi hay gặp:”** một dòng cho câu thực hành và vận dụng.

{QUY_TAC_PA}
{_khoi_dot(cfg)}{('## Yêu cầu thêm của giáo viên' + chr(10) + ghi + chr(10)) if ghi else ''}
{DINH_DANG}

""" + chung + ((f"# KIẾN THỨC CỦA {'CÁC BÀI' if gop else 'BÀI'} (tham khảo — bám sát, có thể bổ sung theo SGK)\n" + "\n\n".join((f"### `{b}` — {ten_bai(b)}\n" if gop else "") + g for b, g in kt) + "\n\n") if kt else "") + f"""# KẾT QUẢ TRẢ VỀ
Một khối mã duy nhất ```latex … ``` chứa đúng {n} câu theo thứ tự {thu_tu}. Dòng đầu khối: `% nguồn: {ten}`. Không lời dẫn ngoài khối mã.
Trước khi trả lời, tự giải lại từng câu: đúng một `\\True`, các phương án nhiễu thật sự sai, {dem}.

# DANH MỤC DẠNG ({so_dm} dạng) — chỉ dùng các mã dưới đây
{dm}"""
    return re.sub(r"\n{3,}", "\n\n", p.replace("Đủ số câu như đề", f"Đủ {n} câu như bảng"))


PROMPT = {"dg": prompt_dau_gio, "cc": prompt_cung_co}


def prompt(che_do, cfg):
    if che_do not in PROMPT:
        raise ValueError("Chế độ không hợp lệ.")
    return PROMPT[che_do](cfg)


# ---- mẫu đã lưu (mỗi chế độ một file) -------------------------------------------------
def ds_mau(che_do):
    try:
        ds = json.load(open(TEP_MAU[che_do], encoding="utf-8"))
        return ds if isinstance(ds, list) else []
    except Exception:
        return []


def _ghi(che_do, ds):
    os.makedirs(os.path.dirname(TEP_MAU[che_do]), exist_ok=True)
    json.dump(ds, open(TEP_MAU[che_do], "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def luu_mau(che_do, ten_mau, cfg, prompt_text=""):
    cfg = dict(cfg or {})
    ten_mau = (ten_mau or "").strip() or cfg.get("ten") or "Mẫu"
    if not prompt_text:
        try:
            prompt_text = prompt(che_do, cfg)
        except Exception:
            prompt_text = ""
    mid = time.strftime("%Y%m%d_%H%M%S")
    item = {"id": mid, "ten_mau": ten_mau, "luu_luc": time.strftime("%d/%m/%Y %H:%M"), "cfg": cfg, "prompt": prompt_text}
    ds = [x for x in ds_mau(che_do) if x.get("ten_mau") != ten_mau]
    ds.insert(0, item)
    _ghi(che_do, ds[:60])
    tep_md = ""
    if prompt_text:
        os.makedirs(THU_MUC_PROMPT[che_do], exist_ok=True)
        p_md = os.path.join(THU_MUC_PROMPT[che_do], f"{time.strftime('%Y-%m-%d')}_{ten_khong_dau(ten_mau, 60) or mid}.md")
        open(p_md, "w", encoding="utf-8").write(prompt_text)
        tep_md = os.path.relpath(p_md, GOC)
    return {"item": item, "ds": ds[:60], "tep_md": tep_md}


def xoa_mau(che_do, mid):
    ds = [x for x in ds_mau(che_do) if x.get("id") != mid]
    _ghi(che_do, ds)
    return ds
