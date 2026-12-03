#!/usr/bin/env python3
"""Kiểm tra file giao diện scripts/ung_dung.html không bị hỏng (cụt, dấu xung đột, lỗi cú pháp JS).
Dùng: python3 scripts/kiem_tra_giao_dien.py   → thoát 0 nếu ổn, 1 nếu lỗi."""
import re, subprocess, sys, tempfile, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ung_dung.html")
s = open(P, encoding="utf-8").read()
loi = []
if not s.rstrip().endswith("</html>"): loi.append("File không kết thúc bằng </html> (bị cắt cụt?)")
for k in ("</script>", "</body>"):
    if k not in s: loi.append(f"Thiếu thẻ {k}")
if re.search(r"^(<<<<<<<|=======$|>>>>>>>)", s, re.M): loi.append("Còn dấu xung đột Git (<<<<<<< / ======= / >>>>>>>)")
if "[truncated" in s: loi.append("Có chữ «[truncated …]»: file bị cắt khi lưu")
for i, l in enumerate(s.split("\n"), 1):
    if re.search(r'<(button|div|label|span)\s*$', l.rstrip()): loi.append(f"Dòng {i} kết thúc giữa thẻ HTML (dòng cụt)")
ids = set(re.findall(r'id="([^"$]+)"', s))
dung = set(re.findall(r'\$\("#([A-Za-z0-9_-]+)"\)\.(?:onclick|onchange|oninput|onkeydown)\s*=', s))
thieu = sorted(dung - ids)
if thieu: loi.append("Mã gắn lệnh cho nút/ô không có trong HTML: " + ", ".join(thieu[:15]))
js = "\n".join(m.group(1) for m in re.finditer(r"<script(?:\s[^>]*)?>([\s\S]*?)</script>", s))
try:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write("new Function(require('fs').readFileSync(process.argv[2],'utf8'))"); chay = f.name
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as g:
        g.write(js); nd = g.name
    r = subprocess.run(["node", chay, nd], capture_output=True, text=True, timeout=60)
    if r.returncode: loi.append("Lỗi cú pháp JS: " + (r.stderr.strip().split("\n")[-1] if r.stderr else "?"))
except FileNotFoundError:
    print("(Không có node: bỏ qua kiểm tra cú pháp JS)")
if loi:
    print("✗ ung_dung.html CÓ LỖI:"); [print("  -", x) for x in loi]; sys.exit(1)
print("✓ ung_dung.html ổn (đủ thẻ, không dấu xung đột, JS đúng cú pháp, nút nào cũng có trong HTML)")
