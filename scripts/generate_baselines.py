"""Generate per-element PNG baselines for Airtest visual matching.
Renders each UI element (buttons, tabs, toasts, empty states, icons) in isolated HTML, screenshots via msedge headless."""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "airtest"
OUT.mkdir(parents=True, exist_ok=True)
ICONS = ROOT / "assets" / "production" / "notify-icons"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

PAGE_TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:#fff;font-family:-apple-system,"PingFang TC","Microsoft JhengHei",system-ui,sans-serif;}}
body{{display:inline-block;padding:8px;}}
.btn-friend-primary{{background:#0EA5E9;border-radius:24px;padding:8px 24px;color:#fff;font-size:14px;font-weight:500;border:0;}}
.btn-friend-secondary{{background:#BCBCBC;border-radius:24px;padding:8px 24px;color:#fff;font-size:14px;font-weight:500;border:0;}}
.btn-share-primary{{background:#11A1E9;border-radius:9999px;padding:0 24px;height:40px;color:#fff;font-size:14px;font-weight:500;border:0;display:inline-flex;align-items:center;gap:8px;}}
.btn-share-secondary{{background:#D2D2D2;border-radius:9999px;padding:0 24px;height:40px;width:76px;color:#fff;font-size:14px;border:0;}}
.tab-active{{background:#2263EB;color:#fff;border-radius:1000px;padding:8px 16px;height:40px;display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:500;border:0;}}
.tab-inactive{{background:#F2F2F2;color:#747474;border-radius:1000px;padding:8px 16px;height:40px;display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:500;border:0;}}
.badge-active{{background:#fff;color:#2263EB;width:20px;height:20px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;}}
.badge-inactive{{background:#C8CBCF;color:#fff;width:20px;height:20px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;}}
.toast{{background:#fff;border:1px solid #e5e5e5;border-radius:12px;padding:12px 16px;box-shadow:0 4px 12px rgba(0,0,0,.1);display:inline-flex;align-items:center;gap:8px;font-size:14px;color:#1a1a1a;}}
.toast img{{width:20px;height:20px;}}
.empty{{background:#fff;padding:40px;text-align:center;color:#9CA3AF;width:340px;}}
.empty .title{{font-weight:600;color:#1a1a1a;margin-top:8px;font-size:15px;}}
.empty .desc{{font-size:13px;white-space:pre-line;margin-top:4px;}}
</style></head><body>{body}</body></html>
"""

# (filename_stem, html_body, viewport_w, viewport_h)
SPECS = [
    # ---- buttons (FriendRequestItem) ----
    ("btn_approve",        '<button class="btn-friend-primary">同意</button>',          120, 60),
    ("btn_collect",        '<button class="btn-friend-primary">收入</button>',          120, 60),
    ("btn_ignore_request", '<button class="btn-friend-secondary">忽略</button>',        120, 60),
    # ---- buttons (ShareItem) ----
    ("btn_share",          '<button class="btn-share-primary">分享</button>',           120, 70),
    ("btn_ignore_share",   '<button class="btn-share-secondary">忽略</button>',         120, 70),
    # ---- tabs (active variants with badge) ----
    ("tab_invite_active",   '<button class="tab-active"><span>邀請</span><span class="badge-active">24</span></button>', 130, 70),
    ("tab_recomm_active",   '<button class="tab-active"><span>推薦</span><span class="badge-active">10</span></button>', 130, 70),
    ("tab_share_active",    '<button class="tab-active"><span>分享</span><span class="badge-active">8</span></button>',  130, 70),
    # ---- tabs (inactive) ----
    ("tab_invite_inactive", '<button class="tab-inactive"><span>邀請</span><span class="badge-inactive">24</span></button>', 130, 70),
    ("tab_recomm_inactive", '<button class="tab-inactive"><span>推薦</span><span class="badge-inactive">10</span></button>', 130, 70),
    ("tab_share_inactive",  '<button class="tab-inactive"><span>分享</span><span class="badge-inactive">8</span></button>',  130, 70),
    # ---- toasts ----
    ("toast_collected",       '<div class="toast"><img src="' + (ICONS / 'CardFolderIcon.svg').as_uri() + '"> 已收入名片</div>', 240, 60),
    ("toast_request_sent",    '<div class="toast"><img src="' + (ICONS / 'RequestSentIcon.svg').as_uri() + '"> 已送出申請</div>', 240, 60),
    ("toast_already_collected", '<div class="toast">已收入過該名片</div>', 200, 60),
    ("toast_card_deleted",    '<div class="toast">你已刪除這張名片</div>', 220, 60),
    # ---- empty states ----
    ("empty_invite", '<div class="empty"><img src="' + (ICONS / 'WalletIcon.svg').as_uri() + '" width="36" height="36"><div class="title">尚無邀請</div><div class="desc">未開啟「自動同意申請」時\n可在此審核所有想收入你名片的申請</div></div>', 380, 200),
    ("empty_recomm", '<div class="empty"><img src="' + (ICONS / 'WalletIcon.svg').as_uri() + '" width="36" height="36"><div class="title">尚無推薦</div><div class="desc">你還未擁有對方名片\n推薦您收入，讓連結更完整</div></div>', 380, 200),
    ("empty_share",  '<div class="empty"><img src="' + (ICONS / 'WalletIcon.svg').as_uri() + '" width="36" height="36"><div class="title">尚無分享</div><div class="desc">對方還未擁有你的名片\n立即分享，建立雙向聯繫！</div></div>', 380, 200),
    # ---- icons (just standalone for Airtest template) ----
    ("icon_chevron_down",   '<img src="' + (ICONS / 'ChevronDownIcon.svg').as_uri() + '" width="32" height="32">', 60, 60),
    ("icon_wallet",         '<img src="' + (ICONS / 'WalletIcon.svg').as_uri() + '" width="48" height="48">',     80, 80),
    ("icon_card_folder",    '<img src="' + (ICONS / 'CardFolderIcon.svg').as_uri() + '" width="32" height="32">', 60, 60),
    ("icon_request_sent",   '<img src="' + (ICONS / 'RequestSentIcon.svg').as_uri() + '" width="32" height="32">',60, 60),
    ("icon_insert_card",    '<img src="' + (ICONS / 'InsertCard.svg').as_uri() + '" width="32" height="32">',     60, 60),
    ("icon_share_button",   '<div style="background:#11A1E9;border-radius:50%;padding:8px;display:inline-block;"><img src="' + (ICONS / 'ShareButtonIcon.svg').as_uri() + '" width="24" height="24" style="filter:brightness(0) invert(1);"></div>', 70, 70),
    ("icon_back_arrow",     '<img src="' + (ICONS / 'BackArrowIcon.svg').as_uri() + '" width="32" height="32">',  60, 60),
    ("icon_bell",           '<img src="' + (ICONS / 'BellIcon.svg').as_uri() + '" width="56" height="56">',       80, 80),
]

# Render each spec
ok = 0
fail = 0
for stem, body, w, h in SPECS:
    html = PAGE_TEMPLATE.format(body=body)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html)
        tmp_html = tf.name
    out_png = OUT / f"{stem}.png"
    cmd = [
        EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
        f"--window-size={w},{h}",
        f"--screenshot={out_png}",
        f"file:///{tmp_html.replace(chr(92), '/')}",
    ]
    r = subprocess.run(cmd, capture_output=True, timeout=30)
    Path(tmp_html).unlink(missing_ok=True)
    if out_png.exists() and out_png.stat().st_size > 200:
        ok += 1
        print(f"  OK  {stem}.png  ({out_png.stat().st_size} B)")
    else:
        fail += 1
        print(f"  FAIL {stem}.png  stderr={r.stderr[:200]}")

print(f"\n{ok}/{len(SPECS)} baselines generated → {OUT}")
