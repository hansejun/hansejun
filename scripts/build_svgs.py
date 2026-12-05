"""프로필 README용 애니메이션 SVG 카드를 생성하는 스크립트.

사용법 (저장소 루트에서 실행):
    GITHUB_TOKEN=$(gh auth token) python3 scripts/build_svgs.py
토큰이 없으면 통계 카드는 건너뛰고 나머지 카드만 만든다.
GitHub Actions(.github/workflows/build-svgs.yml)가 매일 이 스크립트를 실행해 통계를 갱신한다.

색 위계: 히어로(가장 밝음) > 두 번째 줄(움직이는 장면) > 통계 > 스택(가장 어둡고 흐림)
"""
import base64
import json
import os
import urllib.request
from datetime import date
from pathlib import Path

# ---- 콘텐츠 설정 ----
USER = "hansejun"
NAME = "Sejun Han"
TAGLINE = "FRONTEND DEVELOPER"
HERO_PILLS = ["web", "interface", "open source"]
ABOUT_LINES = ["I like building things", "people actually use."]
ABOUT_SUB = "open to collaboration"
SIDE_CARDS = [("FOCUS", "Web Frontend"), ("LATELY", "Developer Tools")]
STACK = ["TypeScript", "JavaScript", "React", "Next.js", "Tailwind CSS",
         "Node.js", "Python", "Git", "Vercel", "Figma"]

# ---- 팔레트 (채도를 낮춘 톤) ----
BG = "#0b0c0f"
STROKE = "#ffffff12"
T1 = "#f4f4f5"   # 가장 중요한 글자 (이름, 수치)
T2 = "#c8cad0"   # 본문, 태그
T3 = "#7d828c"   # 라벨
T4 = "#5a5e67"   # 가장 약한 정보
# 색은 바이올렛 계열 + 와인 포인트 한 가지로만 사용
VIOLET, WINE, INDIGO = "#564b85", "#6a3546", "#2c3160"

W = 840
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

