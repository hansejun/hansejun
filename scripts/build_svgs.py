"""프로필 README용 애니메이션 SVG 카드를 생성하는 스크립트.

사용법: python3 scripts/build_svgs.py  (저장소 루트에서 실행)
문구나 색을 바꾸려면 아래 설정 값만 수정한 뒤 다시 실행하면 된다.
"""
from pathlib import Path

# ---- 설정 ----
NAME = "hansejun"
TAGLINE = "FRONTEND DEVELOPER"
HERO_PILLS = ["web", "interface", "open source"]
ABOUT_LINES = ["I like building things", "people actually use."]
ABOUT_SUB = "open to collaboration"
SIDE_CARDS = [("FOCUS", "Web Frontend"), ("LATELY", "Developer Tools")]
STACK = ["TypeScript", "JavaScript", "React", "Next.js", "Tailwind CSS",
         "Node.js", "Python", "Git", "Vercel", "Figma"]
LINKS = {"github": "GitHub", "email": "Email"}

# 팔레트: 어두운 바탕 + 채도 낮은 초록·와인·보라 빛
BG = "#0c0e12"
CARD = "#12151b"
STROKE = "#ffffff14"
TEXT = "#f2f3f5"
MUTED = "#8a909c"
GREEN, WINE, VIOLET, TEAL = "#2f6b4f", "#7a2639", "#4b3a7a", "#245a63"

W = 840
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
OUT = Path(__file__).resolve().parent.parent / "assets"

# 공통 스타일: 빛 덩어리 이동, 글자 페이드인, 커서 깜빡임
BASE_STYLE = f"""
  text {{ font-family: {FONT}; }}
  .blob {{ transform-box: fill-box; transform-origin: center; }}
  .d1 {{ animation: drift1 16s ease-in-out infinite alternate; }}
  .d2 {{ animation: drift2 20s ease-in-out infinite alternate; }}
  .d3 {{ animation: drift3 18s ease-in-out infinite alternate; }}
  @keyframes drift1 {{ from {{ transform: translate(0,0) scale(1); }} to {{ transform: translate(60px,25px) scale(1.15); }} }}
  @keyframes drift2 {{ from {{ transform: translate(0,0) scale(1.1); }} to {{ transform: translate(-70px,-20px) scale(0.95); }} }}
  @keyframes drift3 {{ from {{ transform: translate(0,0) scale(0.95); }} to {{ transform: translate(40px,-30px) scale(1.12); }} }}
  .fade {{ opacity: 0; animation: fade 1.2s ease-out forwards; }}
  .f2 {{ animation-delay: .25s; }} .f3 {{ animation-delay: .5s; }} .f4 {{ animation-delay: .75s; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
  .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 3s ease-in-out infinite; }}
  @keyframes pulse {{ 0%,100% {{ opacity: .55; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.25); }} }}
"""


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{BASE_STYLE}</style><defs>'
            f'<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="45"/></filter>'
            f'<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
            f'<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .05 0"/></filter>'
            f'{defs}</defs>{body}</svg>')


def card(x, y, w, h, cid, blobs, r=18):
    """빛 덩어리가 움직이는 둥근 유리 카드."""
    clip = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
    inner = "".join(
        f'<circle class="blob {cls}" cx="{cx}" cy="{cy}" r="{rr}" fill="{c}" opacity="{op}" filter="url(#blur)"/>'
        for cx, cy, rr, c, op, cls in blobs)
    body = (f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CARD}"/>{inner}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" filter="url(#grain)"/></g>'
            f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{r}" fill="none" stroke="{STROKE}"/>')
    return clip, body


def pill(cx, y, label, size=12, pad=14, h=26):
    """가운데 정렬 알약 모양 태그. 글자 폭은 대략치로 계산한다."""
    w = len(label) * size * 0.58 + pad * 2
    return (f'<rect x="{cx - w/2}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#ffffff0d" stroke="{STROKE}"/>'
            f'<text x="{cx}" y="{y + h/2 + size*0.36}" font-size="{size}" fill="#c9ccd3" text-anchor="middle">{label}</text>'), w


def pill_row(labels, cy, gap=10, size=12):
    widths = [len(l) * size * 0.58 + 28 for l in labels]
    total = sum(widths) + gap * (len(labels) - 1)
    x = (W - total) / 2
    out = ""
    for l, w in zip(labels, widths):
        out += pill(x + w / 2, cy, l, size)[0]
        x += w + gap
    return out


