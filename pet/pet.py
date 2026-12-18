#!/usr/bin/env python3
"""The tiny pet at the top of github.com/heymuskann.

It reads my public contribution graph, then draws the pet twice, as pet-light.svg
and pet-dark.svg, and the README shows the one that matches your GitHub theme.
The pet naps until a commit drops in, wakes up, waves while it says "hi, i'm
muskan", puts on glasses for "gtm engineer at supermemory", then hops.

The SVGs use CSS animation only, with the fonts inlined and no scripts, so GitHub
shows them as plain images. The story plays on a 12 second loop: after you've had
time to read, the bubble pops away, the pet naps and the commits drop in again.
Anyone with reduced motion sees the finished picture, standing still. A GitHub Action runs this every six
hours and commits the SVGs when the numbers change. Standard library only.
"""
import base64, datetime as dt, json, os, re, urllib.request

USER = "heymuskann"
JOINED = dt.date(2026, 4, 11)          # the day the account was made: the pet's birthday
HERE = os.path.dirname(os.path.abspath(__file__))

# supermemory's brand colours, with orange as the one accent (the bow)
PAPER, NAVY, FIELD = "#F5F8FD", "#0A182F", "#0562EF"
LSQ, LINE, GROUND = "#6D9EF2", "#9FBFF5", "#DBE6F5"
ORANGE, PEACH, WHITE = "#F58B4B", "#FBC499", "#FFFFFF"
SKYDOT, CLOUD = "#2373F1", "#3A83F3"
THEMES = {
    "light": {"card": PAPER, "edge": GROUND, "accent": FIELD, "text": NAVY, "soft": "#5B6B86", "empty": LINE, "bezel": NAVY},
    "dark": {"card": NAVY, "edge": "#1F2E4A", "accent": LSQ, "text": GROUND, "soft": "#8C9DBA", "empty": "#2C3D5E", "bezel": "#2C3D5E"},
}


