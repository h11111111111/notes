#!/usr/bin/env python3
"""
化妆品成分推荐与分享互动平台 — 深度调研分析报告 PPT 生成脚本
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.chart.data import CategoryChartData
from pptx.enum.shapes import MSO_SHAPE
import os

# ── Color Palette ──────────────────────────────────────────────
PRIMARY    = RGBColor(0x1A, 0x56, 0xDB)   # Deep blue
SECONDARY  = RGBColor(0x2D, 0x7D, 0x46)   # Green
ACCENT     = RGBColor(0xE8, 0x6B, 0x2C)   # Orange
DARK       = RGBColor(0x1E, 0x1E, 0x2E)   # Near black
GRAY       = RGBColor(0x6B, 0x72, 0x80)   # Medium gray
LIGHT_BG   = RGBColor(0xF5, 0xF6, 0xFA)   # Light background
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
RED_ACCENT = RGBColor(0xDC, 0x35, 0x35)   # Red for warnings
YELLOW_ACC = RGBColor(0xF0, 0x9B, 0x1A)   # Yellow/amber
CHART_COLORS = [
    RGBColor(0x1A, 0x56, 0xDB),
    RGBColor(0x2D, 0x7D, 0x46),
    RGBColor(0xE8, 0x6B, 0x2C),
    RGBColor(0x8B, 0x5C, 0xF6),
    RGBColor(0xDC, 0x35, 0x35),
    RGBColor(0x17, 0xA5, 0x89),
]

# ── Output path ─────────────────────────────────────────────────
OUTPUT = r"c:\Users\Admin\OneDrive\桌面\claude code\化妆品成分推荐分享APP_深度调研分析报告.pptx"

prs = Presentation()
prs.slide_width  = Inches(13.333)  # 16:9 widescreen
prs.slide_height = Inches(7.5)

# ── Helper Functions ────────────────────────────────────────────

def add_blank_slide():
    """Add a blank slide."""
    layout = prs.slide_layouts[6]  # blank layout
    return prs.slides.add_slide(layout)

def add_bg(slide, color=LIGHT_BG):
    """Set solid background color."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, left, top, width, height, fill_color=None, border_color=None):
    """Add a rectangle shape."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.line.fill.background()
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_textbox(slide, left, top, width, height, text="", font_size=14, color=DARK,
                bold=False, alignment=PP_ALIGN.LEFT, font_name="Microsoft YaHei"):
    """Add a text box with formatted text."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = str(text) if not isinstance(text, str) else text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_multiline_textbox(slide, left, top, width, height, lines, font_name="Microsoft YaHei"):
    """Add a text box with multiple formatted lines.
    lines: list of (text, font_size, color, bold, alignment)
    """
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line_data in enumerate(lines):
        text, font_size, color, bold = line_data[:4]
        align = line_data[4] if len(line_data) > 4 else PP_ALIGN.LEFT
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = str(text) if not isinstance(text, str) else text
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.bold = bold
        p.font.name = font_name
        p.alignment = align
        p.space_after = Pt(4)
    return txBox

def add_chart(slide, left, top, width, height, chart_type, data, title="",
              has_legend=True, legend_pos=XL_LEGEND_POSITION.BOTTOM):
    """Add a chart to the slide."""
    chart_frame = slide.shapes.add_chart(chart_type, left, top, width, height, data)
    chart = chart_frame.chart
    chart.has_legend = has_legend
    if has_legend:
        chart.legend.position = legend_pos
        chart.legend.font.size = Pt(10)
        chart.legend.font.name = "Microsoft YaHei"
    if title:
        chart.has_title = True
        chart.chart_title.text_frame.paragraphs[0].text = title
        chart.chart_title.text_frame.paragraphs[0].font.size = Pt(12)
        chart.chart_title.text_frame.paragraphs[0].font.name = "Microsoft YaHei"
        chart.chart_title.text_frame.paragraphs[0].font.bold = True
    # Style series colors
    plot = chart.plots[0]
    for idx, series in enumerate(plot.series):
        color = CHART_COLORS[idx % len(CHART_COLORS)]
        series.format.fill.solid()
        series.format.fill.fore_color.rgb = color
    # Style axes (skip for pie/doughnut charts which have no axes)
    try:
        chart.category_axis.tick_labels.font.size = Pt(9)
        chart.category_axis.tick_labels.font.name = "Microsoft YaHei"
    except (ValueError, AttributeError):
        pass
    try:
        chart.value_axis.tick_labels.font.size = Pt(9)
        chart.value_axis.tick_labels.font.name = "Microsoft YaHei"
    except (ValueError, AttributeError):
        pass
    return chart_frame

def add_slide_number(slide, num):
    """Add slide number at bottom right."""
    add_textbox(slide, Inches(12.2), Inches(7.05), Inches(0.9), Inches(0.35),
                str(num), font_size=9, color=GRAY, alignment=PP_ALIGN.RIGHT)

def make_section_header(slide, section_num, title, subtitle=""):
    """Create a section header slide."""
    add_bg(slide, PRIMARY)
    # Accent bar
    add_rect(slide, Inches(1.2), Inches(3.3), Inches(0.06), Inches(0.7), ACCENT)
    add_textbox(slide, Inches(1.5), Inches(3.1), Inches(10), Inches(0.5),
                f"PART {section_num}", font_size=14, color=ACCENT, bold=True)
    add_textbox(slide, Inches(1.5), Inches(3.5), Inches(10), Inches(0.8),
                title, font_size=36, color=WHITE, bold=True)
    if subtitle:
        add_textbox(slide, Inches(1.5), Inches(4.3), Inches(10), Inches(0.5),
                    subtitle, font_size=14, color=RGBColor(0xB0, 0xC4, 0xDE))

def make_content_slide(slide, title, slide_num):
    """Set up standard content slide with title bar."""
    add_bg(slide, LIGHT_BG)
    # Top bar
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.06), PRIMARY)
    add_textbox(slide, Inches(0.8), Inches(0.3), Inches(11.5), Inches(0.55),
                title, font_size=24, color=DARK, bold=True)
    # Separator line
    add_rect(slide, Inches(0.8), Inches(0.9), Inches(11.7), Inches(0.015), RGBColor(0xDD, 0xDD, 0xDD))
    add_slide_number(slide, slide_num)

# ══════════════════════════════════════════════════════════════════
# SLIDE 1: COVER
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
add_bg(slide, DARK)
# Decorative shapes
add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.08), PRIMARY)
add_rect(slide, Inches(0), Inches(7.42), Inches(13.333), Inches(0.08), PRIMARY)
add_rect(slide, Inches(5.5), Inches(2.8), Inches(2.3), Inches(2.3),
         fill_color=RGBColor(0x25, 0x25, 0x3A))
# Main title
add_textbox(slide, Inches(1.5), Inches(2.0), Inches(10.3), Inches(0.6),
            "化妆品成分推荐与分享互动平台", font_size=38, color=WHITE, bold=True,
            alignment=PP_ALIGN.CENTER)
add_textbox(slide, Inches(1.5), Inches(2.65), Inches(10.3), Inches(0.5),
            "深度调研分析报告", font_size=22, color=RGBColor(0xB0, 0xC4, 0xDE),
            alignment=PP_ALIGN.CENTER)
