# Ngân hàng câu hỏi cá nhân — Hướng dẫn

Thư mục này **không đụng** đến dữ liệu gốc của phần mềm NganHangTHPT (vẫn dùng được như cũ trên Windows).
Mọi thứ chạy bằng Python 3 trên Mac (Terminal), mở thư mục `NganHangCaNhan` rồi gõ lệnh.

## Cấu trúc

| Thư mục / file | Nội dung |
|---|---|
| `cau-hoi/lop10, lop11, lop12/<chương>/<dạng>.tex` | **Kho chính** — mỗi dạng toán một file, đã gỡ mã hoá. Thầy sửa/thêm câu trực tiếp ở đây |
| `cau-hoi/_chua_phan_loai/` | 198 câu chưa có mã `%[..]` — gắn mã rồi chuyển vào đúng file dạng |
| `ma-tran/*.json` | Ma trận đề (mẫu: `vi_du_GHK1_lop12.json`) |
| `khung/DeThi/` | Khung LaTeX in đề (Khaibao, ex_test.sty…); `mau_de.tex` là phần đầu file đề |
| `de-da-ra/<tên đề>/` | Đề đã trộn: mỗi mã đề 1 file đề + 1 file lời giải, `dap_an.csv` |
| `du-lieu/` | Chỉ mục (`nganhang.sqlite`, `chi_muc.jsonl`), thống kê, báo cáo, lịch sử dùng câu |
| `cau_hinh.json` | Quy đổi mức độ B/Y/T/K/G → N/H/V/C (em đoán, thầy sửa nếu khác) |
| `_cu/` | Bản cũ/tạm, xoá được |

## Mỗi câu hỏi

```latex
\begin{ex}%[2D1N1-2]%[ma:e42229d3]
   ...
\end{ex}
```
- `%[2D1N1-2]`: lớp 12 (2), Đại số (D), chương 1, mức N, bài 1, dạng 2.
- `%[ma:e42229d3]`: mã riêng của câu (để theo dõi câu đã dùng). Câu mới chưa có mã sẽ được tự gắn.

## Ứng dụng "Ra đề theo ma trận" (nhấp đúp, không cần gõ lệnh)

Nhấp đúp **`Ra de theo ma tran.app`** trong thư mục này. Giao diện mở trong trình duyệt (chạy ngay trên máy, không cần mạng):

1. Cột trái: tích các chương cần ra đề.
2. Bảng giữa: mỗi dòng một dạng toán, mỗi ô là số câu cần lấy theo loại (Trắc nghiệm / Đúng-Sai / Trả lời ngắn) và mức (N/H/V/C). Số nhỏ dưới ô là số câu kho đang có.
   Nút **Tự động điền** rải đều số câu theo "Mục tiêu" (mặc định 12 TN – 4 ĐS – 6 TLN) qua các dạng đã chọn.
3. Điền thông tin đề (tên kỳ thi, môn – lớp, số mã đề…), bấm **Xem trước** để xem câu được chọn, rồi **Xuất đề**.
   Nếu máy có MacTeX, ứng dụng tự biên dịch 2 file gộp ra PDF; nút **Mở thư mục đề** mở kết quả trong Finder.
4. **Lưu ma trận** để lần sau mở lại (ô "Mở ma trận đã lưu…"). **Cập nhật kho** sau khi thầy sửa/thêm câu trong `cau-hoi/`.
5. Bấm **Thoát** khi xong (ứng dụng cũng tự tắt sau 3 phút không còn cửa sổ nào mở).

Nếu macOS báo không mở được ứng dụng: nhấp phải vào file `.app` → **Mở** → **Mở** (chỉ cần làm một lần),
hoặc nhấp đúp `Ra de theo ma tran.command` (mở bằng Terminal). Nhật ký lỗi: `/tmp/ra_de_theo_ma_tran.log`.

### Trang chủ gọn
- Thanh đầu chỉ còn 4 nhóm menu: **Ra đề** · **Dạy học** · **AI** · **Ngân hàng**. Mỗi mục trong menu có một dòng mô tả ngắn. Nút **⚡ Tạo nhanh theo bài** luôn nằm bên phải.
- **🔎 Tìm chức năng** (`Ctrl K` / `⌘K` hoặc phím `/`): gõ không dấu để tìm chức năng, ma trận đã lưu hoặc lớp, rồi bấm Enter để mở. Khi chưa gõ gì, danh sách hiện các chức năng **dùng gần đây** lên đầu.
- Chưa tích chương nào thì giữa màn hình hiện 4 việc hay làm và các chức năng dùng gần đây.
- Cột trái có ô **Lọc chương** (gõ không dấu được). App tự mở lớp thầy dùng gần nhất, hoặc lớp có chương đang tích.
- Khung **Thông tin đề & tuỳ chọn xuất** gập gọn và hiện một dòng tóm tắt (kỳ thi · lớp · thời gian · số mã đề · PDF/Beamer). Thầy bấm vào để mở; lần sau app nhớ khung đang mở hay đóng.

## Thêm câu hỏi mới vào ngân hàng

**Cách 1: thêm vài câu.** Mở file dạng tương ứng trong `cau-hoi/lopXX/<chương>/<dạng>.tex`, chép một khối mẫu từ
`mau_cau_moi.tex` vào cuối file, sửa nội dung. Mã `%[ma:…]` không cần gõ, chương trình tự gắn.
Xong bấm **Cập nhật kho** trong ứng dụng (hoặc `python3 scripts/lap_chi_muc.py`).

**Cách 2: nhập cả file** (câu thầy tự soạn, đồng nghiệp gửi, đề cũ, file đã trộn của phần mềm cũ…).
Trong ứng dụng bấm **Nhập câu hỏi** → chọn một hay nhiều file `.tex` → xem trước → **Nhập vào ngân hàng**. Hoặc:
```bash
python3 scripts/nhap_cau.py duong/dan/file1.tex file2.tex --thu   # xem trước, chưa ghi
python3 scripts/nhap_cau.py duong/dan/file1.tex file2.tex         # nhập thật
```
Chương trình tự: tách từng câu, xếp vào đúng file dạng theo mã `%[..]` (tạo file dạng mới nếu chưa có),
**bỏ câu trùng** với câu đã có, gỡ lệnh rác nếu file bị mã hoá, gắn mã câu, rồi cập nhật chỉ mục.
Câu chưa có mã dạng vào `cau-hoi/_chua_phan_loai/<tên file>.tex`; gắn mã cho chúng rồi chuyển vào đúng file dạng.

