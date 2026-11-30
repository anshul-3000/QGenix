from __future__ import annotations

import io
from typing import Any
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, PageBreak, HRFlowable
)

from app.schemas.generation import ExportOptions
from app.services.domain_knowledge import (
    get_topic_domain, get_short_answer_data, get_descriptive_data
)


def _escape(text: Any) -> str:
    """Safely escape XML characters in user inputs for ReportLab Paragraphs."""
    if text is None:
        return ""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _format_credits(raw_credits: str | None) -> str:
    """Format credits cleanly, omitting placeholder text or empty values."""
    if not raw_credits:
        return ""
    c = str(raw_credits).strip()
    if c.lower() in ("none", "n/a", "not applicable", "-", "3/4/5 credits", "credits", "no credits"):
        return ""
    if c.isdigit():
        return f"{c} Credits"
    if not c.lower().endswith("credits"):
        return f"{c} Credits"
    return c


def _has_branch(course_work: str | None, branch: str | None) -> bool:
    """Determine whether branch/department is applicable and specified."""
    if not branch or not branch.strip():
        return False
    b = branch.strip().lower()
    if b in ("none", "n/a", "not applicable", "-", "no branch", "general"):
        return False
    cw = (course_work or "").strip().lower().replace(" ", "").replace(".", "")
    # Courses where branches/departments are not applicable
    non_branch_prefixes = ("bba", "bca", "mba", "mca", "bcom", "ba", "llb", "bed", "bsc")
    if any(cw.startswith(p) for p in non_branch_prefixes):
        return False
    return True


def _make_roll_no_table(digits: int = 10) -> Table:
    """Build the university roll number boxes [ ][ ][ ]..."""
    boxes = Table([[""] * digits], colWidths=[0.17 * inch] * digits, rowHeights=[0.21 * inch])
    boxes.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.75, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    return boxes