# Separator
add_rect(slide, Inches(5.5), Inches(3.3), Inches(2.3), Inches(0.03), ACCENT)
# Meta info
add_multiline_textbox(slide, Inches(3), Inches(3.7), Inches(7.3), Inches(1.5), [
    ("报告版本：V2.0  |  编制日期：2026年6月  |  密级：内部参考", 11, GRAY, False, PP_ALIGN.CENTER),
    ("", 8, GRAY, False, PP_ALIGN.CENTER),
    ("覆盖维度：市场环境 · 竞争格局 · 风险分析 · 盈利模式 · 成本预估 · 差异化战略", 10, GRAY, False, PP_ALIGN.CENTER),
], font_name="Microsoft YaHei")
add_textbox(slide, Inches(1.5), Inches(5.5), Inches(10.3), Inches(0.4),
            "战略咨询团队  |  2026年6月", font_size=11, color=GRAY,
            alignment=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════
# SLIDE 2: EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "执行摘要", 2)

# Key metrics cards
card_data = [
    ("¥4,653亿", "2025年中国化妆品零售额", "+5.1% YoY", PRIMARY),
    ("22.4%", "AI化妆品配方市场CAGR", "2033年达$22.9亿", SECONDARY),
    ("58.8%", "消费者成分决策占比", "首要购买因素", ACCENT),
    ("4,000万+", "美丽修行累计用户", "行业第一", RGBColor(0x8B, 0x5C, 0xF6)),
]
for i, (num, label, sub, clr) in enumerate(card_data):
    x = Inches(0.8 + i * 3.05)
    card = add_rect(slide, x, Inches(1.25), Inches(2.8), Inches(1.65), WHITE)
    card.shadow.inherit = False
    # Top color bar
    add_rect(slide, x, Inches(1.25), Inches(2.8), Inches(0.05), clr)
    add_textbox(slide, x + Inches(0.2), Inches(1.45), Inches(2.4), Inches(0.55),
                num, font_size=28, color=clr, bold=True)
    add_textbox(slide, x + Inches(0.2), Inches(1.95), Inches(2.4), Inches(0.35),
                label, font_size=11, color=DARK, bold=False)
    add_textbox(slide, x + Inches(0.2), Inches(2.3), Inches(2.4), Inches(0.3),
                sub, font_size=9, color=GRAY)

# Bottom: 3-column summary
col_titles = ["核心发现", "战略定位", "推荐路径"]
col_content = [
    "• \"成分科学+社交互动\"交叉定位为市场蓝海\n• 美丽修行一家独大但社交属性极弱\n• AI赋能赛道CAGR 22%，是新进入者最佳窗口\n• 商业模式已验证，多元变现路径清晰",
    "\"AI驱动的成分社交决策平台\"\n——不做\"又一个美丽修行\"\n做\"成分党的朋友圈\"\n以成分科学为信任锚点\n以社交互动为留存抓手",
    "第一阶段(0-12月)\n  → 工具MVP验证 PMF\n第二阶段(12-24月)\n  → 社区+初步变现\n第三阶段(24-36月)\n  → 规模化+自有品牌"
]
for i in range(3):
    x = Inches(0.8 + i * 4.1)
    add_rect(slide, x, Inches(3.15), Inches(3.85), Inches(4.0), WHITE)
    add_rect(slide, x, Inches(3.15), Inches(3.85), Inches(0.05), CHART_COLORS[i])
    add_textbox(slide, x + Inches(0.25), Inches(3.35), Inches(3.35), Inches(0.35),
                col_titles[i], font_size=14, color=CHART_COLORS[i], bold=True)
    add_textbox(slide, x + Inches(0.25), Inches(3.75), Inches(3.35), Inches(3.2),
                col_content[i], font_size=10, color=DARK)

# ══════════════════════════════════════════════════════════════════
# SLIDE 3: SECTION - MARKET
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "01", "市场环境分析",
                    "中国化妆品万亿市场 · 全球成分APP赛道 · 消费者成分决策趋势")

# ══════════════════════════════════════════════════════════════════
# SLIDE 4: China Cosmetics Market Overview
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "中国化妆品市场总览（2025年）", 4)

# Chart 1: Market scale bar chart
chart_data = CategoryChartData()
chart_data.categories = ['限额以上\n化妆品零售额', '全渠道行业\n总交易额', '护肤品品类\n交易额', '线上交易额']
chart_data.add_series('2025年交易额（亿元）', [4653, 11042, 4725, 7218])
chart_data.add_series('2024年交易额（亿元）', [4427, 10738, 4231, 6910])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(7.0), Inches(3.3),
          XL_CHART_TYPE.COLUMN_CLUSTERED, chart_data, "2025年中国化妆品市场核心数据（亿元）")

# Key metrics on the right
metrics_lines = [
    ("同比增长率对比", 14, DARK, True),
    ("", 6, DARK, False),
    ("化妆品零售额增速  +5.1%", 13, SECONDARY, True),
    ("  vs 社零总额增速   +3.7%", 10, GRAY, False),
    ("  vs GDP增速        +5.0%", 10, GRAY, False),
    ("", 8, DARK, False),
    ("护肤品增速       +11.7%", 13, ACCENT, True),
    ("  全品类中增速最高", 10, GRAY, False),
    ("", 8, DARK, False),
    ("线上渗透率       65.36%", 13, PRIMARY, True),
    ("国货品牌份额     57.37%", 13, PRIMARY, True),
    ("  （首次以绝对优势领跑）", 10, GRAY, False),
]
add_multiline_textbox(slide, Inches(8.3), Inches(1.3), Inches(4.5), Inches(3.0),
                      metrics_lines)

# Bottom insight box
add_rect(slide, Inches(0.8), Inches(4.7), Inches(11.7), Inches(2.5), WHITE)
add_rect(slide, Inches(0.8), Inches(4.7), Inches(0.06), Inches(2.5), ACCENT)
add_multiline_textbox(slide, Inches(1.2), Inches(4.85), Inches(11.0), Inches(2.2), [
    ("核心洞察", 16, DARK, True),
    ("", 6, DARK, False),
    ("▶ 化妆品零售增速（+5.1%）跑赢社会消费品零售大盘（+3.7%），\"颜值经济\"韧性突出", 12, DARK, False),
    ("▶ 护肤品以4,724.8亿元体量和+11.7%增速成为最强细分赛道，是成分推荐APP的核心品类腹地", 12, DARK, False),
    ("▶ 线上渗透率65.36%意味着数字化成分决策工具天然贴近用户的购买场景", 12, DARK, False),
    ("▶ 国货品牌份额57.37%且持续提升，本土成分叙事成为品牌竞争新战场，平台数据服务需求旺盛", 12, DARK, False),
    ("", 4, DARK, False),
    ("数据来源：国家统计局、中国香妆协会、青眼情报（2025年）", 9, GRAY, False),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 5: Global Market & Consumer Drivers
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "全球成分分析APP市场与消费者决策驱动", 5)

# Chart: Global market CAGR comparison (horizontal bar style using bar chart)
chart_data = CategoryChartData()
chart_data.categories = ['AI化妆品配方市场', '化妆品成分APP市场', '护肤品成分检测器市场', '全球护肤APP市场(总体)']
chart_data.add_series('CAGR (%)', [22.4, 8.3, 7.5, 5.3])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(6.0), Inches(2.8),
          XL_CHART_TYPE.BAR_CLUSTERED, chart_data, "全球各细分市场 CAGR 对比")

# Add 2035 forecast markers
forecast_data = [
    ("AI化妆品配方市场", "2033年达 $22.9亿", "22.4%"),
    ("化妆品成分APP市场", "2035年达 $25亿", "8.3%"),
    ("护肤品成分检测器市场", "2035年达 $48亿", "7.5%"),
    ("全球护肤APP市场(总体)", "2032年达 $19.3亿", "5.3%"),
]
add_multiline_textbox(slide, Inches(7.3), Inches(1.2), Inches(5.5), Inches(2.8), [
    ("2035年各市场远期预测", 14, DARK, True),
    ("", 6, DARK, False),
] + [
    (f"▎{n}: {f}  (CAGR {c})", 10, DARK, False) for n, f, c in forecast_data
] + [
    ("", 8, DARK, False),
    ("数据来源：QY Research、WiseGuy Reports、", 9, GRAY, False),
    ("Congruence Market Insights", 9, GRAY, False),
])

# Bottom: Consumer decision factors
chart_data2 = CategoryChartData()
chart_data2.categories = ['成分安全性', '功效成分浓度', '用户真实评价', '价格/性价比', '品牌知名度', '达人推荐', '包装设计']
chart_data2.add_series('消费者占比 (%)', [62.3, 58.8, 54.1, 45.2, 33.7, 27.9, 15.3])

add_chart(slide, Inches(0.8), Inches(4.3), Inches(11.7), Inches(2.9),
          XL_CHART_TYPE.BAR_CLUSTERED, chart_data2,
          "消费者购买护肤品决策因素排序（%，多选，2025年）")