**Nhập file .txt / .json** (cùng nút **Nhập câu hỏi**, cùng lệnh `nhap_cau.py`):
- `.txt` / `.md`: chứa các khối `\begin{ex}…\end{ex}` đúng cấu trúc như file `.tex` (AI trả về kèm rào ```latex cũng được).
- `.json`: mảng câu hỏi, mỗi câu là
  - một chuỗi chứa sẵn khối `\begin{ex}…\end{ex}`, hoặc
  - một đối tượng theo trường — đúng **mẫu 13 trường** của thầy (xem `mau_cau_moi.json`):
    `Loại` (Trắc nghiệm | Đúng/Sai | Trả lời ngắn | Tự luận), `Mức độ nhận thức`, `Nội dung`,
    `Lựa chọn A / Mệnh đề a` … `D`, `Đáp án đúng` (`B` | `a-Đúng, b-Sai, c-Đúng, d-Sai` | `2,5`), `Lời giải`;
    thêm trường `Mã dạng` (vd `2D1N1-2`) nếu có. Tên trường tiếng Anh (`question`, `options`, `answer`, `solution`…) cũng nhận.
  - Công thức trong `$…$`; viết `\\frac` hay lỡ viết `\frac` đều đọc đúng.
- Khi nhập, ứng dụng hỏi **mã dạng mặc định** cho các câu chưa có mã (vd `2D1?1-2`, dấu `?` tự thay bằng mức độ của câu
  N/H/V/C). Để trống thì câu chưa có mã vào `cau-hoi/_chua_phan_loai/`. Dòng lệnh: thêm `--ma-dang 2D1?1-2`.

**Cách 3: nhờ AI gõ lại đề thi** (đề PDF, ảnh chụp, Word chưa có LaTeX)
1. Trong ứng dụng, tích các chương của đề ở cột trái → bấm **Prompt cho AI** → **Chép prompt**
   (hoặc dùng file soạn sẵn theo lớp trong `prompt-ai/prompt_go_de_lop10.md`, `…lop11.md`, `…lop12.md`;
   hay `python3 scripts/tao_prompt.py --pham-vi 2D1,2H2 --ra prompt.md`).
2. Mở ChatGPT / Gemini / Claude, dán prompt, **đính kèm đề**, gửi.
   Prompt yêu cầu AI: mỗi câu một khối `ex`/`bt`, gắn mã dạng lấy từ danh mục (đúng lớp – chương – bài – dạng – mức N/H/V/C),
   trắc nghiệm đúng một `\True` và lời giải không ghi "Chọn A", Đúng/Sai đủ 4 `\itemch` (để đảo ý a, b, c được),
   trả lời ngắn có `\shortans` dấu phẩy thập phân; câu không chắc ghi `% KIEM_TRA`, hình chưa vẽ ghi `% CAN_VE_HINH`.
3. Chép khối mã AI trả về, lưu thành file `.tex` → **Nhập câu hỏi** → xem trước → nhập.
   Câu AI ghi `%[?]` (không tìm được dạng) vào `cau-hoi/_chua_phan_loai/` để thầy phân loại.
   Nên dò lại các câu có `% KIEM_TRA` / `% CAN_VE_HINH` (tìm trong thư mục `cau-hoi/`).
4. Khi nhập, chương trình **tự sửa** số thập phân trong công thức (`$15,25$` → `$15{,}25$`) và **cảnh báo** (⚠ ở bước xem trước):
   Đúng/Sai thiếu `itemchoice` hoặc lời giải ghi "Đúng/Sai" không khớp `\True`, đáp số trả lời ngắn quá 4 ô,
   lời giải trắc nghiệm ghi "Chọn A…". Câu có cảnh báo vẫn nhập được; sửa trong file dạng sau.

**Cách 4: nhờ AI soạn câu hỏi MỚI theo bài học** (từ SGK, chuyên đề, phiếu… của bài)
1. Bấm **Prompt cho AI** → **Soạn câu hỏi theo bài học**.
2. Chọn **Lớp → Chương → Bài học**; tích các **dạng toán** muốn có (mỗi dạng hiện số câu đang có trong kho — dạng ít câu nên ưu tiên).
3. Điền **số câu theo loại × mức** (Trắc nghiệm / Đúng-Sai / Trả lời ngắn / Tự luận × N / H / V / C),
   tên tài liệu sẽ đính kèm, **cách soạn** (bám sát ví dụ – bài tập của tài liệu / soạn mới / kết hợp),
   tuỳ chọn ưu tiên toán thực tế và yêu cầu thêm → **Tạo prompt** → **Chép prompt**.
4. Mở AI, dán prompt, **đính kèm tài liệu của bài**, gửi. Prompt buộc AI: đúng phạm vi bài, rải đều các dạng đã chọn,
   đúng số câu từng mức, nhiễu trắc nghiệm theo lỗi sai thường gặp, đáp án rải đều A–D, Đúng/Sai tăng dần độ khó a → d,
   lời giải chi tiết, đúng định dạng kho và tự kiểm tra trước khi trả.
5. Lưu kết quả thành `.txt`/`.tex` → **Nhập câu hỏi** → xem trước → nhập.

**Bảng mã dạng (tra cứu nhanh):** nút **Bảng mã dạng** trên thanh đầu, hoặc nút **Tra mã…** cạnh ô gán mã khi nhập câu.
Lọc theo lớp, gõ từ khoá không cần dấu (vd `trung vi`, `tich vo huong`, `0D6?3`), chọn mức N/H/V/C hoặc giữ `?`;
bấm một dòng: đang gán mã thì điền thẳng vào ô, không thì chép `%[mã]` để dán vào dòng `\begin{ex}` của câu.
Bản đầy đủ dạng bảng tính: `du-lieu/danh_muc_ma_dang.csv`.

**Quy ước để câu được nhận đúng loại:**
- Trắc nghiệm: `\begin{ex}` + `\choice{…}{…}{…}{…}`, đúng **một** `\True`
- Đúng/Sai: `\begin{ex}` + `\choiceTF{…}{…}{…}{…}`, ý đúng có `\True`
- Trả lời ngắn: `\begin{bt}` + `\shortans{đáp số}`
- Tự luận: `\begin{bt}` không có `\shortans`
- Mã dạng ngay sau `\begin{..}`: `%[2D1N1-2]` → tra trong `du-lieu/danh_muc_ma_dang.csv`

Sau khi nhập, nhớ lưu lên GitHub: `git add -A && git commit -m "Nhập câu …" && git push`.

## Các lệnh

```bash
python3 scripts/lap_chi_muc.py                                   # sau mỗi lần thêm/sửa câu
python3 scripts/tao_mau_ma_tran.py GHK1_12 --pham-vi 2D1,2D2,2H2   # sinh bảng ma trận để điền
python3 scripts/tron_de.py ma-tran/GHK1_12.csv --thu              # xem trước câu được chọn
python3 scripts/tron_de.py ma-tran/GHK1_12.csv --so-ma-de 4 --bien-dich   # xuất đề + PDF
```
(`scripts/tach_cau.py` chỉ chạy lại khi muốn chuyển đổi lại từ dữ liệu phần mềm — sẽ cất bản hiện tại vào `_cu/`.)

## Xuất đề thi theo ma trận (3 phần: Trắc nghiệm – Đúng/Sai – Trả lời ngắn)

**1. Sinh bảng ma trận.** `tao_mau_ma_tran.py <tên> --pham-vi <chương,…>` tạo `ma-tran/<tên>.csv`:
mỗi dòng một dạng toán, cột `kho_TN(N/H/V/C)` cho biết kho đang có bao nhiêu câu mỗi mức.
Mở bằng Excel/Numbers, điền số câu cần lấy vào các cột `TN_N … TN_C`, `DS_N … DS_C`, `TLN_N … TLN_C`
(và `TL_…` nếu có tự luận), để trống = 0, lưu lại dạng CSV.
Excel cài tiếng Việt (dấu phân cách `;`) thì thêm `--cham-phay` khi sinh bảng.

**2. Thông tin đầu đề** (Sở, trường, năm học, thời gian) đặt một lần trong `cau_hinh.json → thong_tin_de`.
Tên kỳ thi, môn/lớp, số mã đề… ghi trong một file JSON đi kèm (mẫu `ma-tran/VD_GHK1_12.json`):

```json
{"ten": "GHK1_12A", "ten_ky_thi": "ĐỀ KIỂM TRA GIỮA HỌC KỲ I", "mon": "TOÁN -- Lớp 12",
 "so_ma_de": 4, "ma_de_bat_dau": 101, "sap_xep": "do_kho", "ma_tran_csv": "ma-tran/GHK1_12.csv"}
```
- `sap_xep`: `ngau_nhien` · `do_kho` (N→H→V→C) · `noi_dung` (theo chương/bài) · `noi_dung_do_kho`
- `xao_phuong_an`: đảo A/B/C/D của câu trắc nghiệm (tự bỏ qua câu có lời giải ghi "Chọn A…" hay phương án "Cả A và B").
- `xao_y_dung_sai`: câu Đúng/Sai đảo thứ tự ý **a, b, c**, **giữ ý d (ý khó) ở cuối**; lời giải từng ý đảo theo.
  Tự bỏ qua câu có nội dung nhắc "ý a", "b)"… hoặc lời giải không chia đủ 4 ý (`\\itemch`).
- **In tiết kiệm giấy** (khung đề chính thức): `"tiet_kiem": true, "co_chu": 10` (hoặc 11) — chữ nhỏ, lề hẹp, giãn dòng sát;
  thêm `"hai_cot": true` để in 2 cột (hình vẽ thu nhỏ 75%, hình cạnh đề chuyển xuống dưới). Thử với đề 12–4–6:
  chữ 12 = 5 trang · chữ 11 = 4 trang · chữ 10 = 4 trang · chữ 10 + 2 cột = 3 trang. Trong ứng dụng: ô **Khổ in** và **In 2 cột**.
- `moi_ma_de_cau_khac_nhau`: `true` = mỗi mã đề một bộ câu riêng (4 mã × 12 câu TN = 48 câu khác nhau); mặc định các mã đề cùng bộ câu, chỉ hoán vị.
- **Chọn ngẫu nhiên theo bài**: trong ứng dụng, hàng **Bài …** (nhãn "ngẫu nhiên theo bài") cũng có ô nhập; điền số ở đó thì
  hệ thống lấy câu ở **các dạng khác nhau trong bài**, mỗi mã đề phủ càng nhiều dạng càng tốt và các mã đề khác nhau về dạng.
  "Tự động điền" chọn được **theo từng dạng** hoặc **theo bài**. Trong bảng CSV là dòng `(CẢ BÀI …)` có mã kiểu `2D1?1`.
- **Bù câu thông minh** khi kho thiếu (nhất là lúc nhiều mã đề khác câu):
  1. lấy câu đúng dạng, đúng mức;
  2. thiếu thì lấy **mức cùng nhóm, cùng dạng**: nhóm 1 = Nhận biết + Thông hiểu (N↔H), nhóm 2 = Vận dụng + VDC (V↔C) — `bu_cung_nhom`;
  3. vẫn thiếu thì lấy dạng khác **cùng bài**, rồi bài khác **cùng chương**, giữ nhóm mức — `mo_rong_dang_khac`;
  4. còn thiếu nữa thì cho vài câu dùng chung giữa các mã (không bao giờ trùng trong cùng một mã).
  Câu bù được rải đều cho các mã đề để độ khó các mã ngang nhau; chương trình in rõ đã bù bao nhiêu câu, từ đâu.
- `cau_da_dung` — câu đã ra ở đề trước (ghi trong `du-lieu/lich_su_dung.json` mỗi lần xuất):
  `uu_tien` (mặc định: dùng câu chưa ra trước, hết mới lấy câu cũ ít dùng nhất) · `loai_bo` (**không bao giờ lấy lại**) · `khong` (không xét).
  Trong ứng dụng: ô số nhỏ dưới mỗi ô ma trận ghi `chưa dùng/tổng` (vd `8/12`); nút **Lịch sử đã dùng** xem các đề đã ra,
  **Bỏ một đề…** (trả câu của đề thử về kho) hoặc **Xoá toàn bộ lịch sử** (đầu năm học mới).
- Chương trình báo khi kho thiếu câu cho một ô ma trận, và nhắc nếu đề không đúng cấu trúc 12–4–6.
- Ma trận viết thẳng bằng JSON (không cần CSV) vẫn dùng được: xem `ma-tran/vi_du_GHK1_lop12.json`.

**3. Kết quả**: mỗi lần xuất tạo một thư mục riêng **`de-da-ra/<Tên kỳ thi> - <ngày-tháng-năm>/`**
(xuất lần nữa cùng ngày thì thêm "(2)", "(3)"…):

| File | Nội dung |
|---|---|
| `De_101.pdf` … `De_104.pdf` | Đề từng mã, in cho học sinh (đầu đề Sở/Trường, ô Mã đề, PHẦN I–III, HẾT) |
| `LoiGiai_101.pdf` … | Đề + lời giải + bảng đáp án từng mã |
| `DapAn.xlsx` | Đáp án mọi mã đề theo mẫu Chấm Phiếu AI: sheet **Đáp án**, ô A1 = `Câu`, dòng 1 là mã đề, các dòng `1…12`, `II.1…II.4` (dạng ĐSĐS), `III.1…III.6` (dấu phẩy thập phân); phông Times New Roman, có viền |
| `tex/` | Toàn bộ mã nguồn LaTeX: `De_101.tex`, `De_101_LoiGiai.tex`, `TatCa_De.tex` (mọi mã một file), khung Khaibao… |

PDF chỉ tự xuất khi máy có MacTeX (`pdflatex`). Không có thì mở các file trong `tex/` bằng TeXstudio, biên dịch pdfLaTeX 2 lần.
Nạp đáp án: Chấm Phiếu AI → ô **Đáp án** → **Nhập từ file Excel** → chọn `DapAn.xlsx`.

Khung đề chính thức nằm ở `khung/DeThiChinhThuc/mau_de.tex` (in đen trắng). Muốn dạng ôn tập có màu
như phần mềm cũ thì ghi `"khung": "DeThi"` trong file JSON.

## Tuyển sinh 10: không lấy lại bài đã ra
- Ô **Bài đã ra ở đề trước**: *Ưu tiên bài chưa dùng* (mặc định) / *Không lấy lại (ẩn bài đã ra)* / *Không xét*. Lịch sử ghi khi bấm Tạo đề
  (`du-lieu/ts10_lich_su.json`). Chọn "Không lấy lại" thì bài đã ra không xuất hiện ở đề sau (cả khi ↻ Đổi bài); hết bài thì báo "hết bài chưa dùng".

## Nhập đề tuyển sinh 10 từ PDF (kho lớp 9 + kho Tuyển sinh 10)
- Quy trình cho Antigravity/Claude: `.agents/workflows/nhap-ts10.md` (nói "nhập đề TS10 từ … đề 3, 4").
- Tách chữ PDF miễn phí: `python3 scripts/pdf_sang_chu.py "<file.pdf>" --trang 5-8` (PDF scan → NotebookLM gõ thô).
- Bài có dòng `% nguon: … Tuyển sinh 10 … Bài N` nhập vào kho lớp 9 sẽ **tự đồng bộ** sang `cau-hoi-ts10/Bai1..7.tex`
  (xếp bài theo nội dung, gán mã dạng TS10, biên dịch thử, bỏ bài trùng). Đồng bộ tay: menu Tuyển sinh 10 → **⇄ Đồng bộ từ kho lớp 9**
  hoặc `python3 scripts/ts10_tu_kho9.py`.
- Nhập kho trong menu Tuyển sinh 10 (dán kết quả AI) nay **biên dịch thử**: bài lỗi không vào kho, ghi `ai-nhap/_loi/`.

## Gộp bài trong ma trận (lấy ngẫu nhiên các bài gộp lại)
- Tích chương ở cột trái → bấm **⊕ Gộp bài…** → tích 2 bài trở lên → **Thêm dòng gộp**.
- Dòng gộp hiện ở đầu bảng (nền xanh), điền số câu theo loại và mức như dòng thường. Có thể tạo nhiều dòng gộp; bấm ✕ để bỏ.
- Khi ra đề: câu lấy ngẫu nhiên trong các bài đã gộp, **rải đều giữa các bài** (6 câu gộp 3 bài → mỗi bài khoảng 2 câu); nhiều mã đề khác câu thì mỗi mã cũng chia đều các bài.
- Trong file ma trận: `"dang": "0D1?1+0D1?2+0H5?3"` (CSV: cột `ma_dang` ghi y như vậy). Lưu ma trận, mở lại, Bộ đề nhiều lần đều giữ dòng gộp.

## Thi trực tuyến (link cho học sinh làm bài — Cloudflare Pages)
- Chuẩn bị 1 lần: tài khoản Cloudflare (miễn phí) + Node.js trên máy (nodejs.org, kiểm tra `node -v`).
- Ra đề (ma trận / ôn thi học kì) → **Xem trước** → **🌐 Link thi trực tuyến**: đặt tên đề, đường dẫn, thời gian, cách lật phương án,
  URL nhận điểm Google Sheets (nếu dùng) → **Đăng lên Cloudflare**. Lần đầu trình duyệt mở trang Cloudflare: đăng nhập, bấm Allow.
- Kết quả: link `https://<dự án>.pages.dev/<đường-dẫn>/` + mã QR (chiếu lên lớp). Bài kiểm tra đúng mẫu của ứng dụng trình chiếu
  (12–4–6, đồng hồ, tự chấm thang 10, gửi điểm Google Sheet).
- **Kèm bài giảng chữa đề** (trong hộp đăng đề): tích *Trình chiếu HTML* (mỗi mã một trang, có Đáp án / Xem lời giải) và/hoặc
  *PDF Beamer sửa bài* (xuất đúng bộ câu, không đảo, biên dịch thêm 1–3 phút), chọn mục lục lớp → đăng cùng lúc với đề,
  vào `…/bai-giang/<đường-dẫn>-101-chua/`, `…/<đường-dẫn>-pdf/` và mục lục lớp (chỉ tài khoản giáo viên xem).
- **Nhiều mã đề một lần**: ra đề nhiều mã (ô Số mã đề) → hộp đăng chọn *Tất cả N mã đề*: mỗi mã một link `…/<đường-dẫn>-101/`, `-102/`…
  (cùng bộ câu thì máy tự đảo thứ tự câu và phương án theo ô Đảo phương án / Đảo ý Đ-S). Tích **link chung** → thêm `…/<đường-dẫn>/`:
  mỗi học sinh mở được chia ngẫu nhiên 1 mã (tải lại vẫn mã đó). Mở lời giải / Đóng / Xoá ở link chung áp cho cả nhóm.
- **Ẩn đáp án**: trang làm bài không chứa đáp án, lời giải; máy chủ chấm (xem mục Đăng nhập học sinh).
- Nút **🌐 Thi trực tuyến** (thanh trên): danh sách đề đã đăng — **Mở lời giải** (đăng bản có đáp án + lời giải ở đúng link),
  **Đóng đề**, **Mở lại**, **Xoá**, QR, chép link; Cài đặt tên dự án, địa chỉ trang, URL nhận điểm.
- Dữ liệu ở `thi-truc-tuyen/` (đồng bộ GitHub để máy nào cũng đăng được mà không mất đề cũ): `site/` = đúng những gì trên mạng,
  `du_lieu/*.goc.html` = bản gốc có đáp án. Đã cài wrangler riêng: đặt biến `NH_WRANGLER=wrangler`.

### 📊 Tổng hợp quá trình học online (theo lớp)
- Thi & học trực tuyến → Thư viện → **📊 Tổng hợp quá trình** → chọn lớp.
- Thẻ số liệu: số đợt đã giao, số em tham gia, % lượt bài hoàn thành, điểm TB lớp, số em tiến bộ; biểu đồ số em nộp + điểm TB từng đợt.
- Bảng mỗi em × mỗi đợt (điểm cao nhất, tô màu), hoàn thành x/y, TB, tiến bộ (TB 2 bài gần nhất − 2 bài đầu) và **nhận xét tích cực** tự soạn cho từng em (bấm để sửa).
- **Nhận xét chung cho lớp** (khen chăm chỉ, tiến bộ, xuất sắc; nhắc nhẹ làm bù, không nêu tên em chưa làm) — sửa được, **Chép** gửi nhóm Zalo lớp.
- **Tải bảng tổng hợp (Excel)** kèm nhận xét. Cần **Đăng lại tất cả** một lần sau khi cập nhật để máy chủ có chức năng này.
- **📽 Trình chiếu** (nút hồng ở chân hộp Tổng hợp): chiếu lên lớp, chữ to, nền tối — các trang: số liệu lớp → 🏆 bục vinh danh top 3 → 🏅 bảng xếp hạng (mặc định top 10, nút “👥 Xếp hạng cả lớp” để chiếu hết) → 🌟 bảng vàng (🔥 chăm chỉ, 🚀 tiến bộ, ⭐ xuất sắc, 🔁 không bỏ cuộc, 🎯 làm thêm) → lời cảm ơn. Phím ← → / Space chuyển trang, F toàn màn hình, Esc thoát. Huy hiệu chỉ để khen, không có nhãn chê.
- Có cả trên **trang giáo viên** (thi-toan-vtl.pages.dev, đăng nhập GV) → nút **📊 Tổng hợp quá trình** — xem được trên điện thoại.
- **⚑ Học sinh cần quan tâm**: máy tự đánh dấu em chưa làm, thiếu bài, TB dưới 5, tụt từ 1 điểm, hoặc đang lo lắng/mệt (cảm xúc khi làm bài). Bấm ⚑ trong bảng để đánh dấu / bỏ đánh dấu thêm (nhớ theo lớp).
- Mỗi em được đánh dấu có **tin nhắn riêng tích cực, vui** (sửa được, 🎲 đổi câu khác). **💌 Gửi vào trang học** → em thấy khung “💌 Thầy nhắn em” khi đăng nhập, bấm “Em đã đọc 👍”; bảng của thầy hiện “✓ em đã đọc”. Hoặc **Chép tin nhắn** để gửi Zalo.

### 💡 Cẩm nang dạy học (trang giáo viên web)
- Bàn làm việc giáo viên → nút **💡 Cẩm nang** (trang `/_gv/meo.html`): mẹo dùng hệ thống theo nhịp một tuần dạy (trước giờ, đầu giờ, trong giờ, cuối giờ, ở nhà, hằng tuần, phụ đạo, cuối kỳ), động viên, chống gian lận, phím tắt, hỏi đáp; có ô tìm (gõ không dấu, phím /), in được, tự theo nền sáng/tối. Nội dung sửa ở `scripts/may_chu/meo.html`.

### 🗺 Bản đồ lỗ hổng kiến thức theo dạng + 🩹 phiếu vá
- Tổng hợp quá trình → chọn lớp → **🗺 Lỗ hổng theo dạng** (app và trang GV web). Máy cộng tỉ lệ đúng theo **mã dạng** của từng câu (lần làm gần nhất mỗi đề + phiếu cuối giờ + thi đấu).
- **📉 Dạng cả lớp còn yếu nhất** (thanh %, số em hổng) và **🌡 bảng nhiệt** từng em × từng dạng; bấm tên em → danh sách dạng em đó cần vá. Ngưỡng hổng chỉnh 40/50/65%.
- Tick dạng (hoặc “Chọn các dạng này” của một em) → **🩹 Tạo phiếu vá lỗ hổng** (chỉ trong app — cần ngân hàng): mỗi dạng 2 câu dễ → khó, giao cho **các em đang hổng** (ghi thẳng tài khoản ở ô Lớp giao, vd `10a1-05, 10a1-07`), cả lớp hoặc PD10. Em được giao thấy phiếu trên trang học.
- Đề đăng trước bản này cần **Đăng lại tất cả** một lần để máy chủ biết câu nào thuộc dạng nào (bài đã nộp vẫn được tính).

### 🎫 Phiếu cuối giờ (exit ticket)
- Thư viện → **🎫 Phiếu cuối giờ** → chọn khối, bài vừa học, số câu (3–5) → **Tạo & mở phiếu**: máy rút câu trắc nghiệm của bài (dễ → khó, rải các dạng), đăng, mở màn chiếu có QR (cần đăng nhập GV trên trình duyệt).
- Học sinh quét QR, đăng nhập, làm trên điện thoại (không xếp hạng, không tính tốc độ); cuối phiếu tự đánh giá **😀 Hiểu rõ · 😐 Còn chỗ chưa chắc · 😟 Chưa hiểu**.
- Màn chiếu: % đúng từng câu, số em chọn A/B/C/D, **sai nhiều nhất**, tỉ lệ tự đánh giá. **🏁 Kết thúc & lưu** → **💡 Gợi ý mở đầu tiết sau** (câu dưới 60%, đáp án sai phổ biến) + tải Excel; kết quả tự lưu.
- Tổng hợp lớp có mục **🎫 Phiếu cuối giờ — mức hiểu bài qua từng tiết**; kết quả cũng vào Bản đồ lỗ hổng. Cần Đăng lại tất cả (cơ sở dữ liệu bản 8).

### 🎮 Phòng thi đấu trực tiếp (kiểu Quizizz)
- Mở phòng: Thư viện (app) hoặc trang GV web → nút **🎮 Thi đấu** ở đề → trang chiếu mở ra, chọn: học sinh vào bằng **tài khoản** hay **biệt danh**; nhịp **thầy bấm sang câu** hay **học sinh tự làm**; **cá nhân** hay **2–6 đội** (máy chia ngẫu nhiên, chia lại được); số giây mỗi câu → **Mở phòng**.
- Học sinh quét **QR** (hoặc vào …pages.dev/choi, nhập mã 6 số) → chọn đáp án trên điện thoại (A/B/C/D, Đúng/Sai từng ý, nhập đáp số). Tải lại trang vẫn giữ điểm.
- Điểm: đúng 600–1000 tuỳ nhanh chậm, đúng liên tiếp thưởng thêm (🔥 chuỗi), Đúng/Sai tính theo số ý đúng; đội = điểm trung bình thành viên.
- Thầy điều khiển: ⏹ Hết giờ · hiện đáp án (tự hiện khi cả lớp đã trả lời hoặc hết giờ), +10 giây, Câu tiếp ▶ (phím → hoặc Space), F toàn màn hình. Sau mỗi câu: số em chọn từng phương án, bảng xếp hạng, điểm đội.
- Kết thúc: bục vinh danh, xếp hạng đầy đủ, **💾 Lưu kết quả vào máy chủ** (kèm điểm quy ra thang 10), **⬇ Tải Excel**. Phòng tự xoá sau 6 giờ.
- Lần đầu: bấm **Đăng lại tất cả** — app tự đăng thêm máy chủ phòng (worker “…-phong”, Durable Objects, gói miễn phí dùng được).

### 🎯 Lớp phụ đạo theo khối (PD10, PD11, PD12…)
- Mọi em đang **⭐ theo dõi** tự thuộc thêm **lớp phụ đạo khối** của mình: lớp 10A4 → **PD10**. Em vẫn ở lớp chính, điểm lớp chính không đổi.
- Đưa em vào: bấm ☆ trong bảng tổng hợp lớp, hoặc trong khung ⚑ cần quan tâm chọn các em → **🎯 Đưa các em đã chọn vào lớp phụ đạo**. Bỏ ra: ★ → ☆ hoặc “Bỏ theo dõi”.
- **Ra đề thêm riêng**: khi đăng đề (Xem trước → Link thi trực tuyến, hoặc ⚡ Tạo nhanh) ghi ô **Lớp giao = PD10** (có gợi ý sẵn). Chỉ các em phụ đạo thấy và làm được; em khác mở link bị chặn.
- Xem kết quả: Tổng hợp quá trình → ô Lớp chọn **🎯 Phụ đạo khối 10 (PD10)**; Bảng điểm lọc lớp PD10. Đề ra cho PD tự tính là đã giao.

### 📋 Bảng điểm từng lượt (trang giáo viên trên web)
- Đăng nhập GV tại thi-toan-vtl.pages.dev → nút **📋 Bảng điểm** (mọi đợt) hoặc **📋 Điểm** ở từng đề (một đợt). Trong app: Tổng hợp quá trình → **📋 Bảng điểm từng lượt**.
- Mỗi lượt: lớp, STT, họ tên, đợt, mã đề, lần, **điểm, số phút làm bài, số lần rời tab**, cảm xúc, số câu mở 💡, giờ nộp. Rời tab ≥ 3 tô đỏ, làm dưới 3 phút tô vàng.
- Khi chọn **một đợt**: 3 khung thống kê, mỗi khung có dãy **số thứ tự cách nhau dấu phẩy** + nút **📋 Chép STT**: 🏆 điểm cao → thấp (điểm cao nhất mỗi em), ⏳ em chưa làm đợt này (kèm số bài đã giao em đã bỏ), 🔁 em hay bỏ bài (≥ 2 bài đã giao chưa làm). Nhiều lớp thì dãy STT tách theo lớp.
- Chọn đợt / lớp, tìm tên, “Chỉ lần điểm cao nhất mỗi em”, bấm tiêu đề cột để sắp xếp, **Tải Excel (CSV)**. Cần Đăng lại tất cả một lần.

### ✓ Bài đã giao / chưa giao (để tổng hợp chính xác)
- Chỉ bài **✓ Đã giao** mới tính vào hoàn thành, điểm TB, tiến bộ, ⚑ cần quan tâm. Mặc định **mọi bài là chưa giao** cho tới khi thầy **xác nhận đã giao** (nút trong Thư viện, hoặc danh sách “○ Bài chưa xác nhận giao” trong bảng tổng hợp). Bài xác nhận giao tính cho các lớp ghi ở ô Lớp giao (để trống = mọi lớp).
- Ngay trong **Thư viện**, mỗi đề có nhãn và nút **✓ Đã giao / ○ Chưa giao** (bấm → xác nhận); lọc nhanh bằng chip Trạng thái “✓ Đã giao / ○ Chưa giao”.
- Trong bảng tổng hợp lớp, dưới tên mỗi đợt có nút **✓ Đã giao / ○ Chưa giao** — bấm để đổi (lưu trên máy chủ, Đăng lại tất cả không làm mất).
- Bài chưa giao mà em vẫn tự làm hiện ở cột **Tự luyện** (xám): không trừ ai, chỉ để khen (“chủ động làm thêm 1 bài tự luyện”). Cần Đăng lại tất cả một lần (cơ sở dữ liệu bản 6).

### 👤 Hồ sơ từng học sinh & ⭐ theo dõi học sinh yếu
- Trong bảng tổng hợp lớp, **bấm tên em** → hồ sơ: mọi lần làm từng đợt (điểm, điểm từng phần TN · ĐS · TLN, thời gian, cảm xúc, 💡, rời tab, ngày nộp), biểu đồ điểm, tiến bộ, nhận xét, lịch sử lời nhắn (đã đọc / chưa) và ô **💌 Nhắn riêng**.
- Bấm **☆** (cột ⭐) hoặc nút **☆ Theo dõi em này** trong hồ sơ để đưa em vào danh sách theo dõi (lưu trên máy chủ — app và trang web GV dùng chung), kèm ghi chú (vd “hổng kiến thức lớp 9”).
- Ô Lớp → **⭐ Học sinh đang theo dõi (mọi lớp)**: mỗi em một thẻ có biểu đồ điểm, bài gần nhất, mấy ngày chưa nộp, ghi chú và **tin nhắn tự chọn đúng lúc**: vừa tiến bộ → khen 🎉, đã làm bài → ghi nhận sự chăm chỉ, chưa làm bài mới → nhắc vui, điểm thấp → động viên. 💌 Gửi một chạm.
- Cần **Đăng lại tất cả** một lần (nâng cơ sở dữ liệu lên bản 5).

### Phiếu tự luận: chọn bố cục
- Ô **Bố cục** (kiểu Chỉ tự luận): *Song song* (trái ví dụ mẫu – phải tự luyện) hoặc *Trên – dưới* (ví dụ mẫu + lời giải ở trên, các bài tự luyện bên dưới, dùng cả bề ngang giấy, dòng làm bài dài hơn).

### Thư viện đề & bài giảng (hộp Thi & học trực tuyến)
- Mọi đề thi, bài giảng, phiếu học tập nằm chung một danh sách, xếp **Khối → Chương → Bài** (đề tự nhận chương/bài từ mã dạng của câu; đề nhiều chương xếp vào "Đề kiểm tra – Ôn thi · <kỳ>").
- Ô tìm trên cùng gõ không dấu được (vd `phuong trinh`, `10a1`, `bai 6`). Lọc nhanh theo Khối, Loại (Đề thi / Bài giảng / Phiếu), Trạng thái; bộ lọc được nhớ cho lần sau.
- Mỗi mục có nút **📤 Gửi HS**: link, nút Chép link, QR chiếu lớp, Mở thử và **tin nhắn mẫu** (sửa được) để dán vào Zalo/Messenger. Nếu đề đang đóng hoặc bài chỉ cho GV xem, hộp này nhắc trước khi gửi.
- Đầu mỗi khối có **🔗 Chép link trang Toán N** (trang học sinh của khối, thấy mọi đề và bài đã mở) và QR.
- Nút **⋯** mở các thao tác ít dùng: lớp giao/số lượt, mở/ẩn lời giải, đóng/mở đề, bật/tắt 💡 Gợi ý AI, ẩn/hiện, cho HS xem, thay file, xoá. Link chung nhiều mã đề có nút **N mã ▾** để chép link từng mã.
- Phiếu đã đăng từ bản cũ tự có nút ▶ Trình chiếu và 🌓 nền sáng/tối trên web (máy chủ chèn phần nâng cấp /_phieu/tc.js, cần Đăng lại tất cả một lần). Muốn dựng lại cả trang bằng mẫu mới: ⋯ → **⟳ Làm lại bằng mẫu mới** — app tự tìm thư mục phiếu gốc, dựng lại trang và đăng lại (giữ nguyên link, quyền HS).

## Đăng nhập học sinh / giáo viên (thi trực tuyến)
- Máy chủ nhỏ trên Cloudflare (Pages Functions + cơ sở dữ liệu D1, miễn phí) tự dựng ở lần **Đăng** đầu tiên.
- **Học sinh chỉ đăng nhập để làm bài thi**; **bài giảng + mục lục lớp chỉ tài khoản giáo viên** mở được.
- Thẻ **👥 Tài khoản**: dán từ Excel (*STT ⇥ Họ tên*, ô Lớp; hoặc *Lớp ⇥ STT ⇥ Họ tên*) → **Tạo / cập nhật tài khoản**:
  tên đăng nhập dạng `10a1-05`, mật khẩu lần đầu 6 số → **In phiếu** cắt phát. Lần đầu đăng nhập học sinh **bắt buộc đổi mật khẩu**.
  Đặt lại mật khẩu, khoá/mở, xoá; thêm tài khoản giáo viên (không phải đổi mật khẩu). Sai 5 lần → khoá 10 phút.
- Đăng đề: ô **Giao cho lớp** (trống = mọi lớp) và **Số lượt làm mỗi em** (mặc định 2; 0 = không giới hạn) — sửa sau bằng nút **Lớp/lượt**.
- **Chọn cảm xúc trước khi làm:** học sinh bấm Bắt đầu → chọn 1 trong 4 cảm xúc (🤩 Tự tin · 🙂 Bình thường · 😰 Lo lắng · 😴 Mệt mỏi) → hiện một câu động viên "Thầy Lực: …" ngẫu nhiên (50 câu mỗi loại, không lặp câu vừa xem) → **Vào làm bài**. Tiếp tục lần đang làm thì không hỏi lại. Cảm xúc hiện ở cột **Cảm xúc** trong bảng điểm và file CSV. Sửa câu động viên: `scripts/may_chu/dong_vien.json` rồi bấm **Đăng lại tất cả**.
- Trang làm bài: lớp, STT, họ tên **tự điền theo tài khoản** (không sửa được); máy chủ cấp lượt, **máy chủ chấm** — trang làm bài
  không chứa đáp án; link chung chia mã đề cố định theo tài khoản (mở mã khác bị đưa về đúng mã).
- Nút **Điểm** ở mỗi đề: bảng điểm (lớp, STT, họ tên, lần, điểm, thời gian, rời tab), **+1 lượt** cho em cần làm lại,
  **Xoá lần này**, **Tải bảng điểm (Excel/CSV)**. Học sinh xem điểm các lần ở trang chính `…pages.dev/`.
- Bí mật (mã quản trị, mật khẩu lần đầu) ở `thi-truc-tuyen/bi_mat.json`, `mat_khau_dau.json` — không đồng bộ GitHub.

## Bài giảng trực tuyến + mục lục theo lớp
- Nút **🌐 Thi trực tuyến** → thẻ **📚 Bài giảng** → **＋ Đăng bài giảng…**, nguồn:
  *File đã xuất từ ứng dụng* (PDF phiếu / trình chiếu beamer / đề / lời giải trong `de-da-ra/`, và bài **trình chiếu HTML** đã chuyển —
  file JSON trong `de-da-ra/TrinhChieu/` tự dựng lại thành trang trình chiếu) · *Chọn file trên máy* (HTML/PDF, tối đa 25 MB).
- Từ **Xem trước** câu được chọn: **📚 Đăng bài giảng** → bộ câu thành trang trình chiếu HTML (có nút Đáp án, Xem lời giải).
- Mỗi bài giảng một link `…pages.dev/bai-giang/<đường-dẫn>/` + QR; **mục lục lớp** `…pages.dev/toan10/` (toan6…toan12) tự cập nhật,
  học sinh chỉ cần nhớ 1 link cả năm. Thao tác: Ẩn / Hiện / **Thay file…** (đăng bản mới ở đúng link cũ) / Xoá.

## Sang ứng dụng trình chiếu HTML (Soạn đề & trình chiếu Toán)
- Điền ma trận → **Xem trước câu được chọn** → (đổi câu nếu cần) → **▶ Sang trình chiếu HTML**.
- Bộ câu của mã đề đang xem được chuyển sang ứng dụng `khung/TrinhChieu/ung_dung_trinh_chieu.html`; trình duyệt mở ngay đề đó.
  Hình TikZ và bảng được MacTeX vẽ sẵn thành SVG, nên trình chiếu có hình ngay.
- Từ ứng dụng trình chiếu: trình chiếu trên lớp, xuất HTML trình chiếu, bài kiểm tra cho học sinh (gửi điểm Google Sheet), Word, lưu Thư viện bài dạy.
- File lưu ở `de-da-ra/TrinhChieu/` (.html mở thẳng, .json nạp lại vào ứng dụng). Lệnh: `python3 scripts/trinh_chieu.py <mã câu…> --ten "…"`.
- Có bản ứng dụng mới hơn: chép đè vào `khung/TrinhChieu/ung_dung_trinh_chieu.html` (giữ đúng tên).

## Ôn thi học kì (ma trận từng câu 12 TN · 4 Đúng/Sai · 6 Trả lời ngắn)

Nút **Ôn thi học kì** trên thanh đầu. Chọn **Lớp 9/10/11/12** và **Kỳ** (giữa/cuối HK I, II); bảng có sẵn ma trận mặc định

**Lớp 9 (cuối HK I)** theo Phụ lục 5 của Sở: 10 câu tự luận, ma trận 1 NB · 6 TH · 2 VD · 1 VDC. Câu 1 căn thức; Câu 2a/b/c phương trình tích, phương trình ẩn ở mẫu, bất phương trình; Câu 3 tỉ số lượng giác thực tiễn; Câu 4a/b diện tích – chu vi (hình quạt, vành khuyên); Câu 5 lập phương trình/hệ; Câu 6a/b đường tròn – tiếp tuyến. Mỗi dòng gộp nhiều bài (`9D3?7+9D3?8+9D3?9`) để đề mỗi lần có dạng khác nhau. Bảng cũ (TN/ĐS/TLN) của lớp 9 tự đổi sang bảng mới khi mở app; muốn trả về mặc định bấm «Ma trận mặc định».
22 câu (theo KNTT), mỗi câu một dòng — sửa được **Chủ đề**, **Bài trong ngân hàng**, **Mức** (NB/TH/VD/VDC),
**Ngữ cảnh thực tế**, **Câu mẫu** (+ "Form mẫu": tạo câu mới cùng dạng; "Phân loại 9–10": câu khó). Bảng tự lưu theo lớp.
- **Ra đề từ ngân hàng**: mỗi dòng lấy đúng 1 câu theo bài + mức (thiếu mức thì bù mức cùng nhóm, rồi dạng khác cùng bài),
  xuất như nút Xuất đề (số mã đề, PDF, Word, Leftnote, Beamer, đáp án Excel… theo các ô ở khung chính). Lớp 9 chưa có trong kho.
- **Tạo prompt AI (nguồn ngoài)**: prompt cho ChatGPT/Gemini/Claude sinh đề **JSON** (`trac_nghiem`, `dung_sai`, `tra_loi_ngan`,
  kèm `ma_dang` chọn từ danh sách dạng của bài, `figures` là mã TikZ); tuỳ chọn số mã đề AI, giải thích bẫy sai lầm, tự phản biện.
  JSON AI trả về: **Trộn đề từ file** (ra mã đề, PDF, Word, đáp án) hoặc **Nhập câu hỏi** (đưa vào ngân hàng đúng dạng).
- **Nhập đề AI (JSON)**: prompt AI nay **bắt buộc AI trả một khối mã ```json** (bấm Copy code) và tạo thêm file .json để tải về nếu công cụ cho phép;
  đề dài thì AI ghi "CÒN TIẾP", nhắn "tiếp" để nhận khối JSON kế tiếp. Bấm **Nhập đề AI (JSON)** → dán nguyên câu trả lời (nhiều khối cũng được)
  hoặc chọn file .json → **Kiểm tra đề**: máy tách từng mã đề AI, đếm 12–4–6 so với ma trận, soát lỗi từng câu (thiếu 4 phương án, đáp án sai kiểu,
  đáp số quá 4 ô, thiếu lời giải). Mỗi mã: **Trộn đề từ mã này…** (ra mã đề, PDF, Word, đáp án; tên kỳ thi lấy từ bảng ôn thi),
  **Nhập vào ngân hàng** (xem trước, câu lỗi biên dịch bị loại), **Tải JSON chuẩn**.
- **Xem trước & đổi câu**: xem 22 câu được chọn (đủ đáp án), **↻ Đổi câu** từng câu, **Random lại tất cả**, **Sang trình chiếu HTML**,
  rồi **Xác nhận & xuất đề**. Đóng xem trước là quay lại bảng ôn thi.
- **Câu đã ra ở đề trước** (lịch sử rút câu của cả ngân hàng, ghi khi xuất đề): *Ưu tiên câu chưa dùng* / *Không lấy lại (ẩn câu đã ra)* / *Không xét*.
  Chọn "Không lấy lại" thì câu đã ra ở bất kỳ đề nào trước đây không xuất hiện ở đề sau, kể cả khi bấm ↻ Đổi câu; thiếu câu thì báo.
- **Nhiều bộ (Lần 1, 2, 3…)**: ô **Bộ** chọn bộ đang làm; **⧉ Sao chép thành lần mới** chép nguyên bảng sang bộ mới để sửa thêm/bớt;
  ✎ đổi tên, ✕ xoá bộ. Mỗi bộ nhớ các câu đã ra; tích **Tránh câu đã ra ở lần khác** thì lần 2, 3… không lấy lại câu của các lần trước.
  Tên đề và thư mục tự thêm "(Lần 2)"…

## Câu lạc bài — chuyển đúng dạng hoặc xoá

Nút **Câu lạc bài** trên thanh đầu, 2 thẻ:
- **Nghi lạc bài**: máy so nội dung từng câu với "hồ sơ từ khoá" của mọi bài học; câu nào giống một bài khác rõ hơn bài
  đang gắn thì liệt kê (xếp theo độ lệch, rõ nhất trước) kèm **gợi ý dạng đúng** (vd câu cấp số cộng đang nằm ở
  "Hàm số liên tục" → gợi ý `1D2?2-3 Số hạng tổng quát của cấp số cộng`). Lần đầu mất khoảng 15 giây.
- **Tìm câu theo nội dung**: gõ cụm từ (không cần dấu), mã dạng hoặc mã câu, Enter — để tự tìm câu lạc mà thầy biết.
Mỗi câu: chọn dạng gợi ý, hoặc gõ mã vào ô bên / bấm **Tra mã…** (mở Bảng mã dạng, bấm dòng là điền), rồi
- **Chuyển**: đổi mã `%[..]` (giữ mức N/H/V/C cũ nếu mã có `?`) và dời câu sang file của dạng mới;
- **Xoá**: gỡ câu khỏi kho; **Đúng rồi**: câu xếp đúng, lần sau không báo (lưu `du-lieu/da_kiem_tra_lac.json`).
Có thể tích nhiều câu rồi dùng các nút ở chân hộp thoại. Mọi câu bị chuyển/xoá đều có bản sao trong `du-lieu/da_xoa/`.
Dòng lệnh: `python3 scripts/quan_ly_cau.py` (thống kê) · `python3 scripts/quan_ly_cau.py --tim "cấp số cộng"`.

## Câu hỏi trùng — dò và xoá

Nút **Câu trùng** trên thanh đầu dò toàn bộ ngân hàng (khoảng 10 giây), chia 3 thẻ:
- **Trùng hoàn toàn**: cùng đề bài và cùng bộ phương án/đáp số (chỉ khác cách gõ, khoảng trắng, thứ tự phương án, lời giải).
  Mặc định đã **chọn sẵn các bản thừa**, giữ 1 bản "nên giữ" (đã phân loại dạng, lời giải dài hơn, có hình).
- **Cùng đề, khác phương án**: cùng lời dẫn nhưng khác phương án/đáp án — thường là câu khác nhau, chỉ xoá khi chắc chắn.
- **Gần giống (≥ 90%)**: khác vài chữ, vài số — xem kỹ trước khi xoá.
Mỗi câu hiện mã dạng, loại, đáp án, độ dài lời giải, số lần đã dùng, file chứa, nội dung; mở "Mã LaTeX" để xem đầy đủ.
Tích/bỏ tích rồi **Xoá câu đã chọn** (không cho xoá hết cả một nhóm). Câu bị xoá được lưu bản sao trong
`du-lieu/da_xoa/xoa_trung_<thời điểm>.tex` để khôi phục; chỉ mục tự lập lại. Dòng lệnh: `python3 scripts/cau_trung.py`.

## Trộn đề có sẵn từ file (đề AI gõ lại, đề tự soạn…)

Bấm **Trộn đề từ file** → chọn file `.tex` / `.txt` / `.json` đúng cấu trúc `\begin{ex}…\end{ex}` (ví dụ đề AI gõ lại bằng
"Prompt cho AI → Gõ lại đề thi") → chọn số mã đề, mã bắt đầu, thứ tự câu (đảo trong từng phần / giữ nguyên / theo độ khó),
đảo phương án, đảo ý a b c, **cỡ chữ 10/11/12**, PDF 2 cột, **Xuất PDF**, **Xuất Word**, Word K12Online, quyển đề cương → **Trộn đề**.
Mọi mã đề dùng đúng các câu trong file. Kết quả giống khi ra đề theo ma trận: thư mục `<Tên kỳ thi> - <ngày>` gồm
`De_101.pdf`, `LoiGiai_101.pdf`, `Word_De_101.docx`, `Word_LoiGiai_101.docx`, `DapAn.xlsx` (Chấm Phiếu AI), `tex/`.
File gốc được lưu lại trong `de-da-ra/_nguon/`. Câu trong file không ghi vào lịch sử dùng câu của kho.
Dòng lệnh: `python3 scripts/tron_de.py --tu-file de.txt --so-ma-de 4 --co-chu 11 --word-de --bien-dich`.

## Word đề thi (bố cục như đề PDF)

Ô **"Xuất Word đề thi (bố cục như PDF)"** (khi ra đề theo ma trận) hoặc ô **Xuất Word** (khi trộn từ file): mỗi mã đề 2 file
- `Word_De_101.docx`: đầu đề 2 cột (Sở/Trường – Kỳ thi/Năm học/Môn/Thời gian), "(Đề thi có N trang)", Họ tên/Số báo danh,
  ô **Mã đề 101**, PHẦN I/II/III, `Câu 1.`, phương án A. B. C. D. **tự xếp 4 cột / 2 cột / 1 cột** theo độ dài như đề PDF,
  ý a) b) c) d), "HẾT", chân trang `Trang x/y – Mã đề 101`.
- `Word_LoiGiai_101.docx`: như trên + lời giải dưới từng câu (đáp án đúng gạch chân) + bảng đáp án cuối.
- Cỡ chữ theo ô Khổ in / Cỡ chữ (10, 11, 12). Công thức: Equation của Word hoặc ảnh SVG (ô "Công thức trong Word").

## Bộ 4 file cho mỗi mã đề (như phần mềm cũ)

Ngoài `De_101.pdf` (đề in) và `LoiGiai_101.pdf` (đề + lời giải), mỗi mã đề có thêm (bật sẵn, bỏ tích nếu không cần):
- **`Leftnote_101.pdf`** — ô *Bản Leftnote (chừa lề ghi chú)*: đề in 0,7 bề rộng trang, 0,3 bên phải là cột **GHI CHÚ** có dòng kẻ
  để học sinh ghi lời giải, sửa lỗi sai cạnh câu hỏi.
- **`BeamerTrang_101.pdf`** — ô *Bản Beamer trình chiếu sửa bài*: trình chiếu 16:9, nền trắng chữ đen, chữ to, **mỗi slide 1 câu**
  (chiếu lên bảng để viết, sửa bài trực tiếp). Slide đề → bấm tiếp: tô đáp án đúng / hiện Đúng–Sai từng ý / hiện đáp số
  → slide **Lời giải câu n** (dài thì tự sang nhiều slide).
- **`BeamerXanh_101.pdf`** — cùng nội dung, nền xanh, thanh tiêu đề xanh, hiệu ứng chuyển slide (thao giảng, ôn tập).
- Ô **"Đề bài trên slide Beamer chiếm"**: *2/3 trên* (mặc định) hoặc *1/2 trên* — chữ đề dồn sát mép trên, phần dưới màn hình
  để trống cho giáo viên viết, vẽ khi giảng; *Cả màn hình* — chữ to nhất. Chỉ áp dụng slide đề bài, slide lời giải giữ nguyên.
Cùng thứ tự câu, cùng phương án với mã đề tương ứng. Mở PDF Beamer bằng chế độ toàn màn hình (Preview/Acrobat) để trình chiếu.
Mã nguồn trong `tex/` (`Leftnote_101.tex`, `BeamerTrang_101.tex`, `BeamerXanh_101.tex`).

## Quyển đề cương ôn tập (2 file PDF: Câu hỏi / Lời giải)

Ô **"Gộp thành quyển đề cương ôn tập (PDF)"** (bật sẵn) tạo thêm 2 file trong thư mục đề:
- `Đề cương ôn tập - <Tên kỳ thi> - Câu hỏi.pdf`: bìa → mục lục → tất cả mã đề (không lời giải).
- `Đề cương ôn tập - <Tên kỳ thi> - Lời giải.pdf`: bìa → mục lục → lời giải chi tiết + bảng đáp án từng đề.

Chân trang mọi trang: `GV: <tên giáo viên> | <tên kỳ thi> | Trang x/y`. Tên giáo viên mặc định **Vũ Tiến Lực**, sửa ở ô
"Giáo viên" (hoặc `giao_vien` trong `cau_hinh.json` / ma trận). Mã nguồn: `tex/DeCuong_CauHoi.tex`, `tex/DeCuong_LoiGiai.tex`.
Bỏ quyển này: bỏ tích ô, hoặc `"de_cuong": false`.

## Xuất Word theo mẫu K12Online

Tích **Xuất Word K12Online** trong ứng dụng, hoặc thêm `--word` khi chạy `tron_de.py`
(chạy riêng: `python3 scripts/k12word.py "de-da-ra/<thư mục đề>"`). Mỗi mã đề có thêm `Word_K12Online_<mã>.docx`:

- **Phần I:** Trắc nghiệm nhiều lựa chọn — `Câu 1:` … `A.` `B.` `C.` `D.` (chữ cái đáp án đúng **gạch chân**), rồi `Lời giải:`.
- **Phần II:** Trắc nghiệm đúng – sai — `Câu 1:` … mỗi ý `a)` `b)` `c)` `d)` (ý **đúng** gạch chân `a)`), sau mỗi ý là `Lời giải:` của ý đó.
- **Phần III:** Trả lời ngắn — `Câu 1:` … `Đáp án:` (dòng dưới là đáp số, dấu phẩy thập phân) rồi `Lời giải:`.
- Số câu đánh lại từ 1 ở mỗi phần. Chữ Times New Roman 12.
- **Công thức** chuyển thành **Equation của Word** (thẳng dòng với chữ, sửa được, K12Online nhận được).
  Cần **pandoc**: `brew install pandoc` hoặc `pip3 install pypandoc_binary`. Không có pandoc thì công thức thành ảnh SVG.
- Bảng biến thiên, hình vẽ (và công thức pandoc không đọc được) là **ảnh SVG** sắc nét (kèm PNG 600 dpi) — cần MacTeX đầy đủ.
- **Công thức là ảnh SVG**: chọn ô "Công thức trong Word → Ảnh SVG sắc nét, thẳng hàng chữ" (hoặc `--word-svg`).
  Mỗi công thức được LaTeX vẽ cỡ 12pt bằng phông Times (khớp chữ Times New Roman) và hạ xuống đúng phần nằm dưới
  chân chữ (Font → Advanced → Position: Lowered) nên **thẳng hàng với dòng chữ trong Word (Windows/Mac)**.
  Pages, LibreOffice, Google Docs không hiểu thông số hạ ảnh nên ở đó công thức sẽ nhô lên — hãy mở bằng Word.

- **Thứ tự câu Word K12Online** (ô cạnh "Xuất Word K12Online"):
  - *Theo từng mã đề (đã trộn)*: mỗi mã đề một file `Word_K12Online_101.docx`…
  - *Giữ thứ tự đã chọn trong ma trận (không đảo)*: **1 file** `Word_K12Online_ThuTuDaChon.docx`, mỗi phần xếp câu đúng
    thứ tự các dạng trên bảng ma trận (theo chương trình: bài → dạng, ví dụ câu 1 mệnh đề, câu 2 tập hợp…; trong một dạng
    theo mức N → H → V → C), **không đảo câu, không đảo phương án/ý** — K12Online tự trộn khi giao bài.
    Khi trộn đề từ file: giữ đúng thứ tự câu trong file. Dòng lệnh: `--k12-giu-thu-tu`.
  - *Cả hai*.

## Biên dịch đề
Mở file trong `de-da-ra/<tên>/` bằng TeXstudio, biên dịch **pdfLaTeX** như các đề cũ của phần mềm
(cần gói `vietnam` — có sẵn trong MacTeX đầy đủ). Hoặc thêm `--bien-dich` khi trộn.
Chữ ở đầu/chân trang sửa trong `khung/DeThi/Khaibao/HeaderAndFooter.tex`.

## Tra cứu nhanh
`du-lieu/thong_ke_theo_dang.csv` (mở bằng Excel/Numbers): số câu theo dạng × loại × mức.
`du-lieu/nganhang.sqlite`: mở bằng "DB Browser for SQLite" để lọc câu.

## Phiếu bài học · chuyên đề · ôn tập chương

Nút **Phiếu bài học** trên thanh đầu ứng dụng.

1. Chọn **Lớp → Chương**, tích **bài**:
   - 1 bài → *Phiếu bài học*; vài bài → *Phiếu chuyên đề*; bấm **cả chương** → *Phiếu ôn tập chương*.
2. Tích/bỏ **dạng toán** (bên cạnh là số câu trong kho TN/ĐS/TLN).
3. **Thời lượng** 45 phút (mặc định 8 TN · 2 ĐS · 2 TLN) hoặc 90 phút (12 · 4 · 6) — sửa được số câu.
   Bài tập về nhà có **cùng số câu, cùng dạng, cùng mức** nhưng là câu khác.
   **Bổ sung câu vận dụng / vận dụng cao** (tích ô, nhập số câu): thêm mục "Vận dụng – Vận dụng cao" vào cả Luyện tập và
   Bài tập về nhà (câu khác nhau, rải đều các dạng, nhãn đỏ "Vận dụng"/"Vận dụng cao"), có trong bảng đáp án và lời giải.
   Kho không đủ câu mức đó thì ứng dụng báo thiếu.
4. **I. Kiến thức trọng tâm** — chọn cách in trên phiếu:
   - *In sẵn nội dung*: in nội dung LaTeX thầy dán (có nút *Prompt AI soạn kiến thức trọng tâm*);
   - *Không in (tiết kiệm giấy)*: bỏ hẳn mục I; phiếu đánh số lại I. LUYỆN TẬP, II. BÀI TẬP VỀ NHÀ
     (kiến thức đã soạn vẫn được lưu và vẫn chiếu trên Beamer);
   - *Dòng trống để học sinh tự ghi*: khung "Kiến thức cần nhớ" (4 dòng; 6 dòng với 90 phút) + "Phương pháp" từng dạng (2 dòng; 3 dòng với 90 phút).
   Nội dung đã soạn vẫn được lưu ở `du-lieu/kien_thuc/` và vẫn dùng cho Beamer (chiếu phương pháp để học sinh chép vào phiếu).
   Ô nội dung để trống thì phiếu luôn có dòng kẻ.
5. In ấn: cỡ chữ 10/11/12, 2 cột tiết kiệm giấy. Chân trang: **GV** (ô Giáo viên ở khung chính) · tên phiếu · Trang x/y.

Kết quả ở `de-da-ra/Phiếu … - <tên> - <ngày>/` — mỗi phiếu có **file câu hỏi** (phát học sinh) và **file lời giải** riêng
(bảng đáp án đầu trang, rồi lời giải chi tiết), cả PDF lẫn TeX (thư mục `tex/`, sửa rồi biên dịch lại được):

| PDF | TeX câu hỏi | TeX lời giải |
|---|---|---|
| `<tên>.pdf` – đầy đủ I + II + III | `PhieuBaiHoc.tex` | `PhieuBaiHoc_LoiGiai.tex` |
| `<tên> - Trên lớp.pdf` – I + II | `PhieuTrenLop.tex` | `PhieuTrenLop_LoiGiai.tex` |
| `<tên> - Về nhà.pdf` – bài tập về nhà | `PhieuVeNha.tex` | `PhieuVeNha_LoiGiai.tex` |

| `<tên> - Trình chiếu.pdf` – Beamer 16:9 | `PhieuBeamer.tex` | |

**Beamer trình chiếu** (tích ô *Beamer trình chiếu*): bìa → nội dung các dạng → kiến thức trọng tâm → mỗi dạng một màu:
slide mở dạng → slide **PHƯƠNG PHÁP GIẢI** (các bước đánh số tròn màu) → **Câu 1 – Ví dụ mẫu** (bấm tiếp hiện đáp án, rồi lời giải)
→ **Câu 2 – Học sinh tự làm** (đề chiếm 2/3 trên, chừa chỗ viết; bấm tiếp hiện đáp án, rồi lời giải) → slide giao bài về nhà.
Câu 1, 2 lấy từ phần Luyện tập của phiếu (đúng câu học sinh có trên phiếu).
Phương pháp từng dạng lấy từ ô Kiến thức trọng tâm: dòng `%% DANG <mã dạng>` (prompt AI đã hướng dẫn) hoặc mục `\textbf{Dạng n. …}`;
được lưu ở `du-lieu/phuong_phap/` để dùng lại cho phiếu sau. Chưa có thì slide phương pháp để các bước trống cho thầy ghi bảng.

**Kiểu phiếu "Chỉ tự luận"** (ô *Kiểu phiếu*): mỗi dạng một khối 2 cột song song —
trái **VÍ DỤ MẪU** (đề + lời giải in sẵn), phải **TỰ LUYỆN**: câu tương tự (mặc định 2) + câu vận dụng (1 hoặc 2, nhãn đỏ).
Hai cột có nền màu, mép trên – mép dưới luôn bằng nhau, tự ngắt sang trang sau khi dài (không bỏ trống nửa trang), dòng kẻ làm bài chỉnh được.
Nguồn câu: tự luận → trả lời ngắn → trắc nghiệm đổi sang tự luận (bỏ phương án, chỉ nhận câu có đề tự đủ nghĩa).
Xuất: `<tên>.pdf` (phiếu học sinh), `<tên> - Lời giải.pdf` (lời giải các bài tự luyện, 2 cột), `<tên> - Trình chiếu.pdf`
(Beamer cùng loại phiếu: phương pháp → ví dụ mẫu → từng bài tự luyện: đề chiếm 2/3 trên, bấm tiếp hiện đáp số, rồi lời giải).

**Ngân hàng chưa đủ câu?** Khi tạo phiếu bị thiếu câu (hoặc dạng chưa có câu nào), hộp kết quả có nút
**Prompt AI bổ sung câu thiếu…**: ứng dụng soạn sẵn prompt đúng số câu còn thiếu theo từng dạng × loại × mức
(phiếu tự luận: câu TL có lời giải chi tiết). Chép prompt → dán vào ChatGPT/Gemini/Claude (kèm SGK nếu có) → lưu kết quả thành file
→ bấm **Nhập câu AI trả về…** (chính là chức năng Nhập câu hỏi) → tạo lại phiếu.

Không có hai câu trùng đề (khác mã nhưng cùng nội dung) trong cùng một phiếu.
Câu được lấy xoay vòng qua các dạng, ưu tiên câu chưa dùng; thiếu câu sẽ được báo.
Dòng lệnh: `python3 scripts/phieu_bai_hoc.py cau_hinh.json --bien-dich`.


## Toán tư duy lớp 4, 5 (bám SGK Kết nối tri thức + Violympic, Singapore)

- Danh mục: `du-lieu/toan4_tuduy.json` (12 chương, 49 bài, 111 dạng) và `du-lieu/toan5_tuduy.json` (11 chương, 47 bài, 102 dạng).
- Chương = **chủ đề SGK KNTT**, số bài = **đúng số bài SGK** (bỏ các bài Luyện tập chung, Ôn tập, Thực hành trải nghiệm).
  Mỗi bài có các dạng tư duy nâng cao kiểu Violympic, SASMO, SEAMO, Kangaroo. Cuối mỗi lớp có chương **Mở rộng** (logic, tổ hợp, que diêm…).
- Quy ước mã: `4`/`5` + D (số, đo lường) hoặc H (hình) + số chủ đề; chủ đề 10, 11, 12 ghi `C0`, `C1`, `C2`; Mở rộng ghi `4C4`, `5C3`.
  Ví dụ `4D5?25-2` = lớp 4, Chủ đề 5, Bài 25 (Tổng – hiệu), dạng 2; `5C0?60-3` = lớp 5, Chủ đề 10, Bài 60, chuyển động cùng chiều.
- Sửa, thêm dạng: sửa file JSON rồi chạy `python3 scripts/them_thcs.py` và `python3 scripts/lap_chi_muc.py`.
- **Prompt AI bổ sung câu thiếu** có hướng dẫn riêng cho toán tư duy: bám kiến thức bài SGK, không dùng ẩn x,
  giải bằng sơ đồ đoạn thẳng, giả thiết tạm; ưu tiên Trả lời ngắn như Violympic.

## 📝 Câu tương tự THEO MẪU (phiếu tự luận, Luyện mỗi ngày)

Vấn đề cũ: câu "tự luyện" chỉ cùng dạng nên không giống ví dụ mẫu. Nay:
1. **Phiếu bài học** → kiểu *Chỉ tự luận* (hoặc *📅 Luyện mỗi ngày*) → *Mỗi dạng: câu tương tự* = số câu (1–8) →
   *phải*: **giống ví dụ mẫu** / **giống mẫu, câu cuối nâng cao hơn** / **nâng cao hơn mẫu một chút**.
2. Bấm **📝 Prompt AI soạn câu tương tự theo mẫu…**: app chọn ví dụ mẫu cho từng dạng và soạn prompt (đề + lời giải mẫu, luật
   "cùng cấu trúc, cùng số bước, chỉ đổi số liệu/ngữ cảnh"; câu nâng cao "thêm đúng một bước"). Chép prompt → ChatGPT / Gemini / Claude.
3. **Dán kết quả AI → nhập kho & in phiếu…** → dán nguyên khối ```latex → **Nhập kho & tạo phiếu theo mẫu**:
   câu được biên dịch thử, nhập ngân hàng (câu lỗi để riêng ở `ai-nhap/_loi`), file lưu `ai-nhap/da-nhap/…_tuong-tu-theo-mau.tex`,
   rồi tạo **phiếu riêng** "… – tương tự theo mẫu": mỗi dạng = ví dụ mẫu + đúng các câu con (câu nâng cao gắn nhãn *Nâng cao*).
