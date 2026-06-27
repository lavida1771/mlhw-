"""
Build RadNet, Inc. (NASDAQ: RDNT) financial summary workbook.

Figures compiled from RadNet SEC filings / earnings press releases:
  - Q1 2026 Form 10-Q (period ended 2026-03-31; filed May 2026)
  - FY2025 Form 8-K / earnings release (filed 2026-03-02) and Form 10-K
  - FY2024 Form 8-K / earnings release (filed 2025-02-27)
All dollar figures in USD thousands unless noted otherwise.

Note: the SEC's own Financial_Report.xlsx could not be downloaded directly
(sec.gov is blocked by this environment's egress policy), so this workbook was
assembled from the figures disclosed in those filings / releases. Some
line items not disclosed in the summary releases are left blank.
"""
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

NA = None  # not disclosed in source release

wb = Workbook()

# ---- styles ----
NAVY = "1F3864"
LBLUE = "DCE6F1"
GREY = "F2F2F2"
title_font = Font(bold=True, size=16, color="FFFFFF")
sub_font = Font(italic=True, size=9, color="FFFFFF")
hdr_font = Font(bold=True, color="FFFFFF")
sec_font = Font(bold=True, size=11, color=NAVY)
bold = Font(bold=True)
ital = Font(italic=True, size=9, color="595959")
navy_fill = PatternFill("solid", fgColor=NAVY)
lblue_fill = PatternFill("solid", fgColor=LBLUE)
grey_fill = PatternFill("solid", fgColor=GREY)
thin = Side(style="thin", color="BFBFBF")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
right = Alignment(horizontal="right")
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_wrap = Alignment(horizontal="left", wrap_text=True, vertical="top")

NUMFMT = '#,##0;(#,##0)'
NUMFMT2 = '#,##0.0;(#,##0.0)'
EPSFMT = '0.00;(0.00)'
PCTFMT = '0.0%'


def style_header(ws, row, cols):
    for c in cols:
        cell = ws.cell(row=row, column=c)
        cell.font = hdr_font
        cell.fill = navy_fill
        cell.alignment = center
        cell.border = box


def section(ws, row, text, span):
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = sec_font
    for c in range(1, span + 1):
        ws.cell(row=row, column=c).fill = lblue_fill
        ws.cell(row=row, column=c).border = box


def put(ws, row, col, val, fmt=None, font=None, align=None, border=True):
    cell = ws.cell(row=row, column=col, value=val)
    if fmt and isinstance(val, (int, float)):
        cell.number_format = fmt
    if font:
        cell.font = font
    if align:
        cell.alignment = align
    if border:
        cell.border = box
    return cell


# =====================================================================
# Sheet 1 — Overview
# =====================================================================
ws = wb.active
ws.title = "Overview"
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 34
ws.column_dimensions['B'].width = 22
ws.column_dimensions['C'].width = 22
ws.column_dimensions['D'].width = 22

ws.merge_cells('A1:D1')
c = ws['A1']; c.value = "RadNet, Inc.  (NASDAQ: RDNT) — Financial Summary"
c.font = title_font; c.fill = navy_fill; c.alignment = Alignment(horizontal="left", vertical="center")
ws.row_dimensions[1].height = 28
ws.merge_cells('A2:D2')
c = ws['A2']; c.value = "Largest U.S. outpatient diagnostic imaging network + Digital Health (AI) segment  |  CIK 0000790526"
c.font = sub_font; c.fill = navy_fill
ws.row_dimensions[2].height = 16

meta = [
    ("Latest filing", "Form 10-Q — quarter ended March 31, 2026 (filed May 2026)"),
    ("Prior annual filing", "Form 10-K — fiscal year ended December 31, 2025 (filed March 2026)"),
    ("Reporting currency / units", "USD; figures in thousands unless marked"),
    ("Workbook prepared", "2026-06-27"),
]
r = 4
for k, v in meta:
    put(ws, r, 1, k, font=bold)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    put(ws, r, 2, v); r += 1