# ══════════════════════════════════════════════════════════════════
# SLIDE 6: SECTION - COMPETITION
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "02", "竞争格局深度剖析",
                    "国内第一/第二梯队 · 国际对标 · 跨界威胁 · 战略空白点识别")

# ══════════════════════════════════════════════════════════════════
# SLIDE 7: Domestic Competitors
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "国内主要竞争者对比", 7)

# Table-like layout
competitors = [
    ("美丽修行", "★★★★★", "4000万+", "2015年", "数据库最全(300万+产品)\n品牌公信力最强\n已盈利(2018年起)", "社区互动极弱\nUI偏传统\nAI推荐初级阶段", "工具为主\n社交为辅", PRIMARY),
    ("透明标签", "★★★", "数百万", "2017年", "设计年轻化\nUX体验优于美丽修行\nUGC测评氛围好", "数据库体量差距大\n品牌认知度不足\n商业化偏弱", "成分解析\n+UGC测评", SECONDARY),
    ("你今天真好看", "★★★", "千万级", "2016年", "AI拍照测肤技术领先\n千万级用户基础", "成分查询非核心\n更像测肤工具", "AI测肤\n为主", ACCENT),
    ("CosDNA", "★★", "数百万", "2010年", "社区驱动数据库\n港台华人用户基础\n先发优势", "大陆运营弱\n界面陈旧\n技术落后", "社区成分\n数据库", RGBColor(0x8B, 0x5C, 0xF6)),
]

# Header
col_headers = ["产品", "竞争力", "用户量", "成立", "核心优势", "核心劣势", "定位"]
col_widths = [Inches(1.3), Inches(0.7), Inches(0.85), Inches(0.6), Inches(3.0), Inches(3.0), Inches(1.3)]
col_starts = [Inches(0.8)]
for w in col_widths[:-1]:
    col_starts.append(col_starts[-1] + w)

# Header row
for j, (hdr, cs, cw) in enumerate(zip(col_headers, col_starts, col_widths)):
    add_rect(slide, cs, Inches(1.2), cw, Inches(0.45), PRIMARY)
    add_textbox(slide, cs + Inches(0.08), Inches(1.22), cw - Inches(0.16), Inches(0.4),
                hdr, font_size=10, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

# Data rows
for i, comp in enumerate(competitors):
    y = Inches(1.7 + i * 1.25)
    bg_color = WHITE if i % 2 == 0 else RGBColor(0xF0, 0xF3, 0xF8)
    for j, (val, cs, cw) in enumerate(zip(comp, col_starts, col_widths)):
        add_rect(slide, cs, y, cw, Inches(1.15), bg_color)
        clr = comp[-1] if j == 0 else DARK
        bld = True if j <= 1 else False
        fs = 13 if j == 0 else (10 if j >= 3 else 11)
        add_textbox(slide, cs + Inches(0.1), y + Inches(0.08), cw - Inches(0.2), Inches(1.0),
                    val, font_size=fs, color=clr, bold=bld)

# Strategic gap callout
add_rect(slide, Inches(0.8), Inches(6.85), Inches(11.7), Inches(0.45), RGBColor(0xFF, 0xF3, 0xE0))
add_textbox(slide, Inches(1.0), Inches(6.9), Inches(11.3), Inches(0.35),
            "★ 战略空白点：\"强工具 × 强社交\"交叉地带目前无强势产品占据 —— 这是本产品的核心切入点",
            font_size=11, color=ACCENT, bold=True)

# ══════════════════════════════════════════════════════════════════
# SLIDE 8: Competitive Positioning Map
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "竞争定位图谱", 8)

# Draw 2x2 matrix using shapes
matrix_left = Inches(1.5)
matrix_top = Inches(1.5)
matrix_w = Inches(5.5)
matrix_h = Inches(5.5)
center_x = matrix_left + matrix_w / 2
center_y = matrix_top + matrix_h / 2

# Axes
add_rect(slide, center_x - Inches(0.005), matrix_top, Inches(0.01), matrix_h, DARK)  # vertical
add_rect(slide, matrix_left, center_y - Inches(0.005), matrix_w, Inches(0.01), DARK)  # horizontal

# Quadrant backgrounds (subtle)
add_rect(slide, matrix_left, matrix_top, matrix_w / 2, matrix_h / 2, RGBColor(0xE8, 0xF0, 0xFE))  # top-left
add_rect(slide, center_x, matrix_top, matrix_w / 2, matrix_h / 2, RGBColor(0xE8, 0xF5, 0xEA))  # top-right
add_rect(slide, matrix_left, center_y, matrix_w / 2, matrix_h / 2, RGBColor(0xFE, 0xEE, 0xE2))  # bottom-left
add_rect(slide, center_x, center_y, matrix_w / 2, matrix_h / 2, RGBColor(0xFD, 0xFD, 0xE2))  # bottom-right

# Axis labels
add_textbox(slide, Inches(4.2), Inches(7.1), Inches(2.5), Inches(0.3),
            "社交互动强度 →", font_size=12, color=GRAY, bold=True, alignment=PP_ALIGN.LEFT)
add_textbox(slide, Inches(0.15), Inches(3.8), Inches(1.2), Inches(0.3),
            "← 成分科学深度 →", font_size=10, color=GRAY, bold=True, alignment=PP_ALIGN.CENTER)
# Rotate would need advanced XML manipulation, skip
add_textbox(slide, Inches(0.3), Inches(1.3), Inches(1.0), Inches(0.4),
            "成分科学\n深  度", font_size=9, color=GRAY, bold=True, alignment=PP_ALIGN.CENTER)

# Quadrant labels
add_textbox(slide, Inches(1.7), Inches(1.5), Inches(2.0), Inches(0.3),
            "高工具 · 弱社交", font_size=9, color=GRAY)
add_textbox(slide, Inches(5.0), Inches(1.5), Inches(2.0), Inches(0.3),
            "高工具 · 强社交 ★", font_size=9, color=SECONDARY, bold=True)
add_textbox(slide, Inches(5.0), Inches(6.9), Inches(2.0), Inches(0.3),
            "弱工具 · 强社交", font_size=9, color=GRAY)

# Position competitors as bubbles
positions = [
    ("美丽修行", Inches(3.4), Inches(2.8), 0.4, PRIMARY),
    ("透明标签", Inches(3.8), Inches(2.3), 0.35, SECONDARY),
    ("CosDNA", Inches(2.2), Inches(3.3), 0.3, GRAY),
    ("小红书", Inches(5.6), Inches(4.0), 0.5, ACCENT),
    ("★ 我们", Inches(5.2), Inches(2.5), 0.55, RED_ACCENT),
]
for name, x, y, sz, clr in positions:
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, Inches(sz), Inches(sz))
    circle.fill.solid()
    if name == "★ 我们":
        circle.fill.fore_color.rgb = RED_ACCENT
        circle.line.color.rgb = RED_ACCENT
        circle.line.width = Pt(2)
    else:
        circle.fill.fore_color.rgb = clr
        circle.line.fill.background()
    add_textbox(slide, x - Inches(0.3), y + Inches(sz) + Inches(0.02), Inches(sz + 0.6), Inches(0.3),
                name, font_size=9, color=DARK, bold=(name == "★ 我们"), alignment=PP_ALIGN.CENTER)

