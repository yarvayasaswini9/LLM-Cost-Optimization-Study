from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image, PageBreak
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch

pdf = SimpleDocTemplate(
    "LLM_Cost_Optimization_Report.pdf",
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=40,
    bottomMargin=40
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "CustomTitle",
    parent=styles["Title"],
    fontSize=20,
    alignment=TA_CENTER,
    spaceAfter=20
)

heading_style = ParagraphStyle(
    "CustomHeading",
    parent=styles["Heading2"],
    fontSize=13,
    spaceBefore=14,
    spaceAfter=8
)

body_style = styles["BodyText"]

content = []

# TITLE
content.append(Paragraph(
    "LLM COST OPTIMIZATION STUDY", title_style
))
content.append(Paragraph(
    "Comparative Evaluation of Google Gemini Models",
    ParagraphStyle(
        "Subtitle",
        parent=body_style,
        alignment=TA_CENTER,
        spaceAfter=20
    )
))

# 1. OBJECTIVE
content.append(Paragraph("1. OBJECTIVE", heading_style))
content.append(Paragraph(
    "Compare Google Gemini models for invoice Order ID extraction. "
    "Evaluate accuracy, completion rate, response latency and "
    "estimated API cost.",
    body_style
))

# 2. EXPERIMENT SETUP
content.append(Paragraph("2. EXPERIMENT METHODOLOGY", heading_style))
content.append(Paragraph(
    "Task: Extract Order IDs from invoice text.<br/>"
    "Dataset: Five synthetic invoice test cases per model.<br/>"
    "Models: Gemini 3.5 Flash-Lite, Gemini 3.1 Flash-Lite "
    "and Gemini 3.5 Flash.<br/>"
    "Evaluation metrics: Accuracy, completion rate, latency "
    "and estimated cost.",
    body_style
))

# 3. MODEL COMPARISON
content.append(Paragraph(
    "3. MODEL COMPARISON RESULTS", heading_style
))

data = [
    ["Model", "Accuracy", "Completion", "Avg. Latency"],
    ["Gemini 3.5 Flash-Lite", "100% (5/5)", "100%", "0.895 sec"],
    ["Gemini 3.1 Flash-Lite", "100% (5/5)", "100%", "25.357 sec"],
    ["Gemini 3.5 Flash", "100% (1/1)", "20%", "63.975 sec"]
]

table = Table(
    data,
    colWidths=[2.0*inch, 1.1*inch, 1.0*inch, 1.25*inch]
)

table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
]))

content.append(table)

content.append(Spacer(1, 8))
content.append(Paragraph(
    "Accuracy is calculated only among successful requests. "
    "Gemini 3.5 Flash completed only one of its five attempted requests.",
    body_style
))

# 4. COST COMPARISON
content.append(Paragraph(
    "4. ESTIMATED COST COMPARISON", heading_style
))

cost_data = [
    ["Model", "Successful Requests", "Avg. Cost / Request"],
    ["Gemini 3.5 Flash-Lite", "5", "$0.00003396"],
    ["Gemini 3.1 Flash-Lite", "5", "$0.00002480"],
    ["Gemini 3.5 Flash", "1", "$0.00014850"]
]

cost_table = Table(
    cost_data,
    colWidths=[2.0*inch, 1.5*inch, 1.85*inch]
)

cost_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24476B")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke)
]))

content.append(cost_table)

content.append(Spacer(1, 8))
content.append(Paragraph(
    "Costs are estimates based on the assumed model prices "
    "used in the experiment, not confirmed billing charges.",
    body_style
))

# 5. CHARTS
content.append(PageBreak())
content.append(Paragraph(
    "5. VISUAL COMPARISON", heading_style
))

charts = [
    ("accuracy_completion_chart.png",
     "Figure 1: Model accuracy and completion rate"),
    ("latency_chart.png",
     "Figure 2: Average response latency"),
    ("cost_chart.png",
     "Figure 3: Average estimated cost per successful request")
]

for filename, caption in charts:
    content.append(Spacer(1, 8))
    content.append(Image(
        filename,
        width=5.7*inch,
        height=3.15*inch
    ))
    content.append(Paragraph(
        caption,
        ParagraphStyle(
            "Caption",
            parent=body_style,
            alignment=TA_CENTER,
            spaceAfter=10
        )
    ))

# 6. FINDINGS
content.append(PageBreak())
content.append(Paragraph("6. FINDINGS AND DISCUSSION", heading_style))
content.append(Paragraph(
    "1. Gemini 3.1 Flash-Lite had the lowest average estimated "
    "cost per successful request.<br/>"
    "2. Gemini 3.5 Flash-Lite had the lowest average latency.<br/>"
    "3. Both Flash-Lite models achieved 100% accuracy and "
    "100% completion in this test.<br/>"
    "4. Gemini 3.5 Flash had a 20% completion rate because "
    "four requests failed due to API quota limits.<br/>"
    "5. Gemini 3.1 Flash-Lite's average latency was affected "
    "by a 117.273-second outlier. Its median latency was "
    "1.893 seconds.",
    body_style
))

# 7. VALIDATION TEST
content.append(Paragraph(
    "7. ADDITIONAL ONE-INVOICE VALIDATION", heading_style
))
content.append(Paragraph(
    "A separate validation request using Gemini 3.5 Flash-Lite "
    "correctly extracted ORD-5012. It used 63 input tokens and "
    "6 output tokens, with a reported latency of 3.265 seconds. "
    "This single request is separate from the original experiment "
    "and is not sufficient for broad conclusions.",
    body_style
))

# 8. LIMITATIONS
content.append(Paragraph("8. STUDY LIMITATIONS", heading_style))
content.append(Paragraph(
    "1. Only five invoices were tested per model.<br/>"
    "2. Gemini 3.5 Flash had four API quota failures.<br/>"
    "3. Latency can vary due to network and service conditions.<br/>"
    "4. Cost values are estimates based on assumed prices.<br/>"
    "5. Results require validation with a larger dataset.",
    body_style
))

# 9. CONCLUSION
content.append(Paragraph("9. CONCLUSION", heading_style))
content.append(Paragraph(
    "In this preliminary invoice extraction experiment, "
    "Gemini 3.1 Flash-Lite provided the lowest estimated cost "
    "per successful request, while Gemini 3.5 Flash-Lite "
    "provided the fastest average response. Both Flash-Lite "
    "models achieved 100% accuracy across five test invoices. "
    "A larger experiment is necessary before drawing general "
    "conclusions about model performance.",
    body_style
))

content.append(Spacer(1, 20))
content.append(Paragraph(
    "END OF REPORT",
    ParagraphStyle(
        "Footer",
        parent=body_style,
        alignment=TA_CENTER
    )
))

pdf.build(content)

print("PDF report created successfully!")
print("File: LLM_Cost_Optimization_Report.pdf")
