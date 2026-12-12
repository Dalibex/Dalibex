"""HUD-style SVG panels for the Dalibex profile README.

Usage: python -I gen_assets.py <gh.json> <output_dir>
gh.json is the answer to stats.graphql (stats, languages, contribution calendar).
The update-readme workflow runs this every day.
"""
import base64
import json
import sys
import textwrap
from collections import Counter
from html import escape
from pathlib import Path

DATA = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["data"]["user"]
OUT = Path(sys.argv[2])
# Only public repos: the workflow token cannot see private ones, and a local run must match it.
ALL_REPOS = {r["name"]: r for r in DATA["repositories"]["nodes"] if not r.get("isPrivate")}
# Stats and languages count only my own work, not forks.
DATA["repositories"]["nodes"] = [r for r in ALL_REPOS.values() if not r["isFork"]]
OUT.mkdir(parents=True, exist_ok=True)

BG = "#08090a"
PANEL = "#0d0f10"
PANEL2 = "#131617"
LINE = "#1f2423"
TEXT = "#e8ecea"
MUTED = "#8a938f"
DIM = "#4e5753"
GREEN = "#4cc38a"
FRAME = "#2c3431"
NEON = "#7fe0ae"
LIME = "#b6f24a"
DARKG = "#0f2a1c"
STAR = "#f5c518"
SANS = "Bahnschrift, 'DIN Alternate', 'Roboto Condensed', 'Arial Narrow', 'Segoe UI', sans-serif"
MONO = "ui-monospace, 'Cascadia Mono', SFMono-Regular, Menlo, Consolas, monospace"
EASE = 'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"'


def svg(w, h, label, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title><defs>{defs}'
        f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'
        f'<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121514"/>'
        f'<stop offset="1" stop-color="{PANEL}"/></linearGradient>'
        f'</defs><style>@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>{body}</svg>'
    )


def t(x, y, s, size, fill=TEXT, font=SANS, weight="normal", anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'
    )


def brackets(x, y, w, h, n=18, color=GREEN, sw=3):
    """HUD corner brackets around a box."""
    p = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        p.append(f"M{cx},{cy + dy * n} L{cx},{cy} L{cx + dx * n},{cy}")
    return f'<path d="{" ".join(p)}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def hatch(x, y, n=6, color=GREEN):
    """The little ////// stripes next to panel titles."""
    return "".join(
        f'<path d="M{x + i * 7},{y + 10} L{x + i * 7 + 5},{y} L{x + i * 7 + 8},{y} L{x + i * 7 + 3},{y + 10}Z" '
        f'fill="{color}" opacity="{0.25 + 0.12 * i:.2f}"/>'
        for i in range(n)
    )


def panel(w, h, title=None, tag=None):
    """Rounded panel with HUD corners, a notched title tab and a tiny tag top-right."""
    els = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="url(#pg)" stroke="{LINE}" stroke-width="2"/>',
        f'<path d="M12,2 H{w - 12}" stroke="#ffffff" stroke-opacity="0.05"/>',
        brackets(6, 6, w - 12, h - 12, 16, FRAME, 2.5),
    ]
    if title:
        tw = len(title) * 11.2 + 28
        els.append(
            f'<path d="M6,6 L{tw},6 L{tw + 14},20 L{w - 160},20" fill="none" stroke="{FRAME}" '
            f'stroke-width="2"/>'
        )
        els.append(hatch(tw + 22, 9, 5))
        els.append(t(24, 44, escape(title), 21, TEXT, SANS, "bold"))
    if tag:
        els.append(t(w - 22, 44, escape(tag), 10, DIM, MONO, anchor="end", extra='letter-spacing="1"'))
    return "".join(els)


BRAND = {
    "Java": "#f89820", "Python": "#3776ab", "TypeScript": "#3178c6", "Spring": "#6db33f",
    "Docker": "#2496ed", "Linux": "#fcc624", "Proxmox": "#e57000", "Ansible": "#ee0000",
    "JavaScript": "#f7df1e",
}
LANG_COLOR = BRAND
# Simple Icons (CC0) 24x24 paths, read from ./icons/<name>.svg
ICONS = {}
for _name in BRAND:
    _f = Path(__file__).with_name("icons") / f"{_name.lower()}.svg"
    if _f.exists():
        ICONS[_name] = __import__("re").search(r'<path d="([^"]+)"', _f.read_text(encoding="utf-8")).group(1)


