import re
from pathlib import Path

src = Path(__file__).resolve().parent.parent / "assets" / "production" / "notify-icons"
files = sorted(src.glob("*.tsx"))

extracted = 0
for tsx in files:
    code = tsx.read_text(encoding="utf-8")
    m = re.search(r"<svg\b[\s\S]*?</svg>", code)
    if not m:
        print(f"  [skip] no <svg> in {tsx.name}")
        continue
    svg = m.group(0)
    # convert JSX attrs to SVG: className -> class, strokeWidth -> stroke-width, etc.
    repl = {
        "className": "class",
        "strokeWidth": "stroke-width",
        "strokeLinecap": "stroke-linecap",
        "strokeLinejoin": "stroke-linejoin",
        "strokeMiterlimit": "stroke-miterlimit",
        "fillRule": "fill-rule",
        "clipRule": "clip-rule",
        "clipPath": "clip-path",
        "stopColor": "stop-color",
        "stopOpacity": "stop-opacity",
        "xmlnsXlink": "xmlns:xlink",
        "xlinkHref": "xlink:href",
    }
    for k, v in repl.items():
        svg = svg.replace(k, v)
    # remove JSX-only attrs like aria-hidden if currentColor (keep)
    # remove {className} expr placeholders -> drop class attr
    svg = re.sub(r'\sclass=\{[^}]*\}', "", svg)
    # if class="" or class={...} stripped, fine
    out = src / (tsx.stem + ".svg")
    out.write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + svg, encoding="utf-8")
    extracted += 1
    print(f"  [ok] {tsx.name} -> {out.name}")

print(f"\nExtracted {extracted}/{len(files)} TSX -> SVG")
print("\nFinal inventory:")
for f in sorted(src.iterdir()):
    print(f"  {f.name}  ({f.stat().st_size}B)")
