#!/usr/bin/env python3
"""Generates the profile SVGs in ./assets. No third-party services.
Live data: GITHUB_TOKEN (GraphQL). Without it, falls back to OFFLINE data. --demo adds fake activity for previews."""
import os, sys, json, math, random, hashlib, textwrap, base64, io, datetime as dt
from html import escape as E
from urllib import request

USER = "chrisvinsonk"
NAME = "Chris Vinson Kunnankada"
ROLE = "Frontend / full-stack engineer"
TAGLINE = "Building useful software and sharing the work in public."
PINNED = ["PANTHEON", "APEX_CORE", "Encrypted-Steganography-Tool", "resume-ats-analyser"]
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")

BG, PANEL, LINE, TXT, MUTED = "#0a0f24", "#111a33", "#24335f", "#e6edf7", "#8b9bc0"
CYAN, AMBER, GREEN = "#4fd1c5", "#ffb454", "#7af0d0"
HEAT = ["#16213f", "#0e4d5c", "#12808a", "#2fb8a8", "#7af0d0"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
LANGCOL = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Java": "#b07219",
           "HTML": "#e34c26", "CSS": "#9b6bd6", "Jupyter Notebook": "#DA5B0B"}

OFFLINE = dict(followers=2, repos=34, stars=9, contributions=270, calendar=[],
    langs={"Python": 51, "JavaScript": 24, "TypeScript": 13, "Jupyter Notebook": 4, "CSS": 3},
    projects=[
     dict(name="PANTHEON", desc="AI council platform: FastAPI + LangGraph backend and React frontend. Bring your own keys.", stars=1, lang="Python"),
     dict(name="APEX_CORE", desc="APEX: AI Race Engineer and F1 Race Strategy Simulator - Phase 1 implementation", stars=0, lang="Python"),
     dict(name="Encrypted-Steganography-Tool", desc="Secure Spring Boot web app for hiding secret messages in images, with AES encryption.", stars=5, lang="Java"),
     dict(name="resume-ats-analyser", desc="ATS resume analyzer that helps job seekers tune resumes to a specific job description.", stars=1, lang="HTML")],
    avatar=None)

