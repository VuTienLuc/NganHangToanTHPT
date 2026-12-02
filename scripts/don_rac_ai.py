"""Gỡ "rác trích dẫn" mà giao diện chat AI chèn vào khi thầy chép kết quả về:
Gemini [span_3](start_span)[span_3](end_span), [cite_start], [cite: 1, 2] · ChatGPT 【4†source】, :contentReference[oaicite:0]{index=0}.
Các mảnh này có dấu "_" nên làm hỏng LaTeX (tự nhảy sang chỉ số dưới) → phải bỏ trước khi đọc."""
import re

_RAC = [
    r"\[span_\d+\]\((?:start|end)_span\)",
    r"\[cite_(?:start|end)\]",
    r"\[cite:\s*[\d,\s\-]+\]",
    r"【[^】\n]{0,40}】",
    r":?contentReference\[oaicite:\d+\]\{index=\d+\}",
    r"\[oaicite:\d+\]",
]
_MAU = re.compile("|".join(_RAC))


def don(t):
    if not isinstance(t, str) or not t:
        return t
    t2 = _MAU.sub("", t)
    if t2 != t:
        t2 = re.sub(r"[ \t]+([.,;:)\]}])", r"\1", t2)
    return t2


def don_sau(x):
    """Gỡ rác trong mọi chuỗi của dict / list (dữ liệu đã đọc từ trước, lưu trong thư viện)."""
    if isinstance(x, str):
        return don(x)
    if isinstance(x, list):
        return [don_sau(v) for v in x]
    if isinstance(x, dict):
        return {k: don_sau(v) for k, v in x.items()}
    return x


if __name__ == "__main__":
    assert don("R=8$[span_0](start_span)[span_0](end_span).") == "R=8$."
    assert don("a [cite_start]b [cite: 1, 2].") == "a b."
    assert don("x【4†source】 y") == "x y"
    print("ok")
