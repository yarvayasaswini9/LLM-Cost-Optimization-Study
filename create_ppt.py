
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.text import MSO_ANCHOR

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Academic presentation theme
NAVY = RGBColor(25, 45, 80)
BLUE = RGBColor(48, 105, 170)
LIGHT = RGBColor(235, 242, 250)
WHITE = RGBColor(255, 255, 255)
DARK = RGBColor(45, 50, 60)
GREY = RGBColor(110, 120, 135)

def add_background(slide):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE

def add_title(slide, title, subtitle=None):
    box = slide.shapes.add_textbox(
        Inches(0.6), Inches(0.35), Inches(12), Inches(0.7)
    )
    p = box.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = NAVY

    if subtitle:
        box2 = slide.shapes.add_textbox(
            Inches(0.65), Inches(1.05), Inches(12), Inches(0.4)
        )
        p2 = box2.text_frame.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(12)
        p2.font.color.rgb = GREY

def add_bullets(slide, items, top=1.6):
    box = slide.shapes.add_textbox(
        Inches(0.9), Inches(top), Inches(11.5), Inches(5.3)
    )
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(21)
        p.font.color.rgb = DARK
        p.space_after = Pt(18)

def add_footer(slide, number):
    box = slide.shapes.add_textbox(
        Inches(0.6), Inches(7.08), Inches(12), Inches(0.2)
    )
    p = box.text_frame.paragraphs[0]
    p.text = f"LLM Cost Optimization Study                                      {number}"
    p.font.size = Pt(9)
    p.font.color.rgb = GREY

def new_slide(title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, title, subtitle)
    add_footer(slide, len(prs.slides))
    return slide

def add_chart(slide, title, categories, values, y_title):
    data = CategoryChartData()
    data.categories = categories
    data.add_series(title, values)

    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(1.0), Inches(2.0), Inches(11.2), Inches(4.5),
        data
    ).chart

    chart.has_legend = False
    chart.has_title = False
    chart.value_axis.has_title = True
    chart.value_axis.axis_title.text_frame.text = y_title
    chart.category_axis.tick_labels.font.size = Pt(12)
    chart.value_axis.tick_labels.font.size = Pt(11)
    chart.plots[0].has_data_labels = True
    chart.plots[0].data_labels.font.size = Pt(12)

# Slide 1: Title
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide)

shape = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
    Inches(13.333), Inches(7.5)
)
shape.fill.solid()
shape.fill.fore_color.rgb = NAVY
shape.line.fill.background()

box = slide.shapes.add_textbox(
    Inches(1.0), Inches(2.0), Inches(11.3), Inches(2.0)
)
tf = box.text_frame
p = tf.paragraphs[0]
p.text = "LLM COST OPTIMIZATION STUDY"
p.font.size = Pt(34)
p.font.bold = True
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER

p = tf.add_paragraph()
p.text = "Gemini Model Comparison for Invoice Order ID Extraction"
p.font.size = Pt(20)
p.font.color.rgb = LIGHT
p.alignment = PP_ALIGN.CENTER
p.space_before = Pt(25)

box = slide.shapes.add_textbox(
    Inches(1), Inches(5.5), Inches(11.3), Inches(0.6)
)
p = box.text_frame.paragraphs[0]
p.text = "Experimental evaluation of accuracy, latency and estimated cost"
p.font.size = Pt(15)
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER

# Slide 2: Objective
slide = new_slide("1. Study Objective")
add_bullets(slide, [
    "Evaluate different Gemini models for invoice Order ID extraction.",
    "Compare response accuracy and request completion rates.",
    "Measure response latency and token usage.",
    "Estimate API costs using the assumed input and output prices.",
    "Identify a suitable balance between cost, speed and reliability."
])

# Slide 3: Models
slide = new_slide("2. Models Evaluated", "Three Gemini models were tested.")
add_bullets(slide, [
    "Gemini 3.5 Flash-Lite",
    "Gemini 3.1 Flash-Lite",
    "Gemini 3.5 Flash",
    "Each model was intended to process five synthetic invoice test cases.",
    "The task was to return the correct Order ID from each invoice."
])