# Right side: key insights
add_multiline_textbox(slide, Inches(7.5), Inches(1.5), Inches(5.3), Inches(5.5), [
    ("定位解读", 16, DARK, True),
    ("", 6, DARK, False),
    ("当前市场格局：", 12, ACCENT, True),
    ("", 4, DARK, False),
    ("● 左上象限（美丽修行、透明标签）：", 11, DARK, True),
    ("  成分科学性强，但社交/社区功能薄弱，", 10, GRAY, False),
    ("  用户\"查完就走\"，停留时间和用户关系链不足", 10, GRAY, False),
    ("", 6, DARK, False),
    ("● 右下象限（小红书）：", 11, DARK, True),
    ("  社交互动最强，UGC内容最丰富，", 10, GRAY, False),
    ("  但结构化成分数据不足，科学权威性偏弱", 10, GRAY, False),
    ("", 6, DARK, False),
    ("● 右上象限（★ 目标定位）：", 11, SECONDARY, True),
    ("  以成分科学为信任锚点 + 社交互动为留存抓手", 10, SECONDARY, False),
    ("  目前无强势产品占据，为明确蓝海", 10, SECONDARY, False),
    ("", 8, DARK, False),
    ("⚠ 最危险跨界威胁：小红书", 11, RED_ACCENT, True),
    ("  若其强化结构化成分数据+AI推荐，", 10, GRAY, False),
    ("  将形成降维打击。防御策略：做深不做广", 10, GRAY, False),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 9: SECTION - RISK
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "03", "产品风险分析",
                    "10项风险矩阵识别 · 致命/严重/中等三级评级 · 应对策略体系")

# ══════════════════════════════════════════════════════════════════
# SLIDE 10: Risk Matrix
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "风险矩阵总览 (Risk Matrix)", 10)

risks = [
    ("R1", "法律合规风险", "成分评分被诉/\n认定医疗建议", "中高", "极高", "🔴 致命"),
    ("R2", "公信力风险", "商业化后\n用户质疑公正性", "中", "极高", "🔴 致命"),
    ("R3", "数据准确度风险", "配方更新频繁\n数据过时错误", "高", "中高", "🟠 严重"),
    ("R4", "巨头挤压风险", "小红书/天猫\n内嵌成分查询", "中", "高", "🟠 严重"),
    ("R5", "AI推荐偏误", "AI幻觉导致\n错误护肤建议", "中高", "中高", "🟠 严重"),
    ("R7", "用户隐私风险", "皮肤照片属于\n敏感个人信息", "中", "高", "🟠 严重"),
    ("R6", "冷启动风险", "社区内容\n从零积累难", "高", "中", "🟡 中等"),
    ("R8", "品牌抵制风险", "负面评价\n引品牌报复", "中", "中高", "🟡 中等"),
    ("R9", "技术演进风险", "AI技术迭代\n研发投入贬值", "中", "中", "🟡 中等"),
    ("R10", "国际化风险", "海外数据库\n合规挑战", "低", "中", "🟢 一般"),
]
risk_colors_list = [RED_ACCENT, RED_ACCENT, ACCENT, ACCENT, ACCENT, ACCENT,
                    YELLOW_ACC, YELLOW_ACC, YELLOW_ACC, SECONDARY]

# Table header
risk_data_cols = [Inches(0.45), Inches(1.7), Inches(2.2), Inches(0.8), Inches(0.8), Inches(1.2)]
risk_resp_col = Inches(4.5)
risk_data_starts = [Inches(0.4)]
for w in risk_data_cols[:-1]:
    risk_data_starts.append(risk_data_starts[-1] + w)
risk_resp_start = risk_data_starts[-1] + risk_data_cols[-1]
risk_hdrs = ["编号", "风险类别", "风险描述", "概率", "影响", "风险等级", "关键应对策略"]

# Header for risk data columns
for j, (hdr, cs, cw) in enumerate(zip(risk_hdrs[:6], risk_data_starts, risk_data_cols)):
    add_rect(slide, cs, Inches(1.15), cw, Inches(0.4), PRIMARY)
    add_textbox(slide, cs + Inches(0.05), Inches(1.17), cw - Inches(0.1), Inches(0.35),
                hdr, font_size=9, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
# Header for response column
add_rect(slide, risk_resp_start, Inches(1.15), risk_resp_col, Inches(0.4), PRIMARY)
add_textbox(slide, risk_resp_start + Inches(0.05), Inches(1.17), risk_resp_col - Inches(0.1), Inches(0.35),
            risk_hdrs[6], font_size=9, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

responses = [
    "专家背书 + 免责声明\n+ 评分方法论透明化",
    "广告与评分严格分离\n+ 算法公开透明\n+ 用户信任委员会",
    "用户纠错激励 + 自动\n更新爬虫 + 数据鲜度标注",
    "做深不做广 + 垂直\n体验壁垒 + 用户关系链",
    "\"AI建议仅供参考\"\n标注 + 人工抽检\n+ 用户反馈机制",
    "端侧AI推理不上传\n原始照片 + PIA评估\n+ 定期等保测评",
    "PGC先行带动UGC\n+ 种子用户邀请制\n+ KOL合作引入",
    "评分科学透明 + 品牌\n申诉通道 + 法务储备",
    "拥抱成熟大模型API\n减少自研依赖\n+ 敏捷迭代",
    "聚焦中国市场\n待规模化后再考虑\n海外扩展",
]

for i, (risk, resp) in enumerate(zip(risks, responses)):
    y = Inches(1.6 + i * 0.55)
    bg = WHITE if i % 2 == 0 else RGBColor(0xF8, 0xF8, 0xFC)
    risk_clr = risk_colors_list[i]
    for j, (val, cs, cw) in enumerate(zip(risk, risk_data_starts, risk_data_cols)):
        add_rect(slide, cs, y, cw, Inches(0.5), bg)
        clr = risk_clr if j == 5 else DARK
        fs = 9 if j > 1 else 10
        bld = True if j in [0, 5] else False
        add_textbox(slide, cs + Inches(0.06), y + Inches(0.04), cw - Inches(0.12), Inches(0.44),
                    val, font_size=fs, color=clr, bold=bld, alignment=PP_ALIGN.CENTER if j <= 5 else PP_ALIGN.LEFT)
    # Response column
    add_rect(slide, risk_resp_start, y, risk_resp_col, Inches(0.5), bg)
    add_textbox(slide, risk_resp_start + Inches(0.1), y + Inches(0.04), risk_resp_col - Inches(0.2), Inches(0.44),
                resp, font_size=8, color=DARK)

# Risk summary footer
add_rect(slide, Inches(0.4), Inches(7.05), Inches(12.5), Inches(0.18), RED_ACCENT)
add_textbox(slide, Inches(0.6), Inches(7.02), Inches(12.0), Inches(0.25),
            "P0 立即行动：外聘化妆品法规法律顾问 + 确定成分评分方法论并获专家背书 + 端侧AI推理隐私保护方案",
            font_size=9, color=WHITE, bold=True)

# ══════════════════════════════════════════════════════════════════
# SLIDE 11: SECTION - PROFIT MODEL
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "04", "产品盈利模式设计",
                    "五大收入引擎 · 三阶段变现路径 · 对标美丽修行/Yuka · ARPU提升策略")

# ══════════════════════════════════════════════════════════════════
# SLIDE 12: Revenue Model Overview
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "五大收入引擎全景", 12)

# Pie chart: Revenue mix (mature stage projection)
chart_data = CategoryChartData()
chart_data.categories = ['B端品牌广告', 'C端电商导购', 'C端VIP订阅', 'B端数据服务', '自有品牌/DTC']
chart_data.add_series('收入占比 (%)', [30, 20, 18, 17, 15])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(5.5), Inches(3.8),
          XL_CHART_TYPE.PIE, chart_data, "成熟期收入结构预测（第36个月+）")

# Revenue model cards on the right
revenue_cards = [
    ("B端品牌广告", "开屏/信息流/品牌专区/成分故事营销", "成熟期月收 20-60万", PRIMARY),
    ("B端数据服务/SaaS", "消费者洞察报告/产品开发情报/API接口", "成熟期月收 10-30万", SECONDARY),
    ("C端电商导购", "天猫CPS 3-15% / 抖音分销 5-20%", "成熟期月收 10-40万", ACCENT),
    ("C端VIP会员订阅", "标准¥19.9/月 | 高级AI顾问¥39.9/月", "成熟期月收 15-50万", RGBColor(0x8B, 0x5C, 0xF6)),
    ("自有品牌/DTC定制", "AI定制配方/平台甄选/数据反向定制", "远期月收 100-500万+", RED_ACCENT),
]
for i, (title, desc, projection, clr) in enumerate(revenue_cards):
    y = Inches(1.2 + i * 1.1)
    add_rect(slide, Inches(6.8), y, Inches(6.0), Inches(0.95), WHITE)
    add_rect(slide, Inches(6.8), y, Inches(0.05), Inches(0.95), clr)
    add_textbox(slide, Inches(7.1), y + Inches(0.06), Inches(3.0), Inches(0.3),
                title, font_size=13, color=clr, bold=True)
    add_textbox(slide, Inches(7.1), y + Inches(0.38), Inches(5.4), Inches(0.25),
                desc, font_size=9, color=DARK)
    add_textbox(slide, Inches(7.1), y + Inches(0.65), Inches(5.4), Inches(0.25),
                projection, font_size=9, color=GRAY)