r += 1
section(ws, r, "Key metrics at a glance", 4); r += 1
style_header(ws, r, [1, 2, 3, 4])
put(ws, r, 1, "Metric", font=hdr_font); put(ws, r, 2, "Q1 2026", font=hdr_font, align=right)
put(ws, r, 3, "FY 2025", font=hdr_font, align=right); put(ws, r, 4, "FY 2024", font=hdr_font, align=right)
r += 1
glance = [
    ("Total revenue ($M)", 575.6, 2040.2, 1829.7, NUMFMT2),
    ("Adjusted EBITDA ($M)", 63.3, 300.2, 279.5, NUMFMT2),
    ("Net income/(loss) attrib. to common ($M)", -33.5, -18.7, NA, NUMFMT2),
    ("Diluted EPS ($)", -0.28, -0.25, NA, EPSFMT),
    ("Cash & equivalents ($M)", 455.3, 767.2, 740.0, NUMFMT2),
    ("Digital Health ARR ($M)", 96.9, 75.4, NA, NUMFMT2),
]
for name, q, y25, y24, fmt in glance:
    put(ws, r, 1, name)
    put(ws, r, 2, q, fmt, align=right)
    put(ws, r, 3, y25, fmt, align=right)
    put(ws, r, 4, y24, fmt, align=right)
    if r % 2 == 0:
        for cc in range(1, 5):
            ws.cell(row=r, column=cc).fill = grey_fill
    r += 1

r += 1
ws.merge_cells(start_row=r, start_column=1, end_row=r + 3, end_column=4)
note = ("Note: Compiled from RadNet's SEC filings and earnings releases. The SEC's machine-readable "
        "Financial_Report.xlsx was not directly downloadable in this environment (sec.gov blocked by "
        "egress policy), so figures were transcribed from the disclosed statements. Line items not "
        "broken out in the summary releases are left blank ('n/a'). See the 'Sources' tab for links. "
        "Always confirm against the original 10-Q / 10-K before use.")
c = ws.cell(row=r, column=1, value=note); c.font = ital; c.alignment = left_wrap

# =====================================================================
# Sheet 2 — Income Statement
# =====================================================================
ws = wb.create_sheet("Income Statement")
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 46
for col in 'BCDE':
    ws.column_dimensions[col].width = 16

ws.merge_cells('A1:E1')
c = ws['A1']; c.value = "Consolidated Statements of Operations  (USD thousands, except per-share)"
c.font = Font(bold=True, size=13, color="FFFFFF"); c.fill = navy_fill
c.alignment = Alignment(vertical="center"); ws.row_dimensions[1].height = 22

hdr = 3
put(ws, hdr, 1, "Line item", font=hdr_font)
put(ws, hdr, 2, "Q1 2026", font=hdr_font, align=center)
put(ws, hdr, 3, "Q1 2025", font=hdr_font, align=center)
put(ws, hdr, 4, "FY 2025", font=hdr_font, align=center)
put(ws, hdr, 5, "FY 2024", font=hdr_font, align=center)
style_header(ws, hdr, [1, 2, 3, 4, 5])

# rows: (label, q1_26, q1_25, fy25, fy24, fmt, bold?)
rows = [
    ("Total revenue", 575600, 471400, 2040200, 1829700, NUMFMT, True),
    ("  Imaging Centers segment revenue", 556800, NA, NA, NA, NUMFMT, False),
    ("  Digital Health segment revenue (incl. intersegment)", 18800, NA, 92700, 65700, NUMFMT, False),
    ("Adjusted EBITDA (non-GAAP)", 63300, 46400, 300200, 279500, NUMFMT, True),
    ("Net income/(loss) attributable to common stockholders", -33500, -37900, -18700, NA, NUMFMT, True),
    ("Diluted EPS ($)", -0.28, NA, -0.25, NA, EPSFMT, False),
]
r = hdr + 1
for label, a, b, cc, d, fmt, isb in rows:
    f = bold if isb else None
    put(ws, r, 1, label, font=f)
    put(ws, r, 2, a, fmt, font=f, align=right)
    put(ws, r, 3, b, fmt, font=f, align=right)
    put(ws, r, 4, cc, fmt, font=f, align=right)
    put(ws, r, 5, d, fmt, font=f, align=right)
    if isb:
        for x in range(1, 6):
            ws.cell(row=r, column=x).fill = grey_fill
    r += 1