- **⚡ Ngân hàng tự sinh** (không phải chép – dán): chọn *phải* = giống mẫu / … → khung *Ngân hàng tự sinh* → chọn cách → **⚡ Tự sinh & in phiếu theo mẫu**.
- Phiếu in ra (cả khi chép – dán prompt) dùng **đúng và đủ các câu vừa sinh** làm bài tự luyện của ví dụ mẫu — không rút câu tương tự cũ trong kho.
  App rút ví dụ mẫu trong kho → sinh câu tương tự → biên dịch thử → nhập ngân hàng → in phiếu riêng theo mẫu (như trên).
  - **🐍 Python** (không cần mạng): đọc số liệu trong đề và các phép tính trong lời giải mẫu, chọn số liệu mới (cùng số chữ số, cùng chẵn/lẻ,
    giữ số tròn, giữ thứ tự lớn – bé), **tính lại toàn bộ lời giải**; chỉ nhận khi mọi kết quả là số tự nhiên dương, chia hết, dòng "thử lại" vẫn đúng.
    Câu *nâng cao* = cùng lời giải, số liệu lớn hơn. Hợp nhất với bài toán có lời văn, tìm x, tính giá trị biểu thức, chu vi – diện tích (tiểu học, THCS).
    Mẫu là bài suy luận / về chữ số / có hình, bảng / số nằm ngoài công thức → Python tự bỏ, thử mẫu khác cùng dạng; không được thì báo để dùng AI.
  - **🤖 AI tự động** — **⚙ Khoá AI…**: dán **nhiều khoá**, mỗi dòng một khoá, app **tự nhận dạng** hãng:
    `AIza…` Gemini · `sk-…` DeepSeek · `sk-ant-…` Claude · `sk-proj-…` OpenAI (chọn mô hình: `deepseek@deepseek-reasoner:sk-…`, `gemini@gemini-3.5-flash:AIza…`).
    *➕ Thêm vào danh sách* / *Thay cả danh sách* / *🔌 Kiểm tra các khoá* (gọi thử từng khoá). Khoá lưu `ai_khoa.json` trên máy, đã chặn khỏi git.
    - **Tự đổi khoá**: dùng lần lượt các khoá; khoá hết lượt / hết tiền / sai (401, 402, 403, 429 "quota") → bỏ 1 giờ; quá tải → nghỉ ngắn;
      mọi khoá đang nghỉ thì chờ rồi chạy tiếp.
    - **Tự chạy tiếp khi bị ngắt**: mỗi lượt gọi chỉ MỘT ví dụ mẫu (câu trả lời ngắn); chỉ giữ khối `\begin{bt}…\end{bt}` hoàn chỉnh,
      AI bị cắt giữa chừng / trả thiếu → tự hỏi tiếp đúng số câu còn thiếu (kèm danh sách đề đã có để không lặp), tối đa 6 lượt mỗi mẫu.
    - Chạy nền: hộp thoại hiện tiến độ từng mẫu, từng lượt, khoá nào đang dùng; xong thì nhập kho và in phiếu.
  - **🐍 Python trước, dạng còn lại 🤖 AI**: tiết kiệm lượt AI; AI lỗi thì vẫn giữ phần Python đã sinh.
  - Dạng chưa sinh được câu theo mẫu → phiếu tạm lấy câu cùng dạng trong kho (có ghi chú trong nhật kí).