# Core principle bar
add_rect(slide, Inches(0.8), Inches(5.4), Inches(11.7), Inches(1.8), RGBColor(0xFD, 0xF2, 0xE9))
add_multiline_textbox(slide, Inches(1.2), Inches(5.5), Inches(11.0), Inches(1.6), [
    ("商业化的核心原则", 14, ACCENT, True),
    ("", 5, DARK, False),
    ("❶ 广告与评分永不交叉 —— 公信力的底线    ❷ 先做大C端信任，再做B端变现 —— 顺序不可颠倒", 11, DARK, False),
    ("❸ 透明化所有商业合作 —— 广告位明确标注\"广告\"    ❹ 给用户选择权 —— 会员可关闭广告", 11, DARK, False),
    ("❺ 永不卖原始用户数据 —— 只卖聚合匿名化洞察报告", 11, DARK, False),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 13: Revenue Forecast Chart
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "分阶段收入预测（3年）", 13)

# Line chart: Revenue forecast (3 scenarios)
chart_data = CategoryChartData()
stages = ['第1年\n(积累期)', '第2年\n(初步变现)', '第3年\n(规模变现)']
chart_data.categories = stages
chart_data.add_series('保守 (万元)', [20, 200, 750])
chart_data.add_series('中性 (万元)', [60, 450, 1500])
chart_data.add_series('乐观 (万元)', [120, 900, 3500])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(7.5), Inches(3.5),
          XL_CHART_TYPE.LINE_MARKERS, chart_data, "年收入预测（万元，三场景模型）")

# Stage detail cards
stage_cards = [
    ("积累期 0-12月", "核心收入来源：无/极少\n月收入 0-3万\n年收入 0-36万\n\n目标：DAU 5,000-10,000\n产品打磨、种子用户", PRIMARY),
    ("初步变现 12-24月", "核心收入来源：品牌广告+电商导购\n月收入 16-60万\n年收入 192-720万\n\n目标：DAU 20,000-60,000\n跑通商业模式", SECONDARY),
    ("规模变现 24-36月", "核心收入来源：广告+数据+导购+会员\n月收入 50-180万\n年收入 600-2,160万\n\n目标：DAU 100,000-350,000\n探索自有品牌", ACCENT),
]
for i, (title, desc, clr) in enumerate(stage_cards):
    x = Inches(0.8 + i * 4.1)
    add_rect(slide, x, Inches(5.0), Inches(3.85), Inches(2.25), WHITE)
    add_rect(slide, x, Inches(5.0), Inches(3.85), Inches(0.45), clr)
    add_textbox(slide, x + Inches(0.15), Inches(5.05), Inches(3.55), Inches(0.35),
                title, font_size=13, color=WHITE, bold=True)
    add_textbox(slide, x + Inches(0.2), Inches(5.55), Inches(3.45), Inches(1.6),
                desc, font_size=10, color=DARK)

# Footnote
add_textbox(slide, Inches(0.8), Inches(7.1), Inches(6.0), Inches(0.3),
            "对标参考：美丽修行收入六年增长近9倍。第3年月收入100-300万是可达中性目标。",
            font_size=9, color=GRAY)

# ══════════════════════════════════════════════════════════════════
# SLIDE 14: SECTION - COST
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "05", "成本构成与成本预估",
                    "4种实施路径 · 模块级功能拆解 · 年度运营成本 · 24个月总投入测算")

# ══════════════════════════════════════════════════════════════════
# SLIDE 15: Development Cost Breakdown
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "开发成本拆解与实施路径对比", 15)

# Chart: Development cost by approach
chart_data = CategoryChartData()
chart_data.categories = ['个人独立开发', '小型工作室外包', '专业开发公司', '自建团队']
chart_data.add_series('最低 (万元)', [3, 12, 35, 50])
chart_data.add_series('最高 (万元)', [10, 30, 80, 150])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(5.8), Inches(2.8),
          XL_CHART_TYPE.COLUMN_CLUSTERED, chart_data, "按实施路径的开发成本范围（万元）")

# Module cost breakdown on right
add_multiline_textbox(slide, Inches(7.0), Inches(1.2), Inches(5.8), Inches(2.8), [
    ("核心功能模块开发成本（小型工作室参考）", 13, DARK, True),
    ("", 6, DARK, False),
    ("  AI拍照测肤           ¥5-12万", 10, DARK, False),
    ("  成分数据库            ¥3-6万", 10, DARK, False),
    ("  AI推荐引擎            ¥3-8万", 10, DARK, False),
    ("  UI/UX设计             ¥3-6万", 10, DARK, False),
    ("  社区基础功能           ¥3-7万", 10, DARK, False),
    ("  成分解析引擎           ¥2-5万", 10, DARK, False),
    ("  条码/OCR扫描           ¥2-4万", 10, DARK, False),
    ("  后端架构+管理后台       ¥4-10万", 10, DARK, False),
    ("  用户系统+搜索+测试      ¥4-10万", 10, DARK, False),
    ("  ─────────────────", 8, GRAY, False),
    ("  MVP裁剪版合计          ¥12-25万", 12, SECONDARY, True),
    ("  中等复杂度合计          ¥29-68万", 12, PRIMARY, True),
])

# Annual operating cost chart
chart_data2 = CategoryChartData()
chart_data2.categories = ['云服务/AI推理', '技术团队', '运营团队', '市场推广', '数据维护', '合规/法务', '办公/其他']
chart_data2.add_series('节俭模式 (万/年)', [5, 0, 0, 8, 4, 3, 1])
chart_data2.add_series('标准模式 (万/年)', [18, 54, 36, 65, 15, 8, 10])
chart_data2.add_series('激进模式 (万/年)', [42, 138, 108, 200, 30, 18, 25])

add_chart(slide, Inches(0.8), Inches(4.3), Inches(11.7), Inches(2.95),
          XL_CHART_TYPE.COLUMN_CLUSTERED, chart_data2, "年度运营成本对比（万元/年，三种模式）")

# ══════════════════════════════════════════════════════════════════
# SLIDE 16: Total Investment Projection
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "24个月总投入测算与云成本详解", 16)

# Stacked bar: Total 24-month investment
chart_data = CategoryChartData()
chart_data.categories = ['一人公司', '精益创业', '标准创业', '资本驱动']
chart_data.add_series('开发成本 (万元)', [7, 20, 58, 100])
chart_data.add_series('24个月运营 (万元)', [22, 75, 160, 300])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(5.5), Inches(3.2),
          XL_CHART_TYPE.COLUMN_STACKED, chart_data, "24个月总投资（万元，按实施模式）")

# Total labels
totals = [("¥16-40万", PRIMARY), ("¥112-225万", SECONDARY), ("¥277-480万", ACCENT), ("¥450-950万", RED_ACCENT)]
for i, (val, clr) in enumerate(totals):
    add_textbox(slide, Inches(1.4 + i * 1.55), Inches(4.3), Inches(1.4), Inches(0.3),
                val, font_size=11, color=clr, bold=True, alignment=PP_ALIGN.CENTER)

# AI/Cloud cost detail on right
add_multiline_textbox(slide, Inches(6.8), Inches(1.2), Inches(5.8), Inches(3.5), [
    ("云服务/AI推理成本详解（DAU 5万规模）", 13, DARK, True),
    ("", 6, DARK, False),
    ("服务项                                月成本(元)        年成本(万元)", 10, GRAY, True),
    ("云服务器(ECS/RDS/Redis)      2,000-8,000        2.4-9.6", 10, DARK, False),
    ("CDN/OSS(图片/静态资源)        1,000-3,000        1.2-3.6", 10, DARK, False),
    ("大模型API(成分解读/推荐)      3,000-15,000      3.6-18", 10, DARK, False),
    ("OCR识别(成分表/条码)           1,500-6,000        1.8-7.2", 10, DARK, False),
    ("AI测肤(图像推理)                 7,500-30,000      9-36", 10, DARK, False),
    ("", 6, DARK, False),
    ("合计(中位值)                     15,000-62,000/月   18-74万/年", 12, SECONDARY, True),
])

