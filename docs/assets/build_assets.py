"""Build the README visuals (dark + light SVG) in the Ordiq visual language.

Colours: navy #0E1A3A, steel #8A94A6, white. Fonts: Manrope (headlines), Inter (text).
Run:  python docs/assets/build_assets.py
"""

from pathlib import Path

OUT = Path(__file__).parent
HEAD = "Manrope, 'Segoe UI', Helvetica, Arial, sans-serif"
BODY = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES = {
    "dark": dict(bg1="#1B2A52", bg2="#0E1A3A", bg3="#0A1330", ink="#FFFFFF", sub="#8A94A6", soft="#DEE1E6",
                 card="#FFFFFF", card_op="0.07", line="#FFFFFF", line_op="0.14", chip="#FFFFFF", chip_op="0.08",
                 accent="#FFFFFF", mark2="#8A94A6", dot="#0E1A3A"),
    "light": dict(bg1="#FFFFFF", bg2="#F3F5F8", bg3="#E8ECF2", ink="#0E1A3A", sub="#5B6577", soft="#2A3553",
                  card="#0E1A3A", card_op="0.045", line="#0E1A3A", line_op="0.12", chip="#0E1A3A", chip_op="0.06",
                  accent="#0E1A3A", mark2="#8A94A6", dot="#FFFFFF"),
}


