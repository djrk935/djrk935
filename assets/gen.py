#!/usr/bin/env python3
"""Regenerates the animated profile SVGs in assets/profile/. Run: python3 assets/gen.py
GitHub strips JS from READMEs, so all motion is CSS keyframes inside each SVG."""
import math, random, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile")
NAME, PLACE = "Dayan Kijege", "Austin, Texas"
W, H = 846, 220
CW, LH = 5.16, 8.6                     # monospace cell at 8.6px
FRAMES, PERIOD = 48, 6.0
RAMP = ".,-~:;=!*#$@"
CLS = {c: ("d" if c in ".,-~" else "m" if c in ":;=!" else "h") for c in RAMP}
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def noise(*k):
    return random.Random(hash(k)).random()   # stable per-cell value (int tuples hash the same every run)


def decrypt(i, cols=76, rows=25):
    """Intel decrypt: scrambled blocks flicker, a sweep resolves them, then the result holds."""
    sweep = min(1, i / (FRAMES * 0.75)) * (cols + 10) - 5
    out = []
    for r in range(rows):
        if r % 2:
            out.append(""); continue
        line = ""
        for c in range(cols):
            if c % 5 == 4:
                line += " "
            elif c < sweep:
                line += "$" if noise(c, r) > 0.45 else "*"      # resolved: one colour class keeps runs long
            elif c < sweep + 2:
                line += "@"                                     # leading edge of the sweep
            else:
                line += ".,-~"[int(noise(c, r, i) * 4)]         # scrambled: dim class only
        out.append(line)
    return out


def frame(lines, x0, y0, i, cls="f", still=False):
    rows = []
    for r, line in enumerate(lines):
        s = line.rstrip()
        a = len(s) - len(s.lstrip())
        if a == len(s):
            continue
        runs, cur, buf = [], None, ""
        for ch in s[a:]:
            k = CLS.get(ch, cur)
            if k != cur and buf:
                runs.append(f'<tspan class="{cur}">{buf}</tspan>'); buf = ""
            cur, buf = k, buf + ch
        runs.append(f'<tspan class="{cur}">{buf}</tspan>')
        # textLength pins each row to the grid whatever monospace font the viewer has
        rows.append(f'<text x="{x0 + a * CW:.1f}" y="{y0 + r * LH:.1f}" textLength="{(len(s) - a) * CW:.1f}" '
                    f'lengthAdjust="spacing">{"".join(runs)}</text>')
    first = " first" if still else ""   # the frame shown when motion is reduced
    return f'<g class="{cls}{first}" style="animation-delay:{-(PERIOD - i * PERIOD / FRAMES):.4f}s">{"".join(rows)}</g>'


CORNERS = ('<g fill="none" stroke="#7ee07e" stroke-width="1.6" opacity=".7">'
           '<path d="M20 14h22M20 14v18"/><path d="M826 14h-22M826 14v18"/>'
           '<path d="M20 204h22M20 204v-18"/><path d="M826 204h-22M826 204v-18"/></g>')


def hero():
    frames = [decrypt(i) for i in range(FRAMES)]
    # identical consecutive frames (the hold at the end) collapse into one longer-lived frame
    groups, i = [], 0
    while i < FRAMES:
        j = i
        while j + 1 < FRAMES and frames[j + 1] == frames[i]:
            j += 1
        groups.append((i, j - i + 1)); i = j + 1
    holds = {n for _, n in groups if n > 1}
    css = (f".f,.g{{opacity:0}}.f text,.g text{{font:500 8.6px {MONO};white-space:pre}}.first{{opacity:1}}"
           ".d{fill:#2f5f2f}.m{fill:#5ec45e}.h{fill:#e8ffe0}"
           f"@keyframes spin{{0%{{opacity:1}}{100 / FRAMES:.4f}%,100%{{opacity:0}}}}"
           + "".join(f"@keyframes hold{n}{{0%{{opacity:1}}{100 * n / FRAMES:.4f}%,100%{{opacity:0}}}}" for n in holds)
           + "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
           f"@media(prefers-reduced-motion:no-preference){{.f{{animation:spin {PERIOD}s step-end infinite}}"
           + "".join(f".g{n}{{animation:hold{n} {PERIOD}s step-end infinite}}" for n in holds)
           + ".bl{animation:blink 1.2s step-end infinite}}"
           f".nm{{font:800 46px {SANS};fill:#f4f1ea;letter-spacing:3px}}"
           f".hud{{font:600 10px {MONO};fill:#7ee07e;letter-spacing:1.5px}}"
           ".id{transform-origin:50px 140px}@media(max-width:530px){.id{transform:scale(1.15)}}")
    defs = ('<clipPath id="frame"><rect x="5" y="0" width="836" height="218" rx="16"/></clipPath>'
            '<linearGradient id="fade" x1="0" x2="1"><stop offset=".52" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".6" stop-color="#fff"/></linearGradient>'
            '<mask id="m"><rect width="846" height="220" fill="url(#fade)"/></mask>')
    body = "".join(frame(frames[s], 440, 8, s, "f" if n == 1 else f"g g{n}", still=n > 1) for s, n in groups)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           f'aria-labelledby="t"><title id="t">{NAME}, {PLACE}</title><defs>{defs}</defs><style>{css}</style>'
           f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="#060906"/>'
           f'<g mask="url(#m)">{body}</g>{CORNERS}'
           '<text class="hud" x="34" y="36">// INTEL</text>'
           '<rect x="706" y="24" width="112" height="17" rx="3" fill="#060906"/>'   # plates keep HUD text off the data
           '<rect x="748" y="182" width="70" height="17" rx="3" fill="#060906"/>'
           '<text class="hud" x="812" y="36" text-anchor="end">DECRYPTING <tspan class="bl">●</tspan></text>'
           '<text class="hud" x="812" y="194" text-anchor="end">KEY 4096</text>'
           f'<g class="id"><text class="nm" x="46" y="122">{NAME.upper()}</text>'
           f'<text class="hud" x="48" y="148" style="font-size:12px;fill:#cfc9bd">{PLACE.upper()} · BUILDER</text></g>'
           '</g></svg>')
    write("hero.svg", svg)