BASE_STYLE = f"""
  text {{ font-family: {FONT}; }}
  .mono {{ font-family: {MONO}; }}
  .blob {{ transform-box: fill-box; transform-origin: center; }}
  .d1 {{ animation: drift1 18s ease-in-out infinite alternate; }}
  .d2 {{ animation: drift2 22s ease-in-out infinite alternate; }}
  .d3 {{ animation: drift3 20s ease-in-out infinite alternate; }}
  @keyframes drift1 {{ to {{ transform: translate(70px, 20px) scale(1.15); }} }}
  @keyframes drift2 {{ to {{ transform: translate(-80px, -20px) scale(.9); }} }}
  @keyframes drift3 {{ to {{ transform: translate(50px, -25px) scale(1.12); }} }}
  .fade {{ opacity: 0; animation: fade 1.2s ease-out forwards; }}
  .f2 {{ animation-delay: .2s; }} .f3 {{ animation-delay: .4s; }} .f4 {{ animation-delay: .6s; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
  .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, defs="", style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{BASE_STYLE}{style}</style><defs>'
            f'<filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="48"/></filter>'
            f'<filter id="blurHeavy" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="80"/></filter>'
            f'<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
            f'<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .045 0"/></filter>'
            f'{defs}</defs>{body}</svg>')


def frame(x, y, w, h, cid, inner, r=18, fill=BG):
    """둥근 카드 틀. inner는 카드 안쪽(잘림 영역)에 그려진다."""
    defs = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
    body = (f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>{inner}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" filter="url(#grain)"/></g>'
            f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{r}" fill="none" stroke="{STROKE}"/>')
    return defs, body


def blobs(items, flt="blur"):
    return "".join(f'<circle class="blob {cls}" cx="{cx}" cy="{cy}" r="{r}" fill="{c}" opacity="{op}" filter="url(#{flt})"/>'
                   for cx, cy, r, c, op, cls in items)


def text_w(label, size):
    return len(label) * size * 0.58


def pill_row(labels, y, cx=W / 2, size=12, gap=10, fg=T2, bg="#ffffff0c", h=26):
    widths = [text_w(l, size) + 28 for l in labels]
    x = cx - (sum(widths) + gap * (len(labels) - 1)) / 2
    out = ""
    for l, w in zip(labels, widths):
        out += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{bg}" stroke="{STROKE}"/>'
                f'<text x="{x + w/2}" y="{y + h/2 + size*.36}" font-size="{size}" fill="{fg}" text-anchor="middle">{esc(l)}</text>')
        x += w + gap
    return out


def label(x, y, s, anchor="start", fill=T3, size=10.5):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" letter-spacing="4" text-anchor="{anchor}">{s}</text>'


# ---------------------------------------------------------------- 1. 히어로
def hero():
    h = 300
    inner = blobs([
        (160, 250, 190, VIOLET, .95, "d1"),
        (700, 70, 170, WINE, .85, "d2"),
        (450, 330, 170, INDIGO, .9, "d3"),
    ])
    # 가운데 은은한 동심원
    inner += (f'<circle cx="{W/2}" cy="150" r="190" fill="none" stroke="#ffffff08"/>'
              f'<circle cx="{W/2}" cy="150" r="260" fill="none" stroke="#ffffff05"/>')
    defs, body = frame(0, 0, W, h, "c", inner, r=22)
    body += (f'<text class="fade" x="{W/2}" y="138" font-size="62" font-weight="700" fill="{T1}" '
             f'text-anchor="middle" letter-spacing="-1.5">{NAME}</text>'
             f'<text class="fade f2" x="{W/2}" y="178" font-size="12" fill="{T3}" text-anchor="middle" letter-spacing="6">{TAGLINE}</text>'
             f'<g class="fade f3">{pill_row(HERO_PILLS, 206)}</g>')
    return svg(W, h, body, defs)


# ---------------------------------------------------------------- 2. 벤토 (움직이는 이미지 배경)
def gif(name, x, y, w, h, opacity):
    """assets/bg/<name>.gif를 SVG 안에 직접 넣는다. GitHub는 외부 이미지를 막기 때문."""
    data = base64.b64encode((OUT / "bg" / f"{name}.gif").read_bytes()).decode()
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
            f'opacity="{opacity}" href="data:image/gif;base64,{data}"/>')


def bento():
    h, gap, lw = 260, 14, 540
    rw = W - lw - gap
    sh = (h - gap) / 2
    rx = lw + gap
    defs = (
        # 왼쪽 카드: 글자 쪽(왼쪽)을 어둡게 눌러 가독성 확보
        f'<linearGradient id="shadeL" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".85"/>'
        f'<stop offset=".55" stop-color="{BG}" stop-opacity=".3"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        # 오른쪽 카드: 아래쪽을 어둡게
        f'<linearGradient id="shadeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".15"/>'
        f'<stop offset="1" stop-color="{BG}" stop-opacity=".85"/></linearGradient>'
    )
    about_inner = (gif("about", 0, 0, lw, h, .75)
                   + blobs([(470, 30, 150, WINE, .55, "d1")])
                   + f'<rect width="{lw}" height="{h}" fill="url(#shadeL)"/>')
    d1, b1 = frame(0, 0, lw, h, "a", about_inner)
    side_bodies = ""
    for i, name in enumerate(["focus", "lately"]):
        t = i * (sh + gap)
        inner = (gif(name, rx, t, rw, sh, .8)
                 + blobs([(rx + rw / 2, t, 90, VIOLET, .45, "d2" if i == 0 else "d3")])
                 + f'<rect x="{rx}" y="{t}" width="{rw}" height="{sh}" fill="url(#shadeB)"/>')
        d, b = frame(rx, t, rw, sh, f"s{i}", inner)
        defs += d
        side_bodies += b

    x0 = 32
    about = (label(x0, 112, "ABOUT", fill=T3)
             + "".join(f'<text class="fade f{i+2}" x="{x0}" y="{152 + i*36}" font-size="30" font-weight="700" '
                       f'fill="{T1}" letter-spacing="-.6">{esc(line)}</text>' for i, line in enumerate(ABOUT_LINES))
             + f'<text class="fade f4 mono" x="{x0}" y="{h-30}" font-size="13" fill="{T3}">› {esc(ABOUT_SUB)}'
               f'<tspan class="cursor" fill="{T1}">_</tspan></text>')
    side = ""
    for i, (lab, value) in enumerate(SIDE_CARDS):
        t = i * (sh + gap)
        side += (label(rx + rw / 2, t + sh - 44, lab, anchor="middle", size=10, fill="#a3a6b4")
                 + f'<text x="{rx + rw/2}" y="{t + sh - 20}" font-size="17" font-weight="600" fill="{T1}" '
                   f'text-anchor="middle">{esc(value)}</text>')
    return svg(W, h, b1 + side_bodies + about + side, d1 + defs)


# ---------------------------------------------------------------- 3. 통계
GQL = """query($login:String!){user(login:$login){
  followers{totalCount} pullRequests{totalCount} issues{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{primaryLanguage{name}}}
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""


def monthly(days):
    """일별 기여를 월별로 합쳐 최근 12개월만 돌려준다. [('2026-01', 123), ...]"""
    sums = {}
    for d in days:
        k = d["date"][:7]
        sums[k] = sums.get(k, 0) + d["contributionCount"]
    return sorted(sums.items())[-12:]


def smooth_path(pts):
    """점들을 지나는 부드러운 곡선(Catmull-Rom → 3차 베지어)."""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def fetch_stats(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": GQL, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-svg-builder"})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    langs = {}
    for n in u["repositories"]["nodes"]:
        if n["primaryLanguage"]:
            k = n["primaryLanguage"]["name"]
            langs[k] = langs.get(k, 0) + 1
    return {
        "contrib": cal["totalContributions"],
        "active": sum(1 for d in days if d["contributionCount"] > 0),
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "langs": sorted(langs.items(), key=lambda x: -x[1]),
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]],
        "months": monthly(days),
    }


