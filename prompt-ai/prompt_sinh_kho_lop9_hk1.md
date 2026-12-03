# Lệnh cho Antigravity — sinh câu hỏi cho ngân hàng ôn thi cuối HK I Toán 9

Dán nguyên khối dưới đây vào Antigravity (mở đúng thư mục NganHangCaNhan).

---

Em đọc `AGENTS.md`, `mau_cau_moi.tex` và `.agents/workflows/nhap-kho.md` trước. Nhiệm vụ: soạn câu hỏi **TỰ LUẬN lớp 9** để ngân hàng đủ ra đề ôn thi cuối HK I theo ma trận mới (Phụ lục 5): 10 câu tự luận, 1 NB · 6 TH · 2 VD · 1 VDC, chương trình Toán 9 KNTT (Chương III căn thức, IV hệ thức lượng, V đường tròn, và Chương I, II phần đã học).

## Quy tắc chung
- Mỗi câu một khối `\begin{bt}%[<mã dạng>] … \loigiai{…} \end{bt}` (môi trường `bt`, không `\choice`, không `\shortans`). Ý nhỏ dùng `\begin{enumerate}[a)] \item … \end{enumerate}`.
- Mã dạng: thay dấu `?` bằng chữ mức N/H/V/C, ví dụ `9D3?9-1` mức TH viết `%[9D3H9-1]`. Mã nằm đúng bảng dưới; cần tra thêm: `python3 scripts/tra_dang.py "<từ khoá>"`.
- Mỗi câu có lời giải đầy đủ từng bước, số liệu và đáp số tính lại bằng `python3 -c` (không tính nhẩm). Đáp số đẹp, số liệu thực tế hợp lý.
- Câu hình học cần hình thì vẽ TikZ gọn; tên điểm, hình, số liệu khác nhau giữa các câu. Không chép đề nguồn có bản quyền, tự soạn mới.
- Mỗi dạng phải **đa dạng**: đổi bối cảnh, số liệu, cách hỏi, mức khó trong cùng mức; không hai câu na ná nhau.
- Trước khi soạn, kiểm tra kho hiện có của dạng (`python3 scripts/tra_dang.py`) và **chỉ soạn bù phần thiếu** so với số lượng bên dưới. Không sửa tay thư mục `cau-hoi/` (quy tắc 7): chỉ nhập bằng `nhap_cau.py`.
- Câu nào không biên dịch được hoặc chưa chắc đúng thì bỏ, không nhập.

## Bảng cần có (số câu tối thiểu mỗi dạng, đã tính cả câu sẵn trong kho)
| Câu | Mức | Mã dạng (số câu mỗi dạng) | Nội dung |
|---|---|---|---|
| 1 | H | 9D3H7-4 (6), 9D3H8-3 (6), 9D3H9-1 (6), 9D3H9-2 (6), 9D3H9-3 (8) | Tính, rút gọn biểu thức chứa căn bậc hai; đưa thừa số, khử mẫu, trục căn thức |
| 2a | N | 9D2N4-1 (10) | Phương trình tích dạng (ax+b)(cx+d)=0, có cả dạng cần phân tích thành nhân tử |
| 2b | H | 9D2H4-2 (10) | Phương trình chứa ẩn ở mẫu: ĐKXĐ, quy đồng, đối chiếu nghiệm |
| 2c | H | 9D2H6-2 (8), 9D2H6-3 (8) | Giải bất phương trình bậc nhất một ẩn, có biểu diễn tập nghiệm trên trục số |
| 3 | H | 9H4H12-3 (8), 9H4H12-2 (8), 9H4H11-1 (8) | Thực tiễn dùng tỉ số lượng giác: chiều cao, khoảng cách, góc dốc; làm tròn theo yêu cầu |
| 4a | H | 9H5H15-1 (8), 9H5H15-2 (8), 9H5H15-3 (8) | Viết biểu thức thu gọn diện tích, chu vi: hình chữ nhật hoặc hình vuông kết hợp nửa hình tròn, hình quạt tròn (cạnh chứa x) |
| 4b | C | 9H5C15-3 (8), 9H5C15-2 (6) | Tìm x thỏa điều kiện (diện tích, chu vi cho trước), hoặc tính giá trị biểu thức khi cho x, y; vành khuyên, quạt tròn |
| 5 | V | 9D1V3-1 (8), 9D1V3-2 (8), 9D1V3-3 (6), 9D1V3-4 (8), 9D2V4-3 (8) | Giải bài toán bằng cách lập hệ phương trình hoặc phương trình chứa ẩn ở mẫu (chuyển động, làm chung công việc, số và chữ số, thực tế) |
| 6a | H | 9H5H16-3 (8), 9H5H16-2 (8), 9H5H13-3 (8), 9H5H14-1 (8) | Hình học: chứng minh vuông góc, song song, bằng nhau, điểm cùng thuộc đường tròn, tính chất hai tiếp tuyến cắt nhau |
| 6b | V | 9H5V16-2 (6), 9H5V16-3 (6), 9H5V17-2 (6), 9H5V14-2 (6) | Tiếp tuyến: bài toán không quen thuộc, tính độ dài, chu vi, diện tích |

Câu 6 là bài hình có hai ý a, b nối tiếp trong cùng một hình: soạn ý a (6a) và ý b (6b) cùng đề gốc, ghi chung dòng `% nguon: tự soạn – Câu 6 nhóm <số>` để dễ ghép. Câu 4 tương tự (4a, 4b cùng hình).

## Cách làm (mỗi lượt khoảng 20 câu, theo thứ tự bảng)
1. Soạn vào `ai-nhap/YYYY-MM-DD_9_<tên nhóm>.tex` (ví dụ `2026-12-03_9_cau1_can_thuc.tex`).
2. `python3 scripts/kiem_tra_ai.py <file>` tới khi 0 câu LỖI (tối đa 3 vòng).
3. `python3 scripts/nhap_cau.py <file> --thu`, đọc báo cáo, tóm tắt cho thầy: số câu mới, số trùng, câu lỗi biên dịch bị loại, cảnh báo mã dạng.
4. **Dừng hỏi thầy xác nhận**, thầy đồng ý mới chạy `python3 scripts/nhap_cau.py <file>`.
5. Chuyển file sang `ai-nhap/da-nhap/`, `git add -A cau-hoi ai-nhap` rồi commit. Không `git push`, đưa lệnh cho thầy.
6. Xong cả bảng: báo thầy mở app, bấm Cập nhật kho, vào Ôn thi học kì, chọn Lớp 9 và xem cột «Kho» của 10 dòng đều hiện «đủ».
