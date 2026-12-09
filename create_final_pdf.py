from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "final_submission" / "Final_CarryBee_Assessment.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=26, leading=32, alignment=TA_CENTER, textColor=colors.HexColor("#123B5D")))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=12, leading=16, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1Blue", parent=styles["Heading1"], textColor=colors.HexColor("#123B5D"), spaceBefore=10, spaceAfter=8))
styles.add(ParagraphStyle(name="CodeSmall", parent=styles["Code"], fontName="Courier", fontSize=6.5, leading=8))

def table(data, widths=None, font=7):
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#123B5D")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), font),
        ("GRID", (0,0), (-1,-1), 0.25, colors.HexColor("#B7C3CF")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F3F7FA")]),
    ]))
    return t

def df_table(df, columns, widths, limit=None, font=7):
    if limit:
        df = df.head(limit)
    data = [columns] + [[str(v) for v in row] for row in df[columns].itertuples(index=False, name=None)]
    return table(data, widths, font)

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
story = []

story += [
    Spacer(1, 1.5*inch),
    Paragraph("CarryBee Express Ltd.", styles["CoverSub"]),
    Spacer(1, 0.3*inch),
    Paragraph("Data Analyst Technical Assessment", styles["CoverTitle"]),
    Spacer(1, 0.35*inch),
    Paragraph("SQL Assessment, Data Analysis, Validation, and Operations Dashboard", styles["CoverSub"]),
    Spacer(1, 1.2*inch),
    Paragraph("<b>Prepared by:</b> The Enchanters", styles["CoverSub"]),
    Paragraph("<b>Date:</b> 9 December 2026", styles["CoverSub"]),
    PageBreak(),
]

story += [
    Paragraph("1. Executive Summary", styles["H1Blue"]),
    Paragraph("The supplied assessment files contain 700 orders, 4,052 order-log records, 48 delivery personnel, and 180 customers, with no missing cells or exact duplicate rows. Selected headline outputs were cross-checked against independent Python calculations. The source case data are described as fictitious; findings in this document must not be interpreted as evidence about CarryBee's real operations."),
    Spacer(1,8),
    table([
        ["Metric","Actual Result"],
        ["Total orders","700"],
        ["Delivered / success rate","473 / 67.57%"],
        ["Returns","188"],
        ["Lost","39"],
        ["SLA breaches","282"],
        ["Repeat customers (last 7 calendar days)","29"],
        ["Registered/delivery city mismatch customers","85"],
        ["City Change orders","111"],
        ["City Change orders ultimately returned","26"],
    ], [260,220], 8),
    PageBreak(),
]

story += [
    Paragraph("2. Dataset Overview and Data Quality", styles["H1Blue"]),
    table([
        ["Dataset","Rows","Columns","Duplicate Rows","Missing Cells"],
        ["orders.xlsx","700","8","0","0"],
        ["order_logs.xlsx","4,052","7","0","0"],
        ["delivery_men.xlsx","48","4","0","0"],
        ["customers.xlsx","180","3","0","0"],
    ], [170,70,70,100,70], 8),
    Spacer(1,8),
    Paragraph("<b>Order date range:</b> 2026-03-01 09:20:46 pickup to 2026-04-21 05:16:38 delivery."),
    Paragraph("<b>Final statuses:</b> Delivery 473, Return 188, Lost 39."),
    Paragraph("<b>Foreign-key validation:</b> every orders customer, delivery man, and order-log relationship resolves to the parent table."),
    Paragraph("<b>Potential quality issue:</b> city and address values are text-based and require normalization during joins; no invalid values or unexpected status values were found."),
    PageBreak(),
]

