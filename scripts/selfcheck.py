"""Test case CSV self-check: structure, IDs, content quality signals."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    ("invite", ROOT / "testcases" / "testcases_invite.csv"),
    ("recomm", ROOT / "testcases" / "testcases_recomm.csv"),
    ("share",  ROOT / "testcases" / "testcases_share.csv"),
]
EXPECTED_COLS = 13
HEADER = [
    "Test Case ID","功能模組","測試目的","Type","Priority",
    "角色與測試資料","Precondition","Test Steps","Expected Result",
    "Requirement Ref","Result","Note","Note(註記)",
]

def main():
    print("=" * 70)
    print("STRUCTURAL CHECK")
    print("=" * 70)
    all_rows = []
    for tag, p in FILES:
        with open(p, "r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        body = rows[1:]
        # column count audit
        bad_cols = [i+2 for i, r in enumerate(body) if len(r) != EXPECTED_COLS]
        ids = [r[0] for r in body if r]
        # id pattern
        prefix_map = {"invite": "NOTIF-INVITE", "recomm": "NOTIF-RECOMM", "share": "NOTIF-SHARE"}
        expected_prefix = prefix_map[tag]
        bad_ids = [i for i in ids if not i.startswith(expected_prefix)]
        # extract numeric part to check sequence
        nums = []
        for i in ids:
            m = re.search(r"-(\d+)([A-Z])?$", i)
            if m:
                nums.append((int(m.group(1)), m.group(2) or ""))
        # duplicate IDs
        dup = [x for x in ids if ids.count(x) > 1]
        # priority/type values
        def safe_get(r, i): return r[i] if i < len(r) else ""
        priorities = [safe_get(r,4) for r in body if r]
        types = [safe_get(r,3) for r in body if r]
        bad_prio = [p for p in priorities if p not in ("P1","P2","P3","P4")]
        bad_type = [t for t in types if t not in ("Positive","Negative")]
        # length checks (warn if too short)
        short_expected = [r[0] for r in body if r and len(safe_get(r,8)) < 60]
        short_steps = [r[0] for r in body if r and len(safe_get(r,7)) < 30]
        # PRD conflict markers
        def safe_get(r, i): return r[i] if i < len(r) else ""
        conflict_marks = sum(1 for r in body if r and ("⚠️" in safe_get(r,12) or "⚠️" in safe_get(r,11)))
        bug_marks = sum(1 for r in body if r and ("🐛" in safe_get(r,12) or "🐛" in safe_get(r,11)))
        production_refs = sum(1 for r in body if r and (".tsx" in safe_get(r,9) or "production_inventory" in safe_get(r,9).lower() or "inventory" in safe_get(r,9).lower()))

        print(f"\n[{tag}]  file: {p.name}  rows: {len(body)}")
        print(f"  IDs: {ids[0]} ~ {ids[-1]}  ({len(set(ids))} unique)")
        print(f"  Column-count violations: {bad_cols if bad_cols else 'none'}")
        print(f"  ID prefix violations:    {bad_ids if bad_ids else 'none'}")
        print(f"  Duplicate IDs:           {set(dup) if dup else 'none'}")
        print(f"  Priority abnormal:       {bad_prio if bad_prio else 'none'}")
        print(f"  Type abnormal:           {bad_type if bad_type else 'none'}")
        print(f"  Short Expected (<60ch):  {short_expected if short_expected else 'none'}")
        print(f"  Short Steps   (<30ch):   {short_steps if short_steps else 'none'}")
        print(f"  ⚠️ PRD-conflict marks:   {conflict_marks} cases")
        print(f"  🐛 Bug marks:           {bug_marks} cases")
        print(f"  Production code refs:    {production_refs} cases")
        all_rows.extend([(tag, r) for r in body])

    print(f"\nTOTAL: {len(all_rows)} cases")

    print("\n" + "=" * 70)
    print("CONTENT SIGNALS (icon-level assertion check)")
    print("=" * 70)
    # NEW: forbidden tokens audit (Airtest user-perspective requirement)
    forbidden = ["#0EA5E9","#11A1E9","#2263EB","#BCBCBC","#D2D2D2","#F2F2F2","#EFF6FF",
                 "bg-[","text-[","rounded-[","data-testid","className=","/notify?",
                 "acceptRequest","ignoreRequest","refetch","navigate(","onClick"]
    def safe_get(r, i): return r[i] if i < len(r) else ""
    for tag, p in FILES:
        with open(p, "r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        body = rows[1:]
        violations = []
        for r in body:
            if not r: continue
            steps = safe_get(r,7)
            expected = safe_get(r,8)
            hits_steps = [t for t in forbidden if t in steps]
            hits_expected = [t for t in forbidden if t in expected]
            if hits_steps or hits_expected:
                violations.append((r[0], hits_steps, hits_expected))
        print(f"\n[{tag}] forbidden tokens in Steps/Expected:")
        if violations:
            for vid, hs, he in violations:
                print(f"    - {vid}  steps={hs}  expected={he}")
        else:
            print("    none — Steps/Expected are user-perspective clean")

    # PRD conflict coverage check
    print("\n" + "=" * 70)
    print("PRD-CONFLICT COVERAGE (從 production_inventory 推測 15 條主要衝突)")
    print("=" * 70)
    expected_conflicts = [
        ("推薦主按鈕『收入名片夾』vs『收入』", ["recomm"]),
        ("推薦標題語意反轉", ["recomm"]),
        ("邀請標題前綴『同意』", ["invite"]),
        ("ShareItem 顏色不一致 #11A1E9/#D2D2D2", ["share"]),
        ("Toast 文案 PRD 未列", ["invite","recomm","share"]),
        ("EmptyState PRD 未列", ["invite","recomm","share"]),
        ("點擊 item 跳轉 PRD 未列", ["invite","recomm","share"]),
    ]
    for name, tags in expected_conflicts:
        hit = []
        for tag, p in FILES:
            if tag not in tags: continue
            content = p.read_text(encoding="utf-8-sig")
            if any(k in content for k in name.split()):
                hit.append(tag)
        status = "✅" if set(hit) >= set(tags) else "⚠️"
        print(f"  {status} {name:50s}  scopes={tags}  hit={hit}")

if __name__ == "__main__":
    main()
