from __future__ import annotations

from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor as PptColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PptInches, Pt as PptPt


ROOT = Path(__file__).resolve().parents[1]
THESIS_MD = ROOT / "docs" / "thesis.md"
OUT_DIR = ROOT / "docs" / "deliverables"


def set_chinese_font(run, name: str = "宋体", size: int | None = None, bold: bool | None = None,
                     color: tuple[int, int, int] | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def set_paragraph_format(paragraph, first_line_indent: bool = False,
                         line_spacing: float = 1.5, space_after: int = 0) -> None:
    paragraph.paragraph_format.line_spacing = line_spacing
    paragraph.paragraph_format.space_after = Pt(space_after)
    if first_line_indent:
        paragraph.paragraph_format.first_line_indent = Pt(24)


def add_page_number(document: Document) -> None:
    section = document.sections[0]
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    set_chinese_font(run, size=10)
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


def add_cover(document: Document, title: str) -> None:
    for _ in range(4):
        document.add_paragraph()
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("本科毕业设计（论文）")
    set_chinese_font(run, "黑体", 28, True, (0, 0, 0))
    paragraph.paragraph_format.space_after = Pt(36)

    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(title)
    set_chinese_font(run, "黑体", 22, True, (0, 0, 0))
    paragraph.paragraph_format.space_after = Pt(28)

    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("专业：计算机科学与技术")
    set_chinese_font(run, "宋体", 14, False, (0, 0, 0))
    paragraph.paragraph_format.space_after = Pt(10)

    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("技术方向：数据分析与可视化")
    set_chinese_font(run, "宋体", 14, False, (0, 0, 0))
    document.add_page_break()


def markdown_table_to_docx(document: Document, rows: list[str]) -> None:
    parsed = []
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if cells and not all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells):
            parsed.append(cells)
    if not parsed:
        return
    table = document.add_table(rows=len(parsed), cols=len(parsed[0]))
    table.style = "Table Grid"
    table.autofit = True
    for row_index, row in enumerate(parsed):
        for col_index, value in enumerate(row):
            if col_index >= len(table.rows[row_index].cells):
                continue
            cell = table.rows[row_index].cells[col_index]
            cell.text = ""
            paragraph = cell.paragraphs[0]
            run = paragraph.add_run(value)
            set_chinese_font(run, "宋体", 10.5, row_index == 0, (0, 0, 0))
            paragraph.paragraph_format.line_spacing = 1.15
    document.add_paragraph()


def create_thesis_docx() -> None:
    text = THESIS_MD.read_text(encoding="utf-8")
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)

    styles = document.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    styles["Normal"].font.size = Pt(12)

    for level, size in ((1, 16), (2, 15), (3, 14)):
        style = styles[f"Heading {level}"]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)

    add_cover(document, "基于Python的高校就业数据可视化分析系统")
    add_page_number(document)

    lines = text.splitlines()
    table_buffer: list[str] = []
    for line in lines:
        if line.strip().startswith("|"):
            table_buffer.append(line)
            continue
        if table_buffer:
            markdown_table_to_docx(document, table_buffer)
            table_buffer = []

        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("### "):
            paragraph = document.add_heading(stripped[4:], level=3)
            paragraph.paragraph_format.space_before = Pt(10)
            paragraph.paragraph_format.space_after = Pt(6)
        elif stripped.startswith("## "):
            paragraph = document.add_heading(stripped[3:], level=2)
            paragraph.paragraph_format.space_before = Pt(14)
            paragraph.paragraph_format.space_after = Pt(8)
        elif stripped.startswith("# "):
            continue
        else:
            paragraph = document.add_paragraph(stripped)
            set_paragraph_format(paragraph, first_line_indent=True, line_spacing=1.5, space_after=6)
            for run in paragraph.runs:
                set_chinese_font(run, "宋体", 12)

    if table_buffer:
        markdown_table_to_docx(document, table_buffer)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    output = OUT_DIR / "基于Python的高校就业数据可视化分析系统毕业论文.docx"
    document.save(output)
    print(f"论文已生成：{output}")


DARK = PptColor(12, 31, 42)
PANEL = PptColor(21, 46, 61)
ACCENT = PptColor(95, 217, 208)
BLUE = PptColor(97, 164, 255)
LIGHT = PptColor(233, 246, 248)
MUTED = PptColor(142, 169, 180)


def add_dark_slide(prs: Presentation) -> Presentation:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = DARK
    return slide


