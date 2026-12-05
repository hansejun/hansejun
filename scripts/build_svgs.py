"""프로필 README용 애니메이션 SVG 카드를 생성하는 스크립트.

사용법 (저장소 루트에서 실행):
    GITHUB_TOKEN=$(gh auth token) python3 scripts/build_svgs.py
토큰이 없으면 통계 카드는 건너뛰고 나머지 카드만 만든다.
GitHub Actions(.github/workflows/build-svgs.yml)가 매일 이 스크립트를 실행해 통계를 갱신한다.

색 위계: 히어로(가장 밝음) > 두 번째 줄(움직이는 장면) > 통계 > 스택(가장 어둡고 흐림)
"""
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
SAGE, WINE, PLUM, SLATE, SAND = "#4f6e60", "#6d3b47", "#4c4664", "#3f5866", "#6f6450"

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
        (150, 250, 180, SAGE, .95, "d1"),
        (700, 70, 170, WINE, .9, "d2"),
        (440, 320, 160, PLUM, .8, "d3"),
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


# ---------------------------------------------------------------- 2. 벤토 (움직이는 장면)
def wave_path(x0, y0, amp, period, length):
    """x0부터 length만큼 이어지는 사인 곡선(2차 베지어 근사)."""
    d = f"M{x0},{y0}"
    q = period / 4
    x = x0
    sign = -1
    while x < x0 + length:
        d += f" Q{x + q},{y0 + sign * amp} {x + 2*q},{y0}"
        x += 2 * q
        sign *= -1
    return d