- Mỗi câu AI soạn có dòng `% mau: <mã câu mẫu>` (thêm `nang_cao` nếu là câu nâng cao). Từ đó **mọi phiếu tự luận / Luyện mỗi ngày
  tự ưu tiên ví dụ mẫu đã có câu con và xếp đúng câu con sau mẫu** — kể cả khi để chế độ "lấy trong kho".

## 📅 Luyện mỗi ngày (tự luận theo ngày – hợp nhất cho lớp 4, 5; lớp nào cũng dùng được)

- Mở **Phiếu bài học** → chọn lớp, chương/bài → **Kiểu phiếu: 📅 Luyện mỗi ngày** → *Mỗi ngày 1 dạng* (hoặc 2 dạng cùng bài) → **Tạo phiếu**.
- Mỗi dạng (theo thứ tự bài SGK) thành **một ngày, một trang A4**: Ví dụ mẫu có lời giải từng bước → 3 bài tự luyện dễ → khó
  (bài cuối gắn nhãn *Vận dụng*) có dòng kẻ → ô *Tự đánh giá* + phụ huynh kí. Trang đầu là **bảng lộ trình N ngày** để đánh dấu.
- Ra 2 file PDF: phiếu học sinh và **lời giải các bài tự luyện theo từng ngày**; kèm trang web `PhieuHocTap_Web.html`.
- **🌐 Phiếu HTML lên web… → Đăng – học sinh khối lớp**: học sinh mở link, thấy ô "Hôm nay em làm Ngày …", đọc ví dụ mẫu,
  tự làm ra giấy, bấm *Em làm xong – xem lời giải*, tự chấm ✅/❌ → được ⭐, đếm 🔥 chuỗi ngày liên tiếp; tiến độ lưu trên máy em.
- Cần mỗi dạng ≥ 4 câu tự luận có lời giải (1 ví dụ + 3 tự luyện). Thiếu → nút *Kiểm tra kho / Prompt AI soạn câu…*.
- Hiện có: **Toán 4 – Chủ đề 1** (60 câu, 15 ngày). Script: `scripts/luyen_moi_ngay.py`.

## Toán THCS 6 – 9 (Kết nối tri thức)

Danh mục theo mục lục SGK KNTT:
- Toán 6: 9 chương, 43 bài, 98 dạng — `du-lieu/toan6_kntt.json`
- Toán 7: 10 chương, 37 bài, 79 dạng — `du-lieu/toan7_kntt.json`
- Toán 8: 10 chương, 39 bài, 112 dạng — `du-lieu/toan8_kntt.json`
- Toán 9: 10 chương, 32 bài, 99 dạng — `du-lieu/toan9_kntt.json`
Nạp vào `id_map.json` bằng `python3 scripts/them_thcs.py` (sửa/thêm dạng trong file json rồi chạy lại).
Mã dạng: số lớp (`6`…`9`) + `D`/`H` + số chương SGK (chương X ghi `0`) + `?` + **số bài SGK** + `-` + dạng.
Ví dụ `8D2?9-1` = Toán 8 Bài 9 Phân tích đa thức thành nhân tử, dạng 1; `9D6?20-4` = Toán 9 Bài 20 Định lí Viète, dạng 4.

Ngân hàng ban đầu chưa có câu lớp 6 – 9. Cách làm phiếu:
1. **Phiếu bài học** → Lớp **6**, **7**, **8** hoặc **9** → chương → tích bài → chọn kiểu phiếu (tự luận rất hợp với ôn thi vào 10).
2. Bấm **Kiểm tra kho / Prompt AI soạn câu…** → ứng dụng tính đúng số câu cần cho phiếu theo từng dạng × loại × mức
   → **Prompt AI bổ sung câu thiếu…** (prompt riêng cho THCS: bám SGK KNTT; lớp 9 theo đề vào 10 TP.HCM, lớp 6 – 8 theo đề kiểm tra; không dùng kiến thức lớp trên).
3. Dán prompt vào AI (kèm file SGK bài đó), lưu kết quả → **Nhập câu AI trả về…** → câu vào `cau-hoi/lop6/…` … `cau-hoi/lop9/…`.
4. Bấm **Tạo phiếu**. Câu đã nhập dùng lại được cho các phiếu, đề sau.


## Nhập kho câu hỏi (dán kết quả AI)

Nút **Nhập câu hỏi** (và nút *Nhập kho câu hỏi…* trong Phiếu bài học, *Nhập câu AI trả về…* trong prompt bổ sung) mở hộp **Nhập kho**:
dán thẳng kết quả AI (cả khối ```latex … ``` cũng được) hoặc chọn file .tex/.txt/.json → **Xem trước & nhập vào kho** → xem số câu, file dạng
sẽ ghi → **Nhập vào ngân hàng**. Nếu hộp Phiếu bài học đang mở, số câu từng dạng tự cập nhật — bấm Tạo phiếu luôn.

## Kho kiến thức trọng tâm

Nút **Kho kiến thức** (hoặc *Kho kiến thức…* trong Phiếu bài học): lớp 6 – 12, mỗi bài một bản kiến thức trọng tâm
(`du-lieu/kien_thuc/<mã bài>.tex`), danh sách hiện ✓ có / chưa có và số dạng đã có phương pháp.
- Bấm tên bài → xem, sửa, **Lưu bài này**. Phương pháp từng dạng (sau dòng `%% DANG <mã dạng>`) tự tách sang `du-lieu/phuong_phap/` để Beamer chiếu.
- **Soạn hàng loạt bằng AI**: tích nhiều bài (có nút *tích bài chưa có*) → **Prompt AI soạn kiến thức** → dán vào AI →
  chép kết quả → **Dán kết quả AI nhiều bài…** → *Nhập kho kiến thức* (tự tách từng bài theo dòng `%%% BAI <mã bài>`).
- Phiếu bài học tự lấy kiến thức: 1 bài → bản của bài đó; nhiều bài / cả chương → ghép bản của từng bài (có tên bài). Sửa trong phiếu thì lưu thành bản riêng cho tổ hợp đó.


## Xem trước bộ câu · đổi câu · xác nhận (ra đề theo ma trận)

Nút **Xem trước câu được chọn** giờ mở hộp xem trước: từng câu hiện đầy đủ đề, phương án (đáp án đúng tô xanh), đáp số, mức, dạng, mã câu,
số lần đã dùng; công thức vẽ bằng MathJax (cần mạng; không có mạng thì hiện mã $…$).
- **↻ Đổi câu**: thay câu đó bằng câu ngẫu nhiên khác cùng loại, cùng dạng, cùng mức (ưu tiên câu chưa dùng; hết thì khác mức, rồi dạng khác cùng bài).
- **↻ Random lại tất cả**: chọn lại cả bộ.
- Chế độ "mỗi mã đề câu khác nhau": có các thẻ *Bộ 1, Bộ 2…* để xem/đổi từng mã đề.
- Câu hiện theo **đúng thứ tự trong đề**: Phần I Trắc nghiệm → II Đúng/Sai → III Trả lời ngắn. Trong mỗi phần, câu được xếp theo ô **Thứ tự câu** ở góc trên (đồng bộ với ô *Sắp xếp câu*) và có tiêu đề mục:
  - Theo độ khó: nhóm Nhận biết → Thông hiểu → Vận dụng → Vận dụng cao.
  - Theo nội dung: nhóm Chương › Bài.
  - Nội dung rồi độ khó: nhóm theo chương, trong mỗi chương xếp theo mức.

  Đổi câu thì câu mới tự về đúng vị trí. Khi xác nhận, **mã đề đầu (hoặc từng mã nếu mỗi mã một bộ) ra đúng thứ tự đang xem**. Các mã sau vẫn xếp theo cùng quy tắc, chỉ đảo các câu cùng nhóm để chống chép.
- **Xác nhận & xuất đề**: xuất đúng bộ câu đang xem (vẫn xáo thứ tự câu/phương án theo cài đặt). Ma trận lưu lại không kèm danh sách câu.


## Ngân hàng tuyển sinh 10 – Toán TP.HCM (nút **Tuyển sinh 10**)

Cấu trúc đề Sở 2025–26, 2026–27: **7 bài, 10 điểm, 120 phút** — Bài 1 hàm số y = ax² (1,5đ) · Bài 2 Viète (1đ) · Bài 3 thống kê – xác suất (1,5đ)
· Bài 4 thực tế biểu thức/phương trình (1đ) · Bài 5 hình khối thực tế (1đ) · Bài 6 lập hệ phương trình (1đ) · Bài 7 hình học đường tròn (3đ).
Dạng toán + tỉ lệ ra đề lấy từ file Excel ma trận 135 đề (`du-lieu/ts10_ma_tran_dang.xlsx` → `du-lieu/ts10_dang.json`).

