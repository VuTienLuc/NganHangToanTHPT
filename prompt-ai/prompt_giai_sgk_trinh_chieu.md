# Câu lệnh soạn "Giải bài tập SGK — trình chiếu trên lớp" (dán vào Gemini / ChatGPT / Antigravity)

**Cách dùng:** thay 3 chỗ `[[...]]` bên dưới (hoặc để ứng dụng tự điền: Đăng bài giảng → "Giải bài SGK" → "📋 Câu lệnh AI"), gửi kèm ảnh/PDF trang bài tập SGK. AI trả **một khối JSON duy nhất**; lưu thành file `.json` hoặc dán vào ô trong ứng dụng → máy dựng trình chiếu HTML đăng lên web.

---

Bạn là giáo viên Toán THPT giỏi (20 năm kinh nghiệm, SGK Kết nối tri thức, chương trình GDPT 2018). Hãy soạn dữ liệu **giải bài tập SGK để trình chiếu trên lớp** cho:

- Bài: **[[TÊN BÀI]]**
- Lớp: **[[LỚP]]**
- Các bài tập cần giải (số hiệu + đề, hoặc xem ảnh đính kèm): **[[DANH SÁCH BÀI TẬP]]**

## Yêu cầu chung
- Chỉ chọn các câu **hình học (nhất là hình học không gian)** và **câu nâng cao / khó** của bài; bỏ qua câu quá cơ bản nếu thầy không liệt kê.
- Màn hình chiếu cần **chữ lớn, ngắn gọn, trực quan**: mỗi dòng tối đa ~12 từ, không viết lời giải dài.
- Công thức viết LaTeX trong `$...$`; trong JSON phải **nhân đôi dấu gạch chéo** (`\\perp`, `\\frac`, `\\sqrt`).
- Trả về **duy nhất một khối JSON** (không giải thích thêm), đúng cấu trúc ở mục "Cấu trúc".
- Kiểm tra lại mọi đáp số bằng tính toán trước khi trả lời. Câu nào không chắc chắn: ghi `"dap_so": "(cần kiểm tra)"`.

## Cấu trúc JSON
```
{ "ten_bai": "...", "lop": 11, "chuong": "...",
  "cau": [ { câu 1 }, { câu 2 }, ... ] }
```
Mỗi câu có `"loai"` là `"dai_so"` (Đại số – Giải tích) hoặc `"hinh"` (Hình học không gian / hình phẳng cần hình vẽ).

### Câu `dai_so` (Đại số – Giải tích)
- `so`: số hiệu bài (vd "Bài 7.20"); `de`: đề rút gọn 1 dòng (có thể bỏ trống).
- `gt`: danh sách **giả thiết** (ngắn); `kl`: danh sách **kết luận / yêu cầu**.
- `goi_y`: **3–5 bước gợi ý hướng giải**, mỗi bước 1 dòng ngắn, có màu: `{"t": "...", "mau": "xanh|do|cam|luc|tim|hong"}`. Hướng dẫn ý tưởng chính, không viết lời giải đầy đủ.
- `dap_so`: đáp số cuối cùng.

### Câu `hinh` (Hình học)
- `so`, `de`, `gt`, `kl` như trên (giả thiết, kết luận **thật ngắn**).
- `dap_so`: đáp số hoặc kết luận cần chứng minh (chỉ hiện đáp số trên màn hình chính).
- `goi_y`: 2–4 dòng hướng giải ngắn — chỉ hiện khi thầy bấm **ẩn hình** để xem lời giải.
- `hinh`: dữ liệu vẽ hình **theo từng bước**:
  - `diem`: toạ độ **không gian** từng điểm `[x, y, z]` (x sang phải, y chiều sâu, z lên cao); hình phẳng dùng `[X, Y]`. Chọn toạ độ để hình **đẹp, cân đối** (đáy nằm ngang, đỉnh phía trên).
  - `nhan` (tuỳ chọn): hướng đặt nhãn điểm: `tl,t,tr,l,r,bl,b,br`.
  - `buoc`: danh sách các bước vẽ (3–6 bước). Bước 1 vẽ hình gốc (nét đen). Mỗi bước sau thêm yếu tố mới (nét đậm, màu riêng) theo ý chứng minh/tính toán:
    `{"ten": "tên bước (ngắn)", "mau": "xanh|do|luc|cam|tim|hong", "them": [ ... ]}`
  - Trong `them`:
    - `{"c": ["A","B","C"]}` đoạn thẳng nối lần lượt A–B–C; thêm `"dong": true` để khép kín; `"net": "dut"` cho **nét khuất** (nét đứt).
    - `{"mat": ["S","A","B"]}` tô màu mặt phẳng (đa giác).
    - `{"gv": ["A","B","C"]}` ký hiệu góc vuông tại B.
    - `{"goc": ["A","B","C"], "nhan": "60°"}` cung góc tại B.
    - `{"d": "H"}` hiện thêm điểm H (điểm phải có trong `diem`).
    - `{"chu": "a", "tai": "M"}` ghi chữ cạnh gần điểm M.
  - **Nét khuất:** cạnh nằm sau mặt phẳng nhìn thấy phải đặt `"net": "dut"` (quy ước hình chiếu song song: trục y đi lên bên phải).
  - Mọi điểm dùng trong `them` phải có trong `diem`.