def defs(t, w, h):
    return f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t['bg1']}"/><stop offset="0.55" stop-color="{t['bg2']}"/><stop offset="1" stop-color="{t['bg3']}"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.78" cy="0.1" r="0.7">
    <stop offset="0" stop-color="{t['mark2']}" stop-opacity="0.22"/><stop offset="1" stop-color="{t['mark2']}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="24" fill="url(#bg)"/>
<rect width="{w}" height="{h}" rx="24" fill="url(#glow)"/>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="24" fill="none" stroke="{t['line']}" stroke-opacity="{t['line_op']}"/>"""


def mark(t, x, y, s=1.0):
    """Speed lines + ring + stem (Ordiq motif) with a tick inside the ring: 'reviewed'."""
    return f"""<g transform="translate({x} {y}) scale({s})">
  <rect x="0" y="-11" width="30" height="5" rx="2.5" fill="{t['mark2']}"/>
  <rect x="0" y="-2.5" width="30" height="5" rx="2.5" fill="{t['mark2']}"/>
  <rect x="0" y="6" width="30" height="5" rx="2.5" fill="{t['mark2']}"/>
  <circle cx="52" cy="0" r="15" fill="none" stroke="{t['accent']}" stroke-width="7"/>
  <path d="M45.5 0.5 l4.5 4.5 l8 -9" fill="none" stroke="{t['accent']}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="70" y="-3.5" width="26" height="7" rx="3.5" fill="{t['accent']}"/>
</g>"""


def check(t, x, y):
    return f"""<circle cx="{x}" cy="{y}" r="9" fill="{t['accent']}"/>
<path d="M{x-4} {y} l3 3 l5.5 -6" fill="none" stroke="{t['dot']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>"""


def chip(t, x, y, text, w):
    return f"""<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{t['chip']}" fill-opacity="{t['chip_op']}" stroke="{t['line']}" stroke-opacity="{t['line_op']}"/>
<text x="{x + w/2}" y="{y + 22}" text-anchor="middle" font-family="{BODY}" font-size="14" font-weight="500" fill="{t['ink']}">{text}</text>"""


def banner(t):
    w, h = 1280, 390
    chips = [("Claude skills", 130), ("MCP server", 120), ("CLI", 64), ("Crossref DOI check", 170)]
    cx, parts = 72, []
    for label, cw in chips:
        parts.append(chip(t, cx, 300, label, cw))
        cx += cw + 12
    # right side: a stylised manuscript being checked
    doc = f"""<g transform="translate(900 70)">
  <rect x="0" y="0" width="300" height="280" rx="20" fill="{t['card']}" fill-opacity="{t['card_op']}" stroke="{t['line']}" stroke-opacity="{t['line_op']}"/>
  <text x="24" y="40" font-family="{HEAD}" font-size="15" font-weight="700" fill="{t['ink']}">Manuscript · Energies</text>
  <text x="24" y="60" font-family="{BODY}" font-size="12" fill="{t['sub']}">automated checks</text>
  <line x1="24" y1="76" x2="276" y2="76" stroke="{t['line']}" stroke-opacity="{t['line_op']}"/>
  {check(t, 34, 102)}<text x="52" y="107" font-family="{BODY}" font-size="13" fill="{t['soft']}">Abstract ≤ 200 words</text>
  {check(t, 34, 136)}<text x="52" y="141" font-family="{BODY}" font-size="13" fill="{t['soft']}">Data availability statement</text>
  {check(t, 34, 170)}<text x="52" y="175" font-family="{BODY}" font-size="13" fill="{t['soft']}">References in citation order</text>
  {check(t, 34, 204)}<text x="52" y="209" font-family="{BODY}" font-size="13" fill="{t['soft']}">DOIs resolve on Crossref</text>
  <circle cx="34" cy="238" r="9" fill="none" stroke="{t['sub']}" stroke-width="2"/>
  <text x="52" y="243" font-family="{BODY}" font-size="13" fill="{t['sub']}">Soundness: you decide</text>
</g>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Energies Review Kit: review MDPI Energies manuscripts with Claude skills, an MCP server and a CLI">
<title>Energies Review Kit</title>
{defs(t, w, h)}
{mark(t, 72, 78, 1.0)}
<text x="186" y="85" font-family="{HEAD}" font-size="22" font-weight="600" fill="{t['ink']}">energies review kit</text>
<text x="72" y="178" font-family="{HEAD}" font-size="54" font-weight="700" letter-spacing="-1.2" fill="{t['ink']}">Every manuscript.</text>
<text x="72" y="238" font-family="{HEAD}" font-size="54" font-weight="700" letter-spacing="-1.2" fill="{t['ink']}">One review flow.</text>
<text x="72" y="276" font-family="{BODY}" font-size="19" fill="{t['sub']}">Reviewing and pre-submission checks for MDPI Energies, built for energy researchers.</text>
{''.join(parts)}
{doc}
</svg>"""


def who_does_what(t):
    w, h = 1280, 640
    cols = [
        ("Skills", "guide", "skills", ["Review method, step by step", "Compliance checklist", "Ethics &amp; data checklist",
                                       "MDPI report format"]),
        ("MCP server", "checks", "server", ["Reads PDF, DOCX, LaTeX", "Flags PASS / PARTIAL / FAIL", "Checks references &amp; DOIs",
                                            "Cites line numbers"]),
        ("Reviewer", "decides", "person", ["Novelty and soundness", "Fair baselines", "Confidential notes",
                                           "Final recommendation"]),
    ]
    cw, gap, x0, y0 = 352, 36, 72, 232
    cards = []
    for i, (title, verb, icon, items) in enumerate(cols):
        x = x0 + i * (cw + gap)
        last = i == 2
        stroke = f'stroke="{t["accent"]}" stroke-width="2.5"' if last else \
            f'stroke="{t["line"]}" stroke-opacity="{t["line_op"]}"'
        ic = {
            "skills": f'<rect x="{x+28}" y="{y0+28}" width="26" height="32" rx="4" fill="none" stroke="{t["ink"]}" stroke-width="2.2"/>'
                      f'<line x1="{x+34}" y1="{y0+38}" x2="{x+48}" y2="{y0+38}" stroke="{t["ink"]}" stroke-width="2.2" stroke-linecap="round"/>'
                      f'<line x1="{x+34}" y1="{y0+46}" x2="{x+48}" y2="{y0+46}" stroke="{t["ink"]}" stroke-width="2.2" stroke-linecap="round"/>'
                      f'<line x1="{x+34}" y1="{y0+54}" x2="{x+43}" y2="{y0+54}" stroke="{t["ink"]}" stroke-width="2.2" stroke-linecap="round"/>',
            "server": mark(t, x + 28, y0 + 44, 0.55),
            "person": f'<circle cx="{x+41}" cy="{y0+36}" r="7" fill="none" stroke="{t["ink"]}" stroke-width="2.2"/>'
                      f'<path d="M{x+28} {y0+60} c2 -10 24 -10 26 0" fill="none" stroke="{t["ink"]}" stroke-width="2.2" stroke-linecap="round"/>',
        }[icon]
        rows = []
        for j, it in enumerate(items):
            yy = y0 + 162 + j * 50
            rows.append(f'<line x1="{x+28}" y1="{yy-26}" x2="{x+cw-28}" y2="{yy-26}" stroke="{t["line"]}" stroke-opacity="{t["line_op"]}"/>'
                        + check(t, x + 40, yy) +
                        f'<text x="{x+60}" y="{yy+5}" font-family="{BODY}" font-size="15" font-weight="500" fill="{t["soft"]}">{it}</text>')
        cards.append(f"""<rect x="{x}" y="{y0}" width="{cw}" height="350" rx="22" fill="{t['card']}" fill-opacity="{t['card_op']}" {stroke}/>
{ic}
<text x="{x+28}" y="{y0+100}" font-family="{HEAD}" font-size="26" font-weight="700" fill="{t['ink']}">{title}</text>
<text x="{x+28}" y="{y0+124}" font-family="{BODY}" font-size="15" fill="{t['sub']}">{verb}</text>
{''.join(rows)}""")
        if i < 2:
            ax = x + cw + gap / 2
            cards.append(f'<path d="M{ax-8} {y0+175} h16 m-6 -6 l6 6 l-6 6" fill="none" stroke="{t["ink"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Who does what: skills guide, the MCP server checks, the reviewer decides">
<title>Who does what</title>
{defs(t, w, h)}
{chip(t, 1076, 56, 'Who does what', 132)}
<text x="72" y="104" font-family="{HEAD}" font-size="44" font-weight="700" letter-spacing="-1" fill="{t['ink']}">Tools where they help.</text>
<text x="72" y="156" font-family="{HEAD}" font-size="44" font-weight="700" letter-spacing="-1" fill="{t['ink']}">Reviewers where it counts.</text>
<text x="72" y="196" font-family="{BODY}" font-size="18" fill="{t['sub']}">The tools read and check. Judgement on novelty and soundness stays with a person.</text>
{''.join(cards)}
</svg>"""


def flow(t):
    w, h = 1280, 380
    ins = ["PDF", "Word", "LaTeX", "References", "DOIs", "Statements"]
    outs = ["Review report", "Fix list", "Checklist table"]
    p = []
    for i, lab in enumerate(ins):
        y = 70 + i * 48
        p.append(f'<text x="250" y="{y+8}" text-anchor="end" font-family="{HEAD}" font-size="22" font-weight="500" fill="{t["soft"]}">{lab}</text>')
        p.append(f'<path class="flow" d="M266 {y} C 330 {y}, 320 {178 + (i//2)*12}, 380 {178 + (i//2)*12}"/>')
    for k in range(3):
        p.append(f'<rect x="384" y="{172 + k*12}" width="96" height="7" rx="3.5" fill="{t["mark2"]}"/>')
    p.append(f'<circle cx="540" cy="190" r="50" fill="none" stroke="{t["accent"]}" stroke-width="20"/>')
    p.append(f'<path d="M518 191 l15 15 l27 -30" fill="none" stroke="{t["accent"]}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<rect x="600" y="180" width="90" height="20" rx="10" fill="{t["accent"]}"/>')
    p.append(f'<circle class="dot" cx="612" cy="190" r="4"/>')
    for i, lab in enumerate(outs):
        y = 130 + i * 60
        p.append(f'<path class="flow" d="M700 190 C 760 190, 750 {y}, 810 {y}"/>')
        p.append(f'<rect x="820" y="{y-22}" width="{len(lab)*12+48}" height="44" rx="22" fill="{t["chip"]}" fill-opacity="{t["chip_op"]}" stroke="{t["line"]}" stroke-opacity="{t["line_op"]}"/>')
        p.append(f'<text x="{844}" y="{y+7}" font-family="{HEAD}" font-size="20" font-weight="700" fill="{t["ink"]}">{lab}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Manuscript files, references, DOIs and statements flow into one check, which produces a review report, a fix list and a checklist table">
<title>One flow: manuscript in, review out</title>
<style>
  .flow {{ fill: none; stroke: {t['mark2']}; stroke-width: 2; stroke-linecap: round; stroke-dasharray: 4 7; animation: flow 1.2s linear infinite; }}
  .dot {{ fill: {t['dot']}; animation: signal 2.4s cubic-bezier(.22,1,.36,1) infinite; }}
  @keyframes flow {{ to {{ stroke-dashoffset: -22; }} }}
  @keyframes signal {{ 0% {{ transform: translateX(0); opacity: 0; }} 15% {{ opacity: 1; }} 70% {{ opacity: 1; }} 100% {{ transform: translateX(62px); opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .flow, .dot {{ animation: none; }} .dot {{ opacity: 0; }} }}
</style>
{defs(t, w, h)}
{''.join(p)}
<text x="1208" y="344" text-anchor="end" font-family="{HEAD}" font-size="18" font-weight="700" fill="{t['ink']}">Every manuscript. One review flow.</text>
</svg>"""


def intro(t):
    """Many inputs, one output: Review (same logic as the hero of nihed-aouf.vercel.app)."""
    w, h = 1280, 460
    ins = ["manuscript", "data", "code", "references", "ethics", "figures"]
    lab = "#DEE1E6" if t["ink"] == "#FFFFFF" else "#5B6577"
    p = []
    for i, word in enumerate(ins):
        y = 92 + i * 56
        tgt = 206 + (i // 2) * 24
        p.append(f'<text x="330" y="{y + 10}" text-anchor="end" font-family="{HEAD}" font-size="30" font-weight="500" fill="{lab}">{word}</text>')
        p.append(f'<path class="flow" d="M344 {y} C 388 {y}, 380 {tgt}, 418 {tgt}"/>')
    for k in range(3):
        p.append(f'<rect x="422" y="{199 + k * 24}" width="102" height="15" rx="7.5" fill="{t["mark2"]}"/>')
    p.append(f'<circle cx="566" cy="230" r="53" fill="none" stroke="{t["accent"]}" stroke-width="24"/>')
    p.append(f'<rect x="626" y="219" width="92" height="22" rx="11" fill="{t["accent"]}"/>')
    p.append(f'<circle class="dot" cx="638" cy="230" r="4.5"/>')
    p.append(f'<text x="744" y="252" font-family="{HEAD}" font-size="64" font-weight="700" letter-spacing="-1.5" fill="{t["ink"]}">Review</text>')
    p.append(f'<text x="748" y="292" font-family="{BODY}" font-size="18" fill="{t["sub"]}">for MDPI Energies</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Manuscript, data, code, references, ethics and figures flow into one output: Review">
<title>Many inputs, one output: Review</title>
<style>
  .flow {{ fill: none; stroke: {t['mark2']}; stroke-width: 2; stroke-linecap: round; stroke-dasharray: 4 7; animation: flow 1.2s linear infinite; }}
  .dot {{ fill: {t['dot']}; animation: signal 2.4s cubic-bezier(.22,1,.36,1) infinite; }}
  @keyframes flow {{ to {{ stroke-dashoffset: -22; }} }}
  @keyframes signal {{ 0% {{ transform: translateX(0); opacity: 0; }} 15% {{ opacity: 1; }} 70% {{ opacity: 1; }} 100% {{ transform: translateX(66px); opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .flow, .dot {{ animation: none; }} .dot {{ opacity: 0; }} }}
</style>
<g transform="translate(80 0)">{''.join(p)}</g>
</svg>"""


def main():
    for name, t in THEMES.items():
        for fn in (intro, banner, who_does_what, flow):
            f = OUT / f"{fn.__name__.replace('_', '-')}-{name}.svg"
            f.write_text(fn(t), encoding="utf-8")
            print("wrote", f.name)


if __name__ == "__main__":
    main()