def _extract_pool_questions(session: Any, options: ExportOptions) -> tuple[str, str, str, str, str, str, list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract metadata and organize available session questions into short and descriptive pools."""
    latest_gen = next(reversed(session.generations.values()), {}) if session.generations else {}
    subject = options.subject_name or latest_gen.get('subject') or 'Computer Science and Engineering'
    subject_code = options.subject_code or 'BCS 101'
    course_work = options.course_work or 'B.Tech.'
    branch = options.branch if options.branch is not None else ('Computer Science and Engineering' if _has_branch(course_work, 'CSE') else '')
    semester = options.semester or 'Even Semester 2026-2027'
    session_year = options.academic_session or '2026-2027'

    session_questions = list(session.questions or [])

    short_pool: list[dict[str, Any]] = []
    desc_pool: list[dict[str, Any]] = []

    for q in session_questions:
        q_type = q.get('question_type', '')
        if q_type in ('short_answer', 'mcq', 'true_false', 'multiple_select'):
            short_pool.append(q)
        else:
            desc_pool.append(q)

    # If pools are insufficient, generate domain-grounded questions from known topics
    topics_list = []
    if latest_gen.get('topics'):
        topics_list = [t.get('name') for t in latest_gen.get('topics') if t.get('name')]
    if not topics_list:
        topics_list = ['Exception', 'Multithreading', 'Turtle', 'Csv', 'Inheritance', 'Pillow', 'Polymorphism', 'Socket']

    subtopics_map = {
        'Exception': ['Exception handling', 'Error types', 'Recovery mechanisms'],
        'Multithreading': ['Thread creation', 'Concurrency', 'Synchronization'],
        'Turtle': ['Turtle commands', 'Graphical drawing', 'Color control'],
        'Csv': ['Data reading', 'Data writing', 'Missing values'],
        'Inheritance': ['Class hierarchy', 'Method overriding', 'Polymorphism'],
        'Pillow': ['Image opening', 'Image manipulation', 'Image saving'],
        'Polymorphism': ['Operator overloading', 'Method overriding', 'Interface'],
        'Socket': ['Connection setup', 'Data transmission', 'Connection closing'],
    }

    fill_idx = 0
    while len(short_pool) < 12:
        top = topics_list[fill_idx % len(topics_list)]
        subs = subtopics_map.get(top, ['Core principles'])
        sub = subs[(fill_idx // len(topics_list)) % len(subs)]
        dom = get_topic_domain(top, sub, subject)
        q_text, ans, _ = get_short_answer_data(dom, top, sub, subject, fill_idx)
        short_pool.append({
            'question': q_text,
            'answer': ans,
            'topic': top,
            'subtopic': sub,
            'question_type': 'short_answer'
        })
        fill_idx += 1

    fill_idx = 0
    while len(desc_pool) < 16:
        top = topics_list[fill_idx % len(topics_list)]
        subs = subtopics_map.get(top, ['Core principles'])
        sub = subs[(fill_idx // len(topics_list)) % len(subs)]
        dom = get_topic_domain(top, sub, subject)
        q_text, m_ans, _, _ = get_descriptive_data(dom, top, sub, subject, fill_idx)
        desc_pool.append({
            'question': q_text,
            'answer': m_ans,
            'model_answer': m_ans,
            'topic': top,
            'subtopic': sub,
            'question_type': 'descriptive'
        })
        fill_idx += 1

    return subject, subject_code, course_work, branch, semester, session_year, short_pool, desc_pool


def generate_major_exam_pdf(session: Any, options: ExportOptions) -> io.BytesIO:
    """
    Generate University Major Examination Paper matching the OBE tabular format:
    Roll No boxes, Course Work, Branch, Year, Semester, Time (3 Hr.), Max Marks (50),
    Table with columns: Q. No., Questions, Marks, CO, BL, PO, PI Code.
    """
    (
        subject, subject_code, course_work, branch, semester, session_year, short_pool, desc_pool
    ) = _extract_pool_questions(session, options)

    credits_label = options.credits or '3/4/5 Credits'
    year_label = options.year or 'II'

    styles = getSampleStyleSheet()

    # Custom styles
    cell_q_style = ParagraphStyle(
        'MajorQCell',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11.5,
        alignment=TA_LEFT,
    )
    cell_meta_style = ParagraphStyle(
        'MajorMetaCell',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        alignment=TA_CENTER,
    )
    cell_bold_style = ParagraphStyle(
        'MajorMetaBold',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )
    sec_header_style = ParagraphStyle(
        'MajorSecHeader',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        fontName='Helvetica-Bold',
    )
    header_title_style = ParagraphStyle(
        'MajorHeaderTitle',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )
    header_sub_style = ParagraphStyle(
        'MajorHeaderSub',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13,
        alignment=TA_CENTER,
    )

    story = []

    # 1. Top Bar: Sub Code on Left, Roll No on Right
    roll_box_table = Table(
        [[Paragraph("<b>Roll No.</b>", styles['Normal']), _make_roll_no_table(10)]],
        colWidths=[0.65 * inch, 1.85 * inch],
    )
    roll_box_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    top_row = Table(
        [[
            Paragraph(f"<b>Sub Code:</b> {subject_code}", styles['Normal']),
            roll_box_table
        ]],
        colWidths=[4.2 * inch, 2.9 * inch],
    )
    top_row.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(top_row)
    story.append(Spacer(1, 0.06 * inch))

    # 2. Institutional / Degree Header Block
    clean_cw = _escape((course_work or "Course").strip())
    clean_cr = _format_credits(options.credits)
    course_header_str = f"<b>{clean_cw} ({_escape(clean_cr)})</b>" if clean_cr else f"<b>{clean_cw}</b>"
    story.append(Paragraph(course_header_str, header_title_style))

    if _has_branch(course_work, branch):
        story.append(Paragraph(f"<b>Branch:</b> {_escape(branch.strip())}", header_sub_style))

    clean_year = (year_label or "").strip()
    clean_sem = (semester or "").strip()
    if clean_year and clean_sem:
        story.append(Paragraph(
            f"<b>Year:</b> {_escape(clean_year)} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <b>Semester:</b> {_escape(clean_sem)}",
            header_sub_style
        ))
    elif clean_year:
        story.append(Paragraph(f"<b>Year:</b> {_escape(clean_year)}", header_sub_style))
    elif clean_sem:
        story.append(Paragraph(f"<b>Semester:</b> {_escape(clean_sem)}", header_sub_style))

    clean_sub = _escape((subject or "General").strip())
    story.append(Paragraph(f"<b>Subject Name: {clean_sub}</b>", header_title_style))
    story.append(Spacer(1, 0.06 * inch))

    # 3. Time & Max Marks Bar
    time_marks_row = Table(
        [[
            Paragraph("<b>Time: 3 Hr.</b>", styles['Normal']),
            Paragraph("<b>Max Marks: 50</b>", ParagraphStyle('RightBold', parent=styles['Normal'], alignment=TA_RIGHT, fontName='Helvetica-Bold'))
        ]],
        colWidths=[3.55 * inch, 3.55 * inch],
    )
    time_marks_row.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 1),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
    ]))
    story.append(time_marks_row)
    story.append(Paragraph("<b>Note: Attempt All questions.</b>", styles['Normal']))
    story.append(Spacer(1, 0.08 * inch))

    # 4. Main OBE Table
    # Columns: Q. No. (0.55 in), Questions (4.15 in), Marks (0.45 in), CO (0.45 in), BL (0.45 in), PO (0.45 in), PI Code (0.60 in)
    col_widths = [0.55 * inch, 4.15 * inch, 0.45 * inch, 0.45 * inch, 0.45 * inch, 0.45 * inch, 0.60 * inch]

    table_data = []
    # Header row
    table_data.append([
        Paragraph("<b>Q. No.</b>", cell_bold_style),
        Paragraph("<b>Questions</b>", cell_bold_style),
        Paragraph("<b>Marks</b>", cell_bold_style),
        Paragraph("<b>CO</b>", cell_bold_style),
        Paragraph("<b>BL</b>", cell_bold_style),
        Paragraph("<b>PO</b>", cell_bold_style),
        Paragraph("<b>PI Code</b>", cell_bold_style),
    ])

    table_styles = [
        ('GRID', (0, 0), (-1, -1), 0.75, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#EEEEEE')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]

    current_row = 1

    # Section Q1: 7 parts, 2 marks each
    table_data.append([
        Paragraph("<b>Q1.</b>", cell_bold_style),
        Paragraph("<b>Attempt any five parts of the following. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(Unit I and II)</b>", sec_header_style),
        "", "", "", "", ""
    ])
    table_styles.append(('SPAN', (1, current_row), (-1, current_row)))
    table_styles.append(('BACKGROUND', (0, current_row), (-1, current_row), colors.HexColor('#F8F8F8')))
    current_row += 1

    part_letters = ['(a)', '(b)', '(c)', '(d)', '(e)', '(f)', '(g)']
    co_plan_q1 = ['CO1', 'CO1', 'CO2', 'CO2', 'CO2', 'CO1', 'CO2']
    bl_plan_q1 = ['BL1', 'BL2', 'BL1', 'BL2', 'BL3', 'BL2', 'BL3']
    po_plan_q1 = ['PO1', 'PO1', 'PO2', 'PO2', 'PO3', 'PO1', 'PO2']
    pi_plan_q1 = ['1.1.1', '1.1.2', '2.1.1', '2.1.2', '3.1.1', '1.2.1', '2.2.1']

    for i in range(7):
        q_obj = short_pool[i] if i < len(short_pool) else desc_pool[i % len(desc_pool)]
        q_text = _escape(q_obj.get('question', ''))
        table_data.append([
            Paragraph(part_letters[i], cell_meta_style),
            Paragraph(q_text, cell_q_style),
            Paragraph("2", cell_meta_style),
            Paragraph(co_plan_q1[i], cell_meta_style),
            Paragraph(bl_plan_q1[i], cell_meta_style),
            Paragraph(po_plan_q1[i], cell_meta_style),
            Paragraph(pi_plan_q1[i], cell_meta_style),
        ])
        current_row += 1

    # Sections Q2 to Q5: 3 parts each, 5 marks each
    sec_configs = [
        ("Q2.", "Attempt any two parts of the following. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(Unit III only)", "CO3", "BL3", "PO3", "3.2.1", desc_pool[0:3]),
        ("Q3.", "Attempt any two parts of the following. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(Unit III only)", "CO3", "BL4", "PO4", "4.1.1", desc_pool[3:6]),
        ("Q4.", "Attempt any two parts of the following. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(Unit IV only)", "CO4", "BL4", "PO4", "4.2.1", desc_pool[6:9]),
        ("Q5.", "Attempt any two parts of the following. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(Unit IV only)", "CO5", "BL5", "PO5", "5.1.1", desc_pool[9:12]),
    ]

    for q_num, note, base_co, base_bl, base_po, base_pi, q_slice in sec_configs:
        table_data.append([
            Paragraph(f"<b>{q_num}</b>", cell_bold_style),
            Paragraph(f"<b>{note}</b>", sec_header_style),
            "", "", "", "", ""
        ])
        table_styles.append(('SPAN', (1, current_row), (-1, current_row)))
        table_styles.append(('BACKGROUND', (0, current_row), (-1, current_row), colors.HexColor('#F8F8F8')))
        current_row += 1

        parts = ['(a)', '(b)', '(c)']
        for idx in range(3):
            q_obj = q_slice[idx] if idx < len(q_slice) else desc_pool[(current_row + idx) % len(desc_pool)]
            q_text = _escape(q_obj.get('question', ''))
            co_tag = base_co
            bl_tag = f"BL{min(6, int(base_bl[-1]) + (idx % 2))}"
            po_tag = base_po
            pi_tag = f"{base_pi[:-1]}{idx + 1}"
            table_data.append([
                Paragraph(parts[idx], cell_meta_style),
                Paragraph(q_text, cell_q_style),
                Paragraph("5", cell_meta_style),
                Paragraph(co_tag, cell_meta_style),
                Paragraph(bl_tag, cell_meta_style),
                Paragraph(po_tag, cell_meta_style),
                Paragraph(pi_tag, cell_meta_style),
            ])
            current_row += 1

    major_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    major_table.setStyle(TableStyle(table_styles))
    story.append(major_table)
    story.append(Spacer(1, 0.12 * inch))

    # Centered Footer Asterisks
    story.append(Paragraph("*******************************", ParagraphStyle('Asterisks', parent=styles['Normal'], alignment=TA_CENTER)))

    # If faculty evaluation scheme is requested, append solutions
    if options.include_answers:
        story.append(PageBreak())
        sol_title_style = ParagraphStyle('SolTitle', parent=styles['Title'], fontSize=13, leading=16, alignment=TA_CENTER)
        story.append(Paragraph("<b>EVALUATION SCHEME &amp; MODEL ANSWERS (MAJOR EXAMINATION)</b>", sol_title_style))
        story.append(Spacer(1, 0.12 * inch))

        ans_body_style = ParagraphStyle('AnsBody', parent=styles['Normal'], fontSize=8.5, leading=12, alignment=TA_JUSTIFY)
        ans_heading_style = ParagraphStyle('AnsHeading', parent=styles['Normal'], fontSize=9.5, leading=13, fontName='Helvetica-Bold')

        # Model answers for Q1
        story.append(Paragraph("<b>SECTION Q1 (Short Conceptual Parts - 2 Marks Each)</b>", ans_heading_style))
        story.append(Spacer(1, 0.06 * inch))
        for i in range(7):
            q_obj = short_pool[i] if i < len(short_pool) else desc_pool[i % len(desc_pool)]
            ans_text = _escape(q_obj.get('answer') or q_obj.get('model_answer') or 'Standard conceptual definition and execution principles apply.').replace('\n', '<br/>')
            q_text = _escape(q_obj.get('question', ''))
            story.append(Paragraph(f"<b>Q1.{part_letters[i]} {q_text}</b>", ParagraphStyle('QBold', parent=styles['Normal'], fontSize=9, leading=12, fontName='Helvetica-Bold')))
            story.append(Paragraph(f"<b>Model Answer / Rubric:</b> {ans_text}", ans_body_style))
            story.append(Paragraph("<i>[Marking: 1.0 mark for accurate definition, 1.0 mark for correct mechanism / technical terms]</i>", ParagraphStyle('Rubric', parent=styles['Normal'], fontSize=8, leading=10, textColor=colors.HexColor('#444444'))))
            story.append(Spacer(1, 0.08 * inch))

        # Model answers for Q2 - Q5
        story.append(Spacer(1, 0.08 * inch))
        story.append(Paragraph("<b>SECTIONS Q2 TO Q5 (Descriptive / Analytical Parts - 5 Marks Each)</b>", ans_heading_style))
        story.append(Spacer(1, 0.06 * inch))
        sec_names = ["Q2", "Q3", "Q4", "Q5"]
        for s_idx, (q_num, _, _, _, _, _, q_slice) in enumerate(sec_configs):
            story.append(Paragraph(f"<b>Section {sec_names[s_idx]} (Attempt any two - 5 Marks Each)</b>", ParagraphStyle('SubSec', parent=styles['Normal'], fontSize=9, leading=12, fontName='Helvetica-Bold')))
            for p_idx in range(3):
                q_obj = q_slice[p_idx] if p_idx < len(q_slice) else desc_pool[(s_idx * 3 + p_idx) % len(desc_pool)]
                ans_text = _escape(q_obj.get('model_answer') or q_obj.get('answer') or 'Comprehensive multi-paragraph technical exposition required.').replace('\n', '<br/>')
                q_text = _escape(q_obj.get('question', ''))
                story.append(Paragraph(f"<b>{sec_names[s_idx]}.{['(a)','(b)','(c)'][p_idx]} {q_text}</b>", ParagraphStyle('QBoldD', parent=styles['Normal'], fontSize=9, leading=12, fontName='Helvetica-Bold')))
                story.append(Paragraph(f"<b>Model Answer:</b><br/>{ans_text}", ans_body_style))
                story.append(Paragraph("<i>[Marking: 2.0 marks for architectural definition &amp; core principles, 2.0 marks for technical workflow / code illustration, 1.0 mark for practical analysis &amp; edge cases]</i>", ParagraphStyle('RubricD', parent=styles['Normal'], fontSize=8, leading=10, textColor=colors.HexColor('#444444'))))
                story.append(Spacer(1, 0.08 * inch))

    output = io.BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=letter,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.45 * inch
    )
    doc.build(story)
    output.seek(0)
    return output


def generate_minor_exam_pdf(session: Any, options: ExportOptions) -> io.BytesIO:
    """
    Generate University Minor Examination Paper matching the exact uploaded image:
    Subject code on top left, Roll No boxes on top right.
    Centered: Course Work (SEM II), Branch, Even semester, Minor test, Year, SUBJECT NAME (bold uppercase).
    Time: 2Hrs, Max Marks: 30.
    Note: Answer all questions.
    Q1, Q2, Q3 each with (a) 4 marks compulsory, (b, c, d) 3 marks each.
    """
    (
        subject, subject_code, course_work, branch, semester, session_year, short_pool, desc_pool
    ) = _extract_pool_questions(session, options)

    styles = getSampleStyleSheet()

    # Typography styles matching the uploaded minor test sheet
    header_center_bold = ParagraphStyle(
        'MinorHeaderCenterBold',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )
    header_center_norm = ParagraphStyle(
        'MinorHeaderCenterNorm',
        parent=styles['Normal'],
        fontSize=10,
        leading=13,
        alignment=TA_CENTER,
    )
    subject_title_style = ParagraphStyle(
        'MinorSubjectTitle',
        parent=styles['Normal'],
        fontSize=12.5,
        leading=16,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )
    section_head_style = ParagraphStyle(
        'MinorSecHead',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13,
        fontName='Helvetica-Bold',
    )
    q_text_style = ParagraphStyle(
        'MinorQText',
        parent=styles['Normal'],
        fontSize=9,
        leading=12.5,
        alignment=TA_LEFT,
    )
    marks_right_style = ParagraphStyle(
        'MinorMarksRight',
        parent=styles['Normal'],
        fontSize=9,
        leading=12.5,
        alignment=TA_RIGHT,
        fontName='Helvetica',
    )

    story = []

    # 1. Top Row: Subject code on Left, Roll No on Right
    roll_box_table = Table(
        [[Paragraph("<b>Roll No.</b>", styles['Normal']), _make_roll_no_table(10)]],
        colWidths=[0.65 * inch, 1.85 * inch],
    )
    roll_box_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    top_row = Table(
        [[
            Paragraph(f"<b>Subject code: {subject_code}</b>", styles['Normal']),
            roll_box_table
        ]],
        colWidths=[4.3 * inch, 2.9 * inch],
    )
    top_row.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(top_row)
    story.append(Spacer(1, 0.08 * inch))

    # 2. Centered Institutional Headers (exact layout of uploaded image)
    sem_short = "SEM II" if "ii" in semester.lower() or "2" in semester else (semester if "sem" in semester.lower() else f"SEM {semester}")
    clean_cw = _escape((course_work or "Course").strip())
    story.append(Paragraph(f"<b>{clean_cw} ({_escape(sem_short)})</b>", header_center_bold))
    if _has_branch(course_work, branch):
        story.append(Paragraph(_escape(branch.strip()), header_center_norm))
    story.append(Paragraph("Even semester" if "even" in semester.lower() else "Odd semester", header_center_norm))
    story.append(Paragraph("<b>Minor test</b>", header_center_bold))
    story.append(Paragraph(_escape(session_year), header_center_norm))
    story.append(Spacer(1, 0.08 * inch))

    # Subject in bold uppercase
    clean_sub_upper = _escape((subject or "Subject").strip().upper())
    story.append(Paragraph(f"<b>{clean_sub_upper}</b>", subject_title_style))
    story.append(Spacer(1, 0.10 * inch))

    # 3. Sub-bar: Time on Left, Max Marks on Right
    time_bar = Table(
        [[
            Paragraph("<b>Time: 2Hrs</b>", ParagraphStyle('TimeLeft', parent=styles['Normal'], fontSize=10, leading=12, fontName='Helvetica-Bold')),
            Paragraph("<b>Max Marks: 30</b>", ParagraphStyle('MarksRight', parent=styles['Normal'], fontSize=10, leading=12, alignment=TA_RIGHT, fontName='Helvetica-Bold'))
        ]],
        colWidths=[3.6 * inch, 3.6 * inch],
    )
    time_bar.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 1),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
    ]))
    story.append(time_bar)
    story.append(Spacer(1, 0.06 * inch))
    story.append(Paragraph("<b>Note: Answer all questions.</b>", ParagraphStyle('NoteStyle', parent=styles['Normal'], fontSize=9.5, leading=12, fontName='Helvetica-Bold')))
    story.append(Spacer(1, 0.10 * inch))

    # 4. Sections Q1, Q2, Q3 (exact match to image)
    # Each section has 4 parts: (a) 4 marks compulsory, (b, c, d) 3 marks each
    # Total per section = 4 + 3 + 3 = 10 marks (student attempts 3 parts including compulsory (a))
    # 3 sections * 10 = 30 marks!
    questions_matrix = [
        desc_pool[0:4],
        desc_pool[4:8],
        desc_pool[8:12],
    ]

    parts_labels = ['(a)', '(b)', '(c)', '(d)']
    parts_marks = ['(4)', '(3)', '(3)', '(3)']

    for sec_idx in range(3):
        q_label = f"Q{sec_idx + 1}. Attempt any three parts of the following. Q{sec_idx + 1}. (A) is compulsory."
        story.append(Paragraph(f"<b>{_escape(q_label)}</b>", section_head_style))
        story.append(Spacer(1, 0.04 * inch))

        q_group = questions_matrix[sec_idx]
        q_rows = []
        for p_idx in range(4):
            q_obj = q_group[p_idx] if p_idx < len(q_group) else desc_pool[(sec_idx * 4 + p_idx) % len(desc_pool)]
            q_text = f"{parts_labels[p_idx]} {_escape(q_obj.get('question', ''))}"
            q_rows.append([
                Paragraph(q_text, q_text_style),
                Paragraph(parts_marks[p_idx], marks_right_style),
            ])

        q_table = Table(q_rows, colWidths=[6.65 * inch, 0.55 * inch])
        q_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(q_table)
        story.append(Spacer(1, 0.12 * inch))

    # Footer asterisks
    story.append(Spacer(1, 0.05 * inch))
    story.append(Paragraph("*******************************", ParagraphStyle('Asterisks', parent=styles['Normal'], alignment=TA_CENTER)))

    # If faculty evaluation scheme is requested, append solutions
    if options.include_answers:
        story.append(PageBreak())
        sol_title_style = ParagraphStyle('SolTitleMinor', parent=styles['Title'], fontSize=13, leading=16, alignment=TA_CENTER)
        story.append(Paragraph("<b>MODEL ANSWERS &amp; MARKING SCHEME (MINOR TEST)</b>", sol_title_style))
        story.append(Spacer(1, 0.12 * inch))

        ans_body_style = ParagraphStyle('AnsBodyMinor', parent=styles['Normal'], fontSize=8.5, leading=12, alignment=TA_JUSTIFY)
        ans_heading_style = ParagraphStyle('AnsHeadMinor', parent=styles['Normal'], fontSize=9.5, leading=13, fontName='Helvetica-Bold')

        for sec_idx in range(3):
            story.append(Paragraph(f"<b>SECTION Q{sec_idx + 1} (Total Marks: 10)</b>", ans_heading_style))
            story.append(Spacer(1, 0.05 * inch))
            q_group = questions_matrix[sec_idx]
            for p_idx in range(4):
                q_obj = q_group[p_idx] if p_idx < len(q_group) else desc_pool[(sec_idx * 4 + p_idx) % len(desc_pool)]
                ans_text = _escape(q_obj.get('model_answer') or q_obj.get('answer') or 'Technical answer text applies.').replace('\n', '<br/>')
                marks_str = "4.0 Marks (Compulsory)" if p_idx == 0 else "3.0 Marks"
                q_text = _escape(q_obj.get('question', ''))
                story.append(Paragraph(f"<b>Q{sec_idx + 1}.{parts_labels[p_idx]} {q_text} &nbsp;&nbsp;[{marks_str}]</b>", ParagraphStyle('QBoldMinor', parent=styles['Normal'], fontSize=9, leading=12, fontName='Helvetica-Bold')))
                story.append(Paragraph(f"<b>Model Answer:</b><br/>{ans_text}", ans_body_style))
                rubric_text = "2.0 marks for definition/concept, 2.0 marks for technical detail/diagram" if p_idx == 0 else "1.5 marks for concept/definition, 1.5 marks for implementation/features"
                story.append(Paragraph(f"<i>[Marking: {rubric_text}]</i>", ParagraphStyle('RubricMinor', parent=styles['Normal'], fontSize=8, leading=10, textColor=colors.HexColor('#444444'))))
                story.append(Spacer(1, 0.08 * inch))
            story.append(Spacer(1, 0.06 * inch))

    output = io.BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.50 * inch,
        bottomMargin=0.50 * inch
    )
    doc.build(story)
    output.seek(0)
    return output