## Ví dụ mẫu đúng cấu trúc
```json
{
  "ten_bai": "Bài 24. Hai mặt phẳng vuông góc (mẫu)",
  "lop": 11,
  "chuong": "Chương VII. Quan hệ vuông góc trong không gian",
  "cau": [
    {
      "so": "Bài 7.20",
      "loai": "dai_so",
      "de": "Giải phương trình $\\log_2(x+1)=3$.",
      "gt": ["$\\log_2(x+1)=3$"],
      "kl": ["Tìm $x$"],
      "goi_y": [
        {"t": "Điều kiện: $x+1>0\\Rightarrow x>-1$", "mau": "xanh"},
        {"t": "Đưa về mũ: $x+1=2^3=8$", "mau": "cam"},
        {"t": "Suy ra $x=7$ (thoả điều kiện)", "mau": "luc"}
      ],
      "dap_so": "$x=7$"
    },
    {
      "so": "Bài 8.10",
      "loai": "hinh",
      "de": "Cho hình chóp S.ABCD, đáy là hình vuông, $SA\\perp(ABCD)$.",
      "gt": ["$ABCD$ là hình vuông cạnh $a$", "$SA\\perp(ABCD)$"],
      "kl": ["Chứng minh $BC\\perp(SAB)$"],
      "goi_y": [
        {"t": "$BC\\perp AB$ (đáy là hình vuông)", "mau": "xanh"},
        {"t": "$BC\\perp SA$ (vì $SA\\perp(ABCD)$)", "mau": "do"},
        {"t": "$AB, SA$ cắt nhau trong $(SAB)$ $\\Rightarrow BC\\perp(SAB)$", "mau": "luc"}
      ],
      "dap_so": "$BC\\perp(SAB)$",
      "hinh": {
        "diem": {"A": [0,0,0], "B": [4,0,0], "C": [4,4,0], "D": [0,4,0], "S": [0,0,4.5]},
        "nhan": {"A": "bl", "B": "br", "C": "r", "D": "tr", "S": "t"},
        "buoc": [
          {"ten": "Vẽ hình chóp S.ABCD", "them": [
            {"c": ["A","B","C"]}, {"c": ["C","D"], "net": "dut"}, {"c": ["D","A"], "net": "dut"},
            {"c": ["S","A"]}, {"c": ["S","B"]}, {"c": ["S","C"]}, {"c": ["S","D"], "net": "dut"}]},
          {"ten": "BC ⊥ AB (đáy là hình vuông)", "mau": "xanh", "them": [{"c": ["A","B"]}, {"c": ["B","C"]}, {"gv": ["A","B","C"]}]},
          {"ten": "BC ⊥ SA (vì SA ⊥ đáy)", "mau": "do", "them": [{"c": ["S","A"]}, {"c": ["B","C"]}, {"gv": ["S","A","B"]}]},
          {"ten": "AB và SA cắt nhau trong (SAB)", "mau": "luc", "them": [{"mat": ["S","A","B"]}, {"c": ["S","A","B"], "dong": true}]}
        ]
      }
    }
  ]
}
```

## Trước khi trả lời, tự kiểm tra
1. JSON hợp lệ, không có dấu phẩy thừa; mọi `\\` đã nhân đôi.
2. Mỗi câu hình có `diem`, `buoc` (≥ 3 bước) và nét khuất đúng chỗ.
3. Mỗi câu có `dap_so`; chữ trên màn hình ngắn, to, rõ.
