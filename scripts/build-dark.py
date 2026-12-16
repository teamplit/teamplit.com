"""app/index.html(밝은 시안)에서 다크 모드 시안 app/dark.html 을 만든다.

색 값은 본 앱의 다크 토큰(app/src/styles/tokens.css)을 따른다.
python3 scripts/build-dark.py
"""
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = (root / "app" / "index.html").read_text(encoding="utf-8")

dark_vars = """
  :root {
    --side: #1C1C1E; --side-line: #2C2C2F; --side-hover: #29292C; --side-text: #C7C7CC;
    --canvas: #141416; --card: #1E1F22; --ink: #ECEDF0; --sub: #9A9EA6; --faint: #6F737B; --line: #2D2F35;
    --blue: #4C82FF; --blue-soft: rgba(76, 130, 255, .16);
    --red: #FF5F6D; --red-soft: rgba(255, 95, 109, .14);
    --green: #2DD4A0; --green-soft: rgba(45, 212, 160, .14);
    --violet: #9C85FF; --violet-soft: rgba(156, 133, 255, .16);
    --orange: #FF9F5A; --orange-soft: rgba(255, 159, 90, .14);
    color-scheme: dark;
  }
"""

# 배경, 테두리로 쓰인 밝은 색 -> 다크 색
fills = {
    "#F1F3F6": "#25272C", "#FAFBFC": "#202125", "#F6F7F9": "#232428", "#F7F8FB": "#232428",
    "#F3F5F8": "#25272C", "#F1F3F7": "#25272C", "#EEF1F6": "#2A2C31", "#F6F9FF": "rgba(76,130,255,.10)",
    "#DFE3EA": "#34373E", "#D5DAE3": "#3E414A", "#C9CDD6": "#4A4D55", "#C4CAD4": "#4A4D55",
    "#E8EBF0": "#2D2F35", "#E8E8E6": "#2C2C2F", "#F3F5F9": "#141416",
}
texts = {"#374151": "#C5C8CE", "#4B5563": "#C5C8CE", "#6B7280": "#9A9EA6", "#9CA3AF": "#6F737B", "#787774": "#8E8E93", "#111827": "#ECEDF0"}

out = src
for k, v in {**fills, **texts}.items():
    out = re.sub(re.escape(k), v, out, flags=re.I)
# 흰 배경은 카드색으로, 흰 글자는 그대로 둔다
out = re.sub(r"(background(?:-color)?\s*:\s*)#fff(?:fff)?\b", r"\1#1E1F22", out, flags=re.I)
out = re.sub(r"(border(?:-[a-z]+)?\s*:[^;\"]*?)#fff(?:fff)?\b", r"\1#1E1F22", out, flags=re.I)
# 남은 밝은 배경, 테두리와 어두운 글자는 밝기로 바꾼다
def lum(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b, max(r, g, b) - min(r, g, b)

def fix_decl(m):
    prop, val = m.group(1), m.group(2)
    def rep(c):
        L, sat = lum(c.group(0))
        if prop.startswith("color"):
            if L < 0.35 and sat < 0.2: return "#E5E5E7"
            return c.group(0)
        if sat > 0.25: return c.group(0)          # 색 있는 칸(아바타 등)은 그대로
        if L > 0.93: return "#232428"
        if L > 0.85: return "#2E3036"
        if L > 0.7: return "#3E414A"
        return c.group(0)
    return prop + ":" + re.sub(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b", rep, val)

out = re.sub(r"((?:background|border|box-shadow|outline|color)[a-z-]*)\s*:([^;}\"]*)", fix_decl, out)

# 메모장 종이 색
out = out.replace("['#FFF7D6', '#EAF2FF', '#FDEDEF', '#EAF7EE', '#FFFFFF']", "['#2F2A1A', '#1B2436', '#33202A', '#1A2D25', '#25272C']")

# 변수 덮어쓰기는 원래 :root 뒤에
out = out.replace("</style>", dark_vars + "</style>", 1)
(root / "app" / "dark.html").write_text(out, encoding="utf-8")
print("app/dark.html")