# ------------------------------------------------------------------ data
def from_api(token):
    """Inside the GitHub Action: the GraphQL API, which doesn't change shape."""
    query = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar"
             "{weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "profile-pet/1.0"})
    weeks = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def from_page():
    """Anywhere else: the public contribution graph on the profile page."""
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                 headers={"User-Agent": "profile-pet/1.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = {i: d for d, i in re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-[\d-]+)"', html)}
    days = {}
    for i, text in re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', html):
        if i in ids:
            m = re.match(r"\s*(\d[\d,]*)", text)
            days[ids[i]] = int(m.group(1).replace(",", "")) if m else 0
    return days


def calendar():
    token = os.environ.get("GITHUB_TOKEN")
    days = from_api(token) if token else from_page()
    if len(days) < 300:   # something changed shape: keep the last pet rather than draw a wrong one
        raise SystemExit(f"read only {len(days)} days from the contribution graph, so the pet stays as it is")
    return sorted(days.items())


def stats(cal):
    today = dt.date.fromisoformat(cal[-1][0])
    streak = 0
    for k, (_, c) in enumerate(reversed(cal)):
        if c:
            streak += 1
        elif k:           # nothing yet today still counts the streak up to yesterday
            break
    return {"week": sum(c for _, c in cal[-7:]), "streak": streak, "age": (today - JOINED).days}


def plural(n, word):
    return f"{n:,} {word}" + ("" if n == 1 else "s")


# ------------------------------------------------------------------ the pet
BODY = [
    "....................",
    "....................",
    "......oooooooo......",
    "....oobbbbbbbboo....",
    "...obhhbbbbbbbbbo...",
    "..obhbbbbbbbbbbbbo..",
    "..obbbbbbbbbbbbbbo..",
    ".obbbbbbbbbbbbbbbbo.",
    ".obbbbbbbbbbbbbbbbo.",
    ".obccbbbbbbbbbbccbo.",
    ".obbbbbbbbbbbbbbbbo.",
    ".obbbbbbbbbbbbbbbbo.",
    "..obbbbbbbbbbbbbbo..",
    "...oobbbbbbbbbboo...",
    ".....oooooooooo.....",
    "....................",
]
BOW = ["rr...rr", "rRrkrRr", "rRrkrRr", "rr...rr"]
FACES = {
    "sleep": [(4, 8, "e"), (5, 8, "e"), (6, 8, "e"), (13, 8, "e"), (14, 8, "e"), (15, 8, "e"), (9, 10, "m"), (10, 10, "m")],
    "happy": [(4, 8, "e"), (5, 7, "e"), (6, 8, "e"), (13, 8, "e"), (14, 7, "e"), (15, 8, "e"),
              (8, 10, "m"), (9, 10, "m"), (10, 10, "m"), (11, 10, "m"), (9, 11, "t"), (10, 11, "t")],
}
TALK = [(8, 10, "b"), (9, 10, "m"), (10, 10, "m"), (11, 10, "b"), (8, 11, "m"), (9, 11, "t"),
        (10, 11, "t"), (11, 11, "m"), (9, 12, "m"), (10, 12, "m")]
GLASSES = ([(x, 6, "e") for x in (4, 5, 6, 13, 14, 15)] + [(x, 9, "e") for x in (4, 5, 6, 13, 14, 15)]
           + [(x, y, "e") for x in (3, 7, 12, 16) for y in (7, 8)]
           + [(x, 7, "e") for x in (2, 8, 9, 10, 11, 17)] + [(4, 7, "w"), (13, 7, "w")])
PAW = [".ooo.", "ohbbo", "obbbo", "obbbo", ".ooo."]
CLOUDS = ["...##...", ".#####..", "########"]
FLOWER = [".w.", "wfw", ".w.", ".s.", ".s."]
PAL = {"o": NAVY, "b": LINE, "h": WHITE, "c": PEACH, "e": NAVY, "m": NAVY, "t": PEACH,
       "r": ORANGE, "R": "#DE6A2C", "k": "#B44F1B", "w": WHITE, "s": LSQ, "f": PEACH}

# a tiny pixel font, 9 rows: 2 ascender, 5 x-height, 2 descender
GLYPHS = {
    "a": ["....", "....", ".##.", "...#", ".###", "#..#", ".###", "....", "...."],
    "e": ["....", "....", ".##.", "#..#", "####", "#...", ".###", "....", "...."],
    "g": ["....", "....", ".###", "#..#", "#..#", "#..#", ".###", "...#", ".##."],
    "h": ["#...", "#...", "###.", "#..#", "#..#", "#..#", "#..#", "....", "...."],
    "i": ["#", ".", "#", "#", "#", "#", "#", ".", "."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#", "....", "...."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", ".....", "....."],
    "n": ["....", "....", "###.", "#..#", "#..#", "#..#", "#..#", "....", "...."],
    "o": ["....", "....", ".##.", "#..#", "#..#", "#..#", ".##.", "....", "...."],
    "p": ["....", "....", "###.", "#..#", "#..#", "#..#", "###.", "#...", "#..."],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#...", "....", "...."],
    "s": ["....", "....", ".###", "#...", ".##.", "...#", "###.", "....", "...."],
    "t": ["...", ".#.", "###", ".#.", ".#.", ".#.", ".##", "...", "..."],
    "u": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###", "....", "...."],
    "y": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###", "...#", "###."],
    ",": [".", ".", ".", ".", ".", ".", "#", "#", "."],
    "'": ["#", "#", ".", ".", ".", ".", ".", ".", "."],
}
U, SPACE, PITCH = 3, 3, 11     # bubble pixel, columns between words, rows between lines


def wordw(w):
    return sum(len(GLYPHS[c][0]) for c in w) + len(w) - 1


def pixword(w, x0, y0):
    out, col = [], 0
    for ch in w:
        g = GLYPHS[ch]
        gw = len(g[0])
        for r, row in enumerate(g):
            c = 0
            while c < gw:
                if row[c] != "#":
                    c += 1
                    continue
                s = c
                while c < gw and row[c] == "#":
                    c += 1
                out.append(f'<rect x="{x0 + (col + s) * U}" y="{y0 + r * U}" width="{(c - s) * U}" height="{U}"/>')
        col += gw + 1
    return "".join(out)


def sprite(face):
    g = [list(r) for r in BODY]
    for (x, y, c) in face:
        g[y][x] = c
    for j, row in enumerate(BOW):
        for i, c in enumerate(row):
            if c != ".":
                g[1 + j][12 + i] = c
    return ["".join(r) for r in g]


def runs(rows, x0, y0, p):
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            c = row[i]
            if c == ".":
                i += 1
                continue
            s = i
            while i < len(row) and row[i] == c:
                i += 1
            out.append(f'<rect x="{x0 + s * p}" y="{y0 + j * p}" width="{(i - s) * p}" height="{p}" fill="{PAL[c]}"/>')
    return "".join(out)


def cells(lst, x0, y0, p):
    return "".join(f'<rect x="{x0 + x * p}" y="{y0 + y * p}" width="{p}" height="{p}" fill="{PAL[c]}"/>' for x, y, c in lst)


def bubble(fw, fh, tail=4):
    """Pixel speech bubble cells: 1-step rounded corners and a stepped tail on the left."""
    L = tail + 1
    fill = {(c, r) for r in range(1, fh + 1) for c in range(L, L + fw)}
    fill -= {(L, 1), (L + fw - 1, 1), (L, fh), (L + fw - 1, fh)}
    rt = fh - 5
    for i in range(tail):
        fill |= {(c, rt + i) for c in range(L - 1 - i, L)}
    edge = {(c + dc, r + dr) for (c, r) in fill for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))} - fill
    return fill, edge, L, rt + tail - 1