story += [
    Paragraph("3. Relational Data Model", styles["H1Blue"]),
    table([
        ["Fact / Dimension","Key","Relationships"],
        ["customers","id","orders.customer_id -> customers.id"],
        ["delivery_men","id","orders.delivery_man_id -> delivery_men.id"],
        ["orders","order_id","order_logs.order_id -> orders.order_id"],
        ["order_logs","id","Event grain: one log row per order event"],
    ], [120,80,320], 8),
    Spacer(1,10),
    Paragraph("A PostgreSQL-oriented schema and import script are provided in database/schema.sql and database/import_data.py. PostgreSQL execution was unavailable in the preparation environment; SQLite was used for local validation. This document does not claim that the assessment queries were executed on PostgreSQL."),
    PageBreak(),
]

sql_files = [
    ("4. SQL Assessment - Q1: Delivery Success and SLA", "sql/q1_delivery_success_sla.sql"),
    ("5. SQL Assessment - Q2: Repeat Customers", "sql/q2_repeat_customers.sql"),
    ("6. SQL Assessment - Q3: City Mismatch", "sql/q3_city_mismatch.sql"),
    ("7. SQL Assessment - Q4: Top 3 Delivery Men", "sql/q4_top_delivery_men.sql"),
    ("8. SQL Assessment - Q5: Tenure and Return Ratio", "sql/q5_delivery_man_analysis.sql"),
    ("9. SQL Assessment - Q6: City Change", "sql/q6_city_change_analysis.sql"),
]
for title, rel in sql_files:
    story.append(Paragraph(title, styles["H1Blue"]))
    story.append(Preformatted((ROOT / rel).read_text(encoding="utf-8"), styles["CodeSmall"]))
    story.append(Spacer(1,8))
    story.append(PageBreak())

story += [
    Paragraph("10. SQL Actual Answers", styles["H1Blue"]),
    Paragraph("<b>Q1.</b> Delivery success rate: 67.57%. Daily average return ratio: 28.55%. SLA breaches: 282."),
    Paragraph("<b>Q2.</b> Repeat customer count: 29. Boundary: 2026-04-15 through 2026-04-21 inclusive."),
    Paragraph("<b>Q3.</b> Distinct mismatched customers: 85."),
    Spacer(1,8),
]
q4 = pd.read_csv(ROOT / "sql_results" / "q4_top_delivery_men.sql_actual.csv")
story.append(Paragraph("Q4 top delivery personnel (36 city/rank rows)", styles["Heading2"]))
story.append(df_table(q4[["delivery_city","city_rank","delivery_man_id","delivery_man_name","working_area","delivered_order_count"]],
                      ["delivery_city","city_rank","delivery_man_id","delivery_man_name","working_area","delivered_order_count"],
                      [85,45,75,95,75,75], font=6))
story.append(PageBreak())

q5 = pd.read_csv(ROOT / "sql_results" / "q5_delivery_man_analysis.sql_actual.csv")
story.append(Paragraph("Q5 qualifying delivery men (32 rows)", styles["Heading2"]))
cols = ["delivery_man_id","delivery_man_name","working_area","tenure_days","total_orders","returned_orders","return_ratio"]
story.append(df_table(q5, cols, [75,90,75,65,65,75,75], limit=32, font=6))
story.append(PageBreak())

story += [
    Paragraph("Q6 city change answer", styles["Heading2"]),
    Paragraph("111 distinct orders contain a City Change event. 26 of those orders ultimately returned."),
]
q6 = pd.read_csv(ROOT / "sql_results" / "q6_city_change_analysis.sql_actual.csv")
story.append(df_table(q6, ["order_id","city_change_reason","final_status","aging_hours","sla_breached"],
                      [55,230,70,65,75], limit=30, font=6))
story.append(Paragraph("Full 111-row result: [sql_results/q6_city_change_analysis.csv]", styles["Normal"]))
story.append(PageBreak())

