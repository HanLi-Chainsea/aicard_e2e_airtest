import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
SRC = [
    ROOT / "testcases" / "testcases_invite.csv",
    ROOT / "testcases" / "testcases_recomm.csv",
    ROOT / "testcases" / "testcases_share.csv",
]
OUT = ROOT / "testcases" / "06_通知中心_測試案例.xlsx"

HEADERS = [
    "Test Case ID","功能模組","測試目的","Type","Priority",
    "角色與測試資料","Precondition","Test Steps","Expected Result",
    "Requirement Ref","Result","Note","Note(註記)",
]

WIDTHS = [18, 16, 50, 10, 10, 35, 50, 50, 50, 30, 10, 20, 30]

wb = Workbook()
ws = wb.active
ws.title = "通知中心測試案例"

# Styling
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
header_fill = PatternFill("solid", fgColor="305496")
header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
body_align = Alignment(vertical="top", wrap_text=True)
thin = Side(border_style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

# Header
for col_idx, h in enumerate(HEADERS, 1):
    c = ws.cell(row=1, column=col_idx, value=h)
    c.font = header_font
    c.fill = header_fill
    c.alignment = header_align
    c.border = border

ws.row_dimensions[1].height = 28

# Body
row_idx = 2
total = 0
section_starts = []
for src in SRC:
    section_starts.append((src.stem, row_idx))
    with open(src, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    # skip header in each csv (first row)
    body = rows[1:]
    for row in body:
        # pad / truncate to 13 columns
        row = (row + [""] * 13)[:13]
        for col_idx, val in enumerate(row, 1):
            c = ws.cell(row=row_idx, column=col_idx, value=val)
            c.alignment = body_align
            c.border = border
        row_idx += 1
        total += 1

# Column widths
for col_idx, w in enumerate(WIDTHS, 1):
    ws.column_dimensions[get_column_letter(col_idx)].width = w

# Freeze header row
ws.freeze_panes = "A2"

# Auto filter
ws.auto_filter.ref = f"A1:{get_column_letter(13)}{row_idx-1}"

wb.save(OUT)
print(f"OK rows={total} out={OUT}")
for name, start in section_starts:
    print(f"  {name} starts at row {start}")