- Kho: `cau-hoi-ts10/Bai1.tex … Bai7.tex`, mỗi mục là **một bài hoàn chỉnh** (đủ ý a, b, c + lời giải, điểm từng ý), dòng đầu `%[TS10 <mã dạng>]`.
- **Prompt AI soạn Bài N…** (mỗi dòng của bảng): tích dạng, số bài → prompt có sẵn yêu cầu riêng từng bài (Bài 1 vẽ (P) TikZ, Bài 3 biểu đồ pgfplots,
  Bài 5 cho sẵn công thức, Bài 7 đủ 3 câu cùng cấu hình + hình vẽ…). Dán vào AI → **Nhập kho (dán kết quả AI)…** → *Kiểm tra* → *Nhập vào kho*.
- Mỗi bài chọn kiểu lấy: *Ngẫu nhiên theo tỉ lệ đề thật* (trọng số = số đề có dạng), *Dạng hay ra nhất (đề Sở)*, hoặc một dạng cụ thể.
- **Xem trước & đổi bài**: xem 7 bài của từng đề, **↻ Đổi bài** (cùng kiểu lấy, ưu tiên bài chưa dùng) → **Xác nhận & tạo đề**; hoặc **Tạo đề ngẫu nhiên** luôn.
- Nhiều đề một lượt không trùng bài (kho hết mới dùng lại). Xuất `de-da-ra/Tuyển sinh 10 - <tên> - <ngày>/`: `Đề 01.pdf`, `Đề 01 - Lời giải.pdf`… + thư mục `tex/`.
- Lịch sử dùng: `du-lieu/ts10_lich_su.json`. **Ma trận & tỉ lệ dạng**: xem nhanh ma trận đề, tỉ lệ từng dạng, số bài trong kho.

## Antigravity (bộ não) + NotebookLM (kho tài liệu)

Mở thư mục này trong **Antigravity**: agent tự đọc `AGENTS.md` và luật `.agents/rules/`, lấy nguồn từ NotebookLM qua MCP,
tự gắn mã dạng, giải lại để kiểm đáp án, kiểm tra chặt rồi nhập bằng chính `nhap_cau.py`.
Cài một lần: nhấp đúp **`Cai dat NotebookLM cho Antigravity.command`**. Lệnh tắt: `/nlm-soan-cau`, `/nlm-go-de`, `/nhap-kho`.
File chờ nhập ở `ai-nhap/`. Công cụ mới: `scripts/kiem_tra_ai.py` (kiểm tra chặt), `scripts/tra_dang.py` (tra mã dạng).
Chi tiết: `notebooklm/HUONG_DAN_NOTEBOOKLM.md`.


## Bộ đề ôn tập nhiều lần (nút **＋ Bộ đề nhiều lần** ở chân trang)

Nhập liên tiếp nhiều ma trận (Lần 1, Lần 2, …), lần sau thêm / bớt / sửa so với Lần 1, rồi xuất một lượt:
1. Lập ma trận trên bảng như bình thường → **＋ Thêm ma trận đang có trên bảng thành lần mới** (Lần 1).
2. **⧉ Nhân bản** → **✎ Sửa** (ma trận của lần đó nạp lên bảng, chân trang hiện “Đang sửa Lần 2”) → chỉnh số câu → **Lưu vào lần này**.
   Bảng bộ đề hiện số câu từng lần và chênh lệch so với Lần 1 (+ thêm / − bớt). Đổi tên lần, số mã đề, thứ tự (↑ ↓), xoá ngay trên bảng.
3. Tuỳ chọn: tên bộ đề, *Tên kỳ thi in trên đề* (vd ĐỀ ÔN TẬP GIỮA KÌ I → in “ĐỀ ÔN TẬP GIỮA KÌ I – LẦN 1”), mã đề bắt đầu,
   **Không lặp câu giữa các lần**.
4. **Xuất cả bộ**: `de-da-ra/<Tên bộ> - <ngày>/` gồm thư mục con `01. Lần 1`, `02. Lần 2`… (đủ đề, lời giải, DapAn.xlsx, tex/ như xuất thường),
   mã đề nối tiếp (101–104, 105–108…), và khi bật biên dịch PDF: 2 quyển gộp **<Tên bộ> - Câu hỏi.pdf**, **<Tên bộ> - Lời giải.pdf**
   (trang bìa + bảng lần/mã đề bấm được để nhảy tới đề).
Bộ đề lưu trong trình duyệt (đóng mở ứng dụng vẫn còn). Dòng lệnh: `python3 scripts/bo_de.py bo.json --bien-dich`.


## Câu lỗi không vào kho

**Nhập câu hỏi** (giao diện hay `nhap_cau.py`) giờ kiểm tra từng câu trước khi nhập: ngoặc/dấu $ cân, trắc nghiệm đúng 1 `\True`,
đáp số trả lời ngắn là số ≤ 4 kí tự, và **biên dịch thử** bằng khung đề thật. Câu lỗi bị loại, ghi riêng ở `ai-nhap/_loi/cau_loi_<ngày giờ>.tex`
(kèm lý do; thư mục này không đồng bộ GitHub) — sửa xong nhập lại file đó. Kiểm tra riêng: `python3 scripts/kiem_bien_dich.py file.tex`.

### Dấu `% LOI_BIEN_DICH` (an toàn thêm)

Câu có dòng đầu chứa `% LOI_BIEN_DICH: <lý do>` bị **tạm loại khỏi chỉ mục** (không vào đề, phiếu, thống kê) — báo cáo kiểm tra liệt kê riêng.
Sửa câu xong thì xoá đoạn `% LOI_BIEN_DICH: …` và bấm **Cập nhật kho**. Danh sách câu nhập từ Archive cần sửa: `cau-hoi/_CAU_CAN_SUA.md`.
Nhập kho không còn đổi dấu phẩy trong hình TikZ thành `{,}` (lỗi cũ làm hỏng tọa độ `(1,2)`).

## ⚡ Tạo nhanh theo bài

Nút **⚡ Tạo nhanh theo bài** (đầu trang):
1. **Chọn bài theo mục lục:** Lớp → Chương → tích một hoặc nhiều bài (nút **Cả chương** để kiểm tra cả chương). Mỗi bài hiện số câu trong kho theo mức NB/TH/VD/VDC.
2. **Chế độ:**
   - 📗 **Tìm hiểu bài** — dễ + trung bình (Nhận biết, Thông hiểu); mặc định 45 phút.
   - 📘 **Chuẩn** — cơ bản + nâng cao (NB, TH, VD, VDC; TN 6–4–2, Đ/S 1–1–2, TLN 0–2–3–1); mặc định 60 phút.
   - Số câu TN/Đ/S/TLN, số mã đề, thời gian sửa được; bảng phân bổ hiện *cần / kho*, ô cam = kho thiếu → tự bù mức cùng nhóm, rồi dạng/bài khác cùng chương.
3. **Tạo gì:** Bài giảng online HTML (vào mục lục lớp, GV xem) · Bài kiểm tra online (giao lớp, số lượt; mỗi mã một link + link chung; cần đúng 12–4–6) · File PDF đề + lời giải · Đáp án Excel (mẫu Chấm Phiếu AI).
4. **Chọn câu & xem trước** → đổi câu nếu muốn → **⚡ Tạo tất cả**. Xong hiện link + QR và nút tải từng file PDF / DapAn.xlsx (file cũng nằm trong `de-da-ra/`).

## 🖨 Đăng link thi / bài giảng → kèm bộ đề PDF in trên lớp
Hộp **🌐 Link thi trực tuyến** và hộp **📚 Đăng bài giảng** (khi đăng từ bộ câu ra đề) có ô **🖨 Kèm bộ đề PDF in trên lớp**, mặc định đã bật. Đăng xong lên Cloudflare, máy xuất tiếp:
- đề PDF và lời giải PDF, cùng đáp án Excel;
- **đúng các câu đã đăng**, cùng thứ tự câu và thứ tự phương án, **mã đề trùng với mã trên mạng** (101, 102…), để học sinh làm giấy và làm online đối chiếu được với nhau;
- lưu vào **Thư mục đề** mặc định (`de-da-ra/Lớp N/Đề kiểm tra – Ôn thi/…`).

Khung kết quả đăng có nút **Mở thư mục** dẫn tới bộ đề in. Đăng lên Cloudflare lỗi thì bộ đề in vẫn được tạo. Trường hợp một bộ câu được đảo thành nhiều mã đề trên mạng, bản in là mã gốc chưa đảo.

## 🧑‍🏫 Bàn làm việc giáo viên (trang chính khi GV đăng nhập)

