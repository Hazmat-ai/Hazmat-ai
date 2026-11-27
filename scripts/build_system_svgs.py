#!/usr/bin/env python3
"""
Generates the System-window themed SVG assets for the Hazmat-ai profile README.

Every asset shares one 18-second colour cycle:
    System blue  ->  monarch purple  ->  red-gate crimson  ->  back to blue
Colour changes use SMIL <animate> so they run inside GitHub's <img> rendering.
Motion (glitches, sparks, spins) uses CSS keyframes. If a viewer freezes animation,
every asset still reads cleanly in its blue phase.

Usage:  python3 scripts/build_system_svgs.py assets/system
"""
import os, random, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/system"
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI','Helvetica Neue',Arial,'DejaVu Sans',sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
BG, TEXT, DIM = "#04060d", "#dcefff", "#7d97bb"
RANK = {"S": "#ff3d6e", "A": "#b06bff", "B": "#3aa8ff", "C": "#2fd6b5", "D": "#7ddc5a", "E": "#9aa4b5"}

# ---- the shared phase cycle -------------------------------------------------
DUR = "18s"
KT = "0;.25;.33;.58;.66;.92;1"           # hold blue, fade, hold purple, fade, hold red, fade
LINE3 = ("#3aa8ff", "#8b5cff", "#ff2e5b")   # borders, bars
CYAN3 = ("#7fdcff", "#c9adff", "#ff8fa8")   # accent text, brackets
DEEP3 = ("#0b1c38", "#160d38", "#2a0a18")   # panel tint
AURA3 = ("#2a3cff", "#5b1fd6", "#c0102f")   # gate glow
LINE, CYAN = LINE3[0], CYAN3[0]

def cyc(attr, c3, begin="0s"):
    b, p, r = c3
    return (f'<animate attributeName="{attr}" values="{b};{b};{p};{p};{r};{r};{b}" keyTimes="{KT}" '
            f'dur="{DUR}" begin="{begin}" repeatCount="indefinite"/>')

def phase(i):
    """Opacity animation that shows an element only during phase i (0 blue, 1 purple, 2 red)."""
    v = ["1;1;0;0;0;0;1", "0;0;1;1;0;0;0", "0;0;0;0;1;1;0"][i]
    return f'<animate attributeName="opacity" values="{v}" keyTimes="{KT}" dur="{DUR}" repeatCount="indefinite"/>'

KT_CUT = "0;.285;.29;.615;.62;.955;.96;1"
def phase_cut(i):
    """Like phase(), but a near-instant cut halfway through each colour fade (for swapping text)."""
    v = ["1;1;0;0;0;0;1;1", "0;0;1;1;0;0;0;0", "0;0;0;0;1;1;0;0"][i]
    return f'<animate attributeName="opacity" values="{v}" keyTimes="{KT_CUT}" dur="{DUR}" repeatCount="indefinite"/>'

def runner(perim, color=CYAN, dur=7, width=2, length=160, c3=CYAN3):
    """Stroke attrs + children for a light that runs around a shape's outline."""
    return (f'fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-dasharray="{length} {perim}" filter="url(#glow)"',
            f'<animate attributeName="stroke-dashoffset" from="0" to="-{perim + length}" dur="{dur}s" repeatCount="indefinite"/>'
            + (cyc("stroke", c3) if c3 else ""))

COMMON_STYLE = f"""
  .sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
  @keyframes fadeUp{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
  @keyframes soft{{from{{opacity:.35}}to{{opacity:1}}}}
  @keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
  @keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
  @keyframes grow{{from{{transform:scaleX(.25)}}to{{transform:scaleX(1)}}}}
  @keyframes spin{{to{{transform:rotate(360deg)}}}}
  @keyframes spinr{{to{{transform:rotate(-360deg)}}}}
  @keyframes rise{{0%{{transform:translateY(0);opacity:0}}15%{{opacity:.9}}100%{{transform:translateY(-160px);opacity:0}}}}
  @keyframes riseS{{0%{{transform:translateY(0);opacity:0}}20%{{opacity:.9}}100%{{transform:translateY(-90px);opacity:0}}}}
  @keyframes draw{{from{{stroke-dashoffset:14}}to{{stroke-dashoffset:0}}}}
  @keyframes glitchA{{0%,88%,100%{{opacity:0;transform:none}}89%{{opacity:.85;transform:translate(-5px,1px)}}91%{{opacity:.85;transform:translate(4px,-2px)}}93%{{opacity:.6;transform:translate(-2px,2px)}}94%{{opacity:0}}}}
  @keyframes glitchB{{0%,88%,100%{{opacity:0;transform:none}}89%{{opacity:.85;transform:translate(5px,-1px)}}91%{{opacity:.85;transform:translate(-4px,2px)}}93%{{opacity:.6;transform:translate(3px,-1px)}}94%{{opacity:0}}}}
  @keyframes flicker{{0%,100%{{opacity:1}}41%{{opacity:1}}42%{{opacity:.35}}43%{{opacity:1}}77%{{opacity:1}}78%{{opacity:.5}}80%{{opacity:1}}}}
  @keyframes zap{{0%,82%,100%{{opacity:0}}84%{{opacity:1}}86%{{opacity:.2}}88%{{opacity:1}}91%{{opacity:0}}}}
  @keyframes shake{{0%,66%,92%,100%{{transform:none}}68%{{transform:translate(2px,-1px)}}70%{{transform:translate(-2px,1px)}}72%{{transform:translate(1px,1px)}}74%{{transform:none}}}}
  @keyframes levelup{{0%,78%{{opacity:0;transform:translateY(8px) scale(.7)}}82%{{opacity:1;transform:translateY(0) scale(1.15)}}86%{{transform:scale(1)}}96%{{opacity:1;transform:translateY(-6px)}}100%{{opacity:0;transform:translateY(-12px)}}}}
  @keyframes plus{{0%,60%{{opacity:0;transform:translateY(6px)}}70%{{opacity:1}}100%{{opacity:0;transform:translateY(-26px)}}}}
  .in{{animation:soft .9s ease-out both}}
  .hin{{animation:fadeUp .7s ease-out both}}
  .pulse{{animation:pulse 2.6s ease-in-out infinite}}
  .blink{{animation:blink 1.1s steps(1) infinite}}
  .flicker{{animation:flicker 4.3s linear infinite}}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

def defs(extra=""):
    return f"""<defs>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="glowBig" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="blur" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>
  <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{DEEP3[0]}" stop-opacity=".96">{cyc("stop-color", DEEP3)}</stop>
    <stop offset="1" stop-color="#050c1c" stop-opacity=".96"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{LINE}" stop-opacity="0">{cyc("stop-color", LINE3)}</stop>
    <stop offset=".5" stop-color="{CYAN}">{cyc("stop-color", CYAN3)}</stop>
    <stop offset="1" stop-color="{LINE}" stop-opacity="0">{cyc("stop-color", LINE3)}</stop>
  </linearGradient>
  <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="1" fill="#7fdcff" opacity=".045"/>
  </pattern>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
    <path d="M40 0H0V40" fill="none" stroke="#1d3d6b" stroke-width=".6" opacity=".35">{cyc("stroke", ("#1d3d6b", "#2d1d6b", "#5a1630"))}</path>
  </pattern>
  {extra}