def bento():
    h, gap, lw = 260, 14, 540
    rw = W - lw - gap
    sh = (h - gap) / 2
    rx = lw + gap
    defs_all = ""

    # 왼쪽 ABOUT: 흐르는 물결 선 + 떠오르는 입자
    period = 180
    waves = ""
    for i in range(7):
        y = 60 + i * 26
        op = .10 + .05 * (3 - abs(3 - i))
        dur = 9 + i * 1.7
        waves += (f'<path class="wave" style="animation-duration:{dur}s" d="{wave_path(-period, y, 10 + i*2, period, lw + period*2)}" '
                  f'fill="none" stroke="#e7b7c0" stroke-opacity="{op:.2f}" stroke-width="1"/>')
    particles = ""
    for i in range(16):
        px = 30 + (i * 67) % (lw - 40)
        dur = 6 + (i * 1.3) % 5
        delay = (i * .9) % dur
        particles += (f'<circle class="rise" style="animation-duration:{dur:.1f}s;animation-delay:-{delay:.1f}s" '
                      f'cx="{px}" cy="{h - 10}" r="{1 + (i % 3) * .4:.1f}" fill="#f0d5da"/>')
    about_inner = (blobs([(430, 40, 160, WINE, .9, "d1"), (70, 250, 120, PLUM, .6, "d2")])
                   + f'<g mask="url(#fadeL)">{waves}</g>{particles}')
    d1, b1 = frame(0, 0, lw, h, "a", about_inner)
    defs_all += d1 + (f'<linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".15"/>'
                      f'<stop offset=".55" stop-color="#fff"/></linearGradient>'
                      f'<mask id="fadeL"><rect width="{lw}" height="{h}" fill="url(#gl)"/></mask>')
    x0 = 32
    about = (label(x0, 112, "ABOUT", fill=T3)
             + "".join(f'<text class="fade f{i+2}" x="{x0}" y="{152 + i*36}" font-size="30" font-weight="700" '
                       f'fill="{T1}" letter-spacing="-.6">{esc(line)}</text>' for i, line in enumerate(ABOUT_LINES))
             + f'<text class="fade f4 mono" x="{x0}" y="{h-30}" font-size="13" fill="{T3}">› {esc(ABOUT_SUB)}'
               f'<tspan class="cursor" fill="{T1}">_</tspan></text>')

    # 오른쪽 위: 지평선으로 흘러가는 원근 격자
    hy = 44  # 지평선 높이
    vx = rx + rw / 2
    grid = ""
    for i in range(-8, 9):
        grid += f'<line x1="{vx}" y1="{hy}" x2="{vx + i*46}" y2="{sh}" stroke="#9fc3cf" stroke-opacity=".22"/>'
    hl = "".join(f'<line x1="{rx}" x2="{rx + rw}" y1="{hy + k*14}" y2="{hy + k*14}" stroke="#9fc3cf" stroke-opacity=".22"/>'
                 for k in range(0, 8))
    grid += f'<g class="scroll">{hl}</g>'
    grid_inner = (blobs([(rx + rw / 2, hy, 90, SLATE, 1, "d2")])
                  + f'<g mask="url(#fadeG)">{grid}</g>'
                  + f'<rect x="{rx}" y="{hy-1}" width="{rw}" height="1.2" fill="#cfe3ea" opacity=".35"/>')
    d2, b2 = frame(rx, 0, rw, sh, "b", grid_inner)
    defs_all += d2 + (f'<linearGradient id="gg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                      f'<stop offset=".35" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff"/></linearGradient>'
                      f'<mask id="fadeG" maskUnits="userSpaceOnUse"><rect x="{rx}" y="{hy}" width="{rw}" height="{sh-hy}" fill="url(#gg)"/></mask>')

    # 오른쪽 아래: 반짝이는 별 + 천천히 도는 궤도
    top = sh + gap
    cx, cy = rx + rw / 2, top + 36
    stars = ""
    for i in range(28):
        sx = rx + 10 + (i * 97) % (rw - 20)
        sy = top + 8 + (i * 53) % (sh - 16)
        stars += (f'<circle class="tw" style="animation-delay:-{(i*.37)%4:.2f}s" cx="{sx}" cy="{sy:.1f}" '
                  f'r="{.6 + (i % 3) * .35:.2f}" fill="#efe6d2"/>')
    orbit = (f'<g transform="translate({cx} {cy:.1f}) scale(1 .32)">'
             f'<circle r="70" fill="none" stroke="#efe6d2" stroke-opacity=".18"/>'
             f'<g class="spin"><circle cx="70" cy="0" r="3.2" fill="#f4ecdc"/></g></g>'
             f'<circle cx="{cx}" cy="{cy:.1f}" r="5" fill="#f4ecdc" opacity=".9"/>'
             f'<circle cx="{cx}" cy="{cy:.1f}" r="14" fill="#f4ecdc" opacity=".08"/>')
    star_inner = blobs([(rx + 40, top + sh, 100, SAND, .8, "d3")]) + stars + orbit
    d3, b3 = frame(rx, top, rw, sh, "d", star_inner)
    defs_all += d3

    side = ""
    for i, (lab, value) in enumerate(SIDE_CARDS):
        t = i * (sh + gap)
        side += (label(rx + rw / 2, t + 78, lab, anchor="middle", size=10)
                 + f'<text x="{rx + rw/2}" y="{t + 102}" font-size="17" font-weight="600" fill="{T1}" text-anchor="middle">{esc(value)}</text>')

    style = """
      .wave { animation: flow linear infinite; }
      @keyframes flow { to { transform: translateX(180px); } }
      .rise { opacity: 0; animation: rise ease-in infinite; }
      @keyframes rise { 0% { opacity: 0; transform: translateY(0); } 20% { opacity: .55; } 100% { opacity: 0; transform: translateY(-200px); } }
      .scroll { animation: scroll 2.4s linear infinite; }
      @keyframes scroll { to { transform: translateY(14px); } }
      .tw { animation: tw 4s ease-in-out infinite; }
      @keyframes tw { 0%,100% { opacity: .15; } 50% { opacity: .9; } }
      .spin { animation: spin 14s linear infinite; }
      @keyframes spin { to { transform: rotate(360deg); } }
    """
    return svg(W, h, b1 + b2 + b3 + about + side, defs_all, style)


