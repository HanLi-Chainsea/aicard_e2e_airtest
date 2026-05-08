import subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "airtest"
ICONS = ROOT / "assets" / "production" / "notify-icons"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#fff;}
body{display:inline-block;padding:8px;}
</style></head><body>{body}</body></html>
"""

# 7 icons that didn't render in first pass
SPECS = [
    ("icon_wallet",         '<img src="' + (ICONS / 'WalletIcon.svg').as_uri() + '" width="48" height="48">',     80, 80),
    ("icon_card_folder",    '<img src="' + (ICONS / 'CardFolderIcon.svg').as_uri() + '" width="32" height="32">', 60, 60),
    ("icon_request_sent",   '<img src="' + (ICONS / 'RequestSentIcon.svg').as_uri() + '" width="32" height="32">',60, 60),
    ("icon_insert_card",    '<img src="' + (ICONS / 'InsertCard.svg').as_uri() + '" width="32" height="32">',     60, 60),
    ("icon_share_button",   '<div style="background:#11A1E9;border-radius:50%;padding:8px;display:inline-block;"><img src="' + (ICONS / 'ShareButtonIcon.svg').as_uri() + '" width="24" height="24" style="filter:brightness(0) invert(1);"></div>', 70, 70),
    ("icon_back_arrow",     '<img src="' + (ICONS / 'BackArrowIcon.svg').as_uri() + '" width="32" height="32">',  60, 60),
    ("icon_bell",           '<img src="' + (ICONS / 'BellIcon.svg').as_uri() + '" width="56" height="56">',       80, 80),
]

ok = 0
for stem, body, w, h in SPECS:
    out_png = OUT / f"{stem}.png"
    if out_png.exists() and out_png.stat().st_size > 200:
        print(f"  SKIP {stem}.png exists")
        ok += 1
        continue
    html = PAGE.replace("{body}", body)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html); tmp = tf.name
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
           f"--window-size={w},{h}", f"--screenshot={out_png}",
           f"file:///{tmp.replace(chr(92), '/')}"]
    try:
        subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        print(f"  TIMEOUT {stem}")
        Path(tmp).unlink(missing_ok=True)
        continue
    Path(tmp).unlink(missing_ok=True)
    if out_png.exists() and out_png.stat().st_size > 200:
        ok += 1
        print(f"  OK   {stem}.png  ({out_png.stat().st_size} B)")
    else:
        print(f"  FAIL {stem}")

print(f"\n{ok}/{len(SPECS)} retried successfully")