def stats_card(s):
    h = 256
    inner = blobs([(120, 270, 150, VIOLET, .35, "d1"), (760, -10, 150, INDIGO, .45, "d2")])
    defs, body = frame(0, 0, W, h, "st", inner)
    # ---- 왼쪽: 월별 기여 영역 차트 ----
    body += label(32, 44, "GITHUB · LAST 12 MONTHS")
    total = f'{s["contrib"]:,}'
    body += (f'<text class="fade" x="32" y="82" font-size="26" font-weight="700" fill="{T1}" letter-spacing="-.6">{total}</text>'
             f'<text class="fade" x="{32 + len(total) * 14 + 6}" y="82" font-size="11" fill="{T3}">contributions</text>'
             f'<text x="440" y="82" font-size="10.5" fill="{T3}" text-anchor="end">'
             f'{s["prs"]:,} PRs · {s["issues"]:,} issues · {s["repos"]} repos</text>')
    months = s["months"]
    cx0, cx1, cy0, cy1 = 40, 432, 104, 196   # 차트 영역
    mx = max([v for _, v in months] + [1])
    step = (cx1 - cx0) / (len(months) - 1)
    pts = [(cx0 + i * step, cy1 - (v / mx) * (cy1 - cy0)) for i, (_, v) in enumerate(months)]
    line = smooth_path(pts)
    area = line + f" L{cx1},{cy1} L{cx0},{cy1} Z"
    defs += (f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f86c9" stop-opacity=".45"/>'
             f'<stop offset="1" stop-color="#8f86c9" stop-opacity="0"/></linearGradient>')
    for k in range(3):  # 옅은 가로 보조선
        gy = cy0 + k * (cy1 - cy0) / 2
        body += f'<line x1="{cx0}" x2="{cx1}" y1="{gy}" y2="{gy}" stroke="#ffffff" stroke-opacity=".05" stroke-dasharray="2 4"/>'
    body += (f'<path class="area" d="{area}" fill="url(#area)"/>'
             f'<path class="draw" d="{line}" fill="none" stroke="#c9c3ee" stroke-width="1.6" pathLength="1"/>')
    peak = max(range(len(months)), key=lambda i: months[i][1])
    for i, (x, y) in enumerate(pts):
        last = i == len(pts) - 1
        body += f'<circle class="dot" style="animation-delay:{1.2 + i*.06:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="{3 if last else 2}" fill="{T1 if last else "#a59dd6"}"/>'
        mname = date(int(months[i][0][:4]), int(months[i][0][5:]), 1).strftime("%b")
        body += f'<text x="{x:.1f}" y="{cy1 + 20}" font-size="9" fill="{T3 if last else T4}" text-anchor="middle">{mname}</text>'
    lx, ly = pts[-1]
    body += f'<circle class="ping" cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="none" stroke="{T1}"/>'
    px, py = pts[peak]
    body += f'<text class="dot" style="animation-delay:1.6s" x="{px:.1f}" y="{py - 9:.1f}" font-size="10" font-weight="600" fill="{T2}" text-anchor="middle">{months[peak][1]:,}</text>'
    body += f'<line x1="470" y1="32" x2="470" y2="{h-32}" stroke="{STROKE}"/>'

    # 언어 막대: 상위 3개 + 기타를 같은 계열의 명도 단계로 표현 (저장소 수 기준)
    rx0, rw0 = 500, 308
    langs = s["langs"]
    total = sum(c for _, c in langs) or 1
    top = langs[:3] + ([("Other", sum(c for _, c in langs[3:]))] if len(langs) > 3 else [])
    tones = ["#d9dbe0", "#9fa4ae", "#6c717b", "#41454d"]
    body += label(rx0, 44, "LANGUAGES")
    x = rx0
    bar = ""
    for (name, c), tone in zip(top, tones):
        w = rw0 * c / total
        bar += f'<rect x="{x:.1f}" y="58" width="{max(w - 2, 1):.1f}" height="6" fill="{tone}"/>'
        x += w
    defs += f'<clipPath id="barc"><rect x="{rx0}" y="58" width="{rw0}" height="6" rx="3"/></clipPath>'
    body += f'<g clip-path="url(#barc)">{bar}</g>'
    for i, ((name, c), tone) in enumerate(zip(top, tones)):
        lx, ly = rx0 + (i % 2) * 154, 82 + (i // 2) * 16
        t = f"{name} {round(100 * c / total)}%"
        body += (f'<circle cx="{lx + 3}" cy="{ly}" r="3" fill="{tone}"/>'
                 f'<text x="{lx + 11}" y="{ly + 3.5}" font-size="10.5" fill="{T2}">{esc(t)}</text>')

    # 최근 22주 기여 히트맵 (단일 색 명도 단계)
    weeks = s["weeks"][-22:]
    mx = max([c for w in weeks for c in w] + [1])
    levels = ["#ffffff0a", "#3a3557", "#554d82", "#7d74b0", "#bdb6e6"]
    body += label(rx0, 132, "RECENT ACTIVITY")
    for wi, wk in enumerate(weeks):
        for di, c in enumerate(wk):
            lv = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            body += f'<rect x="{rx0 + wi*14}" y="{142 + di*14}" width="11" height="11" rx="2.5" fill="{levels[lv]}"/>'
    body += f'<text x="{W-24}" y="{h-12}" font-size="9" fill="{T4}" text-anchor="end">updated {date.today().isoformat()}</text>'
    style = """
      .draw { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 2s ease-out .3s forwards; }
      @keyframes draw { to { stroke-dashoffset: 0; } }
      .area { opacity: 0; animation: fade 1.4s ease-out 1s forwards; }
      .dot { opacity: 0; animation: fade .5s ease-out forwards; }
      .ping { transform-box: fill-box; transform-origin: center; animation: ping 2.4s ease-out 2.2s infinite; opacity: 0; }
      @keyframes ping { 0% { opacity: .8; transform: scale(1); } 100% { opacity: 0; transform: scale(3.2); } }
    """
    return svg(W, h, body, defs, style)


# ---------------------------------------------------------------- 4. 스택 (가장 어둡고 흐리게)
def stack():
    h = 190
    inner = blobs([(140, 20, 150, WINE, .18, "d1"), (720, 200, 170, VIOLET, .2, "d2")],
                  flt="blurHeavy")
    defs, body = frame(0, 0, W, h, "s", inner, fill="#050507")
    half = (len(STACK) + 1) // 2
    body += (label(W / 2, 48, "STACK", anchor="middle", fill=T4)
             + f'<g class="fade">{pill_row(STACK[:half], 78, fg="#8e929c", bg="#ffffff06")}</g>'
             + f'<g class="fade f2">{pill_row(STACK[half:], 116, fg="#8e929c", bg="#ffffff06")}</g>')
    return svg(W, h, body, defs)


# ---------------------------------------------------------------- 5. 링크 버튼
GITHUB_PATH = ("M12 .3a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1-.7.1-.7.1-.7 "
               "1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 0-.8.4-1.3.7-1.6-2.7-.3-5.5-1.3-5.5-6 0-1.2.5-2.3 1.3-3.1"
               "-.2-.4-.6-1.6 0-3.2 0 0 1-.3 3.4 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.6.2 2.8.1 3.2"
               ".8.8 1.3 1.9 1.3 3.1 0 4.6-2.8 5.6-5.5 5.9.5.4.9 1.1.9 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3")
GMAIL_PATH = ("M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 "
              "1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145"
              "C21.69 2.28 24 3.434 24 5.457z")


def button(path, icon_color, text, border, glow, icon_dy=0, light="#ffffff", delay=0):
    w, h = 132, 42
    # 아이콘(16px) + 간격(9px) + 글자 묶음을 버튼 가운데에 놓는다
    content_w = 16 + 9 + len(text) * 13 * 0.6
    x0 = round((w - content_w) / 2, 1)
    body = (f'<defs><radialGradient id="bg" cx="50%" cy="50%" r="70%"><stop offset="0" stop-color="{glow}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21" fill="#0d0e11"/>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21" fill="url(#bg)" stroke="{border}"/>'
            f'<path transform="translate({x0} {13 + icon_dy}) scale(.67)" fill="{icon_color}" d="{path}"/>'
            f'<text x="{x0 + 16 + 9}" y="25.5" font-size="13" font-weight="600" fill="{T1}">{text}</text>')
    # 테두리 뒤에서 부드럽게 번진 빛 줄기가 천천히 회전하며 테두리만 비추게 한다.
    # (빛 줄기를 흐리게 만든 뒤 테두리 모양 마스크로 잘라, 끝이 자연스럽게 사라지도록 함)
    cx, cy = w / 2, h / 2
    beam = (f'<g class="sweep"><polygon points="{cx},{cy} {cx + 150},{cy - 46} {cx + 150},{cy + 46}" '
            f'fill="{light}" filter="url(#soft)"/></g>')
    ring = f'x="1" y="1" width="{w-2}" height="{h-2}" rx="20" fill="none" stroke="#fff"'
    body += (f'<g mask="url(#edge)" opacity=".95">{beam}</g>'          # 선명한 테두리 빛
             f'<g mask="url(#halo)" opacity=".35">{beam}</g>')         # 테두리 주변 은은한 번짐
    defs = (f'<defs><filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>'
            f'<filter id="hb"><feGaussianBlur stdDeviation="1.5"/></filter>'
            f'<mask id="edge" maskUnits="userSpaceOnUse"><rect {ring} stroke-width="1.2"/></mask>'
            f'<mask id="halo" maskUnits="userSpaceOnUse"><rect {ring} stroke-width="4" filter="url(#hb)"/></mask></defs>')
    style = (f"text{{font-family:{FONT};}}"
             f".sweep{{transform-box:view-box;transform-origin:{cx}px {cy}px;"
             f"animation:sweep 6s linear infinite;animation-delay:-{delay}s}}"
             "@keyframes sweep{to{transform:rotate(360deg)}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>{style}</style>{defs}{body}</svg>')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero())
    (OUT / "bento.svg").write_text(bento())
    (OUT / "stack.svg").write_text(stack())
    (OUT / "btn-github.svg").write_text(button(GITHUB_PATH, T1, "GitHub", "#ffffff22", "#ffffff", light="#ffffff"))
    (OUT / "btn-email.svg").write_text(button(GMAIL_PATH, "#e0574a", "Gmail", "#e0574a3a", "#e0574a", icon_dy=.4, light="#ff9a8f", delay=3))
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        (OUT / "stats.svg").write_text(stats_card(fetch_stats(token)))
    else:
        print("GITHUB_TOKEN이 없어 통계 카드는 건너뜀")
    print("생성 완료:", sorted(p.name for p in OUT.iterdir()))