# ---------- project tiles: 423x206 card, 413x140 slide area that crossfades ----------
SW, SH = 413, 140


def tile(fname, title, sub, slides, period=12.0):
    n, f = len(slides), 4.0
    parts = [f'<g>{slides[0]}</g>']    # slide 0 stays underneath so a fade never shows the bare card
    for k in range(1, n):
        a, b = 100 * k / n, 100 * (k + 1) / n
        end = f"{b:.3f}%{{opacity:1}}{b + f:.3f}%{{opacity:0}}" if k < n - 1 else f"{100 - f:.3f}%{{opacity:1}}100%{{opacity:0}}"
        parts.append(f'<style>@keyframes s{k}{{0%,{a - f:.3f}%{{opacity:0}}{a:.3f}%,{end}}}'
                     f'.s{k}{{opacity:0;animation:s{k} {period}s linear infinite}}</style><g class="s{k}">{slides[k]}</g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="423" height="206" viewBox="0 0 423 206" role="img" '
           f'aria-labelledby="t"><title id="t">{title}. {sub}</title>'
           f'<defs><clipPath id="card"><rect width="413" height="202" rx="14"/></clipPath></defs>'
           f'<style>@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}'
           f'.tt{{font:650 22px {SANS};fill:#f8f8fb}}.st{{font:400 13px {SANS};fill:#a3a3ad}}'
           f'@media(max-width:300px){{.st{{display:none}}.tt{{font-size:30px}}}}.mo{{font-family:{MONO}}}.sa{{font-family:{SANS}}}</style>'
           f'<g transform="translate(5 0)" clip-path="url(#card)"><rect width="413" height="202" fill="#121216"/>'
           f'{"".join(parts)}<text class="tt" x="206.5" y="168" text-anchor="middle">{title}</text>'
           f'<text class="st" x="206.5" y="189" text-anchor="middle">{sub}</text></g></svg>')
    write(fname, svg)


def coach(lift, scheme, pct, week, cite):
    return (f'<rect width="{SW}" height="{SH}" fill="#0e1712"/>'
            f'<text x="28" y="34" class="mo" fill="#5fd39a" font-size="11">WEEK {week} · BLOCK A</text>'
            f'<text x="28" y="70" class="mo" fill="#eafff2" font-size="28" font-weight="700">{lift}</text>'
            f'<text x="28" y="92" class="mo" fill="#9fdcbc" font-size="13">{scheme} @ {pct}% 1RM</text>'
            f'<rect x="28" y="106" width="250" height="6" rx="3" fill="#1f3a2b"/>'
            f'<rect x="28" y="106" width="{int(250 * pct / 100)}" height="6" rx="3" fill="#5fd39a"/>'
            f'<rect x="300" y="26" width="90" height="20" rx="10" fill="#16251c" stroke="#2f5c43"/>'
            f'<text x="345" y="40" text-anchor="middle" class="mo" fill="#9fdcbc" font-size="9.5">{cite}</text>')