# Slide 4: Methodology
slide = new_slide("3. Experimental Methodology")
add_bullets(slide, [
    "Prepare five synthetic invoice test cases with known Order IDs.",
    "Send invoice extraction prompts to each Gemini model.",
    "Compare each model response with the expected Order ID.",
    "Record input tokens, output tokens and response latency.",
    "Estimate request cost using the assumed model pricing.",
    "Record API errors separately from successful responses."
])

# Slide 5: Accuracy and completion
slide = new_slide("4. Accuracy and Completion Results")
add_chart(
    slide, "Completion rate",
    ["3.5 Flash-Lite", "3.1 Flash-Lite", "3.5 Flash"],
    [100, 100, 20],
    "Completion rate (%)"
)
note = slide.shapes.add_textbox(
    Inches(0.9), Inches(6.45), Inches(11.5), Inches(0.35)
)
p = note.text_frame.paragraphs[0]
p.text = "All successful responses were correct. Flash had four quota-related failures."
p.font.size = Pt(12)
p.font.color.rgb = GREY

# Slide 6: Latency
slide = new_slide("5. Response Latency")
add_chart(
    slide, "Average latency",
    ["3.5 Flash-Lite", "3.1 Flash-Lite", "3.5 Flash"],
    [0.895, 25.357, 63.975],
    "Average latency (seconds)"
)
note = slide.shapes.add_textbox(
    Inches(0.9), Inches(6.45), Inches(11.5), Inches(0.4)
)
p = note.text_frame.paragraphs[0]
p.text = "Latency is calculated from successful requests only. 3.1 Flash-Lite median: 1.893 seconds."
p.font.size = Pt(11)
p.font.color.rgb = GREY

# Slide 7: Cost
slide = new_slide("6. Estimated API Cost")
add_bullets(slide, [
    "Gemini 3.5 Flash-Lite: $0.0001698 total for five successful requests.",
    "Gemini 3.1 Flash-Lite: $0.0001240 total for five successful requests.",
    "Gemini 3.5 Flash: $0.0001485 for its one successful request.",
    "The Flash result is not directly comparable because four requests failed.",
    "All figures are estimates based on assumed API prices, not confirmed billing."
])

# Slide 8: API limitations
slide = new_slide("7. API Limitations and Challenges")
add_bullets(slide, [
    "Gemini 3.5 Flash encountered quota-related API errors.",
    "Only one of its five attempted requests completed successfully.",
    "Network and API conditions can affect response latency.",
    "The original experiment did not record thinking-token counts.",
    "A separate one-invoice validation test recorded zero reported thinking tokens."
])

# Slide 9: Key findings
slide = new_slide("8. Key Findings")
add_bullets(slide, [
    "Both Flash-Lite models achieved 100% completion and accuracy.",
    "Gemini 3.1 Flash-Lite had the lowest estimated total cost.",
    "Gemini 3.5 Flash-Lite had the lowest average latency.",
    "Gemini 3.1 Flash-Lite had one unusually slow response.",
    "Gemini 3.5 Flash was affected by API quota limitations."
])

# Slide 10: Conclusion
slide = new_slide("9. Conclusion and Future Work")
add_bullets(slide, [
    "The Flash-Lite models performed reliably on this small invoice dataset.",
    "Gemini 3.1 Flash-Lite had the lowest estimated cost in the original test.",
    "Gemini 3.5 Flash-Lite provided the fastest average response.",
    "Results are preliminary because only five invoices were tested per model.",
    "Future work should use a larger dataset and repeated test runs.",
    "API pricing and quota availability should be verified before deployment."
])

# Save presentation
OUTPUT = "LLM_Cost_Optimization_Study.pptx"
prs.save(OUTPUT)

print("PowerPoint created successfully!")
print("File:", OUTPUT)
print("Total slides:", len(prs.slides))