# Cost optimization tips
add_multiline_textbox(slide, Inches(0.8), Inches(4.9), Inches(11.7), Inches(2.3), [
    ("成本优化五大策略", 14, DARK, True),
    ("", 6, DARK, False),
    ("❶ 高频查询使用缓存 → 减少API调用量 50%+    ❷ AI测肤优先端侧推理(CoreML/TFLite) → 零服务端成本", 11, DARK, False),
    ("❸ 国产大模型(DeepSeek/Qwen)API → 价格仅GPT-4的1/10，中文能力更强", 11, DARK, False),
    ("❹ 自建成分数据库 → 大幅降低外部API依赖    ❺ 跨平台开发(Flutter) → 相比原生开发节省约30%", 11, DARK, False),
    ("", 5, DARK, False),
    ("重要提醒：第一版报告中MVP开发成本估算偏高（¥47-88万），本版基于2025年中国开发市场实际报价重新校准。", 10, RED_ACCENT, True),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 17: SECTION - ONE PERSON COMPANY
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "06", "一人公司可行性分析",
                    "MVP启动策略 · AI赋能9大场景 · 推荐技术栈全栈 · 6阶段时间线 · 国际案例启示")

# ══════════════════════════════════════════════════════════════════
# SLIDE 18: One-Person Company Feasibility
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "一人公司可行性评估与AI赋能场景", 18)

# Feasibility matrix
criteria_data = [
    ("技术实现", "✅ 可行", "AI工具链降低门槛", SECONDARY),
    ("内容运营", "⚠️ 挑战", "UGC冷启动工作量大", YELLOW_ACC),
    ("数据维护", "⚠️ 挑战", "持续更新重体力活", YELLOW_ACC),
    ("商业化", "✅ 可行", "广告联盟+CPS自动化", SECONDARY),
    ("法务合规", "⚠️ 需外包", "化妆品法规专业性强", YELLOW_ACC),
    ("竞争应对", "❌ 困难", "难以抗衡团队作战", RED_ACCENT),
    ("综合判断", "✅ 有条件可行", "需战略聚焦+AI加持", PRIMARY),
]
for i, (dim, verdict, note, clr) in enumerate(criteria_data):
    y = Inches(1.25 + i * 0.43)
    bg = WHITE if i < 6 else RGBColor(0xE8, 0xF0, 0xFE)
    add_rect(slide, Inches(0.8), y, Inches(5.5), Inches(0.38), bg)
    add_textbox(slide, Inches(0.9), y + Inches(0.04), Inches(1.3), Inches(0.3),
                dim, font_size=10, color=DARK, bold=True)
    add_textbox(slide, Inches(2.2), y + Inches(0.04), Inches(1.5), Inches(0.3),
                verdict, font_size=10, color=clr, bold=True)
    add_textbox(slide, Inches(3.7), y + Inches(0.04), Inches(2.5), Inches(0.3),
                note, font_size=9, color=GRAY)