def chip(x, y, label, color=None, size=14, filled=False):
    color = color or BRAND.get(label, GREEN)
    w = len(label) * size * 0.6 + 22
    filled = filled or label in BRAND
    fill = f'fill="{color}" fill-opacity="0.14"' if filled else f'fill="{PANEL2}"'
    if label in ICONS:
        w += 10
        mark = (f'<path d="{ICONS[label]}" fill="{color}" '
                f'transform="translate({x + 7} {y + 5}) scale({16 / 24:.4f})"/>')
        tx = x + 28
    else:
        mark = f'<rect x="{x + 8}" y="{y + 10}" width="6" height="6" fill="{color}"/>'
        tx = x + 20
    return (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="5" {fill} stroke="{color if filled else LINE}" stroke-width="1.5"/>'
        + mark + t(f"{tx}", y + 18, escape(label), size, TEXT, MONO)
    ), w


def chips(x, y, labels, maxw, size=14, color=None):
    out, cx, cy = [], x, y
    for lab in labels:
        w = len(lab) * size * 0.6 + 22 + (10 if lab in ICONS else 0)
        if cx + w > x + maxw:
            cx, cy = x, cy + 34
        s, w = chip(cx, cy, lab, color, size)
        out.append(s)
        cx += w + 8
    return "".join(out)


def blink(dur=1.2):
    return (f'<animate attributeName="opacity" values="1;0.2;1" keyTimes="0;0.5;1" {EASE} '
            f'dur="{dur}s" repeatCount="indefinite"/>')