def load(token, demo):
    if not token:
        d = dict(OFFLINE)
        if demo:
            random.seed(7); today = dt.date.today(); start = today - dt.timedelta(days=26*7 - 1 + (today.weekday()+1) % 7)
            d["calendar"] = [(start + dt.timedelta(i), random.choice([0,0,0,1,2,3,5,8]) if random.random() > .25 else 0) for i in range(26*7)]
        return d
    r = request.Request("https://api.github.com/graphql", json.dumps({"query": """{ user(login:"%s"){ avatarUrl followers{totalCount}
      repositories(ownerAffiliations:OWNER,isFork:false,first:100){ totalCount nodes{ name description stargazerCount
        primaryLanguage{name} languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}} } }
      contributionsCollection{ contributionCalendar{ totalContributions weeks{contributionDays{date contributionCount}} } } } }""" % USER}).encode(),
      {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    u = json.load(request.urlopen(r, timeout=30))["data"]["user"]
    repos = u["repositories"]["nodes"]; sizes = {}
    for rp in repos:
        for e in rp["languages"]["edges"]: sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    tot = sum(sizes.values()) or 1
    langs = dict(sorted(((k, round(v*100/tot)) for k, v in sizes.items()), key=lambda x: -x[1])[:5])
    by = {rp["name"]: rp for rp in repos}
    projects = [dict(name=n, desc=by[n]["description"] or "", stars=by[n]["stargazerCount"],
                     lang=(by[n]["primaryLanguage"] or {}).get("name", "")) for n in PINNED if n in by]
    cal = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    avatar = None
    try: avatar = request.urlopen(u["avatarUrl"], timeout=30).read()
    except Exception: pass
    return dict(followers=u["followers"]["totalCount"], repos=u["repositories"]["totalCount"],
        stars=sum(rp["stargazerCount"] for rp in repos), contributions=u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        calendar=cal, langs=langs, projects=projects, avatar=avatar)

def streaks(cal):
    cnt = [c for _, c in cal]
    best = run = 0
    for c in cnt:
        run = run + 1 if c else 0; best = max(best, run)
    cur = 0; i = len(cnt) - 1
    if i >= 0 and cnt[i] == 0: i -= 1
    while i >= 0 and cnt[i]: cur += 1; i -= 1
    return cur, best

def svg(w, h, body, extra_css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{MONO}">
<style>text{{font-family:{MONO}}}{extra_css}</style>{body}</svg>'''

def px(x, y, w, h, f, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" shape-rendering="crispEdges" {extra}/>'

def card(w, h, title):
    return (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
            f'<text x="32" y="46" font-size="18" fill="{CYAN}" letter-spacing="3">&gt; {E(title)}</text>')

def banner(d):
    W, H = 1200, 420; random.seed(11); o = [f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#080c1e"/><stop offset="1" stop-color="#141f45"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{AMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="scr"><rect x="442" y="122" width="316" height="146"/></clipPath></defs>'
        f'<rect width="{W}" height="{H}" rx="18" fill="url(#g)"/>']
    for x in range(0, W, 48): o.append(px(x, 0, 24, 350, "#ffffff", 'opacity=".02"'))
    o.append(px(0, 350, W, 70, "#241a2c"))
    for i, y in enumerate((370, 392)): o.append(px(0, y, W, 3, "#1a1220"))
    # window
    o += [px(56, 56, 288, 214, "#3a2b3f"), px(70, 70, 260, 186, "#0b1432"), px(194, 70, 8, 186, "#3a2b3f"), px(70, 158, 260, 8, "#3a2b3f"), px(46, 262, 308, 14, "#6b4a3a")]
    for _ in range(14):
        x, y = random.randrange(76, 322, 6), random.randrange(76, 150, 6)
        o.append(px(x, y, 4, 4, "#cfe3ff", f'class="tw" style="animation-delay:{random.random()*3:.1f}s"'))
    o += [px(268, 88, 24, 24, "#f3e9d2"), px(280, 88, 12, 12, "#0b1432")]
    xx = 70
    while xx < 326:
        bw = random.choice((20, 28, 36)); bh = random.choice((30, 44, 60, 78)); bw = min(bw, 326 - xx)
        o.append(px(xx, 256 - bh, bw, bh, "#18244d"))
        for wy in range(256 - bh + 8, 250, 14):
            if random.random() > .5: o.append(px(xx + 6, wy, 4, 5, AMBER, 'opacity=".8"'))
        xx += bw + 2
    # sign
    o += [px(466, 26, 268, 56, "#0a0f24"), px(470, 30, 260, 48, "#f3e9d2"),
          f'<text x="600" y="63" text-anchor="middle" font-size="26" font-weight="800" letter-spacing="4" fill="#1b1730">CHRIS VINSON</text>']
    # lamp
    o += [f'<polygon points="372,222 432,222 500,300 300,300" fill="url(#glow)"/>', px(380, 286, 44, 12, "#2a3358"), px(398, 224, 8, 62, "#2a3358"), px(366, 200, 72, 24, AMBER)]
    # monitor
    o += [px(430, 110, 340, 170, "#2a3358"), px(442, 122, 316, 146, "#070b18"), px(585, 280, 30, 18, "#2a3358"),
          px(360, 298, 480, 16, "#6b4a3a"), px(380, 314, 14, 36, "#4a3328"), px(806, 314, 14, 36, "#4a3328")]
    lines = ["$ whoami", "chris — frontend / full-stack", "$ ls projects/"] + [f"  {p['name'][:30]}" for p in d["projects"][:3]] + ["$ git push origin main", "✔ shipped"]
    t = []
    for i, ln in enumerate(lines):
        c = GREEN if not ln.startswith("$") else CYAN
        t.append(f'<text x="454" y="{146+i*16}" font-size="12" fill="{c}" class="ty" style="animation-delay:{i*0.8:.1f}s">{E(ln)}</text>')
    o.append(f'<g clip-path="url(#scr)">{"".join(t)}{px(454, 146+len(lines)*16-10, 8, 12, GREEN, 'class="cur"')}</g>')
    # mug + steam
    o += [px(800, 272, 24, 26, "#e8e2d0"), px(824, 278, 8, 12, "#e8e2d0")]
    for i in range(3): o.append(px(806 + i*6, 262, 3, 8, "#ffffff", f'class="st" style="animation-delay:{i*.5}s"'))
    # shelves: books colored by top languages
    o += [px(900, 196, 250, 10, "#6b4a3a"), px(900, 300, 250, 10, "#6b4a3a")]
    bx = 912
    for i, (lang, pct) in enumerate(list(d["langs"].items())[:5]):
        bh = 54 + (hash(lang) % 4) * 8; bw = 22 + min(pct, 50) // 8
        o += [px(bx, 196-bh, bw, bh, LANGCOL.get(lang, ["#2f9e8f","#d9534f","#8e6bd6"][i % 3])), px(bx, 196-bh+10, bw, 4, "#ffffff", 'opacity=".25"')]
        bx += bw + 4
    for i in range(3): o += [px(920 + i*40, 276, 26, 12, AMBER), px(926 + i*40, 288, 14, 12, "#c98a2b")]
    # plant
    o += [px(112, 318, 52, 32, "#8a4f35"), px(132, 262, 8, 56, "#2f9e5b"), px(100, 276, 32, 8, "#2f9e5b"), px(140, 290, 32, 8, "#2f9e5b"), px(108, 300, 24, 8, "#2f9e5b")]
    # cat
    o += [px(990, 330, 84, 20, "#e59a55"), px(1060, 314, 26, 20, "#e59a55"), px(1060, 306, 6, 8, "#e59a55"), px(1078, 306, 6, 8, "#e59a55"), px(962, 340, 30, 8, "#d4852f"), px(1000, 336, 40, 4, "#c9742a")]
    o.append(f'<text x="1096" y="300" font-size="18" fill="{MUTED}" class="zz">z</text>')
    o.append(f'<text x="{W-24}" y="{H-18}" text-anchor="end" font-size="12" fill="{MUTED}">night shift · chrisvinsonk</text>')
    css = (".tw{animation:tw 3s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"
           ".ty{opacity:0;animation:ty 14s infinite}@keyframes ty{0%{opacity:0}6%,92%{opacity:1}100%{opacity:0}}"
           ".cur{animation:bl 1s steps(2) infinite}@keyframes bl{50%{opacity:0}}"
           ".st{animation:st 2s ease-out infinite}@keyframes st{0%{opacity:.7;transform:translateY(0)}100%{opacity:0;transform:translateY(-16px)}}"
           ".zz{animation:zz 3s ease-in-out infinite}@keyframes zz{0%{opacity:0;transform:translateY(8px)}50%{opacity:1}100%{opacity:0;transform:translateY(-10px)}}")
    return svg(W, H, "".join(o), css)

def pixel_avatar(raw):
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert("RGB").resize((28, 28), Image.BILINEAR).resize((156, 156), Image.NEAREST)
        b = io.BytesIO(); im.save(b, "PNG"); return base64.b64encode(b.getvalue()).decode()
    except Exception: return None

def about(d):
    W, H = 1200, 250; o = [card(W, H, "ABOUT")]
    o += [f'<text x="32" y="112" font-size="40" font-weight="800" fill="{TXT}">{E(NAME)}</text>',
          f'<text x="32" y="148" font-size="18" fill="{AMBER}">{E(ROLE)}</text>',
          f'<text x="32" y="182" font-size="17" fill="{TXT}">{E(TAGLINE)}</text>',
          f'<text x="32" y="216" font-size="14" fill="{MUTED}">{d["followers"]} followers · {d["repos"]} repositories · github.com/{USER}</text>']
    o += [px(990, 38, 172, 172, "#ffffff"), px(994, 42, 164, 164, BG)]
    b64 = pixel_avatar(d["avatar"]) if d.get("avatar") else None
    if b64: o.append(f'<image x="998" y="46" width="156" height="156" href="data:image/png;base64,{b64}" style="image-rendering:pixelated"/>')
    else:
        random.seed(5)
        for r in range(13):
            for c in range(7):
                if random.random() > .45:
                    f = random.choice(HEAT[2:])
                    o += [px(998+c*12, 46+r*12, 12, 12, f), px(998+(13-c)*12, 46+r*12, 12, 12, f)]
    return svg(W, H, "".join(o))

def stats(d):
    cur, best = streaks(d["calendar"]) if d["calendar"] else (None, None)
    items = [(f'{d["contributions"]:,}', "CONTRIBUTIONS · 1Y"), (str(d["repos"]), "REPOSITORIES"), (str(d["stars"]), "STARS EARNED"), (f"{best}D" if best is not None else "—", "BEST STREAK")]
    o = [f'<rect x="1" y="1" width="1198" height="118" rx="16" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>']
    for i, (v, l) in enumerate(items):
        x = 40 + i*295
        o += [f'<text x="{x}" y="70" font-size="46" font-weight="800" fill="{TXT}">{v}</text>', f'<text x="{x}" y="98" font-size="14" fill="{MUTED}" letter-spacing="2">{l}</text>']
        if i: o.append(px(x-24, 24, 2, 72, LINE))
    return svg(1200, 120, "".join(o))

def identicon(name, x, y, s=100):
    h = hashlib.sha256(name.encode()).digest(); cell = s // 7; o = [f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="10" fill="#14264d"/>']
    for r in range(5):
        for c in range(4):
            if h[r*4+c] % 2:
                f = "#2f6fd6" if h[20+r] % 3 else CYAN
                for cc in {c, 6-c}: o.append(px(x+4+cc*cell, y+4+(r+1)*cell-cell//2, cell, cell, f))
    return "".join(o)

def projects(d):
    W = 1200; rows = math.ceil(len(d["projects"])/2); H = 70 + rows*150
    o = [f'<text x="0" y="40" font-size="22" fill="{CYAN}" letter-spacing="3">&gt; PROJECTS</text>', f'<line x1="230" y1="34" x2="{W}" y2="34" stroke="{LINE}" stroke-dasharray="4 6" stroke-width="2"/>']
    for i, p in enumerate(d["projects"]):
        x, y = (i % 2)*610, 64 + (i//2)*150
        o.append(f'<rect x="{x+1}" y="{y+1}" width="588" height="128" rx="14" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>')
        o.append(identicon(p["name"], x+20, y+14, 98))
        o.append(f'<text x="{x+140}" y="{y+40}" font-size="20" font-weight="800" fill="{TXT}">{E(p["name"][:30])}</text>')
        for j, ln in enumerate(textwrap.wrap(p["desc"], 46)[:2]):
            o.append(f'<text x="{x+140}" y="{y+66+j*20}" font-size="14" fill="{MUTED}">{E(ln)}</text>')
        o.append(f'<text x="{x+140}" y="{y+112}" font-size="16" fill="{GREEN}">★ {p["stars"]}</text>')
        if p["lang"]:
            o += [f'<circle cx="{x+440}" cy="{y+107}" r="6" fill="{LANGCOL.get(p["lang"], MUTED)}"/>', f'<text x="{x+454}" y="{y+112}" font-size="14" fill="{MUTED}">{E(p["lang"])}</text>']
    return svg(W, H, "".join(o))

def stack(d):
    W = 1200; H = 80 + len(d["langs"])*38; o = [card(W, H, "STACK")]
    for i, (l, p) in enumerate(d["langs"].items()):
        y = 80 + i*38
        o += [f'<text x="32" y="{y+14}" font-size="15" fill="{TXT}">{E(l)}</text>', px(240, y, 820, 16, "#16213f"),
              px(240, y, max(8, int(820*p/100)), 16, LANGCOL.get(l, CYAN)), f'<text x="1080" y="{y+14}" font-size="15" fill="{MUTED}">{p}%</text>']
    return svg(W, H, "".join(o))

def activity(d):
    W, H = 1200, 290; o = [card(W, H, "ACTIVITY")]; cal = d["calendar"]
    if cal:
        cur, best = streaks(cal); weeks = [cal[i:i+7] for i in range(0, len(cal), 7)][-26:]
        mx = max([c for _, c in cal] + [1])
        for wi, wk in enumerate(weeks):
            for di, (_, c) in enumerate(wk):
                lvl = 0 if c == 0 else min(4, 1 + int(3*c/mx)); o.append(px(32+wi*24, 76+di*22, 20, 18, HEAT[lvl], 'rx="3"'))
        side = [("CURRENT STREAK", f"{cur} days"), ("BEST STREAK", f"{best} days"), ("LAST YEAR", f'{d["contributions"]:,}')]
    else:
        for wi in range(26):
            for di in range(7): o.append(px(32+wi*24, 76+di*22, 20, 18, HEAT[0]))
        side = [("CURRENT STREAK", "—"), ("BEST STREAK", "—"), ("LAST YEAR", f'{d["contributions"]:,}')]
        o.append(f'<text x="32" y="270" font-size="12" fill="{MUTED}">heatmap fills in after the first workflow run</text>')
    for i, (k, v) in enumerate(side):
        o += [f'<text x="800" y="{86+i*62}" font-size="13" fill="{MUTED}" letter-spacing="2">{k}</text>', f'<text x="800" y="{116+i*62}" font-size="30" font-weight="800" fill="{TXT}">{v}</text>']
    return svg(W, H, "".join(o))

if __name__ == "__main__":
    d = load(os.environ.get("GITHUB_TOKEN"), "--demo" in sys.argv); os.makedirs(OUT, exist_ok=True)
    for n, f in dict(banner=banner, about=about, stats=stats, projects=projects, stack=stack, activity=activity).items():
        open(os.path.join(OUT, n + ".svg"), "w", encoding="utf-8").write(f(d))
    print("generated", OUT)
