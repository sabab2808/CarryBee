"""Build the print-ready PDF version of CarryBee_Technical_Report.md's analysis."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "final_submission" / "CarryBee_Technical_Report.pdf"
FIGURES = ROOT / "analysis" / "figures"

NAVY = colors.HexColor("#143A56")
BLUE = colors.HexColor("#276A8C")
TEAL = colors.HexColor("#168A78")
GOLD = colors.HexColor("#D28B19")
RED = colors.HexColor("#B84A59")
INK = colors.HexColor("#263746")
MUTED = colors.HexColor("#607586")
PALE = colors.HexColor("#EFF5F8")
LINE = colors.HexColor("#D6E0E6")
WHITE = colors.white

PAGE_W, PAGE_H = A4
LEFT = RIGHT = 17 * mm
TOP = 19 * mm
BOTTOM = 17 * mm
CONTENT_W = PAGE_W - LEFT - RIGHT

base = getSampleStyleSheet()
styles = {
    "cover_kicker": ParagraphStyle(
        "CoverKicker", parent=base["Normal"], fontName="Helvetica-Bold",
        fontSize=10, leading=14, textColor=TEAL, alignment=TA_CENTER,
        spaceAfter=14,
    ),
    "cover_title": ParagraphStyle(
        "CoverTitle", parent=base["Title"], fontName="Helvetica-Bold",
        fontSize=27, leading=33, textColor=NAVY, alignment=TA_CENTER,
        spaceAfter=10,
    ),
    "cover_sub": ParagraphStyle(
        "CoverSub", parent=base["Normal"], fontSize=13, leading=19,
        textColor=MUTED, alignment=TA_CENTER,
    ),
    "h1": ParagraphStyle(
        "SectionHeading", parent=base["Heading1"], fontName="Helvetica-Bold",
        fontSize=17, leading=21, textColor=NAVY, spaceBefore=5, spaceAfter=9,
        keepWithNext=True,
    ),
    "h2": ParagraphStyle(
        "SubHeading", parent=base["Heading2"], fontName="Helvetica-Bold",
        fontSize=11, leading=14, textColor=BLUE, spaceBefore=8, spaceAfter=5,
        keepWithNext=True,
    ),
    "body": ParagraphStyle(
        "ReportBody", parent=base["BodyText"], fontName="Helvetica",
        fontSize=9, leading=13, textColor=INK, spaceAfter=6,
    ),
    "small": ParagraphStyle(
        "SmallBody", parent=base["BodyText"], fontName="Helvetica",
        fontSize=7.8, leading=10.5, textColor=INK, spaceAfter=3,
    ),
    "caption": ParagraphStyle(
        "FigureCaption", parent=base["BodyText"], fontName="Helvetica-Oblique",
        fontSize=7.8, leading=10, textColor=MUTED, alignment=TA_CENTER,
        spaceBefore=3, spaceAfter=9,
    ),
    "card_label": ParagraphStyle(
        "CardLabel", parent=base["Normal"], fontName="Helvetica",
        fontSize=7.5, leading=10, textColor=MUTED, alignment=TA_CENTER,
    ),
    "card_value": ParagraphStyle(
        "CardValue", parent=base["Normal"], fontName="Helvetica-Bold",
        fontSize=16, leading=19, textColor=NAVY, alignment=TA_CENTER,
    ),
    "callout": ParagraphStyle(
        "Callout", parent=base["BodyText"], fontName="Helvetica-Bold",
        fontSize=9, leading=13, textColor=NAVY,
    ),
}


def para(text, style="body"):
    return Paragraph(escape(str(text)), styles[style])


def heading(text, level=1):
    return para(text, "h1" if level == 1 else "h2")


def styled_table(rows, widths=None, font_size=8, first_col_bold=False, aligns=None):
    cells = []
    for row_index, row in enumerate(rows):
        cells.append([
            Paragraph(
                escape(str(value)),
                ParagraphStyle(
                    f"Cell{row_index}_{col_index}",
                    parent=styles["small"],
                    fontName=("Helvetica-Bold" if row_index == 0 or (first_col_bold and col_index == 0) else "Helvetica"),
                    fontSize=font_size,
                    leading=font_size + 2,
                    textColor=(WHITE if row_index == 0 else INK),
                    alignment=(aligns[col_index] if aligns else TA_LEFT),
                    spaceAfter=0,
                ),
            )
            for col_index, value in enumerate(row)
        ])
    table = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for row_index in range(1, len(rows)):
        commands.append(("BACKGROUND", (0, row_index), (-1, row_index), WHITE if row_index % 2 else PALE))
    table.setStyle(TableStyle(commands))
    return table


def metric_cards(items):
    width = CONTENT_W / len(items)
    data = [[Paragraph(escape(label), styles["card_label"]) for label, _ in items],
            [Paragraph(escape(value), styles["card_value"]) for _, value in items]]
    table = Table(data, colWidths=[width] * len(items), rowHeights=[22, 31])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def callout(text, fill=PALE, accent=TEAL):
    box = Table([[para(text, "callout")]], colWidths=[CONTENT_W])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fill),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return box


def figure(name, caption, max_height=220):
    path = FIGURES / name
    if not path.exists():
        return [para(f"Figure unavailable: {name}", "small")]
    image = Image(str(path), width=CONTENT_W, height=max_height, kind="proportional", hAlign="CENTER")
    return [KeepTogether([image, para(caption, "caption")])]


def footer(canvas, document):
    canvas.saveState()
    if document.page > 1:
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.5)
        canvas.line(LEFT, PAGE_H - 11 * mm, PAGE_W - RIGHT, PAGE_H - 11 * mm)
        canvas.setFont("Helvetica-Bold", 7)
        canvas.setFillColor(NAVY)
        canvas.drawString(LEFT, PAGE_H - 8.5 * mm, "CARRYBEE EXPRESS  |  TECHNICAL REPORT")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(LEFT, 11 * mm, PAGE_W - RIGHT, 11 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(LEFT, 7.5 * mm, "The Enchanters  |  Synthetic assessment data")
    canvas.drawRightString(PAGE_W - RIGHT, 7.5 * mm, f"{document.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=RIGHT, leftMargin=LEFT,
    topMargin=TOP, bottomMargin=BOTTOM,
    title="CarryBee Express Delivery Operations: Technical Assessment and Reproducible Analysis Report",
    author="The Enchanters",
    subject="Reproducible analysis of supplied fictitious delivery assessment data",
)
story = []

# Cover
story += [Spacer(1, 22 * mm), para("THE ENCHANTERS  /  TECHNICAL SERIES", "cover_kicker"),
          para("CarryBee Express - Delivery Operations", "cover_title"),
          para("Technical Assessment and Reproducible Analysis Report", "cover_sub"),
          Spacer(1, 10 * mm),
          callout("The supplied assessment files are fictitious. This report documents the analysis of those files and makes no empirical claims about CarryBee's real operations.", fill=colors.HexColor("#FFF5E8"), accent=GOLD),
          Spacer(1, 12 * mm),
          metric_cards([("ORDERS", "700"), ("DELIVERED", "473 · 67.6%"), ("RETURNED", "188 · 26.9%"), ("SLA BREACHES", "282 · 40.3%")]),
          Spacer(1, 10 * mm)]
story += figure("figure_01_final_outcomes.png", "FIGURE 1  |  Final status counts in the supplied assessment snapshot.", max_height=210)
story += [Spacer(1, 4 * mm), para("Prepared 9 December 2026  |  Data period: 1 March–21 April 2026", "cover_sub"), PageBreak()]

# Executive summary and scope
story += [heading("Executive summary"),
          para("This report consolidates data profiling, assessment-query results, selected independent calculations, descriptive estimates, an exploratory prediction experiment, and the dashboard deliverable. The four source workbooks contain 700 orders, 4,052 order-log events, 48 delivery-person records, and 180 customer records. The observed final outcomes are 473 delivered, 188 returned, and 39 lost orders. Under the stated strict city-based SLA rules, 282 orders are breaches."),
          para("The prediction experiment uses pre-pickup features and one chronological holdout. Logistic regression achieves 0.706 accuracy, identical to a majority-class baseline; balanced accuracy is 0.50 and ROC AUC is 0.515 (95% holdout bootstrap interval 0.405–0.623). At the fixed 0.50 threshold it predicts every holdout order as delivered, missing all 40 non-delivered test orders. It has no demonstrated operational utility in this experiment."),
          callout("Interpretation boundary: the assessment data are fictitious, cover a short period, and have no external validation. Results are illustrative of the supplied files only.", fill=colors.HexColor("#FFF5E8"), accent=GOLD),
          heading("Report map", 2),
          styled_table([["Section", "Contents"], ["1–2", "Purpose, source data, and structural integrity"], ["3–4", "Metric definitions, descriptive methods, query and model validation"], ["5", "Outcome, city, City Change, and prediction results"], ["6–8", "Dashboard, limitations, conclusion, and reproducibility"]], [55 * mm, CONTENT_W - 55 * mm], 8),
          PageBreak()]

# Data and definitions
story += [heading("1. Source data and integrity"),
          para("The Excel workbooks in source_data/ are treated as the source-of-record files. The combined 4,980 rows are records from tables at different grains, not 4,980 unique orders."),
          styled_table([["Workbook", "Rows", "Columns", "Missing cells", "Duplicate rows"],
                        ["orders.xlsx", "700", "8", "0", "0"],
                        ["order_logs.xlsx", "4,052", "7", "0", "0"],
                        ["delivery_men.xlsx", "48", "4", "0", "0"],
                        ["customers.xlsx", "180", "3", "0", "0"],
                        ["Combined table rows", "4,980", "—", "0", "—"]],
                       [42 * mm, 24 * mm, 24 * mm, 36 * mm, CONTENT_W - 126 * mm], 7.5),
          Spacer(1, 4 * mm),
          para("Passing checks include unique order, log, courier, and customer IDs; resolvable order-to-customer, order-to-courier, and log-to-order references; valid pickup/final timestamps; and no final-delivery timestamp earlier than pickup. These checks establish structural consistency, not factual accuracy or representativeness."),
          para("Pickup timestamps begin 1 March 2026 at 09:20:46; final delivery timestamps extend through 21 April 2026 at 05:16:38. Order-log timestamps span 1 March 2026 at 07:19:25 through 21 April 2026 at 05:21:38."),
          heading("2. Definitions and rules"),
          styled_table([["Measure", "Definition applied"],
                        ["Delivery success", "Final Delivery orders / all 700 closed orders"],
                        ["Daily average return ratio", "Arithmetic mean of each delivery day's Return / total orders"],
                        ["SLA", "Strictly over 24 hours for same-city; over 48 hours otherwise"],
                        ["Repeat customer", "More than one order during 15–21 April 2026 inclusive"],
                        ["Registered city", "Final comma-separated address component, trimmed and case-insensitive"],
                        ["City Change", "Earliest matching event retained per order; aging to final delivery timestamp"],
                        ["Courier tenure", "Latest dataset delivery date minus joining date; threshold >30 days"]],
                       [43 * mm, CONTENT_W - 43 * mm], 7.2),
          para("An order exactly at 24 or 48 elapsed hours is not an SLA breach. City and address conventions follow the assessment definition; alternate operational definitions could change results."),
          PageBreak()]

# Methods and outcomes
story += [heading("3. Methods and validation"),
          heading("Descriptive and association analyses", 2),
          para("Outcome proportions use two-sided 95% Wilson score intervals. Overall delivery, return, and SLA rates also use a percentile bootstrap resampling 51 complete delivery-day clusters (2,000 replicates). A Monte Carlo permutation chi-square test with 4,999 permutations summarizes the global association between delivery city and final outcome; Cramér's V reports association magnitude. These are exploratory analyses, not causal tests. The permutation scheme does not account for every dependency among orders sharing customers, couriers, or dates."),
          heading("SQL and independent calculations", 2),
          para("The repository contains six PostgreSQL-oriented assessment queries and an independent Python calculation path. The saved comparison table reports matches for selected headline outputs; it is not a row-level reconciliation of every result from all six queries. PostgreSQL was unavailable in the preparation environment. SQLite was used for local checks, so successful PostgreSQL execution is not claimed."),
          heading("Prediction design", 2),
          para("The binary target is Delivery versus Return/Lost. Predictors are restricted to route, pickup calendar/time, courier working area, and courier tenure available at pickup. IDs and post-outcome fields are excluded. Twenty-two orders assigned to couriers whose joining date is after pickup are excluded from modeling, leaving 678 eligible rows. The earliest 542 train the L2 logistic regression and the latest 136 form one chronological holdout beginning 13 April 2026 at 19:00:18. Encoding and scaling are fit on training data; the classification threshold is fixed at 0.50. Holdout bootstrap intervals resample orders and are conditional on this one split."),
          heading("4. Outcome and service-level findings"),
          styled_table([["Outcome", "Count", "Rate", "95% Wilson interval", "Day-cluster bootstrap 95% interval"],
                        ["Delivered", "473", "67.6%", "64.0–70.9%", "64.6–70.3%"],
                        ["Returned", "188", "26.9%", "23.7–30.3%", "24.0–30.0%"],
                        ["Lost", "39", "5.6%", "4.1–7.5%", "—"],
                        ["SLA breach", "282", "40.3%", "36.7–44.0%", "37.0–43.7%"]],
                       [30 * mm, 20 * mm, 23 * mm, 46 * mm, CONTENT_W - 119 * mm], 7),
          Spacer(1, 2 * mm)]
story += figure("figure_02_daily_trend.png", "FIGURE 2  |  Daily volume and operational rates. Low-volume days can produce volatile daily percentages.", 190)
story += [PageBreak(), heading("5. City and event-log findings"),
          para("Delivery success varies descriptively by delivery city. Cumilla has the highest scorecard rate (39 of 51; 76.5%); Chattogram has the lowest (34 of 60; 56.7%). Group sizes differ, intervals are unadjusted, and these comparisons do not establish a city effect."),]
story += figure("figure_03_city_success_intervals.png", "FIGURE 3  |  City-level delivery success with Wilson intervals; descriptive and unadjusted.", 215)
story += [para("The global city-by-final-status test gives chi-square = 15.70, Monte Carlo p = 0.837, and Cramer's V = 0.106. The test does not detect a global association; this is not proof that city outcomes are identical."),
          para("The earliest City Change event occurs for 111 distinct orders; 26 eventually have Return status (23.4%). The event marker and de-duplication rule are documented in the source notebook. The records do not establish why an address changed or whether the event caused the outcome."),
          heading("Assessment-query summary", 2),
          styled_table([["Task", "Snapshot result"],
                        ["Q1 — Delivery/SLA", "67.57% success; 28.55% mean daily return ratio; 282 SLA breaches"],
                        ["Q2 — Repeat customers", "29 customers in the final 7-day window"],
                        ["Q3 — City mismatch", "85 distinct customers"],
                        ["Q4 — Courier ranking", "Top three delivered-order counts within each delivery city"],
                        ["Q5 — Tenure/returns", "32 couriers meet the specified strict thresholds"],
                        ["Q6 — City Change", "111 orders; 26 ultimately returned"]],
                       [39 * mm, CONTENT_W - 39 * mm], 7.2),
          PageBreak()]

# Model results
story += [heading("6. Exploratory prediction experiment"),
          styled_table([["Model", "Accuracy", "Balanced acc.", "Precision", "Recall", "Specificity", "F1", "ROC AUC", "Avg. precision", "Brier"],
                        ["Training prevalence", "0.706", "0.500", "0.706", "1.000", "0.000", "0.828", "0.500", "0.705", "0.209"],
                        ["L2 logistic regression", "0.706", "0.500", "0.706", "1.000", "0.000", "0.828", "0.515", "0.730", "0.209"]],
                       [25 * mm, 16 * mm, 18 * mm, 16 * mm, 16 * mm, 17 * mm, 13 * mm, 16 * mm, 19 * mm, 16 * mm], 5.8),
          Spacer(1, 4 * mm),
          para("The 136-order holdout contains 96 delivered and 40 non-delivered orders. At threshold 0.50, the model predicts every row as delivered: it misses all 40 non-delivered cases. Accuracy therefore equals the 96/136 majority baseline, balanced accuracy is 0.50, and Matthews correlation is 0.00."),
          para("ROC AUC is 0.515 (95% order-bootstrap interval 0.405–0.623). The interval includes chance discrimination. Average precision is 0.730 while holdout positive prevalence is 0.706; this small difference does not outweigh the degenerate threshold behavior or establish operational value. Treat the experiment as a negative diagnostic result."),]
story += figure("figure_06_roc_precision_recall.png", "FIGURE 4  |  ROC and precision-recall curves on the one chronological holdout.", 210)
story += [para("The calibration and learning curves are also exported in the analysis package, but share this small holdout and should not be interpreted as stable future-performance estimates."),
          PageBreak()]

# Deliverables and limitations
story += [heading("7. Dashboard and technical artifacts"),
          para("The local HTML dashboard separates page structure, styling, behavior, and bundled data. It supports pickup-city, delivery-city, and delivery-date filters; KPI/chart updates; hover tooltips; chart-click order drill-down; and compatible CSV upload. It is a static assessment snapshot rather than a live API/database-connected service, and Chart.js chart rendering uses a CDN. A native Power BI PBIX and a public dashboard URL are not included."),
          styled_table([["Artifact", "Location"],
                        ["Source workbooks", "source_data/"],
                        ["Notebook and builder", "analysis/exploratory_data_analysis.ipynb; analysis/build_journal_notebook.py"],
                        ["Figures and analysis tables", "analysis/figures/; analysis/tables/"],
                        ["SQL tasks and schema", "sql/; database/schema.sql"],
                        ["Validation comparison", "analysis/validation_comparison.csv"],
                        ["Interactive dashboard", "dashboard/CarryBee_Dashboard.html"]],
                       [45 * mm, CONTENT_W - 45 * mm], 7.5),
          heading("8. Limitations and conclusion"),
          para("The case data are fictitious, small, and limited to roughly seven weeks. Structural checks cannot establish source truth or representativeness. All findings lack external validation. The model has one temporal split and misses every non-delivered holdout order at its fixed threshold. Subgroup confidence intervals are descriptive and unadjusted; observations may share customers, couriers, cities, and dates. Selected headline calculations match in the validation comparison, but every query output has not been reconciled row by row. PostgreSQL execution and public dashboard publishing were not completed."),
          para("This package is suitable as a transparent technical assessment and analysis demonstration. It does not provide evidence about real CarryBee operations, prove causal effects, or establish a deployable delivery-success model."),
          heading("Reproducibility", 2),
          para("From the repository root, install/use Python with pandas, NumPy, Matplotlib, and openpyxl, then run: python analysis/build_journal_notebook.py. The builder regenerates and executes the notebook and writes figure/table outputs under analysis/. Review outputs before replacing project artifacts."),
          heading("References", 2),
          para("Wilson EB (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association 22(158):209–212. doi:10.1080/01621459.1927.10502953.", "small"),
          para("Brier GW (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review 78(1):1–3. doi:10.1175/1520-0493(1950)078&lt;0001:VOFEIT&gt;2.0.CO;2.", "small"),
          para("scikit-learn developers. TimeSeriesSplit documentation and Probability calibration user guide. scikit-learn.org/stable/modules/.", "small")]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