# ------------------------------------------------------------------ header
def header():
    w, h = 1000, 380
    defs = (
        f'<radialGradient id="aura" cx="0.78" cy="0.5" r="0.45"><stop offset="0" stop-color="{GREEN}" stop-opacity="0.12"/>'
        f'<stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="crys" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{LIME}"/>'
        f'<stop offset="0.5" stop-color="{GREEN}"/><stop offset="1" stop-color="#0b3d24"/></linearGradient>'
        f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NEON}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{NEON}" stop-opacity="0.07"/></linearGradient>'
        f'<clipPath id="hud"><rect x="16" y="52" width="{w - 32}" height="{h - 68}" rx="4"/></clipPath>'
        f'<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M28,0 L0,0 L0,28" fill="none" stroke="{TEXT}" stroke-opacity="0.035"/></pattern>'
    )
    els = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
        f'<rect x="1" y="1" width="{w - 2}" height="38" rx="12" fill="{PANEL2}"/>',
        f'<rect x="1" y="28" width="{w - 2}" height="12" fill="{PANEL2}"/>',
        f'<rect x="1" y="40" width="{w - 2}" height="1" fill="{LINE}"/>',
    ]
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        els.append(f'<circle cx="{24 + i * 20}" cy="20" r="6" fill="{c}"/>')
    els.append(t(w / 2, 25, "dalibex@github: ~/operator", 13, MUTED, MONO, anchor="middle"))

    els.append('<g clip-path="url(#hud)">')
    els.append(f'<rect x="16" y="52" width="{w - 32}" height="{h - 68}" fill="{PANEL}"/>')
    els.append(f'<rect x="16" y="52" width="{w - 32}" height="{h - 68}" fill="url(#grid)"/>')
    els.append(f'<rect x="16" y="52" width="{w - 32}" height="{h - 68}" fill="url(#aura)"/>')
    # moving scanline
    els.append(
        f'<rect x="16" y="0" width="{w - 32}" height="60" fill="url(#scan)">'
        f'<animate attributeName="y" values="-60;{h}" dur="5s" repeatCount="indefinite"/></rect>'
    )

    # operator portrait, embedded as base64 (GitHub blocks external images inside SVGs)
    art = Path(__file__).with_name("operator.jpg")
    ih = h - 68
    iw = round(614 * ih / 414)
    ix = w - 16 - iw
    b64 = base64.b64encode(art.read_bytes()).decode()
    defs += (
        f'<linearGradient id="fade" x1="{ix}" y1="0" x2="{ix + 170}" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
        f'<mask id="artmask"><rect x="{ix}" y="52" width="{iw}" height="{ih}" fill="url(#fade)"/></mask>'
    )
    els.append(
        f'<image href="data:image/jpeg;base64,{b64}" x="{ix}" y="52" width="{iw}" height="{ih}" '
        f'preserveAspectRatio="xMidYMid slice" mask="url(#artmask)"/>'
    )
    els.append(f'<rect x="{ix}" y="52" width="{iw}" height="{ih}" fill="url(#grid)" mask="url(#artmask)" opacity="0.6"/>')
    defs += (f'<linearGradient id="vig" x1="0" y1="0" x2="0" y2="1"><stop offset="0.6" stop-color="{BG}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{BG}" stop-opacity="0.75"/></linearGradient>')
    els.append(f'<rect x="{ix}" y="52" width="{iw}" height="{ih}" fill="url(#vig)"/>')
    # small orbiting shards
    for i, (sx, sy, s, d) in enumerate(((672, 112, 12, 3.2), (918, 150, 9, 3.8), (930, 290, 14, 4.4), (656, 300, 8, 3.6))):
        els.append(
            f'<polygon points="{sx},{sy - s} {sx + s * 0.45},{sy} {sx},{sy + s} {sx - s * 0.45},{sy}" '
            f'fill="{LIME}" opacity="0.7"><animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 -8;0 0" keyTimes="0;0.5;1" {EASE} dur="{d}s" repeatCount="indefinite"/></polygon>'
        )
    # readouts
    els.append("</g>")

    # readouts, with real numbers
    cc = DATA["contributionsCollection"]
    ro = [("ACTIVE SINCE", DATA["createdAt"][:4]), ("REPOS", str(len(DATA["repositories"]["nodes"]))),
          ("CONTRIB/YR", str(cc["contributionCalendar"]["totalContributions"]))]
    for i, (k, v) in enumerate(ro):
        els.append(t(956, 86 + i * 16, f'<tspan fill="{MUTED}">{k}</tspan> <tspan fill="{TEXT}">{v}</tspan>', 11, MUTED,
                     MONO, anchor="end", extra='paint-order="stroke" stroke="#0b0f13" stroke-width="3"'))
    # HUD frame of the inner area
    els.append(brackets(24, 60, w - 48, h - 84, 30, FRAME, 3))
    els.append(f'<path d="M58,60 L220,60 L236,72 L280,72" fill="none" stroke="{FRAME}" stroke-width="2"/>')
    els.append(hatch(290, 64, 7))

    # titles
    els.append(t(56, 132, "OPERATOR OVERVIEW <tspan fill='#4cc38a'>//</tspan>", 50, TEXT, SANS, "bold", extra='letter-spacing="0.5"'))
    els.append(t(56, 186, "DALIBEX", 52, GREEN, SANS, "bold", extra='letter-spacing="2"'))
    els.append(t(56, 220, "SOFTWARE ENGINEER // BACKEND · INFRA · PLUGINS", 20, MUTED, SANS))
    # status badge
    els.append(f'<rect x="56" y="236" width="252" height="32" rx="4" fill="{PANEL2}" '
               f'stroke="{FRAME}" stroke-width="1.5"/>')
    els.append(f'<circle cx="74" cy="252" r="5" fill="{NEON}">{blink()}</circle>')
    els.append(t(88, 258, "STATUS: ONLINE // ACTIVE", 17, TEXT, SANS, "bold"))
    els.append(chips(56, 284, ["Java", "Python", "TypeScript", "Spring", "Docker", "Linux", "Proxmox", "Ansible"], 560))
    label = "Operator overview: Dalibex, software engineer (backend, infra, plugins). Status online. Stack: Java, Python, TypeScript, Spring, Docker, Linux, Proxmox, Ansible."
    return svg(w, h, label, "".join(els), defs)