r += 1
section(ws, r, "Year-over-year growth", 5); r += 1
put(ws, r, 1, "Total revenue growth", font=bold)
put(ws, r, 2, 0.221, PCTFMT, align=right)
put(ws, r, 3, NA, align=right)
put(ws, r, 4, 0.115, PCTFMT, align=right)
put(ws, r, 5, 0.135, PCTFMT, align=right)
r += 1
put(ws, r, 1, "Adjusted EBITDA growth", font=bold)
put(ws, r, 2, 0.363, PCTFMT, align=right)
put(ws, r, 3, NA, align=right)
put(ws, r, 4, 0.074, PCTFMT, align=right)
put(ws, r, 5, NA, align=right)
r += 2
c = ws.cell(row=r, column=1,
            value="FY2024 total net income (all stockholders) was $2.8M; FY2023 was $3.0M. "
                  "Q3 2025 revenue was $522.9M with diluted EPS of $0.07.")
c.font = ital; c.alignment = left_wrap
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)

# =====================================================================
# Sheet 3 — Balance Sheet
# =====================================================================
ws = wb.create_sheet("Balance Sheet")
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 46
for col in 'BCD':
    ws.column_dimensions[col].width = 18

ws.merge_cells('A1:D1')
c = ws['A1']; c.value = "Consolidated Balance Sheet  (USD thousands)"
c.font = Font(bold=True, size=13, color="FFFFFF"); c.fill = navy_fill
c.alignment = Alignment(vertical="center"); ws.row_dimensions[1].height = 22

hdr = 3
put(ws, hdr, 1, "Line item", font=hdr_font)
put(ws, hdr, 2, "Mar 31, 2026", font=hdr_font, align=center)
put(ws, hdr, 3, "Dec 31, 2025", font=hdr_font, align=center)
put(ws, hdr, 4, "Dec 31, 2024", font=hdr_font, align=center)
style_header(ws, hdr, [1, 2, 3, 4])

bs = [
    ("ASSETS", None, None, None, True, True),
    ("Cash and cash equivalents", 455300, 767215, 740000, False, False),
    ("Total assets", NA, 3758563, 3330000, False, True),
    ("LIABILITIES", None, None, None, True, True),
    ("Notes payable — current portion", NA, 25424, NA, False, False),
    ("Notes payable, net of current portion (long-term debt)", NA, 1064495, NA, False, False),
    ("Total debt obligations", 1090000, 1089919, NA, False, True),
    ("EQUITY", None, None, None, True, True),
    ("Total stockholders' equity", NA, NA, NA, False, True),
]
r = hdr + 1
for label, a, b, cc, sec, isb in bs:
    if sec:
        section(ws, r, label, 4); r += 1; continue
    f = bold if isb else None
    put(ws, r, 1, label, font=f)
    put(ws, r, 2, a, NUMFMT, font=f, align=right)
    put(ws, r, 3, b, NUMFMT, font=f, align=right)
    put(ws, r, 4, cc, NUMFMT, font=f, align=right)
    r += 1

