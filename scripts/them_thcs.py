# -*- coding: utf-8 -*-
"""Nạp danh mục Toán THCS KNTT (du-lieu/toan8_kntt.json, …) và chuyên đề học tập 10, 11 (toan10_chuyende_kntt.json, …) vào du-lieu/id_map.json (chạy lại được, không trùng)."""
import os, json, glob
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def nap():
    p = os.path.join(GOC, "du-lieu", "id_map.json")
    tho = open(p, "rb").read()
    xuong = "\r\n" if b"\r\n" in tho[:2000] else "\n"
    m = json.loads(tho.decode("utf-8"))
    them = 0
    for f in sorted(glob.glob(os.path.join(GOC, "du-lieu", "toan*_kntt.json")) + glob.glob(os.path.join(GOC, "du-lieu", "toan*_tuduy.json"))):
      src = json.load(open(f, encoding="utf-8"))
      for ch in src["chuong"]:
        for b in ch["bai"]:
          for j, d in enumerate(b["dang"], 1):
            k = f"{ch['ma']}?{b['so']}-{j}"
            v = {"chap_name": ch["ten"], "lesson_name": f"{b['ten']}", "type_name": d}
            if b.get("so_sgk"):
                v["so_sgk"] = b["so_sgk"]          # số bài in trong sách, khi khác số bài trong mã
            if m.get(k) != v:
                them += 1
            m[k] = v
    with open(p, "w", encoding="utf-8", newline=xuong) as f:
        f.write(json.dumps(m, ensure_ascii=False, indent=4))
    return them

if __name__ == "__main__":
    print(f"Đã nạp/cập nhật {nap()} dạng (THCS, chuyên đề 10–11) vào id_map.json")
