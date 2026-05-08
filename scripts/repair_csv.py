"""Repair CSV column issues from agent rewrites:
- invite: agent left bare \n between ,,, and "Note(註記)" opening quote → CSV reader splits row
- share:  agent put 4 empty cols where 3 expected (extra col between Result and Note(註記))
Both produce same target schema: 13 columns per row, RFC 4180 compliant."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "testcases"
HEADER_LEN = 13

def repair_invite(path: Path):
    raw = path.read_text(encoding="utf-8-sig")
    # Replace pattern  ,,,<\n>"  →  ,,,"
    # This rejoins the Note(註記) cell that was wrongly placed on next line
    fixed = re.sub(r",,,\n\"", ",,,\"", raw)
    # Also handle ,,<\n>" → ,," (in case Result was also empty and split)
    fixed = re.sub(r",,\n\"", ",,\"", fixed)
    path.write_text(fixed, encoding="utf-8-sig")
    # Verify
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    body = rows[1:]
    bad = [(i+2, len(r)) for i, r in enumerate(body) if len(r) != HEADER_LEN]
    print(f"[invite] repaired. rows={len(body)} bad={bad}")
    return len(body), bad

def repair_share(path: Path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    out = [rows[0]]
    for r in rows[1:]:
        if not r:
            continue
        if len(r) == HEADER_LEN + 1:
            # Drop one empty field. Most likely the agent put an extra empty between
            # Result(10) and Note(11), or between Note(11) and Note(註記)(12).
            # Find the FIRST empty cell from index 10 onwards and drop it.
            dropped = False
            for i in range(10, len(r) - 1):
                if r[i] == "":
                    del r[i]
                    dropped = True
                    break
            if not dropped:
                # Fallback: drop the last extra empty
                del r[-1]
        # Pad/truncate to 13
        while len(r) < HEADER_LEN:
            r.append("")
        if len(r) > HEADER_LEN:
            r = r[:HEADER_LEN]
        out.append(r)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, quoting=csv.QUOTE_ALL).writerows(out)
    # Verify
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    body = rows[1:]
    bad = [(i+2, len(r)) for i, r in enumerate(body) if len(r) != HEADER_LEN]
    print(f"[share]  repaired. rows={len(body)} bad={bad}")
    return len(body), bad

repair_invite(ROOT / "testcases_invite.csv")
repair_share(ROOT / "testcases_share.csv")
print("\n[recomm] (already clean, skipped)")

# Final verification
print("\n" + "=" * 60)
print("FINAL VERIFICATION")
print("=" * 60)
for tag, fname in [("invite","testcases_invite.csv"),("recomm","testcases_recomm.csv"),("share","testcases_share.csv")]:
    p = ROOT / fname  # repair_csv treats ROOT as testcases dir
    with open(p, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    body = rows[1:]
    bad = [(i+2, len(r)) for i, r in enumerate(body) if len(r) != HEADER_LEN]
    ids = [r[0] for r in body if r]
    print(f"  {tag:8s} rows={len(body):3d}  cols-bad={len(bad)}  IDs={ids[0]}~{ids[-1]}")