r += 1
section(ws, r, "Leverage", 4); r += 1
put(ws, r, 1, "Net Debt / Adjusted EBITDA", font=bold)
put(ws, r, 2, "slightly < 2.0x", align=right)
put(ws, r, 3, "~1.0x", align=right)
put(ws, r, 4, "< 1.0x", align=right)
r += 2
c = ws.cell(row=r, column=1,
            value="Cash declined from $767.2M (Dec-2025) to $455.3M (Mar-2026), reflecting the March 2026 "
                  "Gleamer acquisition and imaging-center transactions. FY2024 total assets shown as ~$3.33B "
                  "(approximate, per third-party aggregation).")
c.font = ital; c.alignment = left_wrap
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)

# =====================================================================
# Sheet 4 — Segments & KPIs
# =====================================================================
ws = wb.create_sheet("Segments & KPIs")
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 44
for col in 'BCD':
    ws.column_dimensions[col].width = 18

ws.merge_cells('A1:D1')
c = ws['A1']; c.value = "Segment results & operating KPIs"
c.font = Font(bold=True, size=13, color="FFFFFF"); c.fill = navy_fill
c.alignment = Alignment(vertical="center"); ws.row_dimensions[1].height = 22

hdr = 3
put(ws, hdr, 1, "Item", font=hdr_font)
put(ws, hdr, 2, "Q1 2026", font=hdr_font, align=center)
put(ws, hdr, 3, "FY 2025", font=hdr_font, align=center)
put(ws, hdr, 4, "FY 2024", font=hdr_font, align=center)
style_header(ws, hdr, [1, 2, 3, 4])

kpi = [
    ("Imaging Centers revenue ($M)", 556.8, NA, NA, NUMFMT2),
    ("Digital Health revenue, incl. intersegment ($M)", 18.8, 92.7, 65.7, NUMFMT2),
    ("Digital Health Adjusted EBITDA ($M)", NA, 15.5, 15.2, NUMFMT2),
    ("Digital Health Annual Recurring Revenue — ARR ($M)", 96.9, 75.4, NA, NUMFMT2),
    ("Digital Health revenue growth (YoY)", NA, 0.411, NA, PCTFMT),
]
r = hdr + 1
for name, q, y25, y24, fmt in kpi:
    put(ws, r, 1, name)
    put(ws, r, 2, q, fmt, align=right)
    put(ws, r, 3, y25, fmt, align=right)
    put(ws, r, 4, y24, fmt, align=right)
    if r % 2 == 0:
        for cc in range(1, 5):
            ws.cell(row=r, column=cc).fill = grey_fill
    r += 1
r += 2
c = ws.cell(row=r, column=1,
            value="Digital Health = RadNet's AI/software segment (DeepHealth, etc.). "
                  "FY2025 ARR represented 81.3% of segment revenue. March-2026 acquisition of Gleamer "
                  "lifted ARR to $96.9M by Mar 31, 2026.")
c.font = ital; c.alignment = left_wrap
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)

# =====================================================================
# Sheet 5 — 2026 Guidance
# =====================================================================
ws = wb.create_sheet("2026 Guidance")
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 42
for col in 'BCDE':
    ws.column_dimensions[col].width = 16

ws.merge_cells('A1:E1')
c = ws['A1']; c.value = "Full-year 2026 guidance  (USD millions)"
c.font = Font(bold=True, size=13, color="FFFFFF"); c.fill = navy_fill
c.alignment = Alignment(vertical="center"); ws.row_dimensions[1].height = 22

hdr = 3
put(ws, hdr, 1, "Metric", font=hdr_font)
put(ws, hdr, 2, "Revised (Q1-26) Low", font=hdr_font, align=center)
put(ws, hdr, 3, "Revised (Q1-26) High", font=hdr_font, align=center)
put(ws, hdr, 4, "Original (Mar-26) Low", font=hdr_font, align=center)
put(ws, hdr, 5, "Original (Mar-26) High", font=hdr_font, align=center)
style_header(ws, hdr, [1, 2, 3, 4, 5])