def rects(cellset, x0, y0, col):
    rows = {}
    for (c, r) in cellset:
        rows.setdefault(r, []).append(c)
    out = []
    for r, cs in sorted(rows.items()):
        cs.sort()
        s = prev = cs[0]
        for c in cs[1:] + [None]:
            if c is not None and c == prev + 1:
                prev = c
                continue
            out.append(f'<rect x="{x0 + s * U}" y="{y0 + r * U}" width="{(prev - s + 1) * U}" height="{U}" fill="{col}"/>')
            if c is not None:
                s = prev = c
    return "".join(out)


def font(name):
    return base64.b64encode(open(os.path.join(HERE, "fonts", name), "rb").read()).decode()


FONTS = ("@font-face{font-family:GM;src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}"
         "@font-face{font-family:GS;src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}"
         % (font("GeistMono-var.woff2"), font("Geist-var.woff2")))

CYCLE = 12.0      # one full story, in seconds; the SVG plays it on repeat

CSS = """
.lbl{font:600 11px GM,ui-monospace,Menlo,monospace;letter-spacing:.14em;fill:@ACCENT}
.k{font:500 10.5px GM,ui-monospace,Menlo,monospace;letter-spacing:.1em;fill:@ACCENT}
.v{font:400 13px GM,ui-monospace,Menlo,monospace;fill:@TEXT}
.cap{font:400 14px GS,system-ui,-apple-system,sans-serif;fill:@SOFT}
@keyframes breathe{0%,100%{transform:scale(1,1)}50%{transform:scale(1.02,1.045)}}
@keyframes wave{from{transform:rotate(-12deg)}to{transform:rotate(22deg)}}
@keyframes drift{from{transform:translateX(-12px)}to{transform:translateX(12px)}}
.cl{animation:drift 6s ease-in-out infinite alternate}
.br{animation:breathe 1.5s ease-in-out infinite}
.z{font:600 15px GM,ui-monospace,Menlo,monospace;fill:#FFFFFF;opacity:0;animation:z 1.5s ease-out infinite}
@keyframes z{0%{opacity:0;transform:translate(0,0)}25%{opacity:1}100%{opacity:0;transform:translate(12px,-30px)}}
.plus{font:600 13px GM,ui-monospace,Menlo,monospace;fill:#FFFFFF;opacity:0}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""
POP = "animation-timing-function:cubic-bezier(.3,1.5,.5,1)"
SPRING = "animation-timing-function:cubic-bezier(.3,1.6,.5,1)"
BOUNCE = "animation-timing-function:cubic-bezier(.3,0,.4,1)"
FALL = "animation-timing-function:cubic-bezier(.5,0,.9,.6)"
OUT = "animation-timing-function:ease-out"
AWAY = "animation-timing-function:cubic-bezier(.55,0,1,.45)"


def draw(theme, st):
    W, H, P = 830, 330, 8
    sx, sy, sw, sh = 28, 54, 470, 250
    ground = sy + sh - 34
    px = sx + 44
    py = ground - 15 * P
    mouth = (px + 10 * P, py + 10 * P)
    foot = f"transform-origin:{px + 10 * P}px {ground}px"

    # the story: it naps, two commits drop in, it wakes and says hi word by word, puts on its
    # glasses, hops, waits while you read, then the bubble pops away and it naps again
    T_WAKE, T_BUB, WAVE, T_GLASS, T_HOP, T_OUT, T_SLEEP = 1.4, 2.35, (2.45, 4.05), 4.15, 6.35, 10.9, 11.3
    FALLS = [(0.85, -40), (1.55, 46)]
    LINES = [[("hi,", NAVY, 2.55), ("i'm", NAVY, 2.9), ("muskan", FIELD, 3.25)],
             [("gtm", NAVY, 4.7), ("engineer", NAVY, 5.05)],
             [("at", NAVY, 5.45), ("supermemory", NAVY, 5.8)]]
    asleep, awake = [(0, T_WAKE), (T_SLEEP, CYCLE)], [(T_WAKE, T_SLEEP)]

    kf = {}

    def track(*stops):
        """One looping animation from (seconds, css) stops; a stop's easing runs until the next stop."""
        body = "".join(f"{t / CYCLE * 100:.3f}%{{{css}}}" for t, css in stops)
        return f"animation:{kf.setdefault(body, f'k{len(kf)}')} {CYCLE:g}s linear infinite"

    def shown(*spans):
        """Visible inside each (start, end) span and hidden outside them, as hard cuts."""
        cuts = {0: 0}
        for a, b_ in spans:
            cuts[a] = 1
            if b_ < CYCLE:
                cuts[b_] = 0
        pts = sorted(cuts.items())
        pts.append((CYCLE, pts[-1][1]))
        return track(*[(t, f"opacity:{v};animation-timing-function:step-end") for t, v in pts])

    css = CSS
    for k in ("accent", "text", "soft"):
        css = css.replace("@" + k.upper(), theme[k])
    css = css.replace("\n", "")

    notch = 6
    frame = (f'M{sx + notch} {sy}H{sx + sw - notch}V{sy + notch}H{sx + sw}V{sy + sh - notch}H{sx + sw - notch}V{sy + sh}'
             f'H{sx + notch}V{sy + sh - notch}H{sx}V{sy + notch}H{sx + notch}Z')
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{theme["card"]}" stroke="{theme["edge"]}"/>',
         '<text class="lbl" x="28" y="38">TINY PET</text>',
         f'<defs><pattern id="sd" width="16" height="16" patternUnits="userSpaceOnUse" x="{sx + 7}" y="{sy + 7}">'
         f'<rect width="2" height="2" fill="{SKYDOT}"/></pattern>'
         f'<clipPath id="scr"><path d="{frame}"/></clipPath></defs>',
         f'<path d="{frame}" fill="{FIELD}"/>',
         f'<g clip-path="url(#scr)"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#sd)"/>']
    for cx, cy, dl in [(sx + 34, sy + 22, 0), (sx + 296, sy + 12, -3)]:
        b.append(f'<g class="cl" style="animation-delay:{dl}s" shape-rendering="crispEdges">'
                 + "".join(f'<rect x="{cx + i * P}" y="{cy + j * P}" width="{P}" height="{P}" fill="{CLOUD}"/>'
                           for j, row in enumerate(CLOUDS) for i, ch in enumerate(row) if ch == "#") + "</g>")
    tufts = "".join(f'<rect x="{sx + P + i * P}" y="{ground - P}" width="{P}" height="{P}" fill="{LINE}"/>'
                    for i in range(int(sw / P) - 2) if (i * 7) % 5 == 0)
    b.append(f'<g shape-rendering="crispEdges"><rect x="{sx}" y="{ground}" width="{sw}" height="{P}" fill="{LINE}"/>'
             f'<rect x="{sx}" y="{ground + P}" width="{sw}" height="{sh}" fill="{GROUND}"/>{tufts}</g>')
    for fx in (sx + 262, sx + 306, sx + sw - 58):
        b.append(f'<g shape-rendering="crispEdges">{runs(FLOWER, fx, ground - 5 * P, P)}</g>')
    b.append(f'<rect x="{px + 3 * P}" y="{ground + P - 3}" width="{14 * P}" height="5" fill="{NAVY}" fill-opacity=".16"/>')

    # asleep, breathing
    b.append(f'<g style="opacity:0;{shown(*asleep)}"><g class="br" style="{foot}" shape-rendering="crispEdges">'
             f'{runs(sprite(FACES["sleep"]), px, py, P)}</g></g>')
    # awake: it bobs, talks, waves, puts on glasses and hops (visibility, movement and breathing each get a layer)
    moves = track((0, "transform:translateY(0)"),
                  (T_WAKE, f"transform:translateY(0);{BOUNCE}"),
                  (T_WAKE + .175, f"transform:translateY(-14px);{BOUNCE}"),
                  (T_WAKE + .5, f"transform:translateY(0);{BOUNCE}"),
                  (T_WAKE + .675, f"transform:translateY(-14px);{BOUNCE}"),
                  (T_WAKE + 1, "transform:translateY(0)"),
                  (T_HOP, f"transform:translateY(0);{BOUNCE}"),
                  (T_HOP + .24, f"transform:translateY(-26px);{BOUNCE}"),
                  (T_HOP + .6, "transform:translateY(0)"),
                  (CYCLE, "transform:translateY(0)"))
    glasses = track((0, "opacity:0;transform:translateY(-46px)"),
                    (T_GLASS, f"opacity:0;transform:translateY(-46px);{POP}"),
                    (T_GLASS + .5, "opacity:1;transform:translateY(0)"),
                    (CYCLE, "opacity:1;transform:translateY(0)"))
    talk = shown(*[(t, t + .17) for line in LINES for (_, _, t) in line])
    pivot = f"transform-origin:{px + P}px {py + 9 * P}px"
    happy = [runs(sprite(FACES["happy"]), px, py, P),
             f'<g style="opacity:0;{talk}">{cells(TALK, px, py, P)}</g>',
             f'<g style="{glasses}">{cells(GLASSES, px, py, P)}</g>',
             f'<g style="opacity:0;{shown(WAVE)}"><g style="{pivot};animation:wave .3s ease-in-out infinite alternate">'
             f'{runs(PAW, px - 4 * P, py + 4 * P, P)}</g></g>']
    b.append(f'<g style="{shown(*awake)}"><g style="{moves}"><g class="br" style="{foot}" shape-rendering="crispEdges">'
             f'{"".join(happy)}</g></g></g>')
    zs = "".join(f'<text class="z" x="{px + 20 * P + 2 + k * 3}" y="{py + 44 - k * 4}" style="animation-delay:{k * 0.5:.1f}s">z</text>'
                 for k in range(3))
    b.append(f'<g style="opacity:0;{shown((0, T_WAKE - .3), (T_SLEEP + .2, CYCLE))}">{zs}</g>')
    for t, dx in FALLS:
        fall = track((0, f"opacity:0;transform:translate({dx}px,-130px)"),
                     (t, f"opacity:0;transform:translate({dx}px,-130px);{FALL}"),
                     (t + .033, f"opacity:1;{FALL}"),
                     (t + .4675, f"opacity:1;transform:translate(0,0);{FALL}"),
                     (t + .55, "opacity:0;transform:translate(0,4px)"),
                     (CYCLE, "opacity:0;transform:translate(0,4px)"))
        b.append(f'<g style="opacity:0;{fall}" shape-rendering="crispEdges">'
                 f'<rect x="{mouth[0] - 8}" y="{mouth[1] - 16}" width="16" height="16" fill="{LINE}"/>'
                 f'<rect x="{mouth[0] - 8}" y="{mouth[1] - 16}" width="8" height="8" fill="{WHITE}"/></g>')
        s = t + .47
        plus = track((0, "opacity:0;transform:translateY(4px)"),
                     (s, f"opacity:0;transform:translateY(4px);{OUT}"),
                     (s + .18, f"opacity:1;{OUT}"),
                     (s + .9, "opacity:0;transform:translateY(-22px)"),
                     (CYCLE, "opacity:0;transform:translateY(-22px)"))
        b.append(f'<text class="plus" x="{px + 3 * P}" y="{py + 12}" style="{plus}">+1</text>')
    b.append("</g>")

    # the speech bubble, one word at a time
    widths = [sum(wordw(w) for w, _, _ in line) + SPACE * (len(line) - 1) for line in LINES]
    padx, padt, padb = 4, 4, 2
    fw, fh = max(widths) + 2 * padx, padt + PITCH * (len(LINES) - 1) + 9 + padb
    fill, edge, L, tip_row = bubble(fw, fh)
    bw = (L + fw + 1) * U
    bx, by = sx + sw - 8 - bw, sy + 46
    tx, ty = bx + (L + padx) * U, by + (1 + padt) * U
    words = []
    for k, line in enumerate(LINES):
        col = 0
        for w, colr, t in line:
            pop = track((0, "opacity:0;transform:translateY(6px)"),
                        (t, f"opacity:0;transform:translateY(6px);{SPRING}"),
                        (t + .24, "opacity:1;transform:translateY(0)"),
                        (CYCLE, "opacity:1;transform:translateY(0)"))
            words.append(f'<g fill="{colr}" style="{pop}">{pixword(w, tx + col * U, ty + k * PITCH * U)}</g>')
            col += wordw(w) + SPACE
    bub = track((0, "opacity:0;transform:scale(.25)"),
                (T_BUB, f"opacity:0;transform:scale(.25);{POP}"),
                (T_BUB + .36, "opacity:1;transform:scale(1)"),
                (T_OUT, f"opacity:1;transform:scale(1);{AWAY}"),
                (T_OUT + .22, "opacity:0;transform:scale(.25)"),
                (CYCLE, "opacity:0;transform:scale(.25)"))
    b.append(f'<g style="transform-origin:{bx + 2 * U}px {by + tip_row * U}px;{bub}" '
             f'shape-rendering="crispEdges">{rects(fill, bx, by, WHITE)}{rects(edge, bx, by, NAVY)}{"".join(words)}</g>')
    b.append(f'<path d="{frame}" fill="none" stroke="{theme["bezel"]}" stroke-width="3" shape-rendering="crispEdges"/>')

    # the status panel
    rx, vx = sx + sw + 34, sx + sw + 34 + 112
    rows = [("MOOD", None), ("FED THIS WEEK", plural(st["week"], "contribution")),
            ("STREAK", plural(st["streak"], "day")), ("AGE", plural(st["age"], "day"))]
    for j, (k, v) in enumerate(rows):
        y = 92 + j * 28
        b.append(f'<text class="k" x="{rx}" y="{y}">{k}</text>')
        if v:
            b.append(f'<text class="v" x="{vx}" y="{y}">{v}</text>')
    b.append(f'<text class="v" x="{vx}" y="92" style="opacity:0;{shown(*asleep)}">sleepy</text>')
    b.append(f'<text class="v" x="{vx}" y="92" style="{shown(*awake)}">happy</text>')
    ly = 92 + 4 * 28
    b.append(f'<text class="k" x="{rx}" y="{ly}">LOVE</text>')
    fills = {7: FALLS[0][0] + 0.47, 8: FALLS[1][0] + 0.47, 9: T_HOP + 0.25}
    for s in range(10):
        x = vx + s * 16
        b.append(f'<rect x="{x + .5}" y="{ly - 9.5}" width="11" height="11" fill="none" stroke="{theme["empty"]}"/>')
        anim = f' style="{shown((fills[s], T_SLEEP))}"' if s in fills else ""
        b.append(f'<rect{anim} x="{x}" y="{ly - 10}" width="12" height="12" fill="{theme["accent"]}"/>')
    b.append(f'<text class="cap" x="{rx}" y="{sy + sh - 34}">it eats my commits</text>')
    b.append(f'<text class="cap" x="{rx}" y="{sy + sh - 12}">no commits, it naps</text>')

    title = (f"a tiny pixel pet wakes up when a commit drops in, waves and says: hi, i'm muskan, "
             f"gtm engineer at supermemory. it ate {plural(st['week'], 'contribution')} this week "
             f"and is on a {st['streak']} day streak")
    keyframes = "".join(f"@keyframes {name}{{{body}}}" for body, name in kf.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{title}"><title>{title}</title><style>{FONTS}{css}{keyframes}</style>{"".join(b)}</svg>')

if __name__ == "__main__":
    st = stats(calendar())
    for name, theme in THEMES.items():
        with open(os.path.join(HERE, f"pet-{name}.svg"), "w") as f:
            f.write(draw(theme, st))
    print(f"this week {st['week']}, streak {st['streak']}, age {st['age']} days")