def add_title(slide, text: str, subtitle: str = "") -> None:
    box = slide.shapes.add_textbox(PptInches(0.55), PptInches(0.34), PptInches(9.0), PptInches(0.75))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = PptPt(30)
    p.font.bold = True
    p.font.color.rgb = LIGHT
    p.font.name = "Microsoft YaHei"
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = PptPt(13)
        p2.font.color.rgb = MUTED
        p2.font.name = "Microsoft YaHei"


def add_bullets(slide, left: float, top: float, width: float, height: float,
                items: list[str], title: str | None = None) -> None:
    box = slide.shapes.add_textbox(PptInches(left), PptInches(top), PptInches(width), PptInches(height))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    start = 0
    if title:
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = PptPt(17)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT
        p0.font.name = "Microsoft YaHei"
        start = 1
    for index, item in enumerate(items, start=start):
        p = tf.paragraphs[index] if index < len(tf.paragraphs) else tf.add_paragraph()
        p.text = item
        p.font.size = PptPt(13)
        p.font.color.rgb = LIGHT
        p.font.name = "Microsoft YaHei"
        p.space_after = PptPt(6)


def add_panel(slide, left: float, top: float, width: float, height: float,
              fill: PptColor | None = None) -> None:
    shape = slide.shapes.add_shape(1, PptInches(left), PptInches(top), PptInches(width), PptInches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill or PANEL
    shape.line.color.rgb = ACCENT
    shape.line.width = PptPt(0.75)
    shape.shadow.inherit = False


def add_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def create_pptx() -> None:
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)

    slide = add_dark_slide(prs)
    panel = slide.shapes.add_shape(1, PptInches(0.8), PptInches(2.1), PptInches(11.73), PptInches(2.4))
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = ACCENT
    tf = panel.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "基于Python的高校就业数据可视化分析系统"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = PptPt(40)
    p.font.bold = True
    p.font.color.rgb = LIGHT
    p.font.name = "Microsoft YaHei"
    p2 = tf.add_paragraph()
    p2.text = "Python · Flask · ECharts · 数据清洗 · 可视化大屏"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = PptPt(18)
    p2.font.color.rgb = ACCENT
    p2.font.name = "Microsoft YaHei"
    add_notes(slide, "介绍项目名称、技术栈和演示重点：完整数据处理闭环、多维度可视化与运行验证。")

    slides = [
        ("汇报内容", ["研究背景与意义", "研究现状与问题", "研究内容与技术路线", "系统需求与可行性", "系统设计与实现", "系统测试与总结"]),
    ]
    for title, items in slides:
        slide = add_dark_slide(prs)
        add_title(slide, title)
        add_bullets(slide, 1.0, 1.6, 11.0, 5.0, items, title=None)
        add_notes(slide, "按答辩顺序简要说明汇报逻辑，控制在30秒内。")

    slide = add_dark_slide(prs)
    add_title(slide, "研究背景与意义", "从分散表格到系统化数据分析")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "毕业生规模扩大，就业结果受专业、学历、地区、企业类型影响明显。",
        "传统Excel人工统计存在口径不统一、清洗滞后、分析维度少的问题。",
        "Python和Flask适合快速构建轻量数据分析系统。",
    ], title="背景")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "统一数据口径，降低重复统计成本。",
        "多维分析支撑专业建设和就业指导。",
        "可视化大屏提升结果表达与汇报效率。",
    ], title="意义")
    add_notes(slide, "强调真实痛点：数据分散、清洗费时、静态图表难以动态筛选。")

    slide = add_dark_slide(prs)
    add_title(slide, "研究现状与问题", "已有实践与本课题切入点")
    add_bullets(slide, 0.7, 1.5, 11.8, 5.2, [
        "国外：多采用毕业生追踪、BI工具和统计模型，但定制成本较高。",
        "国内：就业系统偏登记管理，二次分析和可视化展示不足。",
        "常见问题：人工清洗、总体指标多、动态筛选少、导出能力弱。",
        "本课题：构建导入、清洗、查询、分析、可视化、导出的轻量闭环。",
    ], title=None)
    add_notes(slide, "说明选题依据，突出与已有系统的差异是数据治理和可视化闭环。")

    slide = add_dark_slide(prs)
    add_title(slide, "研究内容与技术路线", "一条从原始数据到可视化结论的链路")
    add_bullets(slide, 0.7, 1.5, 6.2, 4.8, [
        "需求分析与业务流程设计。",
        "数据库和数据结构设计。",
        "数据清洗规则与统计分析方法。",
        "Web接口与前端可视化开发。",
        "功能测试和运行验证。",
    ], title="研究内容")
    add_bullets(slide, 7.2, 1.5, 5.5, 4.8, [
        "CSV/Excel导入 → 自动清洗 → 数据入库。",
        "筛选条件 → SQL聚合 → JSON接口。",
        "ECharts渲染大屏与图表。",
        "分页查询与结果导出。",
    ], title="技术路线")
    add_notes(slide, "说明系统不是单页图表，而是完整数据处理和交互分析系统。")

    slide = add_dark_slide(prs)
    add_title(slide, "关键技术与选型", "成熟开源技术组合")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "Python：数据处理能力强，生态成熟。",
        "Flask：轻量灵活，便于分层与扩展。",
        "SQLAlchemy：ORM查询，降低SQL注入风险。",
    ], title="后端技术")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "Pandas：读取CSV/Excel并执行清洗。",
        "ECharts：柱状图、饼图、折线图、地图等。",
        "SQLite：零安装运行，可迁移MySQL。",
    ], title="数据处理与前端")
    add_notes(slide, "解释为什么用Flask而不是Django：系统规模适中，需要轻量可测试。")

    slide = add_dark_slide(prs)
    add_title(slide, "系统功能需求", "七个核心功能")
    add_bullets(slide, 0.7, 1.5, 11.8, 5.2, [
        "就业数据录入与导入：支持CSV、XLSX、XLS。",
        "自动数据清洗：缺失、重复、非法值和异常薪资处理。",
        "数据查询与筛选：关键词加多条件组合。",
        "统计分析：总览指标、专业、地区、企业、年份、性别。",
        "可视化大屏：指标卡片和六类核心图表。",
        "数据导出：当前筛选结果导出CSV或Excel。",
    ], title=None)
    add_notes(slide, "对应毕设要求逐条说明，强调功能覆盖完整。")

    slide = add_dark_slide(prs)
    add_title(slide, "非功能需求与可行性", "可用、稳定、可维护")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "易用性：浏览器访问，操作反馈清晰。",
        "响应性：异步加载和分页查询。",
        "安全性：限制上传格式，ORM查询。",
    ], title="非功能需求")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "技术可行：开源技术成熟。",
        "经济可行：免费运行，普通电脑可用。",
        "操作可行：模拟数据支持快速演示。",
    ], title="可行性分析")
    add_notes(slide, "答辩时可补充后续要增加登录和权限控制。")

    slide = add_dark_slide(prs)
    add_title(slide, "系统总体架构", "四层分离设计")
    boxes = [
        ("表示层", "HTML/CSS/JS + ECharts", 1.0),
        ("控制层", "Flask路由 + Blueprint", 4.5),
        ("服务层", "数据清洗 + 统计分析", 8.0),
        ("数据层", "SQLAlchemy + SQLite/MySQL", 11.5),
    ]
    for title, desc, left in boxes:
        add_panel(slide, left, 2.4, 2.8, 1.6)
        box = slide.shapes.add_textbox(PptInches(left + 0.15), PptInches(2.6), PptInches(2.5), PptInches(1.2))
        tf = box.text_frame
        tf.clear()
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = PptPt(18)
        p.font.bold = True
        p.font.color.rgb = ACCENT
        p.font.name = "Microsoft YaHei"
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = PptPt(11)
        p2.font.color.rgb = LIGHT
        p2.font.name = "Microsoft YaHei"
    add_notes(slide, "解释分层优点：路由、业务、数据访问解耦，便于测试和维护。")

    slide = add_dark_slide(prs)
    add_title(slide, "数据库设计", "employment_records 核心表")
    add_bullets(slide, 0.7, 1.5, 6.2, 5.2, [
        "学号唯一索引，防止重复导入。",
        "专业、学历、省份、年份、状态建立索引。",
        "薪资用于统计已就业记录的收入水平。",
        "岗位对口字段用于计算对口率。",
        "数据来源支持追溯导入文件。",
    ], title="字段设计")
    rows = [
        ["字段", "含义"],
        ["student_no", "学号，唯一"],
        ["major / education", "专业与学历"],
        ["graduation_year", "毕业年份"],
        ["salary", "月薪，待就业为0"],
        ["province / city", "就业地区"],
        ["company_type", "企业类型"],
        ["relevance_rate", "对口率"],
    ]
    table_shape = slide.shapes.add_table(len(rows), 2, PptInches(7.0), PptInches(1.6), PptInches(5.5), PptInches(4.5)).table
    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            cell = table_shape.cell(row_index, col_index)
            cell.text = value
            cell.text_frame.paragraphs[0].font.size = PptPt(12)
            cell.text_frame.paragraphs[0].font.color.rgb = LIGHT
            cell.text_frame.paragraphs[0].font.name = "Microsoft YaHei"
    add_notes(slide, "说明索引和唯一约束的作用，体现数据质量意识。")

    slide = add_dark_slide(prs)
    add_title(slide, "数据清洗与分析流程", "保证分析口径一致")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "字段校验：检查15个必填字段。",
        "基础清洗：去空格、删缺失、删重复学号。",
        "类型转换：年份、薪资、对口率。",
        "异常处理：薪资超限标记，待就业归零。",
    ], title="自动清洗")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "就业率 = 已就业 / 总数。",
        "平均薪资只统计已就业记录。",
        "对口率只统计已就业记录。",
        "所有图表共用同一筛选条件。",
    ], title="统计口径")
    add_notes(slide, "强调口径统一，这是分析系统可信度的关键。")

    slide = add_dark_slide(prs)
    add_title(slide, "导入与清洗模块实现", "从文件到可靠数据")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "接口：POST /api/import。",
        "支持UTF-8、GBK、GB18030编码。",
        "清洗后返回原始行数、有效行数、重复数、异常数。",
        "相同学号执行更新，避免重复入库。",
    ], title="数据导入")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "缺少必填字段直接拒绝导入。",
        "非法性别、学历、状态被剔除。",
        "毕业年份限制在2015-2030。",
        "清洗报告写入前端展示。",
    ], title="清洗规则")
    add_notes(slide, "结合代码中的clean_dataframe函数说明清洗阶段。")

    slide = add_dark_slide(prs)
    add_title(slide, "统计分析与可视化实现", "六类图表与数据大屏")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "各专业就业率：柱状图。",
        "各专业薪资分布：均值加极值。",
        "就业地区分布：中国地图热力。",
        "企业类型占比：环形饼图。",
    ], title="图表设计")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "对口率趋势：平滑折线图。",
        "男女就业差异：就业率与平均薪资对比。",
        "指标卡片展示总人数、就业率、薪资、对口率。",
        "筛选后自动刷新所有图表。",
    ], title="大屏交互")
    add_notes(slide, "这一页可以直接切换到系统大屏演示。")

    chart_slide = add_dark_slide(prs)
    add_title(chart_slide, "系统测试结果", "核心功能均通过验证")
    chart_data = CategoryChartData()
    chart_data.categories = ["初始化数据", "页面访问", "分析接口", "查询分页", "数据导出", "清洗测试"]
    chart_data.add_series("测试通过", (100, 100, 100, 100, 100, 100))
    chart_frame = chart_slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        PptInches(0.9), PptInches(1.7), PptInches(7.5), PptInches(4.5),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = False
    chart.plots[0].gap_width = 80
    chart.value_axis.maximum_scale = 110
    chart.value_axis.has_major_gridlines = False
    chart.category_axis.tick_labels.font.size = PptPt(10)
    chart.category_axis.tick_labels.font.color.rgb = MUTED
    chart.value_axis.tick_labels.font.size = PptPt(10)
    chart.value_axis.tick_labels.font.color.rgb = MUTED
    add_bullets(chart_slide, 8.8, 1.8, 3.7, 4.3, [
        "4项pytest测试通过。",
        "1500条数据成功导入。",
        "页面与API返回200。",
        "CSV/Excel可导出。",
    ], title="验证结论")
    add_notes(chart_slide, "如果评审老师问测试，说明测试覆盖清洗、分析、查询、导出。")

    slide = add_dark_slide(prs)
    add_title(slide, "总结与展望", "已完成工作与后续改进")
    add_bullets(slide, 0.7, 1.5, 5.8, 4.8, [
        "完成前后端一体化就业数据分析系统。",
        "实现导入、清洗、查询、分析、可视化、导出。",
        "完成数据库设计、接口测试和功能验证。",
    ], title="完成工作")
    add_bullets(slide, 7.0, 1.5, 5.8, 4.8, [
        "增加登录、角色权限和审批流程。",
        "接入真实数据并完善脱敏机制。",
        "引入就业预测和岗位匹配模型。",
    ], title="后续展望")
    add_notes(slide, "收尾强调系统可运行、可扩展，不要重复罗列所有细节。")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    output = OUT_DIR / "高校就业数据可视化分析系统答辩PPT.pptx"
    prs.save(output)
    print(f"PPT已生成：{output}")


if __name__ == "__main__":
    create_thesis_docx()
    create_pptx()