# ------------------------------------------------------------------ about
def icon(kind, x, y):
    g = GREEN
    shapes = {
        "role": f'<rect x="{x}" y="{y + 4}" width="16" height="12" rx="2" fill="{g}"/><rect x="{x + 5}" y="{y}" width="6" height="5" fill="none" stroke="{g}" stroke-width="2"/>',
        "work": f'<rect x="{x}" y="{y}" width="16" height="11" rx="1" fill="none" stroke="{g}" stroke-width="2"/><rect x="{x + 4}" y="{y + 13}" width="8" height="3" fill="{g}"/>',
        "focus": f'<circle cx="{x + 8}" cy="{y + 8}" r="7" fill="none" stroke="{g}" stroke-width="2"/><circle cx="{x + 8}" cy="{y + 8}" r="2.5" fill="{g}"/>',
        "infra": f'<rect x="{x}" y="{y}" width="16" height="6" rx="1" fill="{g}"/><rect x="{x}" y="{y + 9}" width="16" height="6" rx="1" fill="{g}" opacity="0.6"/>',
        "hobby": f'<polygon points="{x + 8},{y} {x + 16},{y + 8} {x + 8},{y + 16} {x},{y + 8}" fill="{g}"/>',
        "lang": f'<circle cx="{x + 8}" cy="{y + 8}" r="7" fill="none" stroke="{g}" stroke-width="2"/><path d="M{x + 1},{y + 8} H{x + 15} M{x + 8},{y + 1} C{x + 3},{y + 6} {x + 3},{y + 10} {x + 8},{y + 15} C{x + 13},{y + 10} {x + 13},{y + 6} {x + 8},{y + 1}" fill="none" stroke="{g}" stroke-width="1.5"/>',
    }
    return shapes[kind]


def about():
    w, h = 1000, 300
    rows = [
        ("role", "Role", "Software Engineering student"),
        ("work", "Work", "IT Support & SysAdmin intern"),
        ("focus", "Current focus", "DevSecOps, Platform Engineering, Cloud"),
        ("infra", "Infra", "Linux, Proxmox, Docker, Ansible, VPN, monitoring"),
        ("hobby", "Side ops", "Hytale & Minecraft plugins, modding, hackathons"),
        ("lang", "Languages", "Spanish (native), English (advanced), Japanese (starter)"),
    ]
    els = [panel(w, h, tag="PERSONNEL FILE")]
    els.append(f'<rect x="28" y="30" width="3" height="30" fill="{GREEN}"/>')
    els.append(t(46, 52, "“Systems, plugins and more.”", 21, TEXT, MONO, extra='font-style="italic"'))
    for i, (k, label, val) in enumerate(rows):
        y = 98 + i * 32
        els.append(icon(k, 30, y - 14))
        els.append(t(58, y, f'<tspan font-weight="bold">{escape(label)}:</tspan> <tspan fill="#c9d4de">{escape(val)}</tspan>', 19))
    label = "About me. " + "; ".join(f"{l}: {v}" for _, l, v in rows)
    return svg(w, h, label, "".join(els))


# ------------------------------------------------------------------ project cards


def project(repo, tag=None):
    """Card for one repository; name, description, language and stars come from GitHub."""
    r = ALL_REPOS.get(repo)
    if r is None:
        print(f"warning: {repo} is missing or private; keeping its previous card", file=sys.stderr)
        return None
    lang = (r["primaryLanguage"] or {}).get("name", "")
    stars = r["stargazerCount"] or None
    w, h = 490, 186
    els = [panel(w, h)]
    els.append(f'<rect x="26" y="30" width="16" height="20" rx="2" fill="none" stroke="{MUTED}" stroke-width="2"/>'
               f'<rect x="30" y="44" width="8" height="2" fill="{MUTED}"/>')
    size = 23 if len(repo) <= 26 else max(16, int(23 * 26 / len(repo)))
    els.append(t(52, 47, escape(repo), size, TEXT, SANS, "bold"))
    if stars is not None:
        els.append(f'<path d="M{w - 74},33 l3.5,7 7.6,1.1 -5.5,5.4 1.3,7.6 -6.9,-3.6 -6.9,3.6 1.3,-7.6 -5.5,-5.4 7.6,-1.1z" fill="{STAR}"/>')
        els.append(t(w - 26, 51, str(stars), 21, TEXT, SANS, "bold", "end"))
    y = 80
    if r["isFork"] and r["parent"]:
        els.append(t(26, 72, "forked from " + escape(r["parent"]["nameWithOwner"]), 12, DIM, MONO))
        y = 98
    desc = textwrap.wrap(r["description"] or "", 54)
    max_lines = 3 if y == 80 else 2
    if len(desc) > max_lines:
        desc = desc[:max_lines]
        desc[-1] = desc[-1].rstrip(" .,") + "…"
    for i, line in enumerate(desc):
        els.append(t(26, y + i * 21, escape(line), 16, "#c9d4de"))
    lc = LANG_COLOR.get(lang, GREEN)
    els.append(f'<rect x="1" y="34" width="3" height="{h - 68}" rx="1.5" fill="{lc}" opacity="0.85"/>')
    cx = 26
    if lang:
        s, lw = chip(cx, 142, lang, lc, 13, filled=True)
        els.append(s)
        cx += lw + 8
    if tag:
        s2, _ = chip(cx, 142, tag, DIM, 13)
        els.append(s2)
    return svg(w, h, f"{repo}: {r['description'] or ''} Language: {lang}.", "".join(els))


