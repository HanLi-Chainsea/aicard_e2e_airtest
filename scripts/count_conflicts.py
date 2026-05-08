"""Count distinct PRD conflicts vs case-level marks."""
import csv
import re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent / "testcases"
FILES = [("invite","testcases_invite.csv"),("recomm","testcases_recomm.csv"),("share","testcases_share.csv")]

# Extract distinct ⚠️ statements per file
all_warnings = []
for tag, fname in FILES:
    p = ROOT / fname
    with open(p, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    body = rows[1:]
    file_warnings = []
    cases_with_warn = 0
    for r in body:
        if not r or len(r) < 13: continue
        note = r[12]  # Note(註記)
        if "⚠️" not in note:
            continue
        cases_with_warn += 1
        # Split by ⚠️ marker, extract following sentence (until 。｜🐛 or end)
        for piece in note.split("⚠️")[1:]:
            sent = re.split(r"[。｜🐛]|$|\n", piece, maxsplit=1)[0].strip()
            sent = sent[:80]
            if sent:
                file_warnings.append(sent)
                all_warnings.append((tag, sent))
    distinct = Counter(file_warnings)
    print(f"\n[{tag}]  cases-with-⚠️={cases_with_warn}  total-⚠️-marks={len(file_warnings)}  distinct={len(distinct)}")
    for s, c in distinct.most_common():
        print(f"   x{c}  {s}")

print("\n" + "=" * 70)
print("CROSS-FILE DISTINCT CONFLICTS")
print("=" * 70)
all_distinct = Counter([s for _, s in all_warnings])
print(f"Total marks across all files: {len(all_warnings)}")
print(f"Distinct phrasings: {len(all_distinct)}")
print(f"\nGrouped by frequency (top 20):")
for s, c in all_distinct.most_common(20):
    print(f"  x{c:3d}  {s}")