# AI empowerment scenarios on right
add_multiline_textbox(slide, Inches(6.8), Inches(1.2), Inches(5.8), Inches(5.8), [
    ("AI赋能一人公司的9大场景", 14, DARK, True),
    ("", 6, DARK, False),
    ("  🖥️ 前端开发: Cursor/Copilot/Cline → 3-5×效率提升", 10, DARK, False),
    ("  🖥️ 后端开发: AI + Supabase/Firebase BaaS → 3-5×", 10, DARK, False),
    ("  🎨 UI设计: Midjourney/DALL·E + Figma AI → 5-10×", 10, DARK, False),
    ("  📊 成分数据: LLM批量解析+结构化 → 10-20×", 10, DARK, False),
    ("  ✍️ 科普内容: LLM生成初稿+人工审核 → 5-10×", 10, DARK, False),
    ("  💬 用户客服: AI客服处理80%常见问题 → 5×", 10, DARK, False),
    ("  📈 数据分析: LLM+自然语言查数据库 → 3-5×", 10, DARK, False),
    ("  📱 营销文案: LLM生成各平台定制版本 → 5-8×", 10, DARK, False),
    ("  🔍 竞品监控: AI爬虫+自动摘要 → 10×", 10, DARK, False),
    ("", 8, DARK, False),
    ("推荐技术栈（一人全栈方案）", 13, SECONDARY, True),
    ("", 5, DARK, False),
    ("  前端: Flutter (一套代码iOS+Android+Web)", 10, DARK, False),
    ("  后端: Supabase/Firebase (BaaS免运维)", 10, DARK, False),
    ("  AI: DeepSeek/Qwen API (¥0.001/1K tokens)", 10, DARK, False),
    ("  测肤: Google ML Kit / Apple Vision (端侧推理)", 10, DARK, False),
    ("  OCR: 百度OCR / 腾讯OCR", 10, DARK, False),
    ("  部署: Vercel / 阿里云ECS (按量付费)", 10, DARK, False),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 19: One-Person Timeline & Cases
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "一人公司时间线与国际案例", 19)

# Timeline
timeline_steps = [
    ("M1-M2", "核心开发", "数据库搭建\n+查询功能", PRIMARY),
    ("M2-M3", "MVP开发", "扫码+用户\n系统+UI", SECONDARY),
    ("M3-M4", "内测", "50-100名\n种子用户", ACCENT),
    ("M4-M5", "发布", "App Store\n上架", RGBColor(0x8B, 0x5C, 0xF6)),
    ("M5-M8", "迭代", "数据驱动\n快速优化", PRIMARY),
    ("M8-M12", "增长实验", "内容营销\n测试获客", SECONDARY),
    ("M12+", "初步变现", "广告+CPS\n覆盖成本", ACCENT),
]
for i, (period, phase, desc, clr) in enumerate(timeline_steps):
    x = Inches(0.8 + i * 1.75)
    # Connector line
    if i < len(timeline_steps) - 1:
        add_rect(slide, x + Inches(1.2), Inches(1.75), Inches(0.55), Inches(0.03), clr)
    # Node circle
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.35), Inches(1.4), Inches(0.5), Inches(0.5))
    circle.fill.solid()
    circle.fill.fore_color.rgb = clr
    circle.line.fill.background()
    add_textbox(slide, x + Inches(0.35), Inches(1.48), Inches(0.5), Inches(0.35),
                str(i+1), font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    # Labels
    add_textbox(slide, x, Inches(2.0), Inches(1.2), Inches(0.3),
                period, font_size=9, color=clr, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, x, Inches(2.25), Inches(1.2), Inches(0.25),
                phase, font_size=11, color=DARK, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, x, Inches(2.5), Inches(1.2), Inches(0.5),
                desc, font_size=8, color=GRAY, alignment=PP_ALIGN.CENTER)

# International case studies
case_cards = [
    ("Glamnetic", "Ann McFerran", "洛杉矶公寓个人创业\n$5,000万/年收入 · 零VC\n社群先行(30K粉才发布)", PRIMARY),
    ("Clear", "Ahana Banerjee", "在校学生 · 零商业经验\n$1,900万估值 · 两年\n痘痘肌社区细分切入", SECONDARY),
    ("Undefined Beauty", "Dorian Morris", "个人创业 · 零融资\nTarget/Ulta货架上架\n10年行业经验 + 自有资金", ACCENT),
]
for i, (name, founder, desc, clr) in enumerate(case_cards):
    x = Inches(0.8 + i * 4.1)
    add_rect(slide, x, Inches(3.4), Inches(3.85), Inches(1.8), WHITE)
    add_rect(slide, x, Inches(3.4), Inches(3.85), Inches(0.05), clr)
    add_textbox(slide, x + Inches(0.2), Inches(3.55), Inches(3.45), Inches(0.3),
                name, font_size=16, color=clr, bold=True)
    add_textbox(slide, x + Inches(0.2), Inches(3.85), Inches(3.45), Inches(0.25),
                f"创始人：{founder}", font_size=10, color=GRAY)
    add_textbox(slide, x + Inches(0.2), Inches(4.1), Inches(3.45), Inches(1.0),
                desc, font_size=10, color=DARK)

# Key takeaways
add_rect(slide, Inches(0.8), Inches(5.5), Inches(11.7), Inches(1.7), WHITE)
add_multiline_textbox(slide, Inches(1.2), Inches(5.6), Inches(11.0), Inches(1.5), [
    ("一人公司成功的三大共同要素", 14, DARK, True),
    ("", 6, DARK, False),
    ("1️⃣ 个人痛点驱动 → 产品有真实需求根基（而非凭空想象）", 11, DARK, False),
    ("2️⃣ 社群先行 → 在发布产品前先建立目标用户社群（30K粉后再发布是经典策略）", 11, DARK, False),
    ("3️⃣ 极致资本效率 → 零VC或极少融资做到规模化收入，保持独立性和控制权", 11, DARK, False),
    ("", 5, DARK, False),
    ("最大陷阱：范围蔓延(Scope Creep) + 完美主义 → MVP永远发不出来。记住：完成 > 完美。", 10, RED_ACCENT, True),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 20: SECTION - MARKET PROSPECT
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "07", "产品市场前景预测",
                    "TAM/SAM/SOM三层测算 · 3年用户增长模型 · 全链路价值延伸")

# ══════════════════════════════════════════════════════════════════
# SLIDE 21: Market Sizing & User Growth
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "市场规模测算与用户增长模型", 21)

# TAM/SAM/SOM funnel visualization
funnel_data = [
    ("TAM 总可触达市场", "2.35亿潜在用户", "中国护肤品消费者4亿+ × 成分关注者58.8%", Inches(10.5), PRIMARY),
    ("SAM 可服务市场", "约7,000万用户", "有主动查询成分行为、使用过类似APP的人群", Inches(7.5), SECONDARY),
    ("SOM 可获得市场", "70万~350万用户", "新品3年内实际可获取（保守1%~乐观5%）", Inches(4.5), ACCENT),
]
y_start = Inches(1.3)
for i, (title, scale, desc, width, clr) in enumerate(funnel_data):
    y = y_start + i * Inches(1.1)
    x_center = Inches(6.66)
    x = x_center - width / 2
    shape = add_rect(slide, x, y, width, Inches(0.9), clr)
    add_textbox(slide, x + Inches(0.2), y + Inches(0.08), width - Inches(0.4), Inches(0.35),
                f"{title}: {scale}", font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, x + Inches(0.2), y + Inches(0.48), width - Inches(0.4), Inches(0.3),
                desc, font_size=9, color=RGBColor(0xD0, 0xD8, 0xE8), alignment=PP_ALIGN.CENTER)

# User growth projection chart
chart_data = CategoryChartData()
timepoints = ['第6月', '第12月', '第18月', '第24月', '第36月']
chart_data.categories = timepoints
chart_data.add_series('保守 DAU', [2000, 8000, 20000, 45000, 100000])
chart_data.add_series('中性 DAU', [5000, 20000, 60000, 150000, 350000])
chart_data.add_series('乐观 DAU', [10000, 50000, 150000, 400000, 1000000])

add_chart(slide, Inches(0.8), Inches(4.1), Inches(7.5), Inches(3.1),
          XL_CHART_TYPE.LINE_MARKERS, chart_data, "用户增长预测 — DAU（日活跃用户）三场景模型")

# Key assumptions on right
add_multiline_textbox(slide, Inches(8.8), Inches(4.2), Inches(4.0), Inches(3.0), [
    ("关键增长假设", 13, DARK, True),
    ("", 6, DARK, False),
    ("年自然增长率（口碑）: 50%-100%", 10, DARK, False),
    ("年度投放Campaign: 1-2次", 10, DARK, False),
    ("主要获客渠道：", 10, DARK, True),
    ("  · 小红书KOL合作（精准度高）", 10, DARK, False),
    ("  · 应用商店ASO（自然量）", 10, DARK, False),
    ("  · 微信私域裂变（成本最低）", 10, DARK, False),
    ("  · 美妆社群/KOC（信任背书强）", 10, DARK, False),
    ("", 6, DARK, False),
    ("对标参考：", 10, DARK, True),
    ("美丽修行 ~8年 → 4,000万+注册", 10, GRAY, False),
    ("新品AI原生体验有望加速增长", 10, GRAY, False),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 22: SECTION - DIFFERENTIATION
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "08", "产品差异化方向建议",
                    "\"成分社交图谱\"核心定位 · 6大差异化方向 · 优先级排序 · 功能设计")

# ══════════════════════════════════════════════════════════════════
# SLIDE 23: Differentiation Strategy
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "六大差异化方向与优先级", 23)

# 6 differentiation cards
diff_cards = [
    ("P0", "成分社交图谱", "基于成分偏好的关系链\n成分匹配好友推荐\n护肤方案一键复制", "成分圈子\n肤质匹配", PRIMARY),
    ("P0", "独立公信力品牌", "从不卖榜到不卖焦虑\n评分透明可追溯\n品牌合作全标注", "科学理性\n不制造焦虑", SECONDARY),
    ("P1", "AI护肤搭子", "对话式护肤顾问\n持续追踪优化\n季节性提醒", "陪伴式\n非报告式", ACCENT),
    ("P1", "成分透明度革命", "浓度可视化\n配方逻辑解读\n产品冲突检测\n平替成分分析", "浓度+配方\n+平替", RGBColor(0x8B, 0x5C, 0xF6)),
    ("P2", "轻社区·重连接", "去KOL化 · 平等推荐\n以肤质为组织逻辑\n真实性激励", "反小红书式\n内容策略", RGBColor(0x17, 0xA5, 0x89)),
    ("P2", "数据飞轮", "使用打卡 → 成分-效果关联\n→ AI推荐精准 → 更多反馈", "正向循环\n长期壁垒", RED_ACCENT),
]
for i, (priority, name, desc, tagline, clr) in enumerate(diff_cards):
    col = i % 3
    row = i // 3
    x = Inches(0.8 + col * 4.1)
    y = Inches(1.2 + row * 2.95)
    add_rect(slide, x, y, Inches(3.85), Inches(2.7), WHITE)
    add_rect(slide, x, y, Inches(3.85), Inches(0.06), clr)
    # Priority badge
    badge = add_rect(slide, x + Inches(0.15), y + Inches(0.2), Inches(0.55), Inches(0.3), clr)
    add_textbox(slide, x + Inches(0.15), y + Inches(0.21), Inches(0.55), Inches(0.28),
                priority, font_size=11, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, x + Inches(0.85), y + Inches(0.18), Inches(2.8), Inches(0.35),
                name, font_size=15, color=clr, bold=True)
    add_textbox(slide, x + Inches(0.2), y + Inches(0.7), Inches(3.45), Inches(0.25),
                f"「{tagline}」", font_size=9, color=GRAY)
    add_textbox(slide, x + Inches(0.2), y + Inches(1.05), Inches(3.45), Inches(1.45),
                desc, font_size=10, color=DARK)

# ══════════════════════════════════════════════════════════════════
# SLIDE 24: SECTION - ACTION PLAN
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_section_header(slide, "09", "结论与行动建议",
                    "三阶段路线图 · 融资节点 · 关键里程碑 · 立即行动三步")

# ══════════════════════════════════════════════════════════════════
# SLIDE 25: Roadmap & Milestones
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "分阶段行动路线图", 25)