# ------------------------------------------------------------------ stats + telemetry
def stats():
    w, h = 490, 236
    cc = DATA["contributionsCollection"]
    repos = DATA["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    items = [
        ("Commits", cc["totalCommitContributions"], "commit"),
        ("PRs", DATA["pullRequests"]["totalCount"], "pr"),
        ("Stars", stars, "star"),
        ("Repos", len(repos), "repo"),
    ]
    els = [panel(w, h, "GITHUB STATS", "COMMITS: LAST 365 DAYS")]
    for i, (lab, val, kind) in enumerate(items):
        x = 26 + i * 112
        y = 82
        if kind == "commit":
            ic = f'<circle cx="{x + 9}" cy="{y}" r="6" fill="none" stroke="{MUTED}" stroke-width="2"/><path d="M{x - 3},{y} H{x + 3} M{x + 15},{y} H{x + 21}" stroke="{MUTED}" stroke-width="2"/>'
        elif kind == "pr":
            ic = f'<circle cx="{x + 3}" cy="{y - 6}" r="3" fill="none" stroke="{MUTED}" stroke-width="2"/><circle cx="{x + 3}" cy="{y + 7}" r="3" fill="none" stroke="{MUTED}" stroke-width="2"/><circle cx="{x + 15}" cy="{y + 7}" r="3" fill="none" stroke="{MUTED}" stroke-width="2"/><path d="M{x + 3},{y - 3} V{y + 4} M{x + 15},{y + 4} V{y - 6} H{x + 9}" fill="none" stroke="{MUTED}" stroke-width="2"/>'
        elif kind == "star":
            ic = f'<path d="M{x + 9},{y - 9} l3,6.5 7,1 -5,5 1.2,7 -6.2,-3.3 -6.2,3.3 1.2,-7 -5,-5 7,-1z" fill="{STAR}"/>'
        else:
            ic = f'<rect x="{x + 2}" y="{y - 8}" width="14" height="17" rx="2" fill="none" stroke="{MUTED}" stroke-width="2"/>'
        els.append(ic)
        els.append(t(x, y + 32, lab, 16, MUTED))
        els.append(t(x, y + 68, f"{val:,}", 36, TEXT, SANS, "bold"))
    total = cc["contributionCalendar"]["totalContributions"]
    weekly = [sum(d["contributionCount"] for d in wk["contributionDays"]) for wk in cc["contributionCalendar"]["weeks"]]
    top_, y0, y1, x0, x1 = max(weekly) or 1, 200, 168, 26, w - 26
    pts = [(x0 + (x1 - x0) * i / (len(weekly) - 1), y0 - (y0 - y1) * v / top_) for i, v in enumerate(weekly)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    els.append(f'<path d="M{x0},{y0} L{line.replace(" ", " L")} L{x1},{y0}Z" fill="{GREEN}" fill-opacity="0.10"/>')
    els.append(f'<polyline points="{line}" fill="none" stroke="{GREEN}" stroke-width="1.6" stroke-linejoin="round" '
               f'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" '
               f'values="1;0" dur="2s" fill="freeze"/></polyline>')
    els.append(f'<path d="M{x0},{y0} H{x1}" stroke="{LINE}"/>')
    els.append(t(x0, 220, "WEEKLY CONTRIBUTIONS", 10, DIM, MONO, extra='letter-spacing="1"'))
    els.append(t(w - 26, 220, f"{total:,} TOTAL", 10, DIM, MONO, anchor="end", extra='letter-spacing="1"'))
    return svg(w, h, f"GitHub stats: {items[0][1]} commits, {items[1][1]} pull requests, {stars} stars, {len(repos)} repositories.",
               "".join(els))


def telemetry():
    w, h = 490, 236
    c = Counter()
    for r in DATA["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            c[e["node"]["name"]] += e["size"]
    total = sum(c.values())
    top = c.most_common(3)
    rows = [(n, v / total) for n, v in top]
    rows.append(("Other", 1 - sum(p for _, p in rows)))
    els = [panel(w, h, "TECH STACK TELEMETRY", "BY CODE SIZE")]
    bw = w - 52
    for i, (n, p) in enumerate(rows):
        y = 88 + i * 38
        els.append(t(26, y, escape(n), 17, TEXT))
        els.append(t(w - 26, y, f"{p * 100:.0f}%", 17, MUTED, SANS, "bold", "end"))
        els.append(f'<rect x="26" y="{y + 8}" width="{bw}" height="6" rx="3" fill="{LINE}"/>')
        els.append(f'<rect x="26" y="{y + 8}" width="0" height="6" rx="3" fill="{GREEN if i < 3 else DIM}">'
                   f'<animate attributeName="width" values="0;{bw * p:.0f}" begin="{0.2 * i:.1f}s" dur="1.2s" fill="freeze"/></rect>')
    return svg(w, h, "Tech stack telemetry: " + ", ".join(f"{n} {p * 100:.0f}%" for n, p in rows), "".join(els))


def contributions():
    weeks = DATA["contributionsCollection"]["contributionCalendar"]["weeks"]
    total = DATA["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    w, h = 1000, 268
    cell, gap = 13, 4
    gx = (w - len(weeks) * (cell + gap) + gap) / 2
    gy = 104
    counts = sorted(d["contributionCount"] for wk in weeks for d in wk["contributionDays"] if d["contributionCount"])
    q = [counts[int(len(counts) * f)] for f in (0.25, 0.5, 0.75)] if counts else [1, 2, 3]
    shades = ["#151918", "#1c3a2c", "#2a6347", "#3f9a6c", "#6fd3a0"]

    def level(n):
        if n == 0:
            return 0
        return 1 + sum(n > x for x in q)

    els = [panel(w, h, "CONTRIBUTION ACTIVITY", "365-DAY OPERATIONS LOG")]
    els.append(t(24, 68, f"{total:,} contributions in the last year", 16, MUTED))
    cells = []
    for i, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            j = int(__import__("datetime").date.fromisoformat(d["date"]).isoweekday() % 7)
            cells.append(f'<rect x="{gx + i * (cell + gap):.1f}" y="{gy + j * (cell + gap)}" width="{cell}" height="{cell}" rx="2" '
                         f'fill="{shades[level(d["contributionCount"])]}"/>')
    els.append("".join(cells))
    import datetime as _dt
    last = None
    for i, wk in enumerate(weeks):
        m = _dt.date.fromisoformat(wk["contributionDays"][0]["date"]).month
        if m != last and i < len(weeks) - 2:
            if last is not None or wk["contributionDays"][0]["date"][8:] <= "07":
                els.append(t(f"{gx + i * (cell + gap):.1f}", gy - 8, _dt.date(2000, m, 1).strftime("%b"), 10, DIM, MONO))
            last = m
    for j, dn in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        els.append(t(f"{gx - 6:.1f}", gy + j * (cell + gap) + 10, dn, 9, DIM, MONO, anchor="end"))
    # scanning column
    gh = 7 * (cell + gap)
    els.append(f'<rect x="{gx - 4}" y="{gy - 6}" width="{cell + 8}" height="{gh + 8}" fill="{TEXT}" opacity="0.06" rx="3">'
               f'<animate attributeName="x" values="{gx - 4};{gx + (len(weeks) - 1) * (cell + gap) - 4}" dur="7s" repeatCount="indefinite"/></rect>')
    # legend
    lx = w - 26 - 5 * 17 - 70
    els.append(t(lx - 8, h - 20, "Less", 11, DIM, MONO, anchor="end"))
    for i, s in enumerate(shades):
        els.append(f'<rect x="{lx + i * 17}" y="{h - 31}" width="{cell}" height="{cell}" rx="2" fill="{s}"/>')
    els.append(t(lx + 5 * 17 + 4, h - 20, "More", 11, DIM, MONO))
    return svg(w, h, f"Contribution activity: {total} contributions in the last year.", "".join(els))


# ------------------------------------------------------------------ socials
def social(name, handle, kind):
    w, h = 240, 74
    g = MUTED
    x, y = 22, 22
    icons = {
        "web": f'<circle cx="{x + 15}" cy="{y + 15}" r="13" fill="none" stroke="{g}" stroke-width="2.5"/><path d="M{x + 2},{y + 15} H{x + 28} M{x + 15},{y + 2} C{x + 7},{y + 10} {x + 7},{y + 20} {x + 15},{y + 28} C{x + 23},{y + 20} {x + 23},{y + 10} {x + 15},{y + 2}" fill="none" stroke="{g}" stroke-width="2"/>',
        "yt": f'<rect x="{x}" y="{y + 3}" width="30" height="24" rx="7" fill="{g}"/><polygon points="{x + 12},{y + 9} {x + 21},{y + 15} {x + 12},{y + 21}" fill="{PANEL}"/>',
        "dc": f'<path d="M{x},{y + 6} Q{x + 15},{y - 2} {x + 30},{y + 6} L{x + 30},{y + 22} Q{x + 15},{y + 30} {x},{y + 22}Z" fill="{g}"/><circle cx="{x + 10}" cy="{y + 15}" r="3" fill="{PANEL}"/><circle cx="{x + 20}" cy="{y + 15}" r="3" fill="{PANEL}"/>',
        "mail": f'<rect x="{x}" y="{y + 4}" width="30" height="22" rx="3" fill="none" stroke="{g}" stroke-width="2.5"/><path d="M{x + 1},{y + 6} L{x + 15},{y + 17} L{x + 29},{y + 6}" fill="none" stroke="{g}" stroke-width="2.5"/>',
    }
    els = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>',
        brackets(5, 5, w - 10, h - 10, 10, FRAME, 2),
        icons[kind],
        t(68, 34, escape(name), 18, TEXT, SANS, "bold"),
        t(68, 54, escape(handle), 14, MUTED),
    ]
    return svg(w, h, f"{name}: {handle}", "".join(els))


def footer():
    w, h = 1000, 44
    els = [
        f'<rect x="0" y="21" width="{w}" height="2" fill="{LINE}"/>',
        f'<rect x="0" y="21" width="140" height="2" fill="{GREEN}"><animate attributeName="x" values="-140;{w}" dur="6s" repeatCount="indefinite"/></rect>',
        f'<rect x="{w / 2 - 170}" y="8" width="340" height="28" rx="4" fill="{BG}" stroke="{LINE}"/>',
        f'<circle cx="{w / 2 - 150}" cy="22" r="4" fill="{NEON}">{blink()}</circle>',
        t(w / 2 + 6, 27, "END OF FILE // THANKS FOR STOPPING BY", 13, MUTED, MONO, anchor="middle"),
    ]
    return svg(w, h, "", "".join(els))


files = {
    "hud-header.svg": header(),
    "hud-about.svg": about(),
    "stats.svg": stats(),
    "telemetry.svg": telemetry(),
    "contributions.svg": contributions(),
    "hud-footer.svg": footer(),
    "card-urban-incidence-manager.svg": project("urban-incidence-manager", "Spring · React · Expo"),
    "card-eloud-uhc.svg": project("eloud-uhc", "Minecraft · Paper"),
    "card-minecraft-mod-test.svg": project("minecraft-mod-test", "Minecraft modding"),
    "card-satellite-wildfire.svg": project("satellite-wildfire-detection-and-analysis", "Vercel"),
    "card-agent-team-kit.svg": project("agent-team-kit", "Claude Code plugin"),
    "card-discord-bot-gaia.svg": project("discord-bot-gaia"),
    "soc-portfolio.svg": social("Portfolio", "dalibex.dev", "web"),
    "soc-youtube.svg": social("YouTube", "@Dalibex", "yt"),
    "soc-discord.svg": social("Discord", "join the server", "dc"),
    "soc-email.svg": social("Email", "contact me", "mail"),
}
for name, content in files.items():
    if content is None:
        continue
    (OUT / name).write_text(content, encoding="utf-8")
    print(name, len(content), "bytes")