Mở trang chính của site thi (vd https://thi-toan-vtl.pages.dev/) bằng tài khoản giáo viên:
- **Hàng số liệu:** số bài giảng (trình chiếu / PDF), đề đang mở, đề đã đăng, số học sinh đã nộp bài.
- **Bài giảng:** ô tìm kiếm (phím `/`, gõ không dấu được, Enter mở bài đầu tiên, Esc xoá), lọc theo lớp, Trình chiếu/PDF, xếp *Theo mục lục* (lớp → chương → bài, nhóm "Chữa đề kiểm tra" riêng) / Mới nhất / A→Z. ☆ **Ghim** bài hay dùng lên đầu; **Mở gần đây** tự nhớ trên máy đó.
- **Đề kiểm tra** (cột phải): thẻ Đang mở / Đã công bố / Đã đóng, số HS nộp + điểm TB, nút Làm thử, Chép link.
- Link mục lục cũ `/toan10/`… tự chuyển về trang này, lọc sẵn lớp.
- Bài giảng tạo bằng ⚡ Tạo nhanh tự ghi chương/bài nên xếp đúng mục lục; bài cũ xếp theo "Bài N" trong tên.

## 📝 Phiếu học tập → trang HTML trên web

Tạo phiếu như cũ (📄 Phiếu bài học, kiểu trắc nghiệm hoặc tự luận) → hộp "Đã tạo phiếu" có nút **🌐 Phiếu HTML lên web…**:
- **👥 Đăng – học sinh khối lớp xem được**: học sinh cùng khối (vd mọi lớp 10) đăng nhập thấy ở trang chính mục *Phiếu học tập*; lớp khác không mở được.
- **🧑‍🏫 Đăng – chỉ giáo viên** (như bài giảng) · **Chỉ tạo file HTML** (`PhieuHocTap_Web.html` trong thư mục phiếu).
- Trang gồm: I. Kiến thức trọng tâm · trắc nghiệm (bấm chọn → chấm ngay), Đúng/Sai (chọn Đ/S → Kiểm tra), trả lời ngắn (nhập đáp số) · phiếu tự luận: ví dụ mẫu có lời giải, bài tự luyện bấm *Xem đáp số / Xem lời giải*. Thanh tiến độ, mục lục bên trái, A−/A+, In (không kèm lời giải), máy nhớ bài đã làm.
- Hình TikZ tự đổi sang SVG (máy cần LaTeX như khi xuất PDF).
- Bài giảng bất kỳ cũng cho HS xem được: 🌐 Thi trực tuyến → thẻ Bài giảng → nút **Cho HS xem / Thôi cho HS**.
- Phiếu tạo từ bản cũ (trước khi có tính năng) cần tạo lại phiếu để có dữ liệu web.

## 💾 Sao lưu & chuyển máy (menu **Ngân hàng**) — phòng hư máy, cài máy mới
**GitHub đã giữ** (mỗi lần Đồng bộ): ứng dụng, ngân hàng câu hỏi, kiến thức, ma trận, lịch sử dùng câu.
**GitHub không giữ** (cố ý): khoá AI `ai_khoa.json`, bí mật thi trực tuyến `thi-truc-tuyen/bi_mat.json`, `mat_khau_dau.json`,
và thư mục đề đã xuất `de-da-ra/`. Hộp **💾 Sao lưu & chuyển máy**:
1. Báo ngân hàng đã lên GitHub đủ chưa (còn bao nhiêu file chưa lưu); nút **📤 Đồng bộ lên GitHub ngay** chạy
   `Dong bo (Mac).command` / `Dong bo (Windows).bat` (nhấp đúp hai file này cũng được).
2. **Tạo file sao lưu** `SaoLuu_NganHang_<ngày giờ>.zip` gồm khoá AI + bí mật, thư mục đề (chỉ file kết quả / kèm tex / không),
   và *kho.bundle* — toàn bộ kho kèm lịch sử (khôi phục được cả khi không vào được GitHub). Nên lưu vào USB / Google Drive và **giữ kín** (có khoá AI).
   Chạy bằng lệnh: `python3 scripts/sao_luu.py --dich ~/Desktop`.
3. **Cài sang máy mới**: chép file zip + file cài đặt (`Cai dat tren Mac.command` hoặc `Cai dat tren Windows.bat`) vào cùng thư mục → nhấp đúp file cài đặt.
   Máy tự cài phần mềm thiếu, tải kho từ GitHub (hoặc từ kho.bundle), chép bí mật, chép lại `de-da-ra` (không ghi đè file đã có), tạo lối tắt trên Desktop.
   Trên Mac kho cài vào `~/NganHangCaNhan` (ngoài iCloud cho git chạy ổn định).
4. **☁️ Tự sao lưu mỗi tuần lên Google Drive** (theo cây /luu-drive: *Drive của tôi › claude › Sao lưu ngân hàng*).
   Cần ứng dụng **Google Drive cho máy tính** (https://www.google.com/drive/download/) đã đăng nhập. Tích *Bật tự sao lưu mỗi 7 ngày*:
   - mỗi 7 ngày tạo `SaoLuu_NganHang_<ngày>.zip` (khoá AI, bí mật, kho.bundle) trong thư mục đó, giữ N bản mới nhất (mặc định 4, bản cũ vào Thùng rác Drive);
   - chép **thư mục đề** sang `Sao lưu ngân hàng/de-da-ra/` (chỉ file mới / đã đổi, không xoá gì) — mở được đề trên điện thoại;
   - chạy khi ứng dụng đang mở (kiểm tra mỗi 3 giờ); tích *Chạy cả khi không mở ứng dụng* để đặt lịch của máy
     (launchd trên Mac / Task Scheduler trên Windows, kiểm tra mỗi ngày 12:30; nhật ký Mac ở `/tmp/nganhang_saoluu.log`).
   - **☁️ Sao lưu lên Drive ngay** để chạy tức thì. Lệnh tay: `python3 scripts/sao_luu.py --tu-dong --ngay`.
   - Máy mới: tải nguyên thư mục *Sao lưu ngân hàng* về, đặt file cài đặt vào trong đó rồi nhấp đúp — tự lấy zip mới nhất và thư mục đề.

## 📥 Đề từ nguồn ngoài (menu **Ra đề**): Word · PDF · ảnh → nhiều mã đề
Dùng khi thầy có một đề kiểm tra, phiếu hoặc bài học ở dạng Word / PDF / ảnh chụp. Hộp có 3 bước.

**① Prompt cho AI** — chọn một trong hai chế độ:
- **📄 Gõ lại đề có sẵn**: AI gõ lại *nguyên văn* thành 3 loại câu (Trắc nghiệm · Đúng/Sai · Trả lời ngắn; tự luận nếu tích),
  **giải lại từng câu để kiểm đáp án** (đề ghi khác kết quả giải → AI đánh đáp án đúng và ghi `% KIEM_TRA: đề ghi …, giải ra …`),
  câu có hình thì gõ mã TikZ ngay trong câu đó; hình khó để chỗ trống `% CAN_VE_HINH` cho thầy bổ sung.
- **✨ AI soạn đề từ tài liệu**: AI đọc tài liệu rồi soạn đề mới theo bảng số câu loại × mức (nút **12 – 4 – 6** điền nhanh),
  chọn cách soạn (bám sát / soạn mới / kết hợp), lời giải chi tiết từng bước để chiếu Beamer.
- Chọn lớp, tên tài liệu, *Kèm mã dạng* (cần khi muốn nhập kho sau; bỏ tích cho prompt ngắn), yêu cầu thêm → **Tạo prompt** → **Chép**.
- Mở ChatGPT / Gemini / Claude, **đính kèm file** đề/tài liệu, dán prompt, gửi.

**② Dán kết quả AI** — dán nguyên văn (khối `latex` hoặc JSON) hoặc mở file .tex/.txt/.json → **Đọc & kiểm tra**.

**③ Xem trước · hình · trộn**
- Mỗi câu một thẻ: loại, mức, mã dạng, đáp án; nhãn ⚠ lỗi (thiếu đáp án, sai số phương án, đáp số TLN > 4 kí tự, lỗi LaTeX…),
  🖼 *cần vẽ hình* (kèm mô tả hình gốc), ❓ *KIEM_TRA* (đáp án đề khác kết quả giải — thầy xem lại).
- **🖨 Biên dịch xem trước**: biên dịch cả đề bằng LaTeX, mỗi câu hiện đúng bản in (hình, đáp án, lời giải). Tự chạy sau khi đọc nếu máy có LaTeX.
- **🖼 Chèn hình TikZ**: dán khối `tikzpicture` (dán cả khối ```latex cũng được), chọn *giữa đề* hoặc *bên phải đề* (immini),
  tích *Bỏ hình cũ* nếu thay hình → câu được biên dịch lại ngay. Hình được đặt đúng chỗ trống `% CAN_VE_HINH` của câu đó.
- **📋 Prompt vẽ hình**: chép prompt nhờ AI vẽ riêng hình của câu (dán kèm ảnh hình gốc). **Không cần hình** bỏ chỗ trống.
- **✎ Sửa mã câu**, ↑ ↓ đổi thứ tự, 🗑 bỏ câu, **＋ Thêm câu** (dán lượt AI tiếp theo nối vào cuối), *Chỉ câu cần xử lý* để lọc.
- Công việc đang làm được lưu tự động trong trình duyệt: đóng hộp mở lại vẫn còn.
- Cuối hộp: **Tên kỳ thi** (in ở đầu đề) · **⬇ .tex** · **📥 Nhập ngân hàng** · **🔀 Trộn đề & xuất…** → hộp Trộn đề
  (số mã đề, đảo câu/phương án/ý) xuất PDF đề + lời giải, Word, **DapAn.xlsx** (mẫu Chấm Phiếu AI) và **Beamer** trình chiếu lời giải
  (BeamerTrang / BeamerXanh từng mã đề) vào Thư mục đề.

## 📚 Ôn thi lý thuyết (nút cạnh **Ôn thi học kì**)
Đề trắc nghiệm 4 phương án **chỉ kiểm tra công thức, định nghĩa, tính chất** để học sinh ghi nhớ công thức giải toán (`scripts/on_thi_ly_thuyet.py`).
1. Tích **nhiều bài** ở cột trái (đổi tab lớp để chọn bài nhiều lớp); mỗi bài một ô số câu. Chọn tỉ lệ **Nhận biết %** (còn lại Thông hiểu), tên đề, yêu cầu thêm.
2. **📝 Tạo prompt / 📋 Chép prompt** → dán sang ChatGPT / Gemini / Claude; hoặc **⚡ Nhờ AI soạn luôn (API)**. Prompt yêu cầu:
   chỉ lý thuyết, chỉ mức N/H, phương án nhiễu là **cách nhớ sai hay gặp** (sai dấu, đảo tử – mẫu, quên điều kiện, nhầm công thức gần giống…),
   4 phương án cùng hình thức, đáp án rải đều A–D, lời giải có dòng **“Bẫy:”** giải thích từng phương án sai; kèm kiến thức đã lưu của bài (nếu có).
3. Dán kết quả → **📥 Đọc kết quả**: xem từng câu (đáp án tô xanh, lời giải · bẫy), thống kê mức và phân bố đáp án A/B/C/D, câu lỗi khung đỏ, **🗑 Bỏ câu**.
4. **🔀 Trộn nhiều mã đề…** → hộp Trộn đề (Word K12Online tích sẵn): PDF đề + lời giải từng mã, đáp án Excel (+UNT), Word K12Online
   **chỉ đánh số Câu 1, 2, …** — không ghi “Phần I:” (đề chỉ một phần; PDF cũng bỏ chữ “PHẦN I.”). Hoặc **📥 Nhập vào ngân hàng** / **💾 Lưu file .tex**.

## 🔬 Phiếu nghiên cứu bài học (menu **Dạy học**)
Một bài học SGK → phiếu nhiều mã đề, đọc rõ trên điện thoại.
- Chọn lớp → chọn **bài** ở cột trái (mỗi bài hiện số câu TN / Đ-S / TLN có trong kho và đã có kiến thức trọng tâm chưa).
- Cấu trúc phiếu: **I. Kiến thức trọng tâm** của bài (từ kho kiến thức; chưa có thì chừa dòng kẻ) → **II. Thực hành theo mẫu** gồm
  Phần 1 Trắc nghiệm · Phần 2 Đúng/Sai · Phần 3 Trả lời ngắn, mỗi phần một màu. Mỗi phần: **🔎 Ví dụ minh hoạ** (đề + đáp án + lời giải đầy đủ)
  → **✍ Áp dụng tương tự**: các câu chọn theo mẫu — câu soạn “tương tự theo mẫu” của chính ví dụ đó trước, rồi cùng dạng, mức gần nhất, xếp dễ → khó.
- Thầy chọn **số câu thực hành** từng loại, **số ví dụ minh hoạ** mỗi loại (nhiều ví dụ: mỗi ví dụ một dạng theo trình tự bài, câu thực hành chia đều),
  dạng dùng làm mẫu, tên phiếu. **🔍 Xem / đổi bộ khác** để xem trước ví dụ và số câu; phiếu tạo ra đúng bộ đang xem.
- **Đối tượng học sinh** (khung 🤖 Soạn bằng AI): 🌱 Yếu · 📘 Trung bình · 📗 Trung bình khá (mặc định) · 🚀 Khá giỏi · 🏆 Giỏi – nâng cao.
  Prompt ghi rõ đối tượng và cách soạn vừa sức: mức ví dụ (Yếu: Nhận biết … Giỏi: Vận dụng), mức câu tương tự, độ chi tiết lời giải
  (Yếu: chia rất nhỏ từng bước + dòng “Cách làm”; Khá giỏi/Giỏi: “Hướng giải”, biến thể tư duy, bẫy hợp lí), số liệu, độ dài đề.
  Lượt AI nhập vào ghi kèm đối tượng (hiện trong ô *Nguồn câu cho phiếu*).
- **Chế độ ✍ Chỉ tự luận** (ô *Chế độ* trong khung số câu): phần thực hành chỉ gồm câu **tự luận** — ví dụ minh hoạ có lời giải từng bước →
  câu tương tự cùng dạng, dưới mỗi câu có **dòng kẻ làm bài** (ô *Dòng làm bài mỗi câu*, mặc định 6; 0 = không kẻ). Không có bảng trả lời
  và Excel UNT; `LoiGiai_<mã>.pdf` có lời giải chi tiết; bản tiết kiệm, phiếu làm bài (3 dòng mỗi câu) và trình chiếu vẫn xuất bình thường.
  Prompt AI ở chế độ này yêu cầu toàn câu `\begin{bt}` có `\loigiai`, nhóm `%%% NHOM TL1 …`. Câu tự luận lấy từ ngân hàng phải có lời giải.
- **Mỗi dạng một ví dụ minh hoạ riêng** (tích sẵn): mỗi dạng đã tích có ví dụ của riêng nó, câu áp dụng đứng ngay sau ví dụ cùng dạng
  (câu 1–2 theo ví dụ 1 dạng A, câu 3–4 theo ví dụ 2 dạng B…). Loại có ít câu hơn số dạng thì xoay vòng để dạng nào cũng có mặt.
  Bỏ tích thì dùng số ví dụ cố định mỗi loại như trước.
- **Nhiều mã đề** (mã đầu mặc định 001): ví dụ giữ nguyên; câu thực hành đảo thứ tự, đảo phương án trắc nghiệm, đảo ý a–c Đúng/Sai (mã đầu giữ thứ tự dễ → khó).
- **Cỡ chữ 14** (A4, hoặc khổ **A5** vừa màn hình điện thoại) hoặc 12 tiết kiệm; 3 mẫu màu; tên giáo viên ở chân trang.
- **Xuất thêm** (tích sẵn):
  - **📄 Bản in tiết kiệm giấy** `TietKiem_<mã>.pdf`: chữ 11, lề hẹp, phần thực hành chia 2 cột, khung viền mảnh ít tô nền — thường còn khoảng nửa số trang;
  - **✏ Phiếu làm bài tiết kiệm** `LamBai_<mã>.pdf`: chữ 10, lề hẹp, 2 cột, dưới mỗi câu áp dụng có **1 dòng kẻ** để học sinh làm bài ngay trên phiếu;
  - Ô **Bố cục** chọn **2 cột** (ít giấy nhất) hoặc **1 cột** (dòng làm bài kéo dài hết trang, dễ viết) cho cả hai bản trên;
  - **🖥 PDF trình chiếu trên lớp** `TrinhChieu_<mã đầu>.pdf` (Beamer 16:9, cùng giao diện Phiếu bài học): bìa → lộ trình bài học → kiến thức trọng tâm →
    mỗi phần một màu: slide mở phần → **ví dụ** (đề → bấm tiếp hiện đáp án → lời giải từng bước) → “Áp dụng tương tự” → từng **câu tự làm**
    (đề → đáp án → lời giải để chữa, đúng số câu trên phiếu mã đầu) → tổng kết.
- Kết quả: `De_<mã>.pdf` (phiếu học sinh, cuối có bảng trả lời) · `LoiGiai_<mã>.pdf` (bảng đáp án + lời giải chi tiết từng câu) ·
  **`DapAn_UNT.xlsx`** — sheet “Đáp án”, cột *Câu* đánh số liên tục qua 3 phần, mỗi mã đề một cột “001”…; TN A–D, Đúng/Sai “ĐSĐS”,
  trả lời ngắn dùng dấu chấm (phân số đổi ra số thập phân). Trộn đề thi thường giờ cũng xuất thêm `DapAn_UNT.xlsx`.
- **🤖 Soạn bằng AI đúng cấu trúc phiếu** (khung tím): đặt số câu, số ví dụ, dạng → **📝 Tạo prompt** → **📋 Chép** sang ChatGPT / Gemini / Claude
  (đính kèm SGK nếu có). Prompt chia sẵn bảng nhóm `%%% NHOM TN1`, `DS1`, `TLN1`… — mỗi nhóm 1 *ví dụ minh hoạ* (`% vai: vi_du`, lời giải từng bước)
  + đúng số *câu tương tự* cùng dạng, cùng cách giải. Prompt chỉ cho soạn **các dạng đã tích**, dòng mở nhóm ghi kèm mã dạng (`%%% NHOM TN2 0D3?2-2`);
  khi nhập, câu nào AI ghi sai / thiếu mã dạng được tự chỉnh về đúng dạng của nhóm (giữ mức); tích *Kèm soạn kiến thức trọng tâm* thì AI viết thêm phần kiến thức (giữa `%%% KIEN_THUC` … `%%% HET_KIEN_THUC`).
  Dán kết quả → **📥 Nhập vào ngân hàng**: câu biên dịch thử, câu lỗi bị loại; câu tương tự tự gắn `% mau: <mã ví dụ>`; kiến thức lưu vào kho kiến thức
  (chỉ khi bài chưa có / ghi đè / không lưu). Hoặc **⚡ Nhờ AI soạn luôn (API)** nếu đã cài khoá AI.
- Mỗi lần nhập thành một **lượt AI** (lưu `du-lieu/pnc_ai.json`, 10 lượt gần nhất mỗi bài). Ô **Nguồn câu cho phiếu**: *🏦 Ngân hàng — tự chọn theo mẫu*
  hoặc chọn một *🤖 Lượt AI* → phiếu dùng **đúng** ví dụ và câu tương tự AI đã soạn (số câu theo đúng lượt đó). Vừa nhập xong là tự chọn lượt mới.

## 🎲 Phiếu hoạt động (menu **Dạy học**): Mật mã · Tìm lỗi sai · Ôn tập ngắt quãng · Leo núi · Mảnh ghép
Chọn lớp, chọn loại phiếu ở 5 thẻ trên cùng, tích các dạng, chọn mẫu PDF và khổ in, rồi bấm **🖨 Tạo phiếu PDF**. Mỗi phiếu ra 2 file: phiếu học sinh và đáp án. Tên giáo viên in ở chân trang.

**🔐 Mật mã**
- Gõ thông điệp (hoặc bấm 🎲). Số câu bằng số chữ cái của thông điệp.
- Câu trắc nghiệm: nhãn phương án là chữ cái, chữ đúng là chữ của thông điệp. Câu trả lời ngắn: học sinh tra đáp số trong bảng giải mã (có số nhiễu).
- Học sinh ghi chữ vào ô giải mã. Chữ ghép ra vô nghĩa nghĩa là có câu sai, nên phiếu tự kiểm tra.

**🔍 Tìm lỗi sai**
- Lời giải "của bạn An" có đúng **một bước sai** (lỗi thường gặp). Học sinh khoanh bước sai, giải thích, rồi sửa lại.
- Bài lấy từ **kho lỗi sai** `du-lieu/tim_loi_sai/<dạng>.json`. Có 2 cách thêm bài:
  - **🤖 AI tạo ngay**: dùng khoá API, vai *Tổng biên tập*;
  - **📝 Prompt AI**: chép prompt sang AI, dán kết quả lại.

  Cả hai cách đều lấy câu **có lời giải đúng trong ngân hàng** làm gốc rồi cho AI cài một lỗi, nên đề và đáp án đúng luôn chuẩn.

**🔄 Ôn tập ngắt quãng**
- Tích cột **Hôm nay** (bài đang học) và cột **Ôn lại**. Bấm 🕑 *Gợi ý theo lịch sử đề* để tự chọn các dạng đã ra đề khoảng 1 tuần, 2 tuần, 1 tháng trước.
- Phiếu khoảng 70% câu mới, 30% câu ôn lại. Mỗi phần ôn lại có ô tự đánh giá mức độ nhớ (nhớ rõ / mang máng / quên).

**⭐ Thử thách 3 mức (Leo núi)**
- Mỗi dạng đã tích là một **chặng**. Mỗi chặng có 3 bậc: ⭐ *Chân núi – Cơ bản* (câu NB–TH, 1 sao), ⭐⭐ *Sườn núi – Vận dụng* (2 sao), ⭐⭐⭐ *Đỉnh núi – Thử thách* (câu VDC, 3 sao; dạng thiếu câu VDC thì lấy câu vận dụng còn lại).
- Đặt số câu mỗi bậc (mặc định 2 – 2 – 1), bật/tắt câu tự luận. Học sinh tự chọn bậc vừa sức, làm đúng thì tích ô *Đạt* và tô sao vào **Bảng tích sao** cuối phiếu (có tổng tối đa và danh hiệu *Nhà leo núi* ≥ 50%, *Chinh phục đỉnh* ≥ 80%).
- Tích **bảng xếp hạng nhóm** để in thêm bảng cộng sao theo nhóm (2–10 nhóm).
- Nhật ký báo bậc nào thiếu câu để thầy bổ sung bằng Prompt AI.

**🧩 Mảnh ghép (Jigsaw)**
- Tích **2–6 dạng**. Mỗi dạng thành một **nhóm chuyên gia** A, B, C… (mỗi nhóm một màu).
- File học sinh gồm: một **tờ chuyên gia** cho mỗi nhóm (phương pháp lấy từ Kho kiến thức, chưa có thì chừa dòng để nhóm tự rút ra; ví dụ mẫu có lời giải; bài luyện; ghi chú để dạy lại bạn) và **tờ mảnh ghép** (mỗi dạng một ô tóm tắt + một bài, cuối có tự đánh giá). Đầu mỗi tờ ghi số bản cần in theo sĩ số.
- File đáp án có **sơ đồ chia nhóm**: học sinh số *n* theo danh sách vào nhóm chuyên gia nào, nhóm mảnh ghép nào; sau đó là lời giải mọi bài.
- Tiến trình gợi ý: nhóm chuyên gia 12–15 phút → nhóm mảnh ghép mỗi bạn giảng ~5 phút → giải bài và tự đánh giá.

**📝 Prompt AI → nhập**: mục cuối hộp có ô tạo prompt cho các dạng đã chọn và ô dán kết quả.
- Leo núi: prompt yêu cầu AI soạn đủ 3 bậc NB-TH / VD / VDC cho mỗi dạng. Mảnh ghép: prompt yêu cầu có câu tự luận lời giải chi tiết để làm ví dụ mẫu. Cả hai đều nhập vào **ngân hàng**.
- **✨ Chỉ dùng câu AI vừa nhập** (hiện cạnh nút Tạo phiếu sau khi nhập kết quả AI, tích sẵn): phiếu chỉ gồm đúng các câu AI vừa sinh,
  **số câu theo đúng số AI sinh ra** — Ôn tập: hết câu bài hôm nay + câu của dạng ôn lại (prompt Ôn tập gồm cả dạng ôn lại đã tích);
  Leo núi: câu chia vào bậc theo mức; Mảnh ghép: mỗi nhóm chuyên gia dùng hết câu của dạng mình (chừa 1 câu cho tờ mảnh ghép);
  Mật mã: thông điệp tối đa bằng số câu AI; Tìm lỗi sai: đúng các bài AI vừa viết. Dạng của câu AI được tự tích.
  Câu AI trùng câu đã có trong kho vẫn được dùng (không nhập lại). Bỏ tích để lấy từ cả ngân hàng như cũ.
- Mật mã và Ôn tập: AI soạn câu JSON, dán vào là nhập **ngân hàng** (biên dịch thử từng câu như mọi lần nhập).
- Tìm lỗi sai: dán vào là nhập **kho lỗi sai**.

## 📐 In công thức – kiến thức trọng tâm (menu **Dạy học**)
1. Chọn lớp. Danh sách hiện **Chương → Bài → Dạng** lấy từ Kho kiến thức. Nhãn *có* là đã soạn; nhãn *chưa có PP* là dạng chưa có phương pháp, khi in sẽ chừa dòng kẻ để học sinh tự ghi.
2. Tích **Kiến thức chung** của bài và các **dạng** cần in. Bấm tiêu đề chương để chọn cả chương. Có ô tìm (gõ không dấu được) và nút *Chọn tất cả / Bỏ hết*. App nhớ lựa chọn của từng lớp.
3. Chọn **Mẫu PDF**: Hiện đại · Tươi sáng · Tối giản (dùng chung bộ mẫu với phiếu bài học).
4. Chọn **Khổ in**:
   - **Tiết kiệm**: 2 cột, chữ 10, lề hẹp.
   - **Vừa**: 2 cột, chữ 11.
   - **Bình thường**: 1 cột, chữ 12.
5. Nhập **tên tài liệu** và **tên giáo viên**. Tên giáo viên in ở chân mọi trang và ở dòng *Giáo viên biên soạn* cuối tài liệu. Có thể thêm dòng họ tên học sinh. Bấm **🖨 Tạo PDF**.

Muốn có thêm nội dung thì soạn ở **Kho kiến thức** (có prompt AI): phần chung của bài, phương pháp từng dạng viết sau dòng `%% DANG <mã dạng>`.

## Phiếu bài học — 3 mẫu trình bày PDF
Trong hộp **Phiếu bài học** có mục **Mẫu trình bày PDF**. Nội dung phiếu giữ nguyên, chỉ thay giao diện. App nhớ mẫu thầy chọn trên máy này.

| Mẫu | Dáng | Hợp với |
|---|---|---|
| **Hiện đại — xanh dương** (mặc định) | Thanh màu bên trái đầu phiếu, tiêu đề chữ không chân, mỗi mục có biểu tượng tròn, nhãn DẠNG bo góc, dòng kẻ làm bài liền nét nhạt | In màu, chiếu màn hình |
| **Tươi sáng — tím cam** | Băng tiêu đề tím có chấm màu, mục dạng thẻ có biểu tượng (💡 kiến thức, ✏ luyện tập, 🏠 về nhà), số dạng trong vòng tròn cam | Học sinh THCS, phiếu dán vở |
| **Tối giản — in đen trắng** | Chữ Palatino, kẻ đôi thanh lịch, gần như không tô nền, nhãn mức đóng khung | Photo đen trắng, tiết kiệm mực |
| Cổ điển (như trước) | Mẫu cũ | — |

Mẫu áp dụng cho cả phiếu trắc nghiệm lẫn phiếu tự luận, và cả file lời giải. Riêng *Luyện mỗi ngày* và Beamer vẫn giữ giao diện riêng. Muốn sửa màu hay kiểu dáng thì sửa `scripts/mau_phieu.py`.

## Phiếu bài học — tắt lí thuyết các dạng toán
Ở mục *I. Kiến thức trọng tâm trên phiếu*, tích **Tắt lí thuyết các dạng toán**: phiếu in chỉ còn **kiến thức trọng tâm + đề bài**.
- Ô kiến thức: chỉ in phần chung. Phương pháp từng dạng (đoạn `%% DANG <mã>` hoặc `\textbf{Dạng n…}`) được bỏ khỏi bản in nhưng vẫn lưu và vẫn dùng cho Beamer.
- Kiểu *Dòng trống*: chỉ chừa dòng ghi kiến thức, không có dòng "Phương pháp" của từng dạng.
- Phiếu tự luận: ví dụ mẫu in như một bài tập (không kèm lời giải), mục đổi tên thành *Bài tập theo dạng*. File lời giải có đủ lời giải mọi bài, kể cả bài vốn là ví dụ mẫu.
- Đáp số viết kèm trong đề (`\dapso{…}`) không còn lộ trên phiếu học sinh.

## 👁 Phiếu bài học — xem trước & đổi câu ưng ý
Trong hộp **Phiếu bài học**, bấm **👁 Xem trước & đổi câu** (cạnh *Tạo phiếu*): máy chọn thử bộ câu đúng như khi tạo phiếu và hiện từng câu theo nhóm.
- Phiếu trắc nghiệm: Luyện tập / Bài tập về nhà × Trắc nghiệm, Đúng/Sai, Trả lời ngắn, Vận dụng – VDC.
- Phiếu tự luận: từng dạng, có nhãn **Ví dụ mẫu** / **Tự luyện – tương tự / vận dụng**.
- **↻ Đổi nhanh**: câu khác cùng dạng, cùng mức (ưu tiên câu chưa dùng). **🔍 Chọn theo nhóm…**: tự duyệt Lớp → Chương → Bài → Dạng → Mức để chọn câu ưng ý. Câu mới vào đúng vị trí câu cũ (ví dụ mẫu vẫn là ví dụ mẫu). Phiếu tự luận chỉ gợi ý câu đổi được sang tự luận.
- **↻ Random lại tất cả** để máy chọn bộ khác; **Xác nhận & tạo phiếu** tạo đúng bộ câu đang xem (lưu trong `tex/cau_hinh_phieu.json`, mục `chon_san`).
- Kiểu *Luyện mỗi ngày* chưa có xem trước.

## Ôn thi học kì — hàng "Xuất đề"

Bảng Ôn thi học kì có hàng **Xuất đề** (máy nhớ lựa chọn):
- **Số đề mỗi lần** + **Mỗi đề câu khác nhau** (tắt: các mã chỉ trộn thứ tự cùng 22 câu).
- **🚫 Tuyệt đối không trùng câu giữa các đề**: không dùng lại câu nào ở 2 đề — so cả *nội dung* (câu khác mã nhưng cùng bài toán, kho có ~800 nhóm như vậy). Kho không đủ thì báo ⚠ thiếu (đề đó ít câu hơn) để giảm số đề hoặc bổ sung câu; nhật ký luôn ghi "Câu trùng giữa các đề: 0". Đổi câu ở Xem trước cũng không lấy câu trùng nội dung.
- **Thiếu câu → lấy câu cùng nhóm (mức gần nhất)**: thứ tự bù khi kho thiếu: mức cùng nhóm (NB↔TH, VD↔VDC) → dạng khác cùng bài → bài khác cùng chương → **cùng bài, mức gần nhất** → **cùng chương, mức gần nhất**. Nhật ký ghi rõ đã bù bao nhiêu câu, từ nhóm nào.
- **📚 Gộp PDF thành 1 cuốn đề cương**: quyển Câu hỏi (bìa, mục lục, mọi đề) + quyển Lời giải.
- **📝 Left note**: bản đề có lề trái để học sinh ghi chú (Leftnote_101…).
- **Lời giải từng đề file riêng** (De_101_LoiGiai.pdf…), **Beamer**, **Biên dịch PDF**.
Áp dụng cho cả *Ra đề từ ngân hàng* và *Xem trước & đổi câu → Xác nhận*.

### ↺ Lấy lại câu đã rút (Ôn thi HK)
Nút cạnh "Tránh câu đã ra ở lần khác":
- **Chỉ lần xuất tới (không xoá)**: tạm bỏ qua câu đã rút.
- **Reset bộ này / cả lớp**: xoá câu đã ra của bộ (hoặc mọi bộ của lớp) khỏi danh sách đã ra và lịch sử dùng câu → được rút lại.
- **Reset toàn bộ lịch sử lớp**: mọi câu lớp đó từng dùng ở bất kỳ đề nào.
Mỗi lần reset đều sao lưu `du-lieu/_cu/lich_su_dung_<ngày-giờ>.json`, có nút **↶ Hoàn tác**.

### Ôn thi học kì — xem trước, lưu từng bộ, rồi mới xuất
1. Chọn **Bộ** (Lần 1), bấm **Xem trước & đổi câu**. Xem từng mã đề (các thẻ Bộ 1, 2… khi bật *Mỗi đề câu khác nhau*), đổi câu cho ưng ý.
2. Bấm **💾 Lưu «Lần 1», chưa xuất**. Bộ câu được lưu lại; ô Bộ hiện *💾 đã lưu 22 câu × 4 mã*. Các bộ sau tự **tránh các câu này** (khi tích *Tránh câu đã ra ở lần khác*).
3. Chọn bộ khác, hoặc **⧉ Sao chép thành lần mới** rồi sửa ma trận, sau đó lặp lại bước 1–2.
4. Bấm **📦 Xuất các bộ đã lưu**: tích các bộ cần xuất, đặt tên bộ đề và mã bắt đầu (mã đề nối tiếp giữa các bộ), chọn:
   - **Biên dịch PDF** từng mã đề + lời giải;
   - **📚 In đề cương gộp**: hai quyển *Câu hỏi* và *Lời giải* cho tất cả các bộ, có bìa và mục lục.

   Mỗi bộ ra đúng các câu và thứ tự đã lưu. Bộ nào sửa ma trận sau khi lưu thì app báo ⚠; thầy bấm *Bỏ lưu* để xem trước và lưu lại.

Nút *Xác nhận & xuất đề* trong xem trước vẫn xuất ngay một bộ như trước.

## 🗂 Thư mục đề (de-da-ra) — xếp theo lớp, chương, kỳ thi

Mọi đề / phiếu / bài kiểm tra xuất ra tự vào đúng chỗ, tên bắt đầu bằng ngày (sắp xếp, tìm kiếm dễ):
```
de-da-ra/
  Lớp 10/
    Mệnh đề. Tập hợp/                     ← phiếu bài học, đề 1 chương, tạo nhanh theo bài
      2026-11-16 Phiếu Bài Học - Mệnh đề/
    Đề kiểm tra – Ôn thi/
      Giữa học kì I/  ·  Cuối học kì I/     ← đề giữa kì, cuối kì, ôn thi HK (nhiều chương)
        2026-11-16 ĐỀ ÔN THI CUỐI HỌC KÌ I – TOÁN 10/
  Lớp 11/ … Lớp 12/ … Lớp 8, 9/ …
  Tuyển sinh 10/2026-11-15 Đề luyện tuyển sinh 10/
  Khác/                                    ← không xác định được lớp
```
Nút **🗂 Thư mục đề** mở trình duyệt đề đã xuất:
- **Cột trái**: 🕘 *Gần đây* (chia Hôm nay / Hôm qua / 7 ngày / 30 ngày), ⭐ *Đã ghim*, rồi từng **Lớp 12 → 6**, *Tuyển sinh 10*, *Khác* kèm số bộ.
  Bấm một lớp: hiện danh sách chương / kỳ thi của lớp đó để nhảy thẳng tới.
- **Ô tìm** (phím `/`): gõ không dấu, nhiều từ, tìm cả tên đề, chương, ngày (`23/11`), ghi chú. Viết tắt: `gk` = giữa kì, `ck` = cuối kì,
  `ts10` = tuyển sinh, số `10` / `11`… = đúng lớp đó. Ví dụ: `gk 10`, `ck 11`, `thales`, `10a1`. Enter mở file đầu tiên.
- Lọc theo loại: Đề kiểm tra · Phiếu bài học · Phiếu hoạt động · Công thức · Trình chiếu. Sắp xếp: mới nhất / cũ nhất / tên.
- **Gộp bản trùng tên**: các bộ “… (2)”, “… (3)” cùng chương/kỳ gộp một dòng (hiện bản mới nhất, nhãn *n bản*); mở ra để xem bản cũ.
- Mỗi bộ có nút mở nhanh: 📄 Đề · ✅ Lời giải · 🖥 Trình chiếu · 📊 Đáp án · W Word · 🌐 Web (PDF mở ở tab mới, Excel/Word tải về);
  ▾ hiện **mọi file** từng mã đề, các bản, ghi chú; 📂 mở thư mục trong Finder; ☆ **ghim** lên đầu.
- **✎ Ghi chú** (vd “đã dùng 10A1, 10A3 – 15/11”, “đề chính thức”) hiện ngay dưới tên và tìm kiếm được. Ghim, ghi chú lưu ở `de-da-ra/_thu_muc.json`.
- **🗄 Cất vào _cu**: chuyển bộ không dùng nữa vào `de-da-ra/_cu/` (không xoá) cho danh sách gọn.
- **🧹 Sắp xếp N thư mục cũ** vào cấu trúc mới (chỉ di chuyển, lịch sử dùng câu đổi tên theo), **↶ Hoàn tác**; **📂 de-da-ra** mở thư mục gốc.

## 💡 Gợi ý AI khi học sinh làm bài (kiểu Pólya)

Bật khi đăng đề (ô **💡 Cho dùng Gợi ý AI** trong 🌐 Link thi trực tuyến / ⚡ Tạo nhanh) hoặc nút **Bật 💡 Gợi ý** ở danh sách đề.
- Trang thi có nút **💡 Gợi ý AI** (góc phải dưới). Bấm → khung gồm *lời nhắn cho AI* (giáo viên Toán xuất sắc, hướng dẫn 4 bước Pólya, ngắn gọn, KHÔNG cho đáp số, chờ học sinh trả lời từng bước) + *đề câu đang làm* (đủ phương án, kể cả đề đang ở chế độ lật).
- Học sinh chụp màn hình khung đó gửi ChatGPT/Gemini, hoặc bấm **Chép chữ** để dán; có nút mở ChatGPT, Gemini.
- Mỗi câu mở gợi ý được đếm: bảng điểm có cột **💡 Gợi ý** (số câu đã mở), có trong file CSV.
- Nên dùng cho đề luyện tập / ôn tập; đề kiểm tra lấy điểm nên tắt.

### ▶ Trình chiếu phiếu HTML
Nút **▶ Trình chiếu** (phím **P**) trên phiếu HTML: bìa → kiến thức trọng tâm (mỗi phần/dạng một slide) → từng câu một slide.
Phím: ←/→/Space đổi slide · **A** đáp án · **S** lời giải · **G** mục lục · **T** nền sáng/tối · **F** toàn màn hình · **Esc** thoát; vuốt trái/phải trên điện thoại.
Chữ tự co cho vừa màn hình (A−/A+ chỉnh tay), bấm vào phương án để đánh dấu lựa chọn của lớp. Nút **🌓** trên thanh công cụ đổi nền cả trang: Tự động / Sáng / Tối.

## 🧑‍⚖️ Hội đồng AI — nhiều AI soạn và phản biện chéo
Nút **🧑‍⚖️ Hội đồng AI sinh câu** trên thanh công cụ: chọn lớp (4 – 12) → chương → tích các dạng cần thêm câu (lọc "chỉ dạng ít câu"), đặt loại (TN / Đúng-Sai / TLN / Tự luận), mức, số câu → bấm **Hội đồng soạn & duyệt → nhập kho**.

| Vai | Mặc định | Vì sao |
|---|---|---|
| ✍ Soạn câu | Gemini | nhanh, rẻ, tiếng Việt tốt, ngữ cảnh dài |
| 🔎 Giải độc lập | DeepSeek (`deepseek-reasoner`) | giải lại đề **đã xoá đáp án**, máy tự so đáp số với người soạn |
| 🧑‍🏫 Phản biện sư phạm | ChatGPT | đúng chương trình, đúng dạng/mức, phương án nhiễu, câu chữ, đủ dữ kiện |
| ✅ Tổng biên tập | Claude | chỉ sửa câu bị gắn cờ (lệch đáp án / phản biện chê), hoặc loại |

- Câu đã sửa được **giải lại**; vẫn lệch → loại. Sau đó vẫn qua bước biên dịch thử của `nhap_cau` như mọi câu khác.
- Câu nhập kho có dòng `% nguon: Hội đồng AI (Gemini soạn · DeepSeek giải · ChatGPT phản biện · Claude duyệt)`.
- Đổi vai: **⚙ Khoá AI…** → bảng *Phân vai Hội đồng AI* (lưu trong `ai_khoa.json`, mục `vai`). Thiếu hãng nào thì app tự dồn vai, cố để người giải và người phản biện khác người soạn. Chỉ có một hãng vẫn chạy được nhưng kém tác dụng.
- Cũng có ô **🧑‍⚖️ Hội đồng phản biện** ở *Ôn thi học kì → AI sinh câu* và *Phiếu bài học → Ngân hàng tự sinh* (cách AI).
- Mỗi câu tốn 3 – 4 lượt gọi AI; nhiều câu thì để máy chạy, theo dõi nhật kí.

## 🧬 Khuôn câu — một câu mẫu thành vô số câu song sinh có kiểm chứng
**Dùng ở đâu**
- Nút **🧬 Song sinh…** trên mỗi thẻ câu khi *Xem trước* (đề theo ma trận, phiếu bài học): chọn số câu giống mẫu và số câu nâng cao, rồi bấm **Sinh & nhập kho**.
- *Phiếu bài học → Ngân hàng tự sinh*: chọn cách **🧬 Khuôn câu** để mỗi dạng lấy một ví dụ mẫu, sinh câu song sinh rồi in phiếu theo mẫu.

**Cách làm việc**
1. AI (vai *Viết khuôn câu*, mặc định Claude, đổi được ở ⚙ Khoá AI → Phân vai) đọc câu mẫu và viết **một lần** một khuôn Python gồm: `tham_so` (bốc số) · `dap_an` (công thức) · `kiem` (tính lại bằng **cách khác hẳn**) · `viet` (đề, phương án, lời giải LaTeX) · `MAU` (bộ số của chính câu mẫu).
2. Máy chạy khuôn trong **hộp cách ly**: không mở file, không vào mạng, chỉ dùng math/fractions…; quá 45 giây thì dừng. Khuôn bị loại khi:
   - `dap_an` và `kiem` lệch nhau ở bất kì bộ số nào;
   - khuôn không tái tạo đúng đáp án câu mẫu;
   - phương án trùng nhau, hoặc đáp số trả lời ngắn quá 4 ô.

   Mỗi lần bị loại, máy gửi lỗi cụ thể cho AI sửa, tối đa 3 lần.
3. Khuôn đạt được lưu ở `du-lieu/khuon/<mã câu mẫu>.py` (đồng bộ qua git), lần sau sinh tiếp **không tốn lượt AI**. Thầy sửa tay được; tích **AI viết lại khuôn** để làm mới.
4. Câu sinh ra có các dòng `% mau: <mã>` (dùng cho phiếu theo mẫu), `% khuon: <mã>`, và với câu TN có thêm `% nhieu: B=quên chia 2; …` (lỗi sai sinh ra từng phương án nhiễu). Sau đó câu vẫn qua bước biên dịch thử của `nhap_cau`.


## 📚 Thư viện bài đã soạn (Phiếu học bài trên lớp)
- Trong hộp **📗 Phiếu học bài trên lớp**, dòng trên cùng: **📚 Mở thư viện · 💾 Lưu · ⎘ Lưu bản mới**.
  - **💾 Lưu**: lưu toàn bộ bài đang soạn (bài học, bài cũ + số câu, kết quả AI, kiến thức, các dạng, tuỳ chọn in) — đang sửa bài đã mở thì ghi đè đúng bản đó.
  - **⎘ Lưu bản mới**: giữ bản cũ, lưu thêm một bản (vd bản cho lớp khá, bản cho lớp yếu).
  - **🖨 Tạo phiếu…** cũng **tự lưu** vào thư viện, kèm thư mục đã xuất.
- **📚 Mở thư viện**: xếp **Lớp → Chương → Bài → các bản lưu**, có ô tìm (không dấu), lọc lớp, mục **🕘 Mở gần đây**. Mỗi bản: **✏️ Mở để sửa** (nạp lại đủ để sửa rồi xuất lại),
  **🌐 Trình chiếu** (mở lại trang Web đã xuất), **📂 Thư mục** (PDF / Beamer), **✎** đổi tên, **🗑** bỏ (dời vào `du-lieu/phieu-hoc-bai/_da_xoa/`, lấy lại được).
- Danh sách bài ở cột trái hiện nhãn **💾 n** cho bài đã có bản lưu. Dữ liệu nằm ở `du-lieu/phieu-hoc-bai/` (đồng bộ iCloud + GitHub); các "mẫu đã lưu" cũ được chép sang tự động.

### 🚪 Phiếu thoát cuối phiếu (Phiếu học bài trên lớp)
- Ô **🚪 Phiếu thoát cuối phiếu** (tích sẵn). Cuối trang 2 có đường cắt ✂ và khung **PHIẾU THOÁT (3 phút cuối giờ)**: Họ tên/Lớp,
  **3 câu** (Câu 1–2 trắc nghiệm khoanh chữ · Câu 3 trả lời ngắn 4 ô), dải **Trả lời** một dòng (Ⓐ Ⓑ Ⓒ Ⓓ / 4 ô) để thầy dò đáp án cả lớp trong 1–2 phút,
  **tự đánh giá** 3 mức (☐ hiểu, tự làm được · ☐ làm được, chưa chắc · ☐ chưa hiểu, cần giảng lại) và 1 dòng *Điều em còn băn khoăn*.
- Prompt AI có thêm mục `%%% PHIEU_THOAT` (3 câu chỉ về bài mới, mức N/H, nhiễu là lỗi hay gặp, đáp số ≤ 4 kí tự). Không có mục này (lấy từ kho) → máy rút 3 câu TN của bài mới trong ngân hàng.
- Lời giải PDF có mục **PHIẾU THOÁT — ĐÁP ÁN** (tô đáp án trên dải trả lời); Beamer có 1 slide phiếu thoát (bấm hiện đáp án); trình chiếu Web có các slide phiếu thoát bấm chọn chấm ngay.

### 🧾 Đề PDF kèm phiếu trả lời chấm camera
- Ô **🧾 Kèm phiếu trả lời chấm camera** có ở mọi nơi xuất đề PDF (Ma trận, Trộn từ file, Ôn thi HK, Xuất bộ đề, Đề in trên lớp khi đăng thi/bài giảng). Tích ở một nơi là mọi nơi cùng theo; app nhớ lựa chọn.
- Nửa trên trang 1 mỗi mã đề in **đúng mẫu phiếu ngang 20 · 6 · 6 của app Chấm Phiếu VTL** (4 ô vuông góc + vạch định hướng): phiếu ghi **tên kỳ thi · môn – lớp** đúng của đề (vd «Kiểm tra giữa kì I · TOÁN – Lớp 12»), **mã đề ghi và tô sẵn**, tiêu đề từng phần ghi đúng số câu của đề.
- Dưới phiếu **bỏ khối đầu đề** (Sở, Trường, họ tên, SBD, ô mã đề — đã có trên phiếu), chỉ còn các phần câu hỏi; chân trang vẫn ghi «Trang x/y – Mã đề …». Phần đề bắt đầu ở 16 cm, chừa khoảng trắng dưới phiếu để camera nhận đúng 4 ô vuông.
- Chỉ áp dụng khi đề có tối đa **20 câu TN · 6 câu Đúng/Sai · 6 câu trả lời ngắn** (vượt thì app báo và in đề như thường). Bản Lời giải và Leftnote không kèm phiếu.
- Chấm: mở Chấm Phiếu VTL, chụp nửa trên trang 1 (có lẫn phần đề phía dưới cũng được) — máy tự đọc mã đề, SBD, đáp án.

### 📚 Gộp các mã đề thành 1 file
- Trộn đề có biên dịch PDF: ngoài `De_101.pdf`, `LoiGiai_101.pdf`… app tạo thêm **`TatCa_De.pdf`** (mọi mã đề nối liền, in 1 lần) và **`TatCa_LoiGiai.pdf`** (cùng cách với bản tiết kiệm / làm bài nếu có).
- Có mã đề lẻ trang thì có thêm **`TatCa_De_In2Mat.pdf`**: chèn 1 trang trắng sau đề lẻ để **mỗi mã đề bắt đầu tờ mới khi in 2 mặt** (không bị đề sau in lên mặt sau đề trước).
- Biên dịch lại thư mục đề cũ cũng tạo các file gộp này.

### ⏱ Phiếu học bài 90 phút — 4 trang A4, hành trình 6 chặng
- Ô **Thời lượng** (mục 2): **45 phút · 2 trang** (như cũ) hoặc **90 phút · 4 trang (6 chặng)** — in 2 tờ A4 hai mặt. Chọn 90 phút thì hiện thêm ô **🔐 Mật thư**.
- Sáu chặng: **1 Khởi động** (bài cũ + bài toán mở đầu) · **2 Khám phá** (học sinh tự rút ra kiến thức qua 1–2 hoạt động có chỗ trống, rồi tự điền khung kiến thức) · **3 Dạng toán** (phương pháp, ví dụ mẫu, Em làm + bạn cùng bàn kiểm tra chéo) · **4 Thám tử bắt lỗi** (lời giải của bạn An có 1 lỗi) · **5 Đường đua** Đồng → Bạc → Vàng (6 câu trả lời ngắn, thi đua nhóm, mật thư tuỳ chọn) · **6 Vận dụng & tổng kết** (giải trọn bài toán mở đầu, sơ đồ ghi nhớ, về nhà + QR bài học online, phiếu thoát).
- Đầu trang 1 có **Bản đồ hành trình** để học sinh tô sao từng chặng. App tự ép đúng 4 trang như phiếu 2 trang.
- Prompt AI có thêm các mục `%%% KHAM_PHA`, `%%% BAT_LOI` (kèm `\baigiaisai{...}`), `%%% DUONG_DUA` (`%%% DONG` / `%%% BAC` / `%%% VANG`), `%%% MAT_THU: <6 chữ>`, `%%% VAN_DUNG`, `%%% TONG_KET`, `%%% VE_NHA`; chỗ học sinh tự điền viết `\dien{đáp án}`. Bấm Đọc, khung xem trước báo ✅/⚠️ từng chặng.
- **Mật thư**: mỗi đáp số đúng ứng với 1 chữ cái trong bảng mã (có đáp số nhiễu), ghép thành từ khoá. Hai câu trùng đáp số hoặc từ khoá sai độ dài thì app báo và dùng từ dự phòng / bỏ mật thư.
- **Lời giải PDF** = đáp án + **kịch bản tổ chức** từng chặng cho giáo viên.
- **Trình chiếu Web**: lộ trình 6 chặng, **đồng hồ đếm ngược** theo hoạt động (số lớn góc màn hình), **🏆 Điểm nhóm** (phím G; mặc định 4 nhóm, thêm/bớt, +1/+2/+3), bấm chỗ trống để lật đáp án, lật từng chữ mật thư. Beamer có đủ các chặng.

### 🗑 Xoá, chọn lại bài học
- Chọn bài xong, cạnh tên bài ở mục **2** có nút **🗑 Xoá, chọn lại bài**: bỏ bài đang soạn (bài học, bài cũ, dạng, nội dung AI đã dán) để chọn bài khác từ đầu. Có hỏi xác nhận; bản đã lưu trong 📚 Thư viện không mất.

### 🔗 Bài cũ có chủ đích + câu hỏi chuyển giao (mặc định bật)
- Ô **🔗 Câu hỏi chuyển giao sang bài mới** (tích sẵn). Prompt AI yêu cầu mỗi câu bài cũ ôn đúng **kiến thức nền mà bài mới dùng lại**, xếp từ nền tảng đến gần bài mới, nhiễu là lỗi sai hay gặp; lời giải ghi «→ Dùng ở bài mới: …».
- Ô **Mục đích** câu bài cũ (cạnh Nguồn): **🧱 Kiến thức nền cho bài mới** (mặc định) · **🔁 Củng cố kiến thức quan trọng đã học** (không cần liên quan bài mới, lời giải ghi «→ Ghi nhớ: …») · **⚖ Cả hai** (nửa củng cố trước, nửa kiến thức nền sau). Câu hỏi chuyển giao có ở cả 3 lựa chọn.
- Chưa chọn bài cũ (nguồn AI): AI **tự chọn 3 câu** theo mục đích đã chọn (nền: kiến thức bài mới cần; củng cố: kiến thức quan trọng của các bài liền trước).
- Mục `%%% CHUYEN_GIAO`: 1 tình huống ngắn — học sinh làm được bước đầu bằng kiến thức cũ nhưng vướng đúng chỗ bài mới giải quyết. Phiếu in có khung **«Bài toán mở đầu»** ngay sau bài cũ, lời dẫn tự nhiên «Xét bài toán thực tế sau, em hãy thử giải quyết.» và 2 dòng «Cách giải quyết của em»; Lời giải có **Gợi ý dẫn dắt** cho GV; Beamer và Web có 1 slide, bấm hiện gợi ý.

### 📄 Phiếu học bài luôn đúng 2 trang A4
- PDF học sinh **luôn ra đúng 2 trang A4** (in 1 tờ 2 mặt): app tự chỉnh mật độ, số dòng kẻ, chỗ ngắt trang.
- Nội dung quá dài: app **thu nhỏ đều** cả phiếu cho vừa 2 trang (nhật ký ghi "↘ Thu nhỏ đều …%"); dưới 77% thì app cảnh báo — nên bớt dạng/bớt câu bài cũ cho chữ dễ đọc.
- Nội dung ngắn: phần trống tự thành **dòng kẻ ghi chép**, phiếu thoát luôn nằm sát chân trang 2.

### 🌐 Bài học trình chiếu lên web cùng lúc với phiếu
- Ô chọn cạnh nút **🖨 Tạo Phiếu…**: **🌐 Đăng lên web · HS khối xem (QR trên phiếu)** (mặc định — học sinh quét mã QR trên phiếu 90 phút, đăng nhập **tài khoản học sinh** là mở được bài) · **🌐 Đăng lên web · chỉ GV** (phiếu không in QR, vì học sinh không mở được) · **Không đăng web**. App nhớ lựa chọn lần trước.
- Bài đã đăng ở chế độ chỉ GV mà muốn học sinh xem: 🌐 Thi trực tuyến → bài đó → **Cho HS xem**.
- **Phiếu 90 phút** (có mã QR): ô đăng web tự khoá ở **HS khối xem** — bấm Tạo phiếu là bài học tự đăng lên web song song với mã QR in trên phiếu (link QR và link đăng luôn trùng nhau, kể cả tên bài dài).
- Bấm Tạo phiếu: trình chiếu HTML của bài được đưa lên trang thi trực tuyến, link cố định `…/bai-giang/bai-hoc-<lớp>-<tên-bài>/`, nằm trong Thư viện bài giảng theo Khối → Chương → Bài. Tạo lại cùng bài thì cập nhật đúng link cũ.
- Hộp kết quả có nút **🔗 Chép link bài học online** và **📱 QR bài học** để chiếu cho cả lớp quét.
- Đăng lỗi (mất mạng, hết đăng nhập Cloudflare): bài vẫn nằm sẵn trong thư viện, sửa lỗi rồi bấm **🌐 Thi trực tuyến → Đăng lại tất cả**.


## Lớp học trực tiếp (bài giảng slide trên web)
- Mở bài giảng đã đăng (/bai-giang/...) bằng tài khoản giáo viên → nút «🎓 Dạy trực tiếp» → có mã lớp 6 số, liên kết và QR.
- Học sinh đăng nhập, mở liên kết `...?live=<mã>`: chỉ xem đúng slide thầy chiếu và chọn đáp án A–D.
- Thầy: «Mở câu hỏi» (đặt giờ, đáp án đúng) → thống kê cột trực tiếp → hết giờ «Công bố đáp án» → gõ «Sửa bài trực tiếp» (ghi chú học sinh thấy ngay).
- «📊 Tổng kết»: thống kê từng câu, câu sai nhiều, học sinh làm tốt/cần hỗ trợ; «Chữa lại các câu sai nhiều» chiếu lần lượt; In/PDF, CSV, Lưu vào hệ thống, Kết thúc buổi học.
- Sau khi cập nhật mã: bấm «Đăng lại tất cả» để đưa worker, functions và live.js lên Cloudflare.
- Lưu ý: đáp án nằm sẵn trong mã trang bài giảng nên em rành kỹ thuật có thể xem trước; phù hợp dạy trên lớp, không dùng thi.
- Điểm danh: khi bấm «Dạy trực tiếp» thầy chọn lớp (có thể nhiều lớp hoặc bỏ qua); mục «Điểm danh» trong bảng bên phải cho biết có mặt/vắng, đổi lớp giữa buổi được. Em nào chuyển tab/tắt màn hình hiện 👀 và đếm số lần rời màn hình.
- Tổng kết có: sĩ số, có mặt, vắng, thời gian buổi học, mỗi em vào lúc nào/ra lúc nào/học bao nhiêu phút, số lần rời màn hình; CSV có cả em vắng. Em xem kết quả cuối buổi thấy số phút mình đã học.

### Nâng cấp lớp học trực tiếp (đếm giờ, xếp hạng, nhắc, hỏi đáp, vẽ, báo cáo)

- **Đúng lớp, đúng buổi:** khi bấm «Dạy trực tiếp» thầy chọn lớp; chỉ học sinh của lớp đó vào được (tắt bằng ô «Chỉ học sinh lớp … được vào»). Học sinh mở bài giảng đúng lớp đang học sẽ được tự đưa vào buổi (bấm «Ở lại ôn tập» nếu muốn tự học, hoặc thêm `?ontap=1`).
- **Đếm giờ + xếp hạng nhẹ:** thanh thời gian và tiếng bíp 3 giây cuối; đúng được 100 điểm + tối đa 50 điểm tốc độ. Học sinh thấy hạng của mình và top 5; thầy bấm «Chiếu lên màn hình» để hiện top 5 cho cả lớp.
- **Phát hiện lơ là:** mục «Cần nhắc» liệt kê em rời màn hình quá 20 giây hoặc bỏ 3 câu liền; bấm tên để nhắc riêng hoặc «Nhắc tất cả» (rung + bíp).
- **Đăng ký trả lời:** học sinh bấm ✋ hoặc 💬 hỏi thầy; thầy thấy «Hộp câu hỏi», bấm Chọn (em được mời), Hiện (chiếu câu hỏi cho cả lớp), Xong.
- **Vẽ lên bài giảng:** phím P hoặc nút ✏️ Vẽ (bút, dạ quang, con trỏ đỏ, xoá); nét vẽ hiện ngay trên máy học sinh, học sinh vào muộn vẫn thấy; đổi slide thì tự xoá.
- **Báo cáo nhiều buổi:** nút «📈 Báo cáo nhiều buổi» (chuyên cần, phút học, % đúng, rời màn hình, điểm xếp hạng theo từng em). Buổi được lưu khi thầy «Kết thúc buổi học»; em vắng cũng được ghi. Cần «Đăng lại tất cả» để tạo bảng mới trên máy chủ.

## Giải bài tập SGK — trình chiếu trên lớp (câu hình và nâng cao)
- Soạn: dùng câu lệnh `prompt-ai/prompt_giai_sgk_trinh_chieu.md` (hoặc nút «📋 Câu lệnh AI» trong hộp Đăng bài giảng → «📐 Giải bài SGK») cho AI kèm ảnh bài tập SGK → nhận JSON.
- Đăng: dán JSON (hoặc chọn file .json) → «👁 Xem thử» → «Đăng bài giảng». Máy báo rõ nếu JSON thiếu điểm/bước; file mẫu: `prompt-ai/mau_giai_sgk.json`.
- Đại số – Giải tích: Giả thiết, Kết luận, hướng giải hiện từng bước (màu), Đáp số. Hình không gian: hình SVG chiếm 2/3 màn hình, hiện từng bước (nét đậm, màu theo bước, nét khuất đứt), chỉ hiện đáp số; phím **H** ẩn hình để xem hướng giải; Space = bước tiếp, ← = bước lại.
- Dùng được trong «Lớp học trực tiếp»: học sinh thấy đúng bước vẽ và trạng thái ẩn/hiện hình thầy đang chiếu. Cần «Đăng lại tất cả» để cập nhật máy chủ.
- Soạn bằng AI từ ảnh/PDF: «🤖 AI soạn từ ảnh/PDF» dùng khoá API đã nhập (Gemini, ChatGPT hoặc Claude đọc được ảnh; DeepSeek thì không). Muốn dùng AI ngoài: «📋 Chép câu lệnh».
- Xem trước từng câu: mục «3. Xem trước từng câu» — 👁 xem riêng câu, ✏ sửa riêng câu sai (AI sửa tự động hoặc chép câu lệnh → dán JSON câu đã sửa → «Thay đúng câu này»). Chỉ thay đúng câu đó, các câu khác giữ nguyên.
- Lưu bài: «💾 Lưu bài» (và tự lưu khi Đăng) vào `du-lieu/giai_sgk/`; «📂 Bài đã lưu» mở lại sửa tiếp, đăng lại tick «Thay bản cũ» để giữ link cũ. Mỗi lần lưu giữ bản cũ ở `_cu/`, xoá chỉ chuyển vào `_da_xoa/`.

## ✍️ Luyện tập tự luận (menu Dạy học)
Mỗi câu có thêm gợi ý (Yếu in đủ, TB 1 gợi ý), lỗi hay gặp và rubric chấm (in trong file đáp án); xuất nhiều phiên bản theo mức cùng lúc; trong kho đánh dấu "HS hay sai" rồi bấm "Phiếu ôn 5 câu sai" (ôn cách quãng). Nguồn đề: chọn theo bài (AI sinh) · gõ lại đề kèm TikZ/ảnh/PDF · lấy từ kho riêng. Chọn mức học sinh (Yếu/TB/Khá/Giỏi) và kiểu dòng kẻ (tự tính theo mức × số bước giải, cố định, hoặc không kẻ). Chép prompt → AI trả JSON → dán khung → xem trước, xoá câu không ưng → Tạo PDF (lề hẹp tiết kiệm giấy, có đáp án riêng nếu chọn) → PDF nằm ở `de-da-ra/Luyện tập tự luận/`. "Lưu vào kho riêng" ghi `du-lieu/tu_luan/kho.json` (không trùng câu). Code: `scripts/tu_luan.py`, prompt: `prompt-ai/prompt_tu_luan.md`.
Phiếu tự luận còn có: khung "Kiến thức trọng tâm" (AI sinh, xem trước/xoá từng ý), chọn Đúng 2 / 4 trang A4 (tự thu nhỏ chữ và dòng kẻ cho vừa, thiếu thì thêm trang dòng kẻ), cỡ chữ 8–12pt, bài song song, dòng kẻ giữa.

### Lời giải + mã QR (Luyện tập tự luận)
Tích "Tạo file Lời giải" → ra file `… - Lời giải.pdf` cho học sinh (đáp số, lời giải, lỗi hay gặp; không có thang chấm). Tích "In mã QR" → QR ở góc phải đầu phiếu, trỏ tới link thầy dán (mặc định: thư mục Drive; nên đặt thư mục ở chế độ **Người xem**). Tự động đẩy lên Drive: dán `scripts/apps_script_loi_giai.gs` vào script.google.com, triển khai "Ứng dụng web" (chạy với tư cách tôi, bất kỳ ai truy cập), dán URL `/exec` + mật khẩu vào menu → app đẩy file lời giải lên thư mục và in QR trỏ đúng file đó (file được đặt chỉ-xem).

## ⭐ Yêu thích & gộp đề cương luyện tập (tự luận)
- Chỉnh phiếu xong (số dòng từng câu, cỡ chữ, số trang…) → **⭐ Lưu yêu thích**. Lưu cả đề lẫn mọi lựa chọn, ở `du-lieu/tu_luan/yeu_thich/`.
- **📚 Yêu thích / Gộp đề cương**: ✏️ Mở sửa lại, 🗑 Xoá; tích chọn các phiếu (thứ tự tích = thứ tự trong đề cương) → nhập tiêu đề, tên thầy, trường, năm học → **Gộp**.
- Đề cương có bìa khung viền (hoặc bìa đơn giản/không bìa), mục lục kèm số trang, chân trang “Giáo viên: tên thầy” + số trang liên tục; tuỳ chọn gộp thêm quyển Lời giải. File lưu ở `de-da-ra/Luyện tập tự luận/Đề cương/`.

## Bộ cài .exe cho Windows
`Cai dat Ngan hang Toan (Windows).exe` (thư mục gốc kho) = bản đóng gói của `Cai dat tren Windows.bat`: nhấp đúp là cài git, Python, MiKTeX, tải ngân hàng, tạo lối tắt Desktop. Đặt file `SaoLuu_NganHang_*.zip` (và thư mục `bi_mat`) cạnh file .exe. File chưa ký số nên Windows có thể cảnh báo: bấm “Thông tin thêm → Vẫn chạy”. Sửa file .bat xong thì chạy lại `python3 scripts/dong_goi_exe/tao_exe.py` (cần `pip install ziglang`) để tạo lại .exe.

## ⏱ Kiểm tra đầu giờ · ✅ Củng cố bài học
Hai menu mới cạnh «📚 Ôn thi lý thuyết», dùng chung hộp và các bước: chọn bài → 📝 Tạo prompt (hoặc ⚡ nhờ AI qua API) → dán kết quả → 📥 Đọc kết quả → 🔀 Trộn nhiều mã đề (PDF đề, lời giải, **Beamer**, đáp án Excel, Word K12Online). Có lưu / mở mẫu riêng cho từng menu.
- **⏱ Kiểm tra đầu giờ** (10 hoặc 15 phút, học sinh đại trà): mỗi **bài cũ** nhập số câu *kiến thức trọng tâm* + số câu *vận dụng thực tế*; chọn **một bài mới** (đổi “bài cũ” thành “bài mới”) cho 2 câu *tìm hiểu bài*. Báo ⚠ khi quá nhiều câu cho thời gian (10 phút ≤ 8 câu, 15 phút ≤ 12 câu).
- **✅ Củng cố bài học**: chọn **một bài** hoặc **gộp nhiều bài** (tối đa 12, được khác lớp; sửa số câu từng bài hoặc bấm ⚖ Chia đều), 10–40 câu = lý thuyết trọng tâm + thực hành các dạng + vận dụng thực tế (mặc định 3-4-3 và 4-6-5, sửa được). Câu xếp dễ → khó, trộn đề giữ thứ tự câu.
Mã nguồn: `scripts/kt_dau_gio.py`.
- **Beamer gọn**: khi trộn đề, mặc định chỉ xuất Beamer (trắng + xanh) cho **mã đề đầu tiên** (vd 101). Muốn xuất cho mọi mã đề thì tick «Beamer cho mọi mã đề» trong hộp Trộn đề.
- **Bản PDF (hộp Trộn đề)**: chọn MỘT bản cho đề và lời giải của mọi mã đề. *🖨 A4 – chữ 14*: bố cục đề thường, in giấy. *📱 Điện thoại*: trang dọc 9,5×17 cm, một cột, phương án xếp dọc, chữ nhỏ/vừa/to, không gộp TatCa. Kiểm tra đầu giờ và Củng cố bài học chỉ có hai bản này và máy nhớ lựa chọn; các menu khác có thêm *A4 – cỡ chữ ở ô trên* (12/11/10). Tên file như nhau: `De_101.pdf`, `LoiGiai_101.pdf`. Cỡ chữ Word vẫn theo ô Cỡ chữ.

- **📽 Beamer cho phiếu luyện tập tự luận**: trong hộp ✍️ Luyện tập tự luận có ô «Beamer trình chiếu». *Kiến thức trọng tâm*: slide tiêu đề + các ý kiến thức, bấm hiện từng ý. *Từng câu*: mỗi câu một slide, 1/3 phía trên là đề (tự co cho vừa khung, hình đặt bên phải), 2/3 phía dưới là bảng đen/xanh/trắng để viết phấn; tick «kèm slide lời giải» để thêm slide lời giải sau mỗi câu. Bấm 📄 Tạo PDF là ra thêm `… - Beamer kiến thức.pdf`, `… - Beamer từng câu.pdf`.

- **🗑 Dọn rác (chỉ giữ ⭐)**: trong 🗂 Thư mục đề, nút «Dọn rác» chuyển MỌI bộ chưa ghim ⭐ vào `de-da-ra/_cu/_don_rac_<giờ>/` (giữ nguyên cấu trúc, không xoá hẳn; hỏi xác nhận kèm số bộ và dung lượng). Muốn lấy lại thì kéo thư mục ra bằng Finder. Muốn giữ bộ nào thì bấm ☆ trước.
  → Cập nhật: tick cả «Phần kiến thức trọng tâm» và «Từng câu» thì ra MỘT file `… - Beamer trình chiếu.pdf` (tiêu đề → kiến thức → từng câu).
- **👩‍🏫 PDF giáo viên (phiếu tự luận)**: tick «Tạo file giáo viên» → thêm `… - Giáo viên.pdf`: mỗi câu có nhận xét bài, lời giải, lỗi hay gặp, hướng dẫn mở rộng, các câu hỏi khác cùng dạng (có đáp số). Tick TRƯỚC khi chép prompt / cho AI soạn thì AI viết luôn; phiếu cũ thì bấm «🤖 AI bổ sung…» hoặc «📋 Chép prompt bổ sung» (dán khối `bo_sung` trả về vào khung mục 3 → Nhập). Đáp số do AI viết: đọc lại trước khi dùng.
- **Phiếu học sinh mặc định ép vừa 2 trang A4**: bớt dòng kẻ trước, giảm cỡ chữ sau (11 → 8pt); quá nhiều câu thì bỏ gợi ý, thu hình và bớt cả số dòng nhập tay (có báo). Chọn «Tự do» nếu không muốn ép.
- **Beamer lời giải vắn tắt**: slide lời giải dùng khoá `giai_tat` (mỗi bước một dòng, ghi tắt như viết bảng); câu chưa có thì dùng lời giải thường và có báo.
- **📘 Phiếu ví dụ mẫu (TB – khá)** (menu Dạy học, `scripts/vi_du_mau.py`): kiến thức trọng tâm ở đầu; mỗi dạng một hàng 2 cột song song: trái = ví dụ mẫu có lời giải B1, B2…, phải = 3 câu tương tự có dòng chấm. Luôn vừa 2 trang A4: app đo chiều cao từng khối, chọn cỡ chữ lớn nhất mà vừa, phần giấy thừa chia thành dòng viết. Nên để 3–4 dạng. Ra `de-da-ra/Phiếu ví dụ mẫu/` (phiếu + đáp án). «💾 Lưu mẫu» cất ở `du-lieu/tu_luan/vi_du_mau/`, bỏ mẫu thì dời vào `_cu/`.
  → Hai mức: *Trung bình – khá*, *Khá – giỏi* (vận dụng – vận dụng cao, có tham số / phối hợp kiến thức). Hai nguồn: *AI soạn theo bài* hoặc *📎 Bắt buộc lấy từ tài liệu (PDF / ảnh)*: mọi câu phải có thật trong tài liệu, chép đúng số liệu, ghi trang / số câu; thiếu thì để thiếu và báo ở «AI lưu ý về tài liệu». Câu không ghi nguồn bị đánh dấu ⚠. Cần khoá Gemini, ChatGPT hoặc Claude (DeepSeek không đọc được tệp).
  → Bỏ tích «In dòng kẻ làm bài» ở mục 4: không in dòng chấm, để giấy trắng cho học sinh viết (vẫn 2 trang; máy nhớ lựa chọn).
  → Giúp tự học (mục 4): «Đáp số in ngược cuối phiếu» (mặc định bật) và «Mã QR xem lời giải đầy đủ»: tạo thêm `… - Lời giải.pdf` khổ điện thoại + mã QR ở đầu phiếu. Dùng chung link / Apps Script / thư mục Drive với hộp Luyện tập tự luận. Không có Apps Script và không có thư mục đồng bộ thì phải tự tải file Lời giải lên Drive. «Xem trước» không đẩy gì lên Drive.
  → Có lớp 8, 9 (chương / bài theo `toan8_kntt.json`, `toan9_kntt.json`): prompt giới hạn đúng kiến thức THCS (vd lớp 8 không dùng hệ phương trình, lớp 9 không dùng kí hiệu khoảng / đoạn), bài hình ghi căn cứ từng bước. Lấy từ tài liệu cũng nên chọn đúng lớp để áp giới hạn này.

## Chuyên đề học tập Toán 10, 11 (Kết nối tri thức)
- Danh mục: `du-lieu/toan10_chuyende_kntt.json` (3 chuyên đề, Bài 1–8), `du-lieu/toan11_chuyende_kntt.json` (3 chuyên đề, Bài 1–12). Sửa / thêm dạng ở CUỐI danh sách rồi chạy `python3 scripts/them_thcs.py` và `python3 scripts/lap_chi_muc.py`.
- Số bài trên ứng dụng theo sách (`so_sgk`); số bài trong MÃ giữ như cũ vì kho đã có câu: `0C2?1` = Bài 3, `0C2?2` = Bài 4, `0C3?1…4` = Bài 5–8, `1C1?4` và `1C1?5` = Bài 4, `1C1?8` = Bài 5, `1C2?1…3` = Bài 8–10, `1C3?1…2` = Bài 11–12.
- Ôn tập cuối chuyên đề: tích cả chuyên đề. Câu conic và nhị thức mức SGK vẫn ở `0H9?5` và `0D8?3`.
- Bộ câu khởi đầu (63 câu) chờ nhập: `ai-nhap/2026-12-23_10-11_chuyen_de_kntt.tex`.