</defs>"""

def svg(w, h, body, extra_defs="", title=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<style>{COMMON_STYLE}</style>
{defs(extra_defs)}
{body}
</svg>
"""

def window(x, y, w, h, corner=18, run=True):
    c = corner
    perim = 2 * (w + h)
    attrs, kids = runner(perim, dur=9, length=220)
    run_el = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" {attrs}>{kids}</rect>' if run else ""
    return f"""
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#panel)"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#scanlines)"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" stroke="{LINE}" stroke-width="1.4" opacity=".9" filter="url(#glow)" class="pulse">{cyc("stroke", LINE3)}</rect>
  <rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" rx="2" fill="none" stroke="{LINE}" stroke-width=".6" opacity=".35">{cyc("stroke", LINE3)}</rect>
  {run_el}
  <path d="M{x} {y+c}V{y}H{x+c}M{x+w-c} {y}H{x+w}V{y+c}M{x+w} {y+h-c}V{y+h}H{x+w-c}M{x+c} {y+h}H{x}V{y+h-c}"
        fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)">{cyc("stroke", CYAN3)}</path>"""

def title_bar(cx, y, label, width=360):
    return f"""
  <line x1="{cx-width}" y1="{y-6}" x2="{cx-90}" y2="{y-6}" stroke="url(#edge)" stroke-width="1.5"/>
  <line x1="{cx+90}" y1="{y-6}" x2="{cx+width}" y2="{y-6}" stroke="url(#edge)" stroke-width="1.5"/>
  <text x="{cx}" y="{y}" text-anchor="middle" class="sans" font-size="22" font-weight="800" letter-spacing="8" fill="{LINE}" filter="url(#blur)" opacity=".9">{cyc("fill", LINE3)}{esc(label)}</text>
  <text x="{cx}" y="{y}" text-anchor="middle" class="sans" font-size="22" font-weight="700" letter-spacing="8" fill="{TEXT}">{esc(label)}</text>"""

def particles(n, x0, x1, y0, y1, seed, anim="rise", rmax=2.2, dmin=4, dmax=9):
    rnd = random.Random(seed)
    out = [f'<g fill="{CYAN}">{cyc("fill", CYAN3)}']
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); r = rnd.uniform(.8, rmax)
        d = rnd.uniform(dmin, dmax); delay = rnd.uniform(0, 8)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" opacity=".7" style="animation:{anim} {d:.1f}s linear -{delay:.1f}s infinite"/>')
    out.append("</g>")
    return "\n  ".join(out)

def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)

