"""Build the Nihed / نهاد signature (dark + light SVG), like the hero of nihed-aouf.vercel.app.

Fonts (SIL Open Font License, from Google Fonts): Mrs Saint Delafield (Latin) and Aref Ruqaa (Arabic).
Each font is cut down to the letters of the signature (keeping Arabic joining and cursive attachment) and
embedded as WOFF2 inside the SVG, so it renders the same on GitHub without loading anything.

Run:  python docs/assets/build_signature.py <MrsSaintDelafield.woff2|ttf> <ArefRuqaa.woff2|ttf>
Needs: fonttools, brotli
"""

import base64
import io
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent


def subset_woff2(path: str, text: str) -> str:
    font = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    opts.name_IDs = []
    opts.notdef_outline = False
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def main(latin: str, arabic: str) -> None:
    lat = subset_woff2(latin, "Nihed")
    ara = subset_woff2(arabic, "نهاد")
    # Same layout as the site: script "Nihed" 96 px behind, Ruqaa "نهاد" 60 px in front, offset (48, 24).
    themes = {"light": ("#DEE1E6", "#0E1A3A"), "dark": ("#3A4566", "#FFFFFF")}
    for name, (back, front) in themes.items():
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 128" width="200" height="128" role="img" aria-label="Nihed Aouf, نهاد">
<title>Nihed Aouf, نهاد</title>
<style>
  @font-face {{ font-family: "SigLatin"; src: url(data:font/woff2;base64,{lat}) format("woff2"); }}
  @font-face {{ font-family: "SigArabic"; src: url(data:font/woff2;base64,{ara}) format("woff2"); }}
</style>
<text x="10" y="96" font-family="SigLatin" font-size="96" fill="{back}">Nihed</text>
<text x="60" y="104" font-family="SigArabic" font-size="60" fill="{front}">نهاد</text>
</svg>"""
        (OUT / f"signature-{name}.svg").write_text(svg, encoding="utf-8")
        print("wrote", f"signature-{name}.svg", len(svg), "bytes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