def hero():
    h = 300
    clip, body = card(0, 0, W, h, "c", [
        (140, 230, 170, GREEN, .9, "d1"),
        (690, 80, 160, WINE, .85, "d2"),
        (430, 300, 150, VIOLET, .7, "d3"),
    ], r=22)
    body += (f'<text class="fade" x="{W/2}" y="138" font-size="62" font-weight="700" fill="{TEXT}" '
             f'text-anchor="middle" letter-spacing="-1.5">{NAME}</text>'
             f'<text class="fade f2" x="{W/2}" y="178" font-size="12" fill="{MUTED}" text-anchor="middle" '
             f'letter-spacing="6">{TAGLINE}</text>'
             f'<g class="fade f3">{pill_row(HERO_PILLS, 206)}</g>')
    return svg(W, h, body, clip)


def bento():
    h = 260
    gap = 14
    lw = 540
    rw = W - lw - gap
    sh = (h - gap) / 2
    c1, b1 = card(0, 0, lw, h, "a", [
        (420, 40, 170, WINE, .95, "d1"),
        (80, 260, 130, VIOLET, .6, "d2"),
    ])
    c2, b2 = card(lw + gap, 0, rw, sh, "b", [(lw + gap + rw - 40, 20, 110, TEAL, .9, "d2")])
    c3, b3 = card(lw + gap, sh + gap, rw, sh, "d", [(lw + gap + 40, sh + gap + sh, 110, GREEN, .9, "d3")])
    x0 = 32
    about = (f'<text class="fade" x="{x0}" y="118" font-size="11" fill="{MUTED}" letter-spacing="4">ABOUT</text>'
             + "".join(f'<text class="fade f{i+2}" x="{x0}" y="{156 + i*36}" font-size="30" font-weight="700" '
                       f'fill="{TEXT}" letter-spacing="-.6">{line}</text>' for i, line in enumerate(ABOUT_LINES))
             + f'<text class="fade f4" x="{x0}" y="{h-30}" font-size="13" fill="{MUTED}" '
               f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">› {ABOUT_SUB}'
               f'<tspan class="cursor" fill="{TEXT}">_</tspan></text>')
    side = ""
    for i, (label, value) in enumerate(SIDE_CARDS):
        cx = lw + gap + rw / 2
        top = i * (sh + gap)
        side += (f'<circle class="pulse" cx="{cx}" cy="{top + 34}" r="4" fill="{TEXT}"/>'
                 f'<text x="{cx}" y="{top + 70}" font-size="10" fill="{MUTED}" text-anchor="middle" letter-spacing="4">{label}</text>'
                 f'<text x="{cx}" y="{top + 96}" font-size="17" font-weight="600" fill="{TEXT}" text-anchor="middle">{value}</text>')
    return svg(W, h, b1 + b2 + b3 + about + side, c1 + c2 + c3)


def stack():
    h = 190
    clip, body = card(0, 0, W, h, "s", [
        (120, 40, 140, WINE, .55, "d1"),
        (730, 170, 150, GREEN, .6, "d2"),
    ])
    half = (len(STACK) + 1) // 2
    body += (f'<text x="{W/2}" y="48" font-size="11" fill="{MUTED}" text-anchor="middle" letter-spacing="6">STACK</text>'
             f'<g class="fade">{pill_row(STACK[:half], 78)}</g>'
             f'<g class="fade f2">{pill_row(STACK[half:], 116)}</g>')
    return svg(W, h, body, clip)


ICONS = {
    # GitHub 마크(단순화)와 편지 봉투 아이콘
    "github": '<path transform="translate(18 11) scale(.75)" fill="{c}" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>',
    "email": '<g transform="translate(18 12)" fill="none" stroke="{c}" stroke-width="1.4"><rect x=".7" y=".7" width="12.6" height="9.6" rx="1.6"/><path d="M1 1.5l6 4.5 6-4.5"/></g>',
}


def button(key, label):
    w, h = 120, 34
    body = (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="17" fill="{CARD}" stroke="#ffffff26"/>'
            + ICONS[key].format(c=TEXT)
            + f'<text x="44" y="21.5" font-size="12.5" font-weight="600" fill="{TEXT}">{label}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>text{{font-family:{FONT};}}</style>{body}</svg>'


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero())
    (OUT / "bento.svg").write_text(bento())
    (OUT / "stack.svg").write_text(stack())
    for k, v in LINKS.items():
        (OUT / f"btn-{k}.svg").write_text(button(k, v))
    print("생성 완료:", sorted(p.name for p in OUT.iterdir()))