g = [
    ("Total net revenue", 2355, 2405, 2325, 2375),
    ("Adjusted EBITDA", 340, 353, 335, 348),
    ("Capital expenditures (net)", 165, 175, 165, 175),
    ("Free cash flow", 112, 122, 105, 115),
    ("Cash interest expense", 45, 50, 45, 50),
]
r = hdr + 1
for name, a, b, cc, d in g:
    put(ws, r, 1, name, font=bold)
    put(ws, r, 2, a, NUMFMT, align=right)
    put(ws, r, 3, b, NUMFMT, align=right)
    put(ws, r, 4, cc, NUMFMT, align=right)
    put(ws, r, 5, d, NUMFMT, align=right)
    if r % 2 == 0:
        for x in range(1, 6):
            ws.cell(row=r, column=x).fill = grey_fill
    r += 1
r += 2
c = ws.cell(row=r, column=1,
            value="Revised guidance (with Q1 2026 results) implies 2026 revenue growth of 17%-19%, "
                  "Adjusted EBITDA growth of 18%-22%, and free cash flow growth of 29%-41% vs FY2025. "
                  "Digital Health revenue expected to grow 45%-55% with ARR approaching/exceeding $140M. "
                  "Note: the revised guidance updated Imaging Center ranges; Digital Health ranges were reaffirmed.")
c.font = ital; c.alignment = left_wrap
ws.merge_cells(start_row=r, start_column=1, end_row=r + 2, end_column=5)

# =====================================================================
# Sheet 6 — Sources
# =====================================================================
ws = wb.create_sheet("Sources")
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 40
ws.column_dimensions['B'].width = 95
ws.merge_cells('A1:B1')
c = ws['A1']; c.value = "Sources & notes"
c.font = Font(bold=True, size=13, color="FFFFFF"); c.fill = navy_fill
c.alignment = Alignment(vertical="center"); ws.row_dimensions[1].height = 22

put(ws, 3, 1, "Document", font=hdr_font)
put(ws, 3, 2, "Reference", font=hdr_font)
style_header(ws, 3, [1, 2])
srcs = [
    ("RadNet Q1 2026 Form 10-Q", "SEC EDGAR CIK 0000790526, accession 0001628280-26-033607 (rdnt-20260331), filed May 2026"),
    ("RadNet Q1 2026 earnings release", "globenewswire.com 2026-05-10 / radnet.com 'q1-2026-results-raised-guidance'"),
    ("RadNet FY2025 results & 2026 guidance", "globenewswire.com 2026-03-02 / Form 8-K accession 0001683168-26-... (FY2025)"),
    ("RadNet FY2025 balance sheet", "Form 10-K FY2025; Dec-31-2025 totals (total assets 3,758,563; cash 767,215)"),
    ("RadNet FY2024 results & 2025 guidance", "globenewswire.com 2025-02-27 / Form 10-K FY2024 (filed 2025-03-03)"),
    ("Investor relations", "https://www.radnet.com/about-radnet/news"),
    ("SEC filings index", "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000790526"),
]
r = 4
for d, ref in srcs:
    put(ws, r, 1, d)
    put(ws, r, 2, ref)
    r += 1
r += 1
ws.merge_cells(start_row=r, start_column=1, end_row=r + 4, end_column=2)
c = ws.cell(row=r, column=1, value=(
    "Methodology: This workbook was assembled from RadNet's public SEC filings and earnings press "
    "releases. Direct download of SEC's machine-readable Financial_Report.xlsx was not possible in this "
    "environment because sec.gov is blocked by the egress network policy. Figures were transcribed from "
    "the disclosed statements and cross-checked across the press release, news coverage, and filing index. "
    "Cells marked 'n/a' (blank) were not broken out in the summary releases used; pull the full 10-Q/10-K "
    "for those line items (e.g., full operating-expense detail, cash-flow statement, and stockholders' "
    "equity). Verify all figures against the originals before relying on them."))
c.font = ital; c.alignment = left_wrap

out = "/home/user/mlhw-/RadNet_RDNT_Financials.xlsx"
wb.save(out)
print("saved", out)