phases = [
    {
        "title": "第一阶段：产品市场验证（0-6个月）",
        "budget": "¥15-38万",
        "color": PRIMARY,
        "items": [
            "成分数据库MVP（1-3万产品入库）",
            "核心功能开发（查询+扫码+用户系统）",
            "成分评分方法论设计+专家背书",
            "法律合规框架搭建（外聘法务）",
            "种子用户招募（目标500-1,000人）",
        ],
        "kpi": "注册≥1,000 / 次日留存≥35% / NPS≥50",
    },
    {
        "title": "第二阶段：增长验证（6-18个月）",
        "budget": "¥23-59万",
        "color": SECONDARY,
        "items": [
            "社区基础功能上线（笔记+圈子）",
            "AI护肤搭子V1.0（对话式推荐）",
            "KOL合作（10-20位中腰部达人）",
            "电商导购功能（CPS跳转）",
            "数据更新体系自动化",
        ],
        "kpi": "DAU≥10,000 / 注册≥50,000 / 月收入覆盖运营成本30%",
    },
    {
        "title": "第三阶段：规模化（18-36个月）",
        "budget": "¥200-500万/年",
        "color": ACCENT,
        "items": [
            "团队扩充至5-8人（技术+运营+商务）",
            "品牌广告系统上线",
            "VIP会员订阅系统上线",
            "自有品牌/DTC探索（可选）",
            "A轮融资（3,000-5,000万）",
        ],
        "kpi": "DAU≥50,000 / 商业模式完全验证 / 月收入≥50万",
    },
]
for i, phase in enumerate(phases):
    x = Inches(0.4 + i * 4.25)
    add_rect(slide, x, Inches(1.2), Inches(4.0), Inches(6.0), WHITE)
    add_rect(slide, x, Inches(1.2), Inches(4.0), Inches(0.5), phase["color"])
    add_textbox(slide, x + Inches(0.2), Inches(1.25), Inches(3.6), Inches(0.4),
                phase["title"], font_size=14, color=WHITE, bold=True)
    # Budget tag
    add_rect(slide, x + Inches(2.2), Inches(1.28), Inches(1.6), Inches(0.38), RGBColor(0xFF, 0xFF, 0xFF,))
    # Semi-transparent not easily done, use lighter shade
    add_textbox(slide, x + Inches(2.3), Inches(1.3), Inches(1.4), Inches(0.35),
                phase["budget"], font_size=10, color=phase["color"], bold=True, alignment=PP_ALIGN.CENTER)
    # Items
    for j, item in enumerate(phase["items"]):
        add_textbox(slide, x + Inches(0.25), Inches(1.9 + j * 0.55), Inches(3.5), Inches(0.45),
                    f"☐  {item}", font_size=10, color=DARK)
    # KPI bar
    kpi_y = Inches(5.5)
    add_rect(slide, x, kpi_y, Inches(4.0), Inches(1.5), RGBColor(0xE8, 0xF0, 0xFE))
    add_textbox(slide, x + Inches(0.2), kpi_y + Inches(0.1), Inches(3.6), Inches(0.3),
                "核心指标", font_size=11, color=phase["color"], bold=True)
    add_textbox(slide, x + Inches(0.2), kpi_y + Inches(0.45), Inches(3.6), Inches(0.9),
                phase["kpi"], font_size=10, color=DARK)

# ══════════════════════════════════════════════════════════════════
# SLIDE 26: Funding & Next Steps
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
make_content_slide(slide, "融资建议与立即行动", 26)

# Funding table as chart
chart_data = CategoryChartData()
chart_data.categories = ['自有资金/朋友', '天使轮', 'A轮']
chart_data.add_series('融资金额 (万元)', [35, 550, 4000])
chart_data.add_series('出让股份 (%)', [0, 12.5, 17.5])

add_chart(slide, Inches(0.8), Inches(1.2), Inches(6.5), Inches(3.3),
          XL_CHART_TYPE.COLUMN_CLUSTERED, chart_data, "融资节奏建议")

# Funding details
funding_data = [
    ("自有资金/朋友", "启动阶段", "¥20-50万", "0%", "MVP开发"),
    ("天使轮", "DAU 5,000+ 验证", "¥300-800万", "10%-15%", "18个月Runway + 团队 + 推广"),
    ("A轮", "DAU 50,000+ 变现", "¥3,000-5,000万", "15%-20%", "规模化增长 + 团队扩张 + AI研发"),
]
for i, (round_name, trigger, amount, equity, use) in enumerate(funding_data):
    y = Inches(1.3 + i * 0.9)
    add_rect(slide, Inches(7.8), y, Inches(5.0), Inches(0.78), WHITE)
    add_rect(slide, Inches(7.8), y, Inches(0.05), Inches(0.78), CHART_COLORS[i])
    add_textbox(slide, Inches(8.1), y + Inches(0.05), Inches(1.8), Inches(0.3),
                round_name, font_size=13, color=CHART_COLORS[i], bold=True)
    add_textbox(slide, Inches(8.1), y + Inches(0.42), Inches(4.4), Inches(0.3),
                f"触发条件: {trigger}  |  金额: {amount}  |  股权: {equity}  |  用途: {use}",
                font_size=9, color=DARK)

# Immediate actions
add_rect(slide, Inches(0.8), Inches(4.8), Inches(11.7), Inches(2.5), WHITE)
add_rect(slide, Inches(0.8), Inches(4.8), Inches(0.06), Inches(2.5), ACCENT)
add_multiline_textbox(slide, Inches(1.2), Inches(4.9), Inches(11.0), Inches(2.3), [
    ("🚀 立即可以开始做的三件事", 16, DARK, True),
    ("", 8, DARK, False),
    ("1️⃣  下载并深度使用所有竞品APP（美丽修行、透明标签、Yuka、Think Dirty、Incidecoder）", 12, DARK, False),
    ("     记录体验优缺点，撰写竞品分析笔记。这将在后续产品设计中提供第一手参考。", 10, GRAY, False),
    ("", 6, DARK, False),
    ("2️⃣  搭建最小成分数据库（先从100个热门产品手工录入开始，验证数据结构的合理性）", 12, DARK, False),
    ("     理解成分数据的结构化难度，为后续自动化方案提供真实需求输入。", 10, GRAY, False),
    ("", 6, DARK, False),
    ("3️⃣  在目标用户社群（小红书/微信群/豆瓣）做需求调研，用5-10个问题验证核心假设：", 12, DARK, False),
    ("     \"你是否需要基于成分的社交推荐？\"\"现有APP最大的不满是什么？\"\"你愿意为AI护肤顾问付费吗？\"", 10, GRAY, False),
])

# ══════════════════════════════════════════════════════════════════
# SLIDE 27: CLOSING
# ══════════════════════════════════════════════════════════════════
slide = add_blank_slide()
add_bg(slide, DARK)
add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.08), PRIMARY)
add_rect(slide, Inches(0), Inches(7.42), Inches(13.333), Inches(0.08), PRIMARY)

add_textbox(slide, Inches(1.5), Inches(2.3), Inches(10.3), Inches(0.8),
            "感谢阅读", font_size=42, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_rect(slide, Inches(5.8), Inches(3.2), Inches(1.7), Inches(0.03), ACCENT)

add_multiline_textbox(slide, Inches(2.5), Inches(3.6), Inches(8.3), Inches(2.5), [
    ("核心结论回顾", 18, ACCENT, True, PP_ALIGN.CENTER),
    ("", 10, DARK, False, PP_ALIGN.CENTER),
    ("市场可行 · 差异化空间充分 · 商业模式可验证 · 成本可控 · 风险可管理", 14, RGBColor(0xB0, 0xC4, 0xDE), False, PP_ALIGN.CENTER),
    ("", 12, DARK, False, PP_ALIGN.CENTER),
    ("\"不做又一个美丽修行，做成分党的朋友圈\"", 16, WHITE, True, PP_ALIGN.CENTER),
    ("", 12, DARK, False, PP_ALIGN.CENTER),
    ("—— 以成分科学为信任锚点，以社交互动为留存抓手 ——", 12, GRAY, False, PP_ALIGN.CENTER),
], font_name="Microsoft YaHei")

add_textbox(slide, Inches(1.5), Inches(6.5), Inches(10.3), Inches(0.4),
            "化妆品成分推荐与分享互动平台 · 深度调研分析报告 V2.0 · 2026年6月 · 内部参考",
            font_size=10, color=GRAY, alignment=PP_ALIGN.CENTER)

# ── SAVE ────────────────────────────────────────────────────────
prs.save(OUTPUT)
print(f"PPT saved to: {OUTPUT}")
print(f"   Total slides: {len(prs.slides)}")