# ---------------------------------------------------------------- 3. 통계
GQL = """query($login:String!){user(login:$login){
  followers{totalCount} pullRequests{totalCount} issues{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{primaryLanguage{name}}}
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""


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
    }


def stats_card(s):
    h = 256
    inner = blobs([(120, 260, 150, SAGE, .55, "d1"), (760, 0, 150, PLUM, .55, "d2")])
    defs, body = frame(0, 0, W, h, "st", inner)
    items = [("CONTRIBUTIONS", s["contrib"]), ("ACTIVE DAYS", s["active"]), ("PULL REQUESTS", s["prs"]),
             ("ISSUES", s["issues"]), ("REPOSITORIES", s["repos"]), ("FOLLOWERS", s["followers"])]
    body += label(32, 44, "GITHUB · LAST 12 MONTHS")
    for i, (lab, val) in enumerate(items):
        x = 32 + (i % 3) * 140
        y = 104 + (i // 3) * 82
        body += (f'<text class="fade f{1 + i//3}" x="{x}" y="{y}" font-size="30" font-weight="700" fill="{T1}" '
                 f'letter-spacing="-.8">{val:,}</text>'
                 f'<text x="{x}" y="{y + 22}" font-size="9.5" fill="{T3}" letter-spacing="2.5">{lab}</text>')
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
    levels = ["#ffffff0a", "#3d5249", "#557265", "#7a9a8b", "#b5cfc2"]
    body += label(rx0, 132, "RECENT ACTIVITY")
    for wi, wk in enumerate(weeks):
        for di, c in enumerate(wk):
            lv = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            body += f'<rect x="{rx0 + wi*14}" y="{142 + di*14}" width="11" height="11" rx="2.5" fill="{levels[lv]}"/>'
    body += f'<text x="{W-24}" y="{h-12}" font-size="9" fill="{T4}" text-anchor="end">updated {date.today().isoformat()}</text>'
    return svg(W, h, body, defs)


# ---------------------------------------------------------------- 4. 스택 (가장 어둡고 흐리게)
def stack():
    h = 190
    inner = blobs([(130, 30, 150, WINE, .4, "d1"), (720, 190, 170, SAGE, .4, "d2"), (430, 100, 140, PLUM, .25, "d3")],
                  flt="blurHeavy")
    defs, body = frame(0, 0, W, h, "s", inner, fill="#08090b")
    half = (len(STACK) + 1) // 2
    body += (label(W / 2, 48, "STACK", anchor="middle", fill=T4)
             + f'<g class="fade">{pill_row(STACK[:half], 78, fg="#a9adb5", bg="#ffffff08")}</g>'
             + f'<g class="fade f2">{pill_row(STACK[half:], 116, fg="#a9adb5", bg="#ffffff08")}</g>')
    return svg(W, h, body, defs)


# ---------------------------------------------------------------- 5. 링크 버튼
GITHUB_PATH = ("M12 .3a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1-.7.1-.7.1-.7 "
               "1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 0-.8.4-1.3.7-1.6-2.7-.3-5.5-1.3-5.5-6 0-1.2.5-2.3 1.3-3.1"
               "-.2-.4-.6-1.6 0-3.2 0 0 1-.3 3.4 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.6.2 2.8.1 3.2"
               ".8.8 1.3 1.9 1.3 3.1 0 4.6-2.8 5.6-5.5 5.9.5.4.9 1.1.9 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3")
GMAIL_PATH = ("M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 "
              "1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145"
              "C21.69 2.28 24 3.434 24 5.457z")


def button(path, icon_color, text, border, glow):
    w, h = 132, 42
    body = (f'<defs><radialGradient id="bg" cx="25%" cy="50%" r="80%"><stop offset="0" stop-color="{glow}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21" fill="#0d0e11"/>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21" fill="url(#bg)" stroke="{border}"/>'
            f'<path transform="translate(26 13) scale(.67)" fill="{icon_color}" d="{path}"/>'
            f'<text x="52" y="25.5" font-size="13" font-weight="600" fill="{T1}">{text}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>text{{font-family:{FONT};}}</style>{body}</svg>')


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero())
    (OUT / "bento.svg").write_text(bento())
    (OUT / "stack.svg").write_text(stack())
    (OUT / "btn-github.svg").write_text(button(GITHUB_PATH, T1, "GitHub", "#ffffff33", "#ffffff"))
    (OUT / "btn-email.svg").write_text(button(GMAIL_PATH, "#e0574a", "Gmail", "#e0574a55", "#e0574a"))
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        (OUT / "stats.svg").write_text(stats_card(fetch_stats(token)))
    else:
        print("GITHUB_TOKEN이 없어 통계 카드는 건너뜀")
    print("생성 완료:", sorted(p.name for p in OUT.iterdir()))
