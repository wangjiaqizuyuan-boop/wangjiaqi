from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


DESKTOP = Path.home() / "Desktop"
OUT_DIR = DESKTOP / "111"
TEMPLATE = DESKTOP / "课程报告格式模板.docx"
OUT = OUT_DIR / "course_report_filled.docx"


def set_run_font(run, font="宋体", size=10.5, bold=False, color=None):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def clear_document(doc):
    body = doc._body._element
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def add_paragraph(doc, text, first_line=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    if first_line:
        p.paragraph_format.first_line_indent = Pt(21)
    run = p.add_run(text)
    set_run_font(run, "宋体", 10.5)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    if level == 1:
        set_run_font(run, "黑体", 16, True, "1F3A5F")
    else:
        set_run_font(run, "黑体", 13.5, True, "2E5C88")
    return p


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, start=120, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in [("top", top), ("bottom", bottom), ("start", start), ("end", end)]:
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:color"), "D0D7E2")


def add_table(doc, rows, widths):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    for r_idx, row in enumerate(rows):
        for c_idx, text in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.width = Inches(widths[c_idx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if r_idx == 0:
                shade_cell(cell, "E8EEF8")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx != 1 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(text)
            set_run_font(run, "宋体", 9.5, r_idx == 0)
    return table


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    set_run_font(run, "宋体", 10)


def add_image(doc, path, caption):
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(6.0))
    add_caption(doc, caption)


def build():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document(TEMPLATE)
    clear_document(doc)

    section = doc.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.5

    header = section.header.paragraphs[0]
    header.text = "《人工智能基础》课程报告"
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in header.runs:
        set_run_font(run, "宋体", 9, False, "666666")
    footer = section.footer.paragraphs[0]
    footer.text = "基于人工智能体的大学生学习规划与课程任务管理系统设计与实现"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        set_run_font(run, "宋体", 9, False, "666666")

    # 封面
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("《人工智能基础》课程报告")
    set_run_font(run, "黑体", 22, True)
    for _ in range(3):
        doc.add_paragraph()
    cover = [
        ("题    目", "基于人工智能体的大学生学习规划与课程任务管理系统设计与实现"),
        ("项目形式", "个人作品"),
        ("院    系", "数据工程学院信息科学与技术系"),
        ("专业班级", "物联2501"),
        ("姓    名", "张某某"),
        ("学    号", "202516XXXX"),
    ]
    for label, value in cover:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(14)
        r1 = p.add_run(f"{label}    ")
        set_run_font(r1, "宋体", 15)
        r2 = p.add_run(value)
        set_run_font(r2, "宋体", 15, True)
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("2026年6月")
    set_run_font(run, "宋体", 14)
    doc.add_page_break()

    # 摘要
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("内容摘要")
    set_run_font(run, "黑体", 16, True)
    add_paragraph(
        doc,
        "本项目面向大学生学习任务多、截止时间紧、复习安排混乱和拖延风险高等问题，设计并实现了一个前后端分离的“大学生学习规划与课程任务管理 AI 智能体”系统。系统后端基于 FastAPI、Pandas、NumPy、Scikit-learn 和 Matplotlib，实现数据上传、数据预处理、随机森林模型训练、逾期风险预测、学习计划生成、智能建议输出和结果可视化；前端基于 React 与 Vite 构建中文网页界面，适合课程展示和答辩演示。项目通过 TaskParserAgent、PlannerAgent、RiskEvaluatorAgent、AdviceAgent 和 ReportAgent 五个智能体模块形成从任务数据到行动建议的闭环，完整体现“数据收集与准备、数据预处理、模型选择、模型训练、模型评估、结果可视化”的人工智能项目流程。需要说明的是，项目内置 demo 数据仅用于系统演示，不代表真实调研数据，正式提交时应替换为自行收集的数据。",
    )
    p = doc.add_paragraph()
    r = p.add_run("关键词：")
    set_run_font(r, "黑体", 10.5, True)
    r = p.add_run("人工智能体；学习规划；课程任务管理；随机森林；风险预测")
    set_run_font(r, "宋体", 10.5)
    doc.add_page_break()

    # 手动目录
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("目录")
    set_run_font(run, "黑体", 16, True)
    toc = [
        "1 项目背景.....................................................1",
        "2 需求分析.....................................................2",
        "3 人工智能体设计.................................................3",
        "4 数据收集与准备.................................................4",
        "5 数据预处理...................................................5",
        "6 模型选择.....................................................6",
        "7 模型训练与评估.................................................7",
        "8 系统功能实现..................................................8",
        "9 结果可视化...................................................10",
        "10 应用价值与推广前景............................................12",
        "11 总结与展望..................................................13",
    ]
    for item in toc:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run(item)
        set_run_font(r, "宋体", 11)
    doc.add_page_break()

    add_heading(doc, "团队任务分工表", 1)
    add_paragraph(doc, "本项目按个人作品方式完成，以下分工表用于说明课程项目实施过程中的主要工作内容。")
    add_table(
        doc,
        [
            ["成员", "任务分工", "工作量占比", "备注"],
            ["张某某", "需求分析、前后端开发、模型训练、可视化、报告撰写", "100%", "个人作品"],
        ],
        [1.1, 4.0, 1.2, 1.2],
    )
    doc.add_page_break()

    body_sections = [
        (
            "1 项目背景",
            [
                "随着高校课程体系和综合实践课程不断丰富，大学生在一个学期内通常需要同时面对课堂作业、实验报告、课程项目、论文写作、期末复习和资格考试准备等多类任务。不同任务之间的截止日期、难度、预计耗时和当前完成度存在明显差异，如果学生仅依靠普通待办清单记录事项，就很难准确判断哪些任务存在逾期风险，也难以及时把大任务拆解为每天可以执行的小计划。",
                "本项目以“大学生学习规划与课程任务管理”为应用场景，设计并实现一个基于人工智能体思想的 Web 系统。系统不是单纯的聊天机器人，而是围绕课程任务数据形成“感知数据、分析状态、预测风险、生成计划、反馈建议”的闭环。通过该系统，学生可以上传课程任务 CSV 数据，查看任务完成情况，训练逾期风险预测模型，获得学习计划和智能建议，并通过可视化图表了解课程压力与时间需求。",
            ],
        ),
        (
            "2 需求分析",
            [
                "从用户角度看，系统的核心用户是需要同时管理多门课程任务的大学生。用户希望系统能够导入自己的学习任务数据，并自动分析任务的紧急程度、完成进度和风险等级。输入数据包括学生编号、课程名称、任务名称、截止日期、预计耗时、任务难度、当前完成度、每日可用学习时间、任务类型、是否完成和逾期风险标签等字段。",
                "从课程项目要求看，系统必须体现完整的人工智能项目流程，即“数据收集与准备 → 数据预处理 → 模型选择 → 模型训练 → 模型评估 → 结果可视化”。因此，本项目采用前后端分离架构：后端负责数据处理、智能体逻辑、机器学习训练和图表生成；前端负责交互页面、结果展示和课程答辩演示。",
            ],
        ),
        (
            "3 人工智能体设计",
            [
                "本系统将学习规划任务拆分为多个具有明确职责的智能体模块。TaskParserAgent 负责读取用户上传的 CSV 或表单输入，检查字段是否完整，并对缺失字段给出提示；PlannerAgent 根据截止日期、预计耗时、完成度和每日可用学习时间生成每日学习计划；RiskEvaluatorAgent 根据剩余天数、预计耗时、完成度、每日可用时间和任务难度进行规则评估，同时调用机器学习模型预测逾期风险；AdviceAgent 根据风险等级输出学习建议、优先级提醒、复习策略、时间分配策略和任务拆解建议；ReportAgent 则负责汇总项目背景、技术流程、模型评估和结果分析。",
                "这种多智能体结构体现了人工智能体的基本思想。系统首先从任务数据中感知环境状态，然后通过规则和模型进行分析，再输出面向行动的计划与建议。与普通聊天机器人相比，本系统更强调任务驱动和结果闭环。",
            ],
        ),
    ]
    for title, paragraphs in body_sections:
        add_heading(doc, title, 1)
        for text in paragraphs:
            add_paragraph(doc, text)

    add_heading(doc, "3.1 智能体模块设计表", 2)
    add_table(
        doc,
        [
            ["模块", "主要职责", "对应文件"],
            ["任务解析智能体", "检查 CSV 字段、提示缺失项、统一任务格式", "task_parser_agent.py"],
            ["学习计划智能体", "根据截止日期、剩余工作量和可用时间生成每日计划", "planner_agent.py"],
            ["风险评估智能体", "结合规则评分和机器学习模型输出风险等级", "risk_evaluator_agent.py"],
            ["智能建议智能体", "生成优先级、复习策略、时间分配和任务拆解建议", "advice_agent.py"],
            ["报告智能体", "汇总项目背景、技术流程和评估结果说明", "report_agent.py"],
        ],
        [1.35, 3.6, 1.85],
    )

    more_sections = [
        (
            "4 数据收集与准备",
            [
                "系统在 backend/data 目录下提供 data_template.csv 和 learning_tasks_demo.csv 两个文件。data_template.csv 用于指导用户按照统一字段采集数据；learning_tasks_demo.csv 包含 25 条演示任务数据，用于课程答辩时快速展示完整功能流程。",
                "数据字段包括 student_id、course_name、task_name、deadline、estimated_hours、difficulty_level、completion_rate、daily_available_hours、task_type、actual_finished 和 overdue_risk。其中 difficulty_level 可取“低、中、高”，completion_rate 表示任务完成率，范围为 0 到 100。需要特别说明的是，demo 数据仅用于系统演示，不代表真实调研数据。",
            ],
        ),
        (
            "5 数据预处理",
            [
                "数据预处理阶段首先使用 Pandas 读取 CSV 文件，并检查字段完整性。如果用户上传的数据缺少必要字段，后端接口会返回错误提示。随后系统对 deadline 字段进行日期转换，并根据当前日期计算 days_remaining，即任务距离截止日期的剩余天数。",
                "数值字段 estimated_hours、completion_rate 和 daily_available_hours 会被转换为数值类型，并对缺失值和异常范围进行处理。difficulty_level 被编码为数值特征，其中低、中、高分别映射为 1、2、3；task_type 则根据当前数据中出现的任务类型进行类别编码。经过预处理后，原始学习任务数据被转化为可用于机器学习模型训练的特征矩阵。",
            ],
        ),
        (
            "6 模型选择",
            [
                "本项目选择 RandomForestClassifier 作为逾期风险预测模型。随机森林由多棵决策树组成，能够处理非线性关系和多特征组合，对中小规模结构化数据具有较好的适应性。与单棵决策树相比，随机森林可以降低单一决策路径造成的不稳定性。",
                "本项目的预测目标 overdue_risk 是二分类变量，因此模型任务属于监督学习中的二分类问题。模型输入特征包括 estimated_hours、difficulty_level_encoded、completion_rate、daily_available_hours、days_remaining 和 task_type_encoded。",
            ],
        ),
    ]
    for title, paragraphs in more_sections:
        add_heading(doc, title, 1)
        for text in paragraphs:
            add_paragraph(doc, text)

    add_heading(doc, "6.1 模型特征说明", 2)
    add_table(
        doc,
        [
            ["特征名称", "含义", "选择原因"],
            ["estimated_hours", "预计耗时", "反映任务规模和完成成本"],
            ["difficulty_level_encoded", "难度编码", "反映任务复杂度"],
            ["completion_rate", "当前完成率", "反映任务进度"],
            ["daily_available_hours", "每日可用学习时间", "反映学习资源"],
            ["days_remaining", "剩余天数", "反映截止压力"],
            ["task_type_encoded", "任务类型编码", "区分作业、实验、复习、项目等任务差异"],
        ],
        [1.8, 1.55, 3.35],
    )

    add_heading(doc, "7 模型训练与评估", 1)
    add_paragraph(doc, "模型训练流程封装在 backend/models/train_model.py 中。系统读取当前数据后，先执行清洗、日期处理、编码和特征构造，然后使用 train_test_split 划分训练集与测试集，再训练 RandomForestClassifier。训练完成后，模型会对全部任务生成 predicted_overdue_risk 和 risk_probability 两个字段，并将预测结果保存到 backend/outputs/predictions/prediction_results.csv。")
    add_paragraph(doc, "模型评估指标包括 accuracy、precision、recall、f1-score 和 classification report。由于本项目 demo 数据量只有 25 条，模型评估结果主要用于展示完整机器学习流程，不能代表真实场景下的最终性能。")
    add_table(
        doc,
        [
            ["指标", "demo 运行结果", "说明"],
            ["Accuracy", "1.0000", "整体预测正确率，demo 数据量较小，仅供演示"],
            ["Precision", "1.0000", "预测为高风险任务中的准确程度"],
            ["Recall", "1.0000", "真实高风险任务被识别出的比例"],
            ["F1-score", "1.0000", "综合 precision 和 recall 的指标"],
        ],
        [1.3, 1.5, 4.0],
    )

    add_heading(doc, "8 系统功能实现", 1)
    add_paragraph(doc, "系统采用前后端分离架构。后端使用 FastAPI 实现接口服务，主要接口包括 GET /、GET /api/demo-data、POST /api/upload-csv、POST /api/train-model、GET /api/charts、POST /api/generate-plan、POST /api/generate-advice 和 GET /api/risk-results。后端开启 CORS，使 React 前端可以正常请求接口；同时将 backend/outputs/charts 挂载为静态文件目录，方便前端展示 Matplotlib 生成的图表。")
    add_paragraph(doc, "前端使用 React + Vite 实现，页面语言为中文。页面包括顶部 Header、左侧 Sidebar、项目首页 Dashboard、数据上传、数据预览、模型训练、风险预测、学习计划、智能建议、结果可视化和项目流程等模块。")
    add_table(
        doc,
        [
            ["接口", "方法", "功能"],
            ["/", "GET", "返回项目基本信息"],
            ["/api/demo-data", "GET", "加载 demo 数据"],
            ["/api/upload-csv", "POST", "上传 CSV 并返回数据预览"],
            ["/api/train-model", "POST", "训练模型并返回评估指标和预测结果"],
            ["/api/charts", "GET", "生成并返回五类图表 URL"],
            ["/api/generate-plan", "POST", "根据任务生成每日学习计划"],
            ["/api/generate-advice", "POST", "根据风险等级生成智能建议"],
        ],
        [2.0, 1.0, 4.0],
    )

    screenshots = sorted(OUT_DIR.glob("微信图片_*.png"))
    image_map = [
        (0, "图1 系统首页 Dashboard：展示总任务数、高风险任务数、平均完成率和课程数"),
        (1, "图2 数据上传页面：支持加载 demo 数据和上传 CSV 文件"),
        (2, "图3 数据预览页面：以表格方式展示课程任务字段"),
        (3, "图4 模型训练页面：展示模型说明、训练按钮和评估指标"),
        (4, "图5 风险预测页面：按风险等级和优先级展示任务"),
        (5, "图6 学习计划页面：提供任务表单并生成每日学习安排"),
        (7, "图7 结果可视化页面：展示后端生成的 Matplotlib 图表"),
        (8, "图8 项目流程页面：展示 AI 项目的完整流程"),
    ]
    for idx, caption in image_map:
        if idx < len(screenshots):
            add_image(doc, screenshots[idx], caption)

    final_sections = [
        (
            "9 结果可视化",
            [
                "系统使用 Matplotlib 生成五类图表，并保存到 backend/outputs/charts 目录。第一类是各课程任务数量柱状图，用于观察不同课程任务分布；第二类是任务完成率分布图，用于分析当前任务完成进度；第三类是不同课程学习压力图，用剩余学习小时数衡量课程压力；第四类是逾期风险分布图，用于展示高风险与低风险任务的数量比例；第五类是每日学习时间需求图，用于帮助学生判断不同课程每天需要投入的学习时间。",
                "这些可视化结果能够让用户更直观地理解当前学习状态。与单纯的文本建议相比，图表可以帮助学生快速定位任务密集课程、高压力课程和需要优先处理的任务，从而提升学习计划的可解释性和可执行性。",
            ],
        ),
        (
            "10 应用价值与推广前景",
            [
                "本项目具有明确的应用价值。对学生而言，系统可以帮助其整理课程任务、识别高风险任务、合理安排每日学习时间，并减少拖延带来的学习压力。对教师和辅导员而言，类似系统可以扩展为学习过程管理和学业预警工具。",
                "在推广方面，系统后续可以接入课表、日历、学习打卡和课程平台数据，实现更准确的动态计划调整。AdviceAgent 当前使用规则模板生成建议，不依赖外部 API，保证课程演示稳定；未来可以预留大语言模型接口，在保护隐私的前提下生成更加自然、个性化和可解释的学习建议。",
            ],
        ),
        (
            "11 总结与展望",
            [
                "本项目完成了一个基于人工智能体的大学生学习规划与课程任务管理 Web 系统。系统能够读取课程任务数据，完成数据预处理和模型训练，预测逾期风险，生成学习计划和智能建议，并通过前端页面展示表格、指标和图表。项目在技术上使用 FastAPI、React、Vite、Pandas、NumPy、Scikit-learn 和 Matplotlib，符合课程对前后端分离、模型训练和可视化展示的要求。",
                "项目的不足主要在于 demo 数据规模较小，模型评估指标只能说明流程可运行，不能代表真实应用效果。未来可以从三个方向改进：第一，收集更多真实学习任务数据，提高模型可靠性；第二，加入用户历史学习行为和日历信息，实现动态计划调整；第三，接入可选的大语言模型 API，使建议生成更加自然，同时加入隐私保护和数据脱敏机制。",
            ],
        ),
    ]
    for title, paragraphs in final_sections:
        add_heading(doc, title, 1)
        for text in paragraphs:
            add_paragraph(doc, text)

    add_heading(doc, "参考资料", 1)
    refs = [
        "FastAPI 官方文档：用于后端接口设计与 CORS 配置。",
        "React 与 Vite 官方文档：用于前端单页应用构建。",
        "Scikit-learn 官方文档：用于 RandomForestClassifier 模型训练与评估。",
        "Pandas 与 Matplotlib 官方文档：用于数据处理和结果可视化。",
    ]
    for item in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.first_line_indent = Pt(-18)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(item)
        set_run_font(run, "宋体", 10.5)

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