story += [
    Paragraph("11. Assumptions and Analytical Explanations", styles["H1Blue"]),
    Paragraph("Success is calculated as final Delivery status divided by all 700 closed orders. Lost and Return statuses are non-successful outcomes."),
    Paragraph("Daily average return ratio is the arithmetic mean of each delivery-date day's Return / total orders ratio."),
    Paragraph("SLA breach is elapsed order pickup-to-delivery time strictly above 24 hours for same city and 48 hours outside city."),
    Paragraph("The last seven days uses the seven inclusive dates ending at the maximum delivery date, 2026-04-21."),
    Paragraph("Address city is the third comma-separated component. Duplicate City Change events are de-duplicated to the earliest log event per order. Aging is final delivery time minus City Change log creation time."),
    PageBreak(),
]

story += [
    Paragraph("12. Dashboard", styles["H1Blue"]),
]
shot = ROOT / "dashboard" / "screenshots" / "CarryBee_Dashboard.png"
if shot.exists():
    im = Image(str(shot), width=5.6*inch, height=5.8*inch, kind="proportional")
    story.append(im)
story += [
    Spacer(1,8),
    Paragraph("<b>Platform status:</b> No native `.pbix` file or public dashboard URL is included in this delivery."),
    Paragraph("<b>Local dashboard:</b> dashboard/CarryBee_Dashboard.html is the interactive HTML deliverable; it is not a hosted report."),
    Paragraph("<b>Dashboard measures:</b> Total Orders, Delivery Success Rate, Return Rate, SLA Breach Count/Rate, Delivery Personnel, status mix, city performance, and delivery-man performance."),
    PageBreak(),
]

story += [
    Paragraph("13. KPI Definitions and Validation", styles["H1Blue"]),
    table([
        ["Metric","Definition"],
        ["Total Orders","COUNT(order_id)"],
        ["Delivery Success Rate","COUNT(order_status='Delivery') / COUNT(order_id)"],
        ["Return Rate","COUNT(order_status='Return') / COUNT(order_id)"],
        ["SLA Breach Count","Elapsed pickup-to-delivery >24 same-city or >48 outside-city"],
        ["Delivery Personnel","DISTINCT delivery_man_id"],
    ], [160,360], 8),
    Spacer(1,10),
]
comp = pd.read_csv(ROOT / "analysis" / "validation_comparison.csv")
story.append(df_table(comp, ["Metric","SQL Result","Python Result","Validation Status"], [180,100,100,140], font=7))
story += [PageBreak(),
    Paragraph("14. Business Insights", styles["H1Blue"]),
    Paragraph("1. 473 of 700 orders (67.57%) have final status Delivery; this describes only the supplied assessment snapshot."),
    Paragraph("2. 282 orders (40.29%) exceed the specified city-based SLA thresholds under the strict elapsed-time rule."),
    Paragraph("3. The arithmetic mean of daily return ratios is 28.55%; day-level rates vary with daily volume."),
    Paragraph("4. Twenty-nine customers have more than one order in the final seven inclusive calendar dates."),
    Paragraph("5. Eighty-five distinct customers have at least one delivery-city/address-city mismatch under the parsing rule; a mismatch is not necessarily an address error."),
    Paragraph("6. City Change appears on 111 distinct orders, of which 26 ultimately have Return status; this descriptive result does not establish causation."),
    PageBreak(),
]

story += [
    Paragraph("15. Conclusion", styles["H1Blue"]),
    Paragraph("The assessment package includes source profiling, a relational schema, six SQL tasks, selected independent calculation checks, an exploratory analysis, a local HTML dashboard, and this PDF. PostgreSQL execution, a native PBIX file, and public dashboard publishing are not claimed. The underlying case data are fictitious, so the reported values are demonstrations rather than empirical findings about CarryBee's real delivery network."),
    Spacer(1,12),
    Paragraph("16. Submission Requirements", styles["H1Blue"]),
    Paragraph("Public dashboard URL: Not available; the included dashboard is a local HTML application."),
    Paragraph("Native PBIX file: Not included."),
    Paragraph("Final deliverable: [final_submission/Final_CarryBee_Assessment.pdf]"),
]

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#667788"))
    canvas.drawRightString(A4[0]-36, 18, f"CarryBee Assessment | Page {doc.page}")
    canvas.restoreState()

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
