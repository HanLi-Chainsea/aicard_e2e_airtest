"""Smarter filter: only BLOCK cases where production behavior is genuinely undefined.
PRD-vs-production text/style differences (case already asserts production) are NOT blockers."""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "testcases"
FILES = [("invite","testcases_invite.csv"),("recomm","testcases_recomm.csv"),("share","testcases_share.csv")]

# Keywords that indicate GENUINE behavior ambiguity (truly need PM clarification)
TRUE_BLOCKER_KEYWORDS = [
    "未明定網路錯誤", "catch 分支不顯示",
    "自動傳送名片 = ON", "自動傳送 ON 時分享通知",
    "後端邏輯邊界情況",
    "探索性測試",
    "PM/後端確認",
]

def safe_get(r, i): return r[i] if i < len(r) else ""

def is_true_blocker(note: str) -> tuple[bool, str]:
    for kw in TRUE_BLOCKER_KEYWORDS:
        if kw in note:
            return True, kw
    return False, ""

print("=" * 76)
print("實用優先序 — 衝突分類後可立即寫腳本的 case")
print("=" * 76)

tiers = {"P1-Positive":[], "P1-Negative":[], "P2-all":[], "P3-all":[], "BLOCKED":[]}

for tag, fname in FILES:
    p = ROOT / fname
    with open(p, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    body = rows[1:]
    for r in body:
        if not r or len(r) < 13: continue
        tid = r[0]
        purpose = safe_get(r,2)
        rtype = safe_get(r,3)
        prio = safe_get(r,4)
        note = safe_get(r,12)
        blocked, blocker_kw = is_true_blocker(note)
        entry = (tag, tid, purpose[:55])
        if blocked:
            tiers["BLOCKED"].append((tag, tid, purpose[:55], blocker_kw))
        elif prio == "P1" and rtype == "Positive":
            tiers["P1-Positive"].append(entry)
        elif prio == "P1" and rtype == "Negative":
            tiers["P1-Negative"].append(entry)
        elif prio == "P2":
            tiers["P2-all"].append(entry)
        elif prio == "P3":
            tiers["P3-all"].append(entry)

print(f"\n[Tier 1] P1 Positive 核心主流程  ({len(tiers['P1-Positive'])} cases)  ★ 第一批寫腳本")
for tag, tid, purpose in tiers["P1-Positive"]:
    print(f"  ✅ {tid}  ({tag})  {purpose}")

print(f"\n[Tier 2] P1 Negative 邊界（Toast 文案／已刪除等）  ({len(tiers['P1-Negative'])} cases)  ★ 第二批")
for tag, tid, purpose in tiers["P1-Negative"]:
    print(f"  ✅ {tid}  ({tag})  {purpose}")

print(f"\n[Tier 3] P2 視覺/文案/邊界完整覆蓋  ({len(tiers['P2-all'])} cases)")
for tag, tid, purpose in tiers["P2-all"]:
    print(f"  • {tid}  ({tag})  {purpose}")

print(f"\n[Tier 4] P3 邊界  ({len(tiers['P3-all'])} cases)")
for tag, tid, purpose in tiers["P3-all"]:
    print(f"  • {tid}  ({tag})  {purpose}")

print(f"\n[BLOCKED] 真正卡住等 PM/後端  ({len(tiers['BLOCKED'])} cases)")
for tag, tid, purpose, kw in tiers["BLOCKED"]:
    print(f"  ⏸  {tid}  ({tag})  [{kw}]  {purpose}")

total = sum(len(v) for v in tiers.values())
ready = total - len(tiers["BLOCKED"])
print(f"\n{'=' * 76}\nREADY TO SCRIPT: {ready}/{total}    BLOCKED: {len(tiers['BLOCKED'])}")
print(f"  Tier1 (P1+): {len(tiers['P1-Positive'])}\n  Tier2 (P1-): {len(tiers['P1-Negative'])}\n  Tier3 (P2):  {len(tiers['P2-all'])}\n  Tier4 (P3):  {len(tiers['P3-all'])}")