def clarity(kind):
    bg = f'<rect width="{SW}" height="{SH}" fill="#0d1420"/>'
    if kind == 0:
        pts = " ".join(f"{30 + i * 18},{96 - 28 * math.sin(i / 2.6) - i * 1.4:.0f}" for i in range(20))
        return (bg + '<text x="28" y="36" class="sa" fill="#8fb4ff" font-size="12">Safe to spend</text>'
                '<text x="28" y="72" class="sa" fill="#f2f6ff" font-size="32" font-weight="700">$1,284</text>'
                f'<polyline points="{pts}" fill="none" stroke="#5b8cff" stroke-width="2.5" stroke-linejoin="round"/>')
    if kind == 1:
        bars = "".join(f'<rect x="{40 + i * 44}" y="{110 - v}" width="16" height="{v}" rx="3" fill="#41c59a"/>'
                       f'<rect x="{58 + i * 44}" y="{110 - u}" width="16" height="{u}" rx="3" fill="#ff7a7a"/>'
                       for i, (v, u) in enumerate([(62, 40), (70, 52), (58, 61), (80, 47), (74, 38), (88, 50), (69, 44), (84, 39)]))
        return bg + '<text x="28" y="30" class="sa" fill="#8fb4ff" font-size="12">Cash flow · in vs out</text>' + bars
    if kind == 2:
        return (bg + '<text x="28" y="36" class="sa" fill="#8fb4ff" font-size="12">Debt payoff plan</text>'
                '<text x="28" y="72" class="sa" fill="#f2f6ff" font-size="26" font-weight="700">Debt-free in 14 months</text>'
                '<rect x="28" y="92" width="357" height="8" rx="4" fill="#1b2638"/><rect x="28" y="92" width="210" height="8" rx="4" fill="#5b8cff"/>')
    return (bg + '<rect x="150" y="22" width="236" height="34" rx="12" fill="#1f3a8a"/>'
            '<text x="166" y="44" class="sa" fill="#e8efff" font-size="12.5">Can I afford a trip in March?</text>'
            '<rect x="28" y="68" width="300" height="50" rx="12" fill="#172133"/>'
            '<text x="44" y="89" class="sa" fill="#cfe0ff" font-size="12.5">Yes, up to $900 if you pause</text>'
            '<text x="44" y="107" class="sa" fill="#cfe0ff" font-size="12.5">the extra card payment for one month.</text>')


def food(px, py, score, name):
    col = "#3fd08a" if score >= 90 else "#f2c14e" if score >= 80 else "#f26b5b"
    grid = "".join(f'<path d="M{x} 0V{SH}" stroke="#1e2a3a"/>' for x in range(0, SW, 28)) + \
           "".join(f'<path d="M0 {y}H{SW}" stroke="#1e2a3a"/>' for y in range(0, SH, 28))
    return (f'<rect width="{SW}" height="{SH}" fill="#0f1620"/>{grid}'
            f'<path d="M0 92C90 78 140 116 230 96S360 64 413 76" stroke="#2c5a8a" stroke-width="9" fill="none"/>'
            f'<circle cx="{px}" cy="{py}" r="7" fill="{col}"/><circle cx="{px}" cy="{py}" r="15" fill="{col}" opacity=".25"/>'
            f'<rect x="{px + 16}" y="{py - 28}" width="124" height="28" rx="6" fill="#0b0f14" stroke="{col}"/>'
            f'<text x="{px + 24}" y="{py - 9}" class="sa" fill="#e8eef6" font-size="12.5">'
            f'<tspan fill="{col}" font-weight="700">{score}</tspan> {name}</text>')


def saves(active):
    rows = [("Save 01", "2h 14m"), ("Save 02", "11h 52m"), ("Save 03", "26h 08m"), ("Save 04", "40h 31m")]
    out = (f'<rect width="{SW}" height="{SH}" fill="#151022"/><rect x="88" y="10" width="237" height="120" rx="10" '
           f'fill="#0b0814" stroke="#3a2d5c"/><text x="102" y="30" class="mo" fill="#b9a6ff" font-size="10">GAMEHUB → GAMENATIVE</text>')
    for j, (name, time) in enumerate(rows):
        y = 40 + j * 22
        on = j == active
        out += (f'<rect x="98" y="{y}" width="217" height="18" rx="4" fill="{"#3b2a74" if on else "#18122a"}"/>'
                f'<text x="106" y="{y + 12.5}" class="mo" fill="#e9e3ff" font-size="10">{name} · {time}</text>'
                f'<text x="306" y="{y + 12.5}" text-anchor="end" class="mo" fill="{"#7dffb0" if on else "#6f63a0"}" '
                f'font-size="10">{"imported ✓" if on else "found"}</text>')
    return out


def write(name, svg):
    open(os.path.join(OUT, name), "w").write(svg)
    print(f"{name:24} {len(svg) // 1024} KB")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero()
    tile("tile-coach-k.svg", "Coach K v2", "Science-grounded AI strength coach", [
        coach("SQUAT", "5×5", 72, 1, "cited ✓"), coach("BENCH", "4×6", 78, 2, "cited ✓"),
        coach("DEADLIFT", "3×3", 85, 3, "cited ✓"), coach("PRESS", "5×3", 90, 4, "cited ✓")])
    tile("tile-clarity.svg", "Clarity", "Personal finance with an AI advisor", [clarity(k) for k in range(4)])
    tile("tile-austin-food.svg", "Austin Food Scores", "Restaurant inspections, mapped", [
        food(80, 50, 96, "Taco stand"), food(220, 70, 84, "Ramen bar"),
        food(300, 44, 71, "Food truck"), food(150, 40, 99, "Bakery")])
    tile("tile-save-swap.svg", "Save Swap", "Move emulator saves on Android handhelds", [saves(k) for k in range(4)])