# ------------------------------------------------------------------ HERO
def hero():
    W, H = 1200, 420
    px, py = 935, 214
    rings = []
    for i, (rx, ry, c3, dur, rev, dash) in enumerate([
        (190, 150, LINE3, 26, False, "60 14 8 14"),
        (160, 128, CYAN3, 18, True, "120 30"),
        (130, 104, LINE3, 14, False, "40 10 4 10"),
        (100, 80, CYAN3, 10, True, "90 20"),
        (70, 56, LINE3, 7, False, "30 8"),
    ]):
        anim = "spinr" if rev else "spin"
        rings.append(
            f'<g style="transform-origin:{px}px {py}px;animation:{anim} {dur}s linear infinite">'
            f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="none" stroke="{c3[0]}" stroke-width="{2.4 - i*0.3:.1f}" '
            f'stroke-dasharray="{dash}" opacity="{.9 - i*.08:.2f}" filter="url(#glow)">{cyc("stroke", c3, f"-{i*0.5}s")}</ellipse></g>')
    # lightning arcs crackling inside the gate
    rnd = random.Random(3); bolts = []
    for k in range(5):
        a = rnd.uniform(0, 6.28); pts = []; x, y = px, py
        import math
        for s in range(6):
            x = px + math.cos(a) * (18 + s * 26) + rnd.uniform(-12, 12)
            y = py + math.sin(a) * (14 + s * 21) + rnd.uniform(-10, 10)
            pts.append(f"{x:.0f},{y:.0f}")
        bolts.append(f'<polyline points="{px},{py} {" ".join(pts)}" fill="none" stroke="#e8f6ff" stroke-width="1.6" filter="url(#glow)" '
                     f'opacity="0" style="animation:zap {rnd.uniform(3, 6):.1f}s linear -{rnd.uniform(0, 5):.1f}s infinite">{cyc("stroke", CYAN3)}</polyline>')
    extra = f"""
  <radialGradient id="void" cx="{px/W:.3f}" cy=".5" r=".45">
    <stop offset="0" stop-color="{AURA3[0]}" stop-opacity=".6">{cyc("stop-color", AURA3)}</stop>
    <stop offset=".35" stop-color="#16206b" stop-opacity=".35">{cyc("stop-color", ("#16206b", "#2a0f63", "#4a0a1c"))}</stop>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="core">
    <stop offset="0" stop-color="#e8f6ff"/>
    <stop offset=".25" stop-color="{CYAN}">{cyc("stop-color", CYAN3)}</stop>
    <stop offset=".6" stop-color="#3b2bd6" stop-opacity=".8">{cyc("stop-color", ("#3b2bd6", "#6a1fd6", "#d0103a"))}</stop>
    <stop offset="1" stop-color="#090b2a" stop-opacity="0"/>
  </radialGradient>
  <pattern id="hazard" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="12" height="24" fill="#ff2e5b" opacity=".55"/>
  </pattern>"""

    def swap(x, y, texts, cls, size, weight="400", fills=(DIM, DIM, DIM), spacing="0", anchor="start", flt=""):
        out = ""
        for i, (t, f) in enumerate(zip(texts, fills)):
            out += (f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}" font-size="{size}" font-weight="{weight}" '
                    f'letter-spacing="{spacing}" fill="{f}" opacity="{1 if i == 0 else 0}" {flt}>{phase_cut(i)}{esc(t)}</text>')
        return out

    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
  <rect width="{W}" height="{H}" fill="url(#void)"/>

  <!-- red-gate alert strip: only during the crimson phase -->
  <g opacity="0">{phase(2)}
    <rect x="0" y="0" width="{W}" height="22" fill="url(#hazard)"/>
    <rect x="0" y="0" width="{W}" height="22" fill="#2a0410" opacity=".55"/>
    <text x="{W/2}" y="16" text-anchor="middle" class="mono blink" font-size="12" font-weight="700" letter-spacing="6" fill="#ffd0da">⚠ GATE INSTABILITY DETECTED ⚠</text>
    <rect x="0" y="{H-4}" width="{W}" height="4" fill="#ff2e5b" class="pulse"/>
  </g>

  <!-- gate -->
  <ellipse cx="{px}" cy="{py}" rx="64" ry="52" fill="url(#core)" class="pulse" filter="url(#glowBig)"/>
  {''.join(rings)}
  {''.join(bolts)}
  {particles(38, 760, 1110, 240, 410, 7)}
  {swap(px, py+196, ["GATE DETECTED · RANK: UNKNOWN", "HIDDEN DUNGEON · ENTRY GRANTED", "RED GATE · EXIT SEALED"], "mono", 12, fills=(DIM, "#b9a2ff", "#ff8fa8"), spacing="4", anchor="middle")}

  <!-- notification window (shakes during the red phase) -->
  <g style="animation:shake {DUR} linear infinite">
  <g class="hin">{window(56, 62, 650, 300)}</g>
  <g class="hin" style="animation-delay:.25s">
    <circle cx="104" cy="114" r="17" fill="none" stroke="{CYAN}" stroke-width="2.2" filter="url(#glow)">{cyc("stroke", CYAN3)}</circle>
    <text x="104" y="121" text-anchor="middle" class="sans" font-size="20" font-weight="800" fill="{TEXT}">!</text>
    {swap(134, 121, ["NOTIFICATION", "HIDDEN QUEST", "WARNING"], "sans", 19, "700", (TEXT, "#e6dcff", "#ffd0da"), "7", flt='filter="url(#glow)"')}
    <line x1="84" y1="144" x2="678" y2="144" stroke="url(#edge)" stroke-width="1.2"/>
  </g>
  <g class="hin" style="animation-delay:.6s">
    {swap(84, 180, ["A new Player has entered the dungeon.", "Hidden quest unlocked: build something new.", "A red gate has opened. Enter anyway?"], "mono", 16, fills=(DIM, "#b9a2ff", "#ff8fa8"))}
  </g>
  <g class="hin" style="animation-delay:1s">
    <text x="82" y="244" class="sans" font-size="58" font-weight="800" letter-spacing="3" fill="{LINE}" filter="url(#blur)" opacity=".85">{cyc("fill", LINE3)}HAMZA RIZVI</text>
    <text x="82" y="244" class="sans" font-size="58" font-weight="800" letter-spacing="3" fill="#ff2e5b" style="animation:glitchA 5.5s linear infinite" opacity="0">HAMZA RIZVI</text>
    <text x="82" y="244" class="sans" font-size="58" font-weight="800" letter-spacing="3" fill="#7fdcff" style="animation:glitchB 5.5s linear infinite" opacity="0">HAMZA RIZVI</text>
    <text x="82" y="244" class="sans flicker" font-size="58" font-weight="800" letter-spacing="3" fill="#f4faff">HAMZA RIZVI</text>
  </g>
  <g class="hin" style="animation-delay:1.4s">
    <text x="84" y="282" class="mono" font-size="15" fill="{DIM}">CLASS</text>
    <text x="146" y="282" class="mono" font-size="15" fill="{CYAN}">{cyc("fill", CYAN3)}Developer × Designer</text>
    <text x="392" y="282" class="mono" font-size="15" fill="{DIM}">GUILD</text>
    <text x="454" y="282" class="mono" font-size="15" fill="{CYAN}">{cyc("fill", CYAN3)}Wilfrid Laurier</text>
  </g>
  <g class="hin" style="animation-delay:1.9s">
    <text x="84" y="327" class="mono" font-size="15" fill="{TEXT}">Open the quest log below?</text>
    <rect x="368" y="307" width="112" height="30" rx="2" fill="#0f2a52" stroke="{CYAN}" stroke-width="1.4" filter="url(#glow)" class="pulse">{cyc("stroke", CYAN3)}{cyc("fill", DEEP3)}</rect>
    <text x="424" y="327" text-anchor="middle" class="mono" font-size="14" font-weight="700" letter-spacing="2" fill="{TEXT}">ACCEPT</text>
    <rect x="494" y="307" width="72" height="30" rx="2" fill="none" stroke="{DIM}" stroke-width="1" opacity=".6"/>
    <text x="530" y="327" text-anchor="middle" class="mono" font-size="14" letter-spacing="2" fill="{DIM}" opacity=".7">NO</text>
    <rect x="576" y="314" width="9" height="16" fill="{CYAN}" class="blink">{cyc("fill", CYAN3)}</rect>
  </g>
  </g>

  <g opacity=".16">
    <rect x="-120" y="0" width="90" height="{H}" fill="url(#edge)" transform="skewX(-18)">
      <animate attributeName="x" values="-200;1400" dur="6s" begin="2.5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect width="{W}" height="{H}" fill="url(#scanlines)"/>
  <text x="{W-24}" y="44" text-anchor="end" class="mono" font-size="11" letter-spacing="3" fill="{DIM}" opacity=".7">[ SYSTEM ]</text>
"""
    write("hero.svg", svg(W, H, body, extra, "System notification: a new Player, Hamza Rizvi, Developer and Designer, has entered the dungeon. A swirling gate cycles from blue to purple to red."))

# ------------------------------------------------------------------ TICKER
def ticker():
    W, H = 1200, 46
    msgs = ["Gate cleared: ARNS Travel Desk", "StudyMind reached release candidate", "Skill levelled up: Neural Sight",
            "New title acquired: The One Who Ships Release Candidates", "Daily quest complete", "Palm hand tracking online",
            "Party raid cleared: Smart Write", "Ability points available: 5", "FitForge training log in progress"]
    line = "   ◆   ".join(f"[SYSTEM] {m}" for m in msgs) + "   ◆   "
    L = round(len(line) * 8.4)
    speed = 70  # px per second
    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" fill="url(#scanlines)"/>
  <line x1="0" y1="1" x2="{W}" y2="1" stroke="url(#edge)" stroke-width="1.5"/>
  <line x1="0" y1="{H-1}" x2="{W}" y2="{H-1}" stroke="url(#edge)" stroke-width="1.5"/>
  <g>
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-{L} 0" dur="{L/speed:.1f}s" repeatCount="indefinite"/>
    <text x="0" y="29" class="mono" font-size="14" fill="{CYAN}" textLength="{L}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{cyc("fill", CYAN3)}{esc(line)}</text>
    <text x="{L}" y="29" class="mono" font-size="14" fill="{CYAN}" textLength="{L}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{cyc("fill", CYAN3)}{esc(line)}</text>
  </g>
  <rect x="0" y="2" width="150" height="{H-4}" fill="{BG}"/>
  <rect x="150" y="2" width="40" height="{H-4}" fill="url(#fadeL)"/>
  <rect x="{W-60}" y="2" width="60" height="{H-4}" fill="url(#fadeR)"/>
  <rect x="16" y="12" width="118" height="22" rx="2" fill="none" stroke="{LINE}" stroke-width="1.2" filter="url(#glow)">{cyc("stroke", LINE3)}</rect>
  <circle cx="30" cy="23" r="4" fill="{CYAN}" class="pulse">{cyc("fill", CYAN3)}</circle>
  <text x="42" y="28" class="mono" font-size="11.5" font-weight="700" letter-spacing="3" fill="{TEXT}">LIVE LOG</text>
"""
    extra = f"""
  <linearGradient id="fadeL"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <linearGradient id="fadeR"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>"""
    write("ticker.svg", svg(W, H, body, extra, "Scrolling System log of recent quests and project milestones."))

# ------------------------------------------------------------------ SECTION HEADERS
def section(slug, label, sub):
    W, H = 1200, 74
    body = f"""
  <rect x="0" y="8" width="{W}" height="58" rx="3" fill="{BG}"/>
  <rect x="0" y="8" width="{W}" height="58" rx="3" fill="url(#scanlines)"/>
  <line x1="20" y1="37" x2="{W-20}" y2="37" stroke="url(#edge)" stroke-width="1" opacity=".55"/>
  <circle cx="0" cy="37" r="3" fill="#fff" filter="url(#glow)">{cyc("fill", CYAN3)}
    <animate attributeName="cx" values="20;{W/2-220};{W/2-220}" keyTimes="0;.45;1" dur="4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;0" keyTimes="0;.4;.46" dur="4s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{W}" cy="37" r="3" fill="#fff" filter="url(#glow)">{cyc("fill", CYAN3)}
    <animate attributeName="cx" values="{W-20};{W/2+220};{W/2+220}" keyTimes="0;.45;1" dur="4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;0" keyTimes="0;.4;.46" dur="4s" repeatCount="indefinite"/>
  </circle>
  <rect x="{W/2-210}" y="16" width="420" height="42" fill="{BG}"/>
  <path d="M{W/2-205} 22l-10 15 10 15M{W/2+205} 22l10 15-10 15" fill="none" stroke="{CYAN}" stroke-width="2" filter="url(#glow)">{cyc("stroke", CYAN3)}
    <animate attributeName="stroke-width" values="2;3.2;2" dur="4s" repeatCount="indefinite"/>
  </path>
  <text x="{W/2}" y="40" text-anchor="middle" class="sans" font-size="22" font-weight="800" letter-spacing="9" fill="{LINE}" filter="url(#blur)">{cyc("fill", LINE3)}{esc(label)}</text>
  <text x="{W/2}" y="40" text-anchor="middle" class="sans flicker" font-size="22" font-weight="800" letter-spacing="9" fill="{TEXT}">{esc(label)}</text>
  <text x="{W/2}" y="56" text-anchor="middle" class="mono" font-size="10.5" letter-spacing="4" fill="{DIM}">{esc(sub)}</text>
"""
    write(f"section-{slug}.svg", svg(W, H, body, title=label))

# ------------------------------------------------------------------ STATUS
def bar(x, y, w, pct, color3, label, value, delay):
    sx, ex = x, x + w * pct
    return f"""
  <text x="{x}" y="{y-8}" class="mono" font-size="13" fill="{DIM}">{esc(label)}</text>
  <text x="{x+w}" y="{y-8}" text-anchor="end" class="mono" font-size="13" fill="{TEXT}">{esc(value)}</text>
  <rect x="{x}" y="{y}" width="{w}" height="9" rx="1" fill="#0e2140" stroke="#1f4677" stroke-width=".8"/>
  <rect x="{x}" y="{y}" width="{w*pct:.0f}" height="9" rx="1" fill="{color3[0]}" filter="url(#glow)"
        style="transform-origin:{x}px 0;animation:grow 1.4s cubic-bezier(.2,.8,.2,1) {delay}s both">{cyc("fill", color3) if len(set(color3)) > 1 else ""}</rect>
  <rect x="{sx}" y="{y}" width="40" height="9" fill="#fff" opacity=".35">
    <animate attributeName="x" values="{sx};{ex-40:.0f}" dur="2.4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;.4;0" dur="2.4s" repeatCount="indefinite"/>
  </rect>"""

def status():
    W, H = 1200, 470
    rows = [("NAME", "Hamza Rizvi"), ("JOB", "CS × UX Student"), ("TITLE", "The One Who Ships Release Candidates"),
            ("GUILD", "Wilfrid Laurier · WLU Robotics"), ("BASE", "Mississauga, ON")]
    r = ""
    for i, (k, v) in enumerate(rows):
        y = 140 + i * 38
        fill = f'fill="{CYAN}">{cyc("fill", CYAN3)}' if k == "TITLE" else f'fill="{TEXT}">'
        r += f"""
  <g class="in" style="animation-delay:{.2+i*.12:.2f}s">
    <text x="90" y="{y}" class="mono" font-size="14" letter-spacing="2" fill="{DIM}">{k}</text>
    <text x="180" y="{y}" class="sans" font-size="18" font-weight="600" {fill}{esc(v)}</text>
  </g>"""
    hp = bar(90, 368, 470, .92, ("#ff4f7b",) * 3, "HP · caffeine", "920 / 1000", .6)
    mp = bar(90, 418, 470, .76, LINE3, "MP · focus", "760 / 1000", .8)
    stats = [("STR", "backend", 78), ("AGI", "frontend", 84), ("INT", "ml · vision", 72),
             ("PER", "ux sense", 88), ("VIT", "testing", 81), ("LUK", "demo day", 61)]
    s = ""
    for i, (k, d, v) in enumerate(stats):
        col, row = i % 2, i // 2
        x = 650 + col * 250; y = 150 + row * 78
        s += f"""
  <g class="in" style="animation-delay:{.5+i*.1:.2f}s">
    <text x="{x}" y="{y}" class="sans" font-size="22" font-weight="800" letter-spacing="2" fill="{TEXT}">{k}</text>
    <text x="{x+62}" y="{y}" class="sans" font-size="22" font-weight="700" fill="{CYAN}" filter="url(#glow)">{cyc("fill", CYAN3, f"-{i*.3}s")}{v}</text>
    <text x="{x}" y="{y+20}" class="mono" font-size="12" letter-spacing="1" fill="{DIM}">{esc(d)}</text>
    <text x="{x+92}" y="{y-2}" class="mono" font-size="12" font-weight="700" fill="{CYAN}" opacity="0" style="animation:plus 6s ease-out {i*1.7:.1f}s infinite">{cyc("fill", CYAN3)}+1</text>
  </g>
  <rect x="{x+110}" y="{y-12}" width="100" height="5" fill="#0e2140"/>
  <rect x="{x+110}" y="{y-12}" width="{v}" height="5" fill="{LINE}" style="transform-origin:{x+110}px 0;animation:grow 1.2s ease-out {.7+i*.1:.2f}s both">{cyc("fill", LINE3, f"-{i*.3}s")}</rect>"""
    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  {window(40, 24, W-80, H-48)}
  {title_bar(W/2, 78, "STATUS", 520)}
  <line x1="614" y1="110" x2="614" y2="420" stroke="{LINE}" stroke-width=".8" opacity=".35">{cyc("stroke", LINE3)}</line>
  {r}
  <g style="transform-origin:470px 132px;animation:levelup 7s ease-out 1.5s infinite" opacity="0">
    <rect x="388" y="112" width="164" height="30" rx="2" fill="#0b2245" stroke="{CYAN}" stroke-width="1.4" filter="url(#glow)">{cyc("stroke", CYAN3)}{cyc("fill", DEEP3)}</rect>
    <text x="470" y="133" text-anchor="middle" class="sans" font-size="17" font-weight="800" letter-spacing="4" fill="{TEXT}">LEVEL UP!</text>
  </g>
  {hp}{mp}
  {s}
  <g class="in" style="animation-delay:1.3s">
    <rect x="650" y="378" width="460" height="48" rx="2" fill="#0b2245" stroke="{LINE}" stroke-width="1" opacity=".9">{cyc("stroke", LINE3)}{cyc("fill", DEEP3)}</rect>
    <text x="672" y="408" class="mono" font-size="14" fill="{DIM}">Available ability points:</text>
    <text x="900" y="408" class="sans pulse" font-size="20" font-weight="800" fill="{CYAN}" filter="url(#glow)">{cyc("fill", CYAN3)}5</text>
    <text x="930" y="408" class="mono" font-size="12" fill="{DIM}">(next commit)</text>
  </g>
"""
    write("status.svg", svg(W, H, body, title="Status window. Name Hamza Rizvi, CS and UX student at Wilfrid Laurier and WLU Robotics, based in Mississauga. Stats: backend 78, frontend 84, ML and vision 72, UX sense 88, testing 81."))

# ------------------------------------------------------------------ SKILLS
def glyph(kind, cx, cy):
    c = "currentColor"
    g = {
        "forge": f'<path d="M{cx-14} {cy+10}h28l-4-8h-20zM{cx-6} {cy+2}v-14h12v14" fill="none" stroke="{c}" stroke-width="2"/>',
        "native": f'<rect x="{cx-9}" y="{cy-15}" width="18" height="30" rx="4" fill="none" stroke="{c}" stroke-width="2"/><circle cx="{cx}" cy="{cy+10}" r="1.6" fill="{c}"/>',
        "eye": f'<path d="M{cx-16} {cy}q16-16 32 0q-16 16-32 0z" fill="none" stroke="{c}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="5" fill="{c}"/>',
        "socket": f'<circle cx="{cx-9}" cy="{cy}" r="5" fill="none" stroke="{c}" stroke-width="2"/><circle cx="{cx+9}" cy="{cy}" r="5" fill="none" stroke="{c}" stroke-width="2"/><path d="M{cx-4} {cy}h8M{cx-9} {cy-12}v7M{cx+9} {cy+5}v7" stroke="{c}" stroke-width="2"/>',
        "rune": f'<path d="M{cx} {cy-15}l13 8v15l-13 8-13-8v-15z" fill="none" stroke="{c}" stroke-width="2"/><path d="M{cx} {cy-6}v12M{cx-5} {cy}h10" stroke="{c}" stroke-width="2"/>',
        "ux": f'<rect x="{cx-14}" y="{cy-12}" width="28" height="22" rx="2" fill="none" stroke="{c}" stroke-width="2"/><path d="M{cx-2} {cy-2}l10 4-4 2-2 4z" fill="{c}"/>',
    }[kind]
    return g

def skills():
    W, H = 1200, 470
    tiles = [
        ("forge", "Full-Stack Forge", "Lv. 8", "React · TS · Node · FastAPI"),
        ("native", "Native Craft", "Lv. 6", "Swift · SwiftUI · SQLite"),
        ("eye", "Neural Sight", "Lv. 6", "PyTorch · MediaPipe · OpenCV"),
        ("socket", "Socket Bind", "Lv. 5", "Python · TCP · threads"),
        ("rune", "Legacy Arts", "Lv. 6", "Java · Swing · Maven · C"),
        ("ux", "Interface Sense", "Lv. 7", "UX research · Figma · Canva"),
    ]
    t = ""
    for i, (g, name, lv, tech) in enumerate(tiles):
        col, row = i % 3, i // 3
        x = 80 + col * 352; y = 112 + row * 124
        off = f"-{i*0.6:.1f}s"   # ripple: each tile shifts colour slightly after the last
        attrs, kids = runner(2 * (52 + 52), dur=3 + i * .4, length=40, width=1.6)
        t += f"""
  <g class="in" style="animation-delay:{.2+i*.12:.2f}s">
    <rect x="{x}" y="{y}" width="330" height="104" rx="2" fill="#0a1c3a" stroke="#1f4677" stroke-width="1">{cyc("fill", ("#0a1c3a", "#120f38", "#22101e"), off)}</rect>
    <rect x="{x}" y="{y}" width="3" height="104" fill="{CYAN}" filter="url(#glow)">{cyc("fill", CYAN3, off)}</rect>
    <rect x="{x+18}" y="{y+18}" width="52" height="52" rx="2" fill="#061024" stroke="{LINE}" stroke-width="1">{cyc("stroke", LINE3, off)}</rect>
    <rect x="{x+18}" y="{y+18}" width="52" height="52" rx="2" {attrs}>{kids}</rect>
    <g color="{CYAN}" filter="url(#glow)">{cyc("color", CYAN3, off)}{glyph(g, x+44, y+44)}</g>
    <text x="{x+86}" y="{y+40}" class="sans" font-size="19" font-weight="700" fill="{TEXT}">{esc(name)}</text>
    <text x="{x+314}" y="{y+40}" text-anchor="end" class="mono" font-size="13" fill="{CYAN}">{cyc("fill", CYAN3, off)}{lv}</text>
    <text x="{x+86}" y="{y+64}" class="mono" font-size="12.5" fill="{DIM}">{esc(tech)}</text>
    <text x="{x+86}" y="{y+88}" class="mono" font-size="10.5" letter-spacing="3" fill="#4f6d96">ACTIVE SKILL</text>
  </g>"""
    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  {window(40, 24, W-80, H-48)}
  {title_bar(W/2, 78, "SKILLS", 520)}
  {t}
  <g class="in" style="animation-delay:1s">
    <rect x="80" y="364" width="1034" height="58" rx="2" fill="#120c2c" stroke="#b06bff" stroke-width="1.2" filter="url(#glow)" class="pulse"/>
    {particles(14, 90, 1100, 400, 425, 11, "riseS", 1.6, 3, 6)}
    <text x="104" y="390" class="mono" font-size="10.5" letter-spacing="3" fill="#b9a2ff">PASSIVE</text>
    <text x="190" y="391" class="sans" font-size="18" font-weight="700" fill="{TEXT}">Honest Release</text>
    <text x="104" y="410" class="mono" font-size="12.5" fill="{DIM}">Playwright and unit tests, CI, and READMEs that say exactly what works and what still needs checking.</text>
  </g>
"""
    write("skills.svg", svg(W, H, body, title="Skills window: Full-Stack Forge, Native Craft, Neural Sight, Socket Bind, Legacy Arts, Interface Sense. Passive: Honest Release."))

# ------------------------------------------------------------------ GATE CARDS
def card(slug, idx, rank, name, lines, chips, state):
    W, H = 600, 250
    c = RANK[rank]
    extra = f"""
  <linearGradient id="rk" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{LINE}">{cyc("stop-color", LINE3)}</stop>
  </linearGradient>
  <radialGradient id="aura"><stop offset="0" stop-color="{c}" stop-opacity=".5"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>"""
    chip_svg = ""; cx = 182
    for i, ch in enumerate(chips):
        w = len(ch) * 7.6 + 22
        chip_svg += (f'<rect x="{cx}" y="182" width="{w:.0f}" height="24" rx="12" fill="#0b1f3d" stroke="#2a5a92" stroke-width="1">'
                     f'{cyc("stroke", ("#2a5a92", "#55399a", "#8a2a45"), f"-{i*.4}s")}</rect>'
                     f'<text x="{cx + w/2:.0f}" y="198" text-anchor="middle" class="mono" font-size="12" fill="{TEXT}">{esc(ch)}</text>')
        cx += w + 8
    desc = "".join(f'<text x="182" y="{128 + i*22}" class="mono" font-size="14" fill="{DIM}">{esc(l)}</text>' for i, l in enumerate(lines))
    state_col = {"CLEARED": "#2fd6b5", "RELEASE CANDIDATE": "#ffcc4d", "IN PROGRESS": CYAN, "LIVE": "#2fd6b5"}[state]
    perim = 2 * ((W - 16) + (H - 16))
    attrs, kids = runner(perim, color=c, dur=6, width=2.4, length=180, c3=None)
    rnd = random.Random(idx); sparks = []
    for _ in range(12):
        sparks.append(f'<circle cx="{rnd.uniform(40,150):.0f}" cy="{rnd.uniform(150,225):.0f}" r="{rnd.uniform(.8,2):.1f}" fill="{c}" '
                      f'style="animation:riseS {rnd.uniform(2.5,5):.1f}s linear -{rnd.uniform(0,5):.1f}s infinite" opacity="0"/>')
    danger = (f'<text x="{W-30}" y="52" text-anchor="end" class="mono blink" font-size="11" font-weight="700" letter-spacing="3" fill="{c}">⚠ HIGH DANGER</text>'
              if rank == "S" else "")
    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect x="8" y="8" width="{W-16}" height="{H-16}" rx="3" fill="url(#panel)"/>
  <rect x="8" y="8" width="{W-16}" height="{H-16}" rx="3" fill="url(#scanlines)"/>
  <rect x="8" y="8" width="{W-16}" height="{H-16}" rx="3" fill="none" stroke="url(#rk)" stroke-width="1.6" filter="url(#glow)" class="pulse"/>
  <rect x="8" y="8" width="{W-16}" height="{H-16}" rx="3" {attrs}>{kids}</rect>
  <path d="M8 30V8h22M{W-30} 8h22v22M{W-8} {H-30}v22h-22M30 {H-8}H8v-22" fill="none" stroke="{c}" stroke-width="3" filter="url(#glow)"/>
  <!-- rank emblem -->
  <circle cx="95" cy="112" r="80" fill="url(#aura)" class="pulse"/>
  {''.join(sparks)}
  <g style="transform-origin:95px 112px;animation:spin 16s linear infinite">
    <circle cx="95" cy="112" r="60" fill="none" stroke="{c}" stroke-width="1.4" stroke-dasharray="24 10 4 10" opacity=".85"/>
  </g>
  <g style="transform-origin:95px 112px;animation:spinr 9s linear infinite">
    <circle cx="95" cy="112" r="68" fill="none" stroke="{LINE}" stroke-width="1" stroke-dasharray="2 14" opacity=".8">{cyc("stroke", CYAN3)}</circle>
  </g>
  <path d="M95 64l42 24v48l-42 24-42-24V88z" fill="#060c1d" stroke="{c}" stroke-width="2.2" filter="url(#glow)"/>
  <text x="95" y="134" text-anchor="middle" class="sans flicker" font-size="62" font-weight="900" fill="{c}" filter="url(#glowBig)">{rank}</text>
  <text x="95" y="134" text-anchor="middle" class="sans" font-size="62" font-weight="900" fill="#ffffff" style="animation:glitchA {4 + idx*.37:.2f}s linear infinite" opacity="0">{rank}</text>
  <text x="95" y="198" text-anchor="middle" class="mono" font-size="11" letter-spacing="4" fill="{DIM}">RANK</text>
  <!-- text -->
  <text x="182" y="52" class="mono" font-size="11.5" letter-spacing="3" fill="{DIM}">GATE {idx:02d}</text>
  <circle cx="262" cy="48" r="4" fill="{state_col}" class="pulse"/>
  <text x="272" y="52" class="mono" font-size="11.5" letter-spacing="2" fill="{state_col}">{state}</text>
  {danger}
  <text x="182" y="94" class="sans" font-size="31" font-weight="800" fill="{LINE}" filter="url(#blur)" opacity=".7">{cyc("fill", LINE3)}{esc(name)}</text>
  <text x="182" y="94" class="sans" font-size="31" font-weight="800" fill="#f2f9ff">{esc(name)}</text>
  {desc}
  {chip_svg}
  <text x="{W-30}" y="{H-24}" text-anchor="end" class="mono pulse" font-size="13" font-weight="700" letter-spacing="3" fill="{CYAN}">{cyc("fill", CYAN3)}ENTER ›</text>
"""
    write(f"gate-{slug}.svg", svg(W, H, body, extra, f"Rank {rank} gate: {name}. {' '.join(lines)} Built with {', '.join(chips)}."))

GATES = [
    ("studymind", "S", "StudyMind", ["Notes and PDFs become summaries, flashcards,", "practice questions and concept maps."], ["React", "FastAPI", "PostgreSQL", "Claude"], "RELEASE CANDIDATE"),
    ("palm", "S", "Palm", ["Learn ASL with in-browser hand tracking:", "learn, practice, explore, track progress."], ["TypeScript", "MediaPipe", "Node", "SQLite"], "RELEASE CANDIDATE"),
    ("portfolio", "A", "Convergence", ["My CS × UX portfolio: 14 builds, UX case", "studies, résumé, scroll-driven orbits."], ["Next.js", "React", "Playwright"], "LIVE"),
    ("fitforge", "A", "FitForge", ["Native training and nutrition log for", "iPhone and iPad. Data stays on device."], ["Swift", "SwiftUI", "SQLite"], "IN PROGRESS"),
    ("campaignos", "A", "campaignOS", ["Write a brief, get a structured marketing", "plan with schema-validated generation."], ["Node", "Gemini", "JSON Schema", "Docker"], "RELEASE CANDIDATE"),
    ("signalbench", "A", "Signal Bench", ["ARM sensor teaching lab: ADC thresholds,", "polling traces, timing, CSV export."], ["JavaScript", "Python", "ARM"], "CLEARED"),
    ("arns", "B", "ARNS Travel Desk", ["Java desktop trip planner with durable", "drafts and supplier follow-up tracking."], ["Java 17", "Swing", "Maven"], "CLEARED"),
    ("remnant", "B", "REMNANT", ["Offline knowledge library and a", "prerequisite-aware community skill tree."], ["Python", "SQLite", "CLI"], "CLEARED"),
]

# ------------------------------------------------------------------ DAILY QUEST
def daily():
    W, H = 1200, 400
    items = [("Push at least one commit", "1/1", True), ("Gym session", "1/1", True),
             ("Sunday soccer", "1/1", True), ("WLU Robotics build night", "1/1", True),
             ("Compare one more drivetrain", "0/∞", False)]
    li = ""
    for i, (t, p, done) in enumerate(items):
        y = 132 + i * 44
        check = (f'<path d="M96 {y-8}l6 6 12-13" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linecap="round" '
                 f'stroke-dasharray="30" filter="url(#glow)" style="animation:draw .5s ease-out {.6+i*.25:.2f}s both">{cyc("stroke", CYAN3, f"-{i*.4}s")}</path>') if done else ""
        box_stroke = f'stroke="{LINE}">{cyc("stroke", LINE3, f"-{i*.4}s")}' if done else f'stroke="{DIM}" class="blink">'
        dots = "." * (46 - len(t))
        li += f"""
  <g class="in" style="animation-delay:{.3+i*.15:.2f}s">
    <rect x="90" y="{y-18}" width="22" height="22" rx="2" fill="#081833" stroke-width="1.4" {box_stroke}</rect>
    {check}
    <text x="130" y="{y}" class="sans" font-size="18" font-weight="600" fill="{TEXT if done else DIM}">{esc(t)}</text>
    <text x="440" y="{y}" class="mono" font-size="14" fill="#2a4a74">{dots[:24]}</text>
    <text x="680" y="{y}" text-anchor="end" class="mono" font-size="16" font-weight="700" fill="{CYAN if done else DIM}">{cyc("fill", CYAN3) if done else ""}[{p}]</text>
  </g>"""
    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  {window(40, 24, W-80, H-48)}
  {title_bar(W/2, 74, "DAILY QUEST", 520)}
  <text x="{W/2}" y="96" text-anchor="middle" class="mono" font-size="11" letter-spacing="4" fill="{DIM}">AWAY FROM THE KEYBOARD</text>
  {li}
  <line x1="730" y1="116" x2="730" y2="330" stroke="{LINE}" stroke-width=".8" opacity=".35">{cyc("stroke", LINE3)}</line>
  <g class="in" style="animation-delay:1.6s">
    <text x="770" y="140" class="mono" font-size="11" letter-spacing="4" fill="{DIM}">REWARDS</text>
    <text x="770" y="170" class="sans" font-size="17" font-weight="600" fill="{TEXT}">+1 curiosity</text>
    <text x="770" y="198" class="sans" font-size="17" font-weight="600" fill="{TEXT}">Fatigue fully recovered</text>
    <text x="770" y="226" class="sans" font-size="17" font-weight="600" fill="{TEXT}">A new "what if I built this?"</text>
    <text x="1110" y="140" text-anchor="end" class="mono" font-size="11" letter-spacing="2" fill="{DIM}">4 / 5</text>
    <rect x="770" y="236" width="340" height="6" fill="#0e2140"/>
    <rect x="770" y="236" width="272" height="6" fill="{LINE}" filter="url(#glow)" style="transform-origin:770px 0;animation:grow 1.4s ease-out 1.8s both">{cyc("fill", LINE3)}</rect>
    <rect x="770" y="256" width="340" height="72" rx="2" fill="#2a0b18" stroke="#ff3d6e" stroke-width="1.2" filter="url(#glow)" class="pulse">
      <animate attributeName="stroke-width" values="1.2;1.2;1.2;1.2;2.6;2.6;1.2" keyTimes="{KT}" dur="{DUR}" repeatCount="indefinite"/>
    </rect>
    <text x="788" y="282" class="mono" font-size="11" letter-spacing="3" fill="#ff7a98">⚠ WARNING</text>
    <text x="788" y="304" class="mono" font-size="12" fill="#f3c6d1">Penalty for skipping: re-reading your</text>
    <text x="788" y="319" class="mono" font-size="12" fill="#f3c6d1">own code from last semester.</text>
  </g>
"""
    write("daily-quest.svg", svg(W, H, body, title="Daily quest away from the keyboard: commit, gym, Sunday soccer, WLU Robotics, and comparing one more drivetrain."))

# ------------------------------------------------------------------ FOOTER
def footer():
    W, H = 1200, 120
    body = f"""
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
  {particles(20, 40, 1160, 80, 120, 21, "riseS", 1.6, 3, 7)}
  {window(250, 22, 700, 76)}
  <text x="600" y="58" text-anchor="middle" class="mono" font-size="15" fill="{TEXT}">[SYSTEM] The quest log updates as the Player levels up.</text>
  <text x="600" y="82" text-anchor="middle" class="mono" font-size="11" letter-spacing="4" fill="{DIM}">SESSION CONTINUES<tspan class="blink" fill="{CYAN}"> _</tspan></text>
"""
    write("footer.svg", svg(W, H, body, title="System: the quest log updates as the Player levels up."))

hero(); ticker(); status(); skills(); daily(); footer()
for s in [("status", "STATUS", "PLAYER INFORMATION"), ("skills", "SKILLS", "ACQUIRED ABILITIES"),
          ("gates", "GATES", "PROJECTS · CLICK A GATE TO ENTER"), ("quest", "DAILY QUEST", "OFF-SCREEN TRAINING"),
          ("record", "BATTLE RECORD", "LIVE GITHUB ACTIVITY")]:
    section(*s)
for i, g in enumerate(GATES, 1):
    card(g[0], i, *g[1:])
print("ok", len(os.listdir(OUT)), "files")
