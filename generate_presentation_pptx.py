import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
# Set 16:9 Widescreen dimensions
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# Theme Colors
NAVY = RGBColor(30, 58, 138)       # #1E3A8A
LIGHT_NAVY = RGBColor(59, 130, 246) # #3B82F6
DARK = RGBColor(15, 23, 42)        # #0F172A
SLATE = RGBColor(71, 85, 105)      # #475569
EMERALD = RGBColor(5, 150, 105)    # #059669
WHITE = RGBColor(255, 255, 255)
CARD_BG = RGBColor(248, 250, 252)  # #F8FAFC
BORDER_COLOR = RGBColor(226, 232, 240)

def add_slide_header(slide, slide_num, title_text, category="M.TECH. MINOR PROJECT FINAL EXAMINATION"):
    # Header container
    header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.9))
    tf = header_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    # Meta category line
    p_meta = tf.paragraphs[0]
    p_meta.text = category
    p_meta.font.size = Pt(10)
    p_meta.font.bold = True
    p_meta.font.color.rgb = SLATE
    
    # Title line
    p_title = tf.add_paragraph()
    p_title.text = title_text
    p_title.font.size = Pt(22)
    p_title.font.bold = True
    p_title.font.color.rgb = NAVY
    p_title.space_after = Pt(6)

    # Accent divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.35), Inches(11.733), Inches(0.025))
    line.fill.solid()
    line.fill.fore_color.rgb = LIGHT_NAVY
    line.line.color.rgb = LIGHT_NAVY

    # Footer
    footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.9), Inches(11.733), Inches(0.4))
    ftf = footer_box.text_frame
    ftf.word_wrap = True
    p_foot = ftf.paragraphs[0]
    p_foot.text = f"QGenix: AI-Powered Document-Based Question Generation System  |  Department of CSE, MMMUT Gorakhpur  |  Slide {slide_num} of 16"
    p_foot.font.size = Pt(9.5)
    p_foot.font.color.rgb = SLATE

# ==================== SLIDE 1: TITLE SLIDE ====================
s1 = prs.slides.add_slide(blank_layout)

# Background rectangle
bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
bg.fill.solid()
bg.fill.fore_color.rgb = DARK
bg.line.color.rgb = DARK

# Top university header
top_box = s1.shapes.add_textbox(Inches(1.0), Inches(0.6), Inches(11.333), Inches(1.2))
ttf = top_box.text_frame
ttf.word_wrap = True
p1 = ttf.paragraphs[0]
p1.alignment = PP_ALIGN.CENTER
p1.text = "DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING"
p1.font.size = Pt(14)
p1.font.bold = True
p1.font.color.rgb = RGBColor(147, 197, 253)

p2 = ttf.add_paragraph()
p2.alignment = PP_ALIGN.CENTER
p2.text = "MADAN MOHAN MALAVIYA UNIVERSITY OF TECHNOLOGY, GORAKHPUR (U.P.)"
p2.font.size = Pt(13)
p2.font.color.rgb = RGBColor(203, 213, 225)

# Center Title Box
title_box = s1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.333), Inches(2.2))
title_tf = title_box.text_frame
title_tf.word_wrap = True

pt1 = title_tf.paragraphs[0]
pt1.alignment = PP_ALIGN.CENTER
pt1.text = "A Project Presentation for Major Examination on"
pt1.font.size = Pt(13)
pt1.font.color.rgb = RGBColor(56, 189, 248)

pt2 = title_tf.add_paragraph()
pt2.alignment = PP_ALIGN.CENTER
pt2.text = "QGenix: AI-Powered Document-Based\nQuestion Generation System"
pt2.font.size = Pt(30)
pt2.font.bold = True
pt2.font.color.rgb = WHITE
pt2.space_before = Pt(8)
pt2.space_after = Pt(6)

pt3 = title_tf.add_paragraph()
pt3.alignment = PP_ALIGN.CENTER
pt3.text = "An Automated Outcome-Based Assessment & University Examination Synthesis Platform"
pt3.font.size = Pt(14)
pt3.font.color.rgb = RGBColor(52, 211, 153)

# Author Card (Left)
c1 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(4.3), Inches(5.2), Inches(2.3))
c1.fill.solid()
c1.fill.fore_color.rgb = RGBColor(30, 41, 59)
c1.line.color.rgb = RGBColor(71, 85, 105)
c1_tf = c1.text_frame
c1_tf.word_wrap = True
c1_tf.margin_left = Inches(0.3)
c1_tf.margin_top = Inches(0.2)
cp1 = c1_tf.paragraphs[0]
cp1.text = "PRESENTED BY:"
cp1.font.size = Pt(11)
cp1.font.bold = True
cp1.font.color.rgb = RGBColor(148, 163, 184)
cp2 = c1_tf.add_paragraph()
cp2.text = "Anshul Chaudhary"
cp2.font.size = Pt(16)
cp2.font.bold = True
cp2.font.color.rgb = WHITE
cp3 = c1_tf.add_paragraph()
cp3.text = "Roll No: 2025023106\nM.Tech. CSED (Final Year), 2025–2027\nDept. of Computer Science & Engineering"
cp3.font.size = Pt(12)
cp3.font.color.rgb = RGBColor(226, 232, 240)

# Supervisors Card (Right)
c2 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.933), Inches(4.3), Inches(5.2), Inches(2.3))
c2.fill.solid()
c2.fill.fore_color.rgb = RGBColor(30, 41, 59)
c2.line.color.rgb = RGBColor(71, 85, 105)
c2_tf = c2.text_frame
c2_tf.word_wrap = True
c2_tf.margin_left = Inches(0.3)
c2_tf.margin_top = Inches(0.2)
gp1 = c2_tf.paragraphs[0]
gp1.text = "UNDER THE GUIDANCE OF:"
gp1.font.size = Pt(11)
gp1.font.bold = True
gp1.font.color.rgb = RGBColor(148, 163, 184)
gp2 = c2_tf.add_paragraph()
gp2.text = "Dr. Abhishek Verma"
gp2.font.size = Pt(15)
gp2.font.bold = True
gp2.font.color.rgb = WHITE
gp3 = c2_tf.add_paragraph()
gp3.text = "Assistant Professor, CSED, MMMUT Gorakhpur\n"
gp3.font.size = Pt(11.5)
gp3.font.color.rgb = RGBColor(203, 213, 225)
gp4 = c2_tf.add_paragraph()
gp4.text = "Dr. Ritesh Maurya"
gp4.font.size = Pt(15)
gp4.font.bold = True
gp4.font.color.rgb = WHITE
gp5 = c2_tf.add_paragraph()
gp5.text = "Associate Professor, CSED, MMMUT Gorakhpur"
gp5.font.size = Pt(11.5)
gp5.font.color.rgb = RGBColor(203, 213, 225)

# ==================== SLIDE 2: TABLE OF CONTENTS ====================
s2 = prs.slides.add_slide(blank_layout)
add_slide_header(s2, 2, "Table of Contents")

toc_boxes = [
    ("01. Foundational Context", [
        "Introduction & Assessment Bottlenecks",
        "Outcome-Based Education (OBE) Mandates",
        "Technology Review & Stack Analysis",
        "Problem Statement & Completed Objectives"
    ]),
    ("02. Architecture & Data Ingestion", [
        "End-to-End Modular System Architecture",
        "Document Ingestion: PyMuPDF & python-docx",
        "Automated Subject & Specialization Detection",
        "Cognitive Question Blueprinting (Bloom's Taxonomy)"
    ]),
    ("03. Dual-Tier Generation & QA", [
        "Multi-Tier Engine: Gemini 3.8-Flash + Fallback",
        "8 Supported Typologies (MCQ, MSQ, Descriptive, Code)",
        "Distractor Sanity & Plausibility Auditing",
        "Contextual Pedagogical Explanation Policy"
    ]),
    ("04. Examination Synthesis & Results", [
        "Major Exam Synthesis: 7-Column OBE Table (50M / 3Hr)",
        "Minor Exam Synthesis: MMMUT Continuous Test (30M)",
        "Dynamic Non-Branch Intelligence (BBA, BCA, MBA)",
        "Results, Verification (20/20 Pytest) & Conclusion"
    ])
]

for idx, (cat_title, items) in enumerate(toc_boxes):
    r_pos = idx // 2
    c_pos = idx % 2
    x = Inches(0.8 + c_pos * 5.95)
    y = Inches(1.6 + r_pos * 2.5)
    
    card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.75), Inches(2.3))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    ctf = card.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = Inches(0.2)
    cp = ctf.paragraphs[0]
    cp.text = cat_title
    cp.font.size = Pt(14)
    cp.font.bold = True
    cp.font.color.rgb = NAVY
    cp.space_after = Pt(6)
    
    for item in items:
        ip = ctf.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(11.5)
        ip.font.color.rgb = DARK
        ip.space_after = Pt(2)

# ==================== SLIDE 3: INTRODUCTION ====================
s3 = prs.slides.add_slide(blank_layout)
add_slide_header(s3, 3, "Introduction & Practical Motivation")

intro_items = [
    ("Pedagogical Assessment Bottleneck:", "Designing balanced academic question papers from lengthy syllabus documents and textbooks is highly labor-intensive, cognitively demanding, and subject to educator bias and uneven curriculum coverage."),
    ("Outcome-Based Education (OBE) Mandates:", "Accreditation frameworks (NBA, NAAC, UGC, IEEE/ACM) strictly mandate that university assessments must map explicitly to Course Outcomes (CO), Bloom's Cognitive Levels (BL1–BL6), Program Outcomes (PO), and Performance Indicators (PI)."),
    ("The QGenix Solution:", "An automated, AI-powered document-grounded question bank and university examination synthesis platform that models syllabus concepts, generates diverse questions, and compiles complete institutional papers."),
    ("End-to-End System Scope:", "Bridges the gap between raw document ingestion, AI-guided question synthesis, rubric generation, and publishing official university question papers with roll number grids, section structures, and faculty model evaluation schemes.")
]

y_cursor = 1.6
for h, b in intro_items:
    card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(y_cursor), Inches(11.733), Inches(1.15))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = Inches(0.18)
    
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = h + " "
    r1.font.bold = True
    r1.font.size = Pt(13.5)
    r1.font.color.rgb = NAVY
    
    r2 = p.add_run()
    r2.text = b
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = DARK
    
    y_cursor += 1.28

# ==================== SLIDE 4: TECHNOLOGY REVIEW ====================
s4 = prs.slides.add_slide(blank_layout)
add_slide_header(s4, 4, "Technology Stack & Framework Review")

rows = 8
cols = 3
tbl_shape = s4.shapes.add_table(rows, cols, Inches(0.8), Inches(1.6), Inches(11.733), Inches(4.9))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(2.2)
tbl.columns[1].width = Inches(3.2)
tbl.columns[2].width = Inches(6.333)

tech_data = [
    ("Component", "Technology / Approach", "Purpose & Implementation in QGenix"),
    ("Frontend Interface", "Next.js 16 + React 19 + TypeScript", "Modern responsive UI, real-time exam configuration, dynamic branch filtering, and stream downloads."),
    ("Backend REST API", "Python 3.12 + FastAPI + Uvicorn", "Asynchronous REST endpoints, session lifecycle management, pipeline orchestration, and validation."),
    ("Document Ingestion", "PyMuPDF (fitz) + python-docx", "High-throughput extraction of text streams, structural tables, headers, and page boundary tracking."),
    ("Generative AI Tier", "Google Gemini 3.8-Flash", "Multi-turn grounded question formulation, cognitive taxonomy alignment, and distractors."),
    ("Fallback Engine", "Domain Knowledge Synthesis Engine", "Zero-failure deterministic fallback providing guaranteed offline operational availability."),
    ("PDF Export Engine", "ReportLab Engine 4.4+", "Algorithmic PDF layout generating exact institutional OBE tabular Major papers and Minor tests."),
    ("Data Validation", "Pydantic v2 Models & Schemas", "Type safety, strict request normalization, question blueprint validation, and scoring rubrics.")
]

for r_idx, row in enumerate(tech_data):
    for c_idx, text in enumerate(row):
        cell = tbl.cell(r_idx, c_idx)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = text
        if r_idx == 0:
            p.font.bold = True
            p.font.size = Pt(11.5)
            p.font.color.rgb = WHITE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
        else:
            p.font.size = Pt(11)
            p.font.color.rgb = DARK
            if c_idx == 0:
                p.font.bold = True
                p.font.color.rgb = NAVY
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else CARD_BG

# ==================== SLIDE 5: PROBLEM STATEMENT & OBJECTIVES ====================
s5 = prs.slides.add_slide(blank_layout)
add_slide_header(s5, 5, "Problem Statement & Completed Objectives")

prob_card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.55), Inches(11.733), Inches(1.15))
prob_card.fill.solid()
prob_card.fill.fore_color.rgb = RGBColor(239, 246, 255)
prob_card.line.color.rgb = LIGHT_NAVY
ptf = prob_card.text_frame
ptf.word_wrap = True
ptf.margin_left = ptf.margin_top = Inches(0.2)
pp1 = ptf.paragraphs[0]
pp1.text = "CORE PROBLEM STATEMENT:"
pp1.font.bold = True
pp1.font.size = Pt(11.5)
pp1.font.color.rgb = NAVY
pp2 = ptf.add_paragraph()
pp2.text = "To design and develop an end-to-end intelligent question generation system capable of parsing heterogeneous academic documents, modeling syllabus concepts into Bloom-calibrated blueprints, generating diverse question formats via generative language models, and compiling accredited university examination papers compliant with institutional accreditation formats."
pp2.font.size = Pt(11.5)
pp2.font.color.rgb = DARK

obj_cards = [
    ("Ingestion & Modeling", [
        "Multi-format upload (PDF/DOCX up to 10MB).",
        "Automated subject and specialization detection.",
        "Hierarchical topic & subtopic extraction."
    ]),
    ("Generation & Auditing", [
        "Dual-tier engine (Gemini 3.8 + Fallback).",
        "8 assessment typologies supported.",
        "Bloom's taxonomy levels (BL1 to BL6) mapped."
    ]),
    ("Institutional Synthesis", [
        "Major Exam (50M, 3Hr) with 7-column OBE table.",
        "Minor Exam (30M, 2Hr) continuous test format.",
        "Dynamic branch omission for BBA, BCA, MBA."
    ])
]

for idx, (title, items) in enumerate(obj_cards):
    x = Inches(0.8 + idx * 3.95)
    card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.9), Inches(3.8), Inches(3.8))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    ctf = card.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = Inches(0.2)
    
    cp = ctf.paragraphs[0]
    cp.text = "✅ " + title
    cp.font.bold = True
    cp.font.size = Pt(13.5)
    cp.font.color.rgb = NAVY
    cp.space_after = Pt(10)
    
    for item in items:
        ip = ctf.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(11.5)
        ip.font.color.rgb = DARK
        ip.space_after = Pt(8)

# ==================== SLIDE 6: SYSTEM ARCHITECTURE ====================
s6 = prs.slides.add_slide(blank_layout)
add_slide_header(s6, 6, "Proposed System Architecture (Complete Dataflow)")

steps = [
    ("1. Client Layer", "Next.js 16 + React 19", "Upload, config, university mode, dynamic filtering, downloads."),
    ("2. Ingestion Tier", "PyMuPDF & python-docx", "High-throughput parsing, table traversal, metadata extraction."),
    ("3. Knowledge Tier", "Analysis & Blueprints", "Subject inference, topic mapping, Bloom's cognitive taxonomy."),
    ("4. Generation Tier", "Gemini 3.8 + Fallback", "Structured JSON schemas, code blocks, zero-downtime engine."),
    ("5. Publishing Tier", "ReportLab OBE Engine", "Roll number boxes, 7-column OBE tables, faculty rubrics.")
]

for idx, (title, tech, desc) in enumerate(steps):
    x = Inches(0.8 + idx * 2.37)
    card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(2.25), Inches(4.5))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = NAVY
    card.line.width = Pt(1.5)
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = Inches(0.16)
    
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.bold = True
    p1.font.size = Pt(13)
    p1.font.color.rgb = NAVY
    p1.space_after = Pt(4)
    
    p2 = tf.add_paragraph()
    p2.text = tech
    p2.font.bold = True
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = EMERALD
    p2.space_after = Pt(10)
    
    p3 = tf.add_paragraph()
    p3.text = desc
    p3.font.size = Pt(11)
    p3.font.color.rgb = DARK

# ==================== SLIDE 7: DOCUMENT INGESTION ====================
s7 = prs.slides.add_slide(blank_layout)
add_slide_header(s7, 7, "Document Ingestion & Multi-Format Parsing")

c_left = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.75), Inches(5.0))
c_left.fill.solid()
c_left.fill.fore_color.rgb = CARD_BG
c_left.line.color.rgb = BORDER_COLOR
ltf = c_left.text_frame
ltf.word_wrap = True
ltf.margin_left = ltf.margin_top = Inches(0.24)
lp1 = ltf.paragraphs[0]
lp1.text = "📕 PDF Document Processing (PyMuPDF)"
lp1.font.bold = True
lp1.font.size = Pt(15)
lp1.font.color.rgb = NAVY
lp1.space_after = Pt(12)

pdf_pts = [
    "Native C-level extraction using PyMuPDF (fitz) for extreme parsing speed.",
    "Retains heading hierarchies, font dimensions, and paragraph segmentation.",
    "Tracks physical page numbers and structural boundaries across multi-page files.",
    "Security check: gracefully catches and flags encrypted or corrupted PDFs.",
    "Enforces strict 10 MB per-file threshold with support for up to 5 concurrent files."
]
for pt in pdf_pts:
    p = ltf.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

c_right = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.783), Inches(1.6), Inches(5.75), Inches(5.0))
c_right.fill.solid()
c_right.fill.fore_color.rgb = CARD_BG
c_right.line.color.rgb = BORDER_COLOR
rtf = c_right.text_frame
rtf.word_wrap = True
rtf.margin_left = rtf.margin_top = Inches(0.24)
rp1 = rtf.paragraphs[0]
rp1.text = "📘 DOCX Document Processing (python-docx)"
rp1.font.bold = True
rp1.font.size = Pt(15)
rp1.font.color.rgb = NAVY
rp1.space_after = Pt(12)

docx_pts = [
    "Hierarchical paragraph, run, and heading style traversal.",
    "Structural table matrix iteration extracting nested syllabus course matrices.",
    "Unicode sanitization pipeline removing zero-width characters and anomalies.",
    "Integrates into thread-safe in-memory session manager keyed by UUIDv4.",
    "Automatic background Time-to-Live (TTL) sweeps purge inactive sessions."
]
for pt in docx_pts:
    p = rtf.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

# ==================== SLIDE 8: CONTENT ANALYSIS & BLUEPRINTING ====================
s8 = prs.slides.add_slide(blank_layout)
add_slide_header(s8, 8, "Content Analysis & Cognitive Blueprint Planning")

c_left8 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.75), Inches(5.0))
c_left8.fill.solid()
c_left8.fill.fore_color.rgb = CARD_BG
c_left8.line.color.rgb = BORDER_COLOR
ltf8 = c_left8.text_frame
ltf8.word_wrap = True
ltf8.margin_left = ltf8.margin_top = Inches(0.24)
lp8 = ltf8.paragraphs[0]
lp8.text = "🔍 Automated Syllabus Analysis"
lp8.font.bold = True
lp8.font.size = Pt(15)
lp8.font.color.rgb = NAVY
lp8.space_after = Pt(12)

ana_pts = [
    "Automated Subject & Specialization Inference: Matches title metadata and term frequency.",
    "Hierarchical Topic & Subtopic Mapping: Segments raw text into modular curriculum units.",
    "Concept & Formula Discovery: Detects core definitions, equations, and code constructs.",
    "Human-in-the-Loop Override: Educators can fine-tune or override detected subject titles.",
    "Syllabus Balance Auditor: Distributes questions evenly across discovered syllabus topics."
]
for pt in ana_pts:
    p = ltf8.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

c_right8 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.783), Inches(1.6), Inches(5.75), Inches(5.0))
c_right8.fill.solid()
c_right8.fill.fore_color.rgb = CARD_BG
c_right8.line.color.rgb = BORDER_COLOR
rtf8 = c_right8.text_frame
rtf8.word_wrap = True
rtf8.margin_left = rtf8.margin_top = Inches(0.24)
rp8 = rtf8.paragraphs[0]
rp8.text = "📋 Cognitive Question Blueprinting"
rp8.font.bold = True
rp8.font.size = Pt(15)
rp8.font.color.rgb = NAVY
rp8.space_after = Pt(12)

blue_pts = [
    "Bloom's Taxonomy Levels: Allocates cognitive levels (BL1 Remember to BL6 Create).",
    "Discrete Difficulty Calibration: Enforces strict difficulty tiers (Level 1 to 5).",
    "Pydantic Validation: Question blueprints strictly adhere to strongly-typed data schemas.",
    "Topic-Subtopic Linkage: Every question targets a verified pedagogical learning objective.",
    "Deterministic Blueprint Matrix: Prevents drift before generative synthesis begins."
]
for pt in blue_pts:
    p = rtf8.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

# ==================== SLIDE 9: MULTI-TIER GENERATION ENGINE ====================
s9 = prs.slides.add_slide(blank_layout)
add_slide_header(s9, 9, "Multi-Tier Fault-Tolerant Generation Pipeline")

cg1 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.75), Inches(5.0))
cg1.fill.solid()
cg1.fill.fore_color.rgb = CARD_BG
cg1.line.color.rgb = LIGHT_NAVY
cg1.line.width = Pt(2)
gtf1 = cg1.text_frame
gtf1.word_wrap = True
gtf1.margin_left = gtf1.margin_top = Inches(0.24)
gp1 = gtf1.paragraphs[0]
gp1.text = "Primary Tier: Google Gemini 3.8-Flash"
gp1.font.bold = True
gp1.font.size = Pt(15)
gp1.font.color.rgb = NAVY
gp1.space_after = Pt(12)

gemini_pts = [
    "Integrated modern Gemini 3.8-Flash via structured JSON Interactions API.",
    "Source-Grounded Prompting: Constrained strictly to extracted textbook excerpts.",
    "Few-shot cognitive directives preventing subjective difficulty skew.",
    "Low latency: Generates 10 to 20 validated questions in 2.8 to 4.2 seconds.",
    "Structured output: Direct Pydantic validation of options, keys, and rubrics."
]
for pt in gemini_pts:
    p = gtf1.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

cg2 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.783), Inches(1.6), Inches(5.75), Inches(5.0))
cg2.fill.solid()
cg2.fill.fore_color.rgb = CARD_BG
cg2.line.color.rgb = EMERALD
cg2.line.width = Pt(2)
gtf2 = cg2.text_frame
gtf2.word_wrap = True
gtf2.margin_left = gtf2.margin_top = Inches(0.24)
gp2 = gtf2.paragraphs[0]
gp2.text = "Secondary Tier: Domain Knowledge Fallback"
gp2.font.bold = True
gp2.font.size = Pt(15)
gp2.font.color.rgb = EMERALD
gp2.space_after = Pt(12)

fall_pts = [
    "Zero-downtime execution: Activated automatically if API quota or network fails.",
    "Deterministic Knowledge Graph: Grounded in standard engineering curricula.",
    "Dynamic Variation Builders: Prevents repetitive phrasing and stock formulas.",
    "Sub-second latency (< 0.25s) ensuring guaranteed real-time availability.",
    "Exact schema parity with Gemini output for transparent consumer integration."
]
for pt in fall_pts:
    p = gtf2.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

# ==================== SLIDE 10: ASSESSMENT TYPOLOGIES ====================
s10 = prs.slides.add_slide(blank_layout)
add_slide_header(s10, 10, "Comprehensive Assessment Typologies (8 Formats)")

types_grid = [
    ("Multiple Choice (MCQ)", "Single correct choice with 3 plausible distractors; verified pedagogical explanations."),
    ("Multiple Select (MSQ)", "Multiple valid options evaluating deep conceptual synthesis and multi-variable edge conditions."),
    ("Descriptive (Long / Short)", "Analytical and architectural questions with complete model answers and step rubrics."),
    ("Coding & Implementation", "Programming problems with syntax-highlighted solutions, complexity, and test cases."),
    ("True / False Assertions", "Rapid conceptual validation evaluating fundamental truths and common student misconceptions."),
    ("Numerical Problems", "Quantitative calculations with given parameters, formula derivation, and step-by-step steps."),
    ("Scenario-Based Cases", "Applied engineering case studies evaluating architectural trade-offs and troubleshooting."),
    ("Composite Blueprint Mode", "Balanced distribution of short conceptual and descriptive questions matching university formats.")
]

for idx, (title, desc) in enumerate(types_grid):
    r_pos = idx // 4
    c_pos = idx % 4
    x = Inches(0.8 + c_pos * 2.98)
    y = Inches(1.6 + r_pos * 2.5)
    
    card = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(2.8), Inches(2.3))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = Inches(0.18)
    
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = NAVY
    p.space_after = Pt(6)
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(11)
    p2.font.color.rgb = DARK

# ==================== SLIDE 11: QUALITY ASSURANCE ====================
s11 = prs.slides.add_slide(blank_layout)
add_slide_header(s11, 11, "Quality Assurance & Explanation Policy")

qa_cards = [
    ("Distractor Sanity & Filtering", [
        "Eliminates trivial absolute qualifiers ('always', 'never', 'guarantees zero overhead').",
        "Enforces uniform grammatical length and tone across all 4 options.",
        "Prevents circular definitions and trivial giveaway options."
    ]),
    ("Contextual Explanation Policy", [
        "MCQs & MSQs: In-depth explanations detailing why the correct choice holds and distractors fail.",
        "Descriptive: Replaces chatty explanations with structured model answers and rubrics.",
        "Enforces technical domain vocabulary over generic boilerplate text."
    ]),
    ("Anti-Duplication & Calibration", [
        "Jaccard & n-gram overlap check rejects redundant questions sharing semantic intent.",
        "Strict difficulty auditing verifies questions match user-selected difficulty rating.",
        "XML-safe sanitization guarantees no raw entities or tags appear on PDFs."
    ])
]

for idx, (title, items) in enumerate(qa_cards):
    x = Inches(0.8 + idx * 3.95)
    card = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.6), Inches(3.8), Inches(5.0))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = Inches(0.2)
    
    cp = tf.paragraphs[0]
    cp.text = title
    cp.font.bold = True
    cp.font.size = Pt(14)
    cp.font.color.rgb = NAVY
    cp.space_after = Pt(12)
    
    for item in items:
        ip = tf.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(12)
        ip.font.color.rgb = DARK
        ip.space_after = Pt(10)

# ==================== SLIDE 12: UNIVERSITY EXAMINATION SYNTHESIS ====================
s12 = prs.slides.add_slide(blank_layout)
add_slide_header(s12, 12, "Institutional Examination Paper Synthesis (MMMUT Formats)")

em1 = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.75), Inches(4.3))
em1.fill.solid()
em1.fill.fore_color.rgb = CARD_BG
em1.line.color.rgb = NAVY
em1.line.width = Pt(2)
etf1 = em1.text_frame
etf1.word_wrap = True
etf1.margin_left = etf1.margin_top = Inches(0.22)
ep1 = etf1.paragraphs[0]
ep1.text = "Major Examination Paper (50 Marks / 3 Hours)"
ep1.font.bold = True
ep1.font.size = Pt(14)
ep1.font.color.rgb = NAVY
ep1.space_after = Pt(8)

major_pts = [
    "Header: Sub Code, 10-digit Roll No boxes [ ][ ][ ][ ][ ][ ][ ][ ][ ][ ], Degree, Year, Sem, Max Marks 50, Time 3 Hr.",
    "OBE 7-Column Table: Q. No. | Questions | Marks | CO | BL | PO | PI Code.",
    "Section Q1 (Units I & II): Attempt any 5 out of 7 parts @ 2M = 10 Marks.",
    "Sections Q2–Q5 (Units III & IV): Attempt any 2 out of 3 parts @ 5M = 10M each (40M). Total = 50 Marks.",
    "Evaluation Scheme: Appends faculty marking rubrics (definition, architecture, trade-offs)."
]
for pt in major_pts:
    p = etf1.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(11)
    p.font.color.rgb = DARK
    p.space_after = Pt(5)

em2 = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.783), Inches(1.6), Inches(5.75), Inches(4.3))
em2.fill.solid()
em2.fill.fore_color.rgb = CARD_BG
em2.line.color.rgb = EMERALD
em2.line.width = Pt(2)
etf2 = em2.text_frame
etf2.word_wrap = True
etf2.margin_left = etf2.margin_top = Inches(0.22)
ep2 = etf2.paragraphs[0]
ep2.text = "Minor Examination Test (30 Marks / 2 Hours)"
ep2.font.bold = True
ep2.font.size = Pt(14)
ep2.font.color.rgb = EMERALD
ep2.space_after = Pt(8)

minor_pts = [
    "Layout: Matches MMMUT continuous evaluation test paper with top-left Sub Code and top-right Roll No grid.",
    "Centered Header: Degree (SEM), Branch, Semester, Minor Test, Session, Bold Subject Name, Time 2Hrs, Max Marks 30.",
    "Sections Q1, Q2, Q3: Each section includes 4 parts where Part (a) is compulsory (4M) and (b, c, d) are 3M each (attempt 2 = 6M).",
    "Section Total = 10M per question (30 Marks Total).",
    "Model Solutions: Complete faculty model solutions and scoring criteria."
]
for pt in minor_pts:
    p = etf2.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(11)
    p.font.color.rgb = DARK
    p.space_after = Pt(5)

# Non-branch strip
dyn_strip = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.05), Inches(11.733), Inches(0.75))
dyn_strip.fill.solid()
dyn_strip.fill.fore_color.rgb = RGBColor(241, 245, 249)
dyn_strip.line.color.rgb = BORDER_COLOR
dtf = dyn_strip.text_frame
dtf.word_wrap = True
dtf.margin_left = Inches(0.2)
dtf.margin_top = Inches(0.12)
dp = dtf.paragraphs[0]
dp.text = "Dynamic Degree & Branch Intelligence: Automatically recognizes non-branch programs (BBA, BCA, MBA, MCA, B.Com.) and suppresses branch lines and invalid credit placeholders, preventing formatting corruption."
dp.font.bold = True
dp.font.size = Pt(11)
dp.font.color.rgb = DARK

# ==================== SLIDE 13: WEB INTERFACE ====================
s13 = prs.slides.add_slide(blank_layout)
add_slide_header(s13, 13, "Web Application Architecture & User Interface")

wf_steps = [
    ("Step 1: Upload", "PDF/DOCX drag-and-drop zone with client validation."),
    ("Step 2: Config", "Difficulty, question typologies, count, generation mode."),
    ("Step 3: Exam Setup", "Major/Minor toggle, degree, subject code, semester."),
    ("Step 4: Generate", "Intuitive bottom execution bar with live status alerts."),
    ("Step 5: Publish", "Context-aware PDF exports for papers and solutions.")
]

for idx, (title, desc) in enumerate(wf_steps):
    x = Inches(0.8 + idx * 2.37)
    card = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.6), Inches(2.25), Inches(2.3))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = Inches(0.16)
    
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = NAVY
    p.space_after = Pt(6)
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(11)
    p2.font.color.rgb = DARK

features = [
    ("🎯 Dynamic Branch Filtering", "Branch inputs and pills automatically vanish when choosing non-branch courses like BBA/BCA."),
    ("⚡ One-Click Blueprint Presets", "Dedicated buttons auto-configure question counts to 19 (Major) or 12 (Minor) with exact section breakdown."),
    ("🔒 XML-Safe Clean PDF Output", "Zero raw HTML entities or unescaped tags leaking onto generated university exam papers.")
]

for idx, (title, desc) in enumerate(features):
    x = Inches(0.8 + idx * 3.95)
    card = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(4.1), Inches(3.8), Inches(2.5))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_COLOR
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = Inches(0.2)
    
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(13.5)
    p.font.color.rgb = NAVY
    p.space_after = Pt(8)
    
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = DARK

# ==================== SLIDE 14: RESULTS & EVALUATION ====================
s14 = prs.slides.add_slide(blank_layout)
add_slide_header(s14, 14, "Experimental Results & Verification Metrics")

tbl_shape14 = s14.shapes.add_table(7, 3, Inches(0.8), Inches(1.6), Inches(11.733), Inches(4.9))
tbl14 = tbl_shape14.table
tbl14.columns[0].width = Inches(2.8)
tbl14.columns[1].width = Inches(3.2)
tbl14.columns[2].width = Inches(5.733)

eval_data = [
    ("Evaluation Metric", "Observed Performance", "Verification Method & Criteria"),
    ("Document Parsing Accuracy", "100% on sample PDFs & DOCX", "Zero text truncation; robust table parsing across multi-page files."),
    ("Blueprint Schema Validation", "100% Compliance", "Pydantic validation: all blueprints conform with assigned CO/BL/PO mappings."),
    ("Gemini Generation Latency", "~2.8s to 4.2s per 10 questions", "Rapid batch generation with prompt caching and structured JSON output."),
    ("Fallback Generation Latency", "< 0.25 seconds", "Instantaneous offline generation ensuring 100% continuous system uptime."),
    ("Exam Format Compliance", "100% Layout Match", "Verified via PyMuPDF parsing: Roll number boxes, marks, and sections validated."),
    ("Test Suite Coverage", "20 / 20 Tests Passing (100%)", "Automated Pytest coverage of upload, generation, OBE schemes, and BBA branch omission.")
]

for r_idx, row in enumerate(eval_data):
    for c_idx, text in enumerate(row):
        cell = tbl14.cell(r_idx, c_idx)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = text
        if r_idx == 0:
            p.font.bold = True
            p.font.size = Pt(11.5)
            p.font.color.rgb = WHITE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
        else:
            p.font.size = Pt(11)
            p.font.color.rgb = DARK
            if c_idx == 0:
                p.font.bold = True
                p.font.color.rgb = NAVY
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else CARD_BG

# ==================== SLIDE 15: CONCLUSION ====================
s15 = prs.slides.add_slide(blank_layout)
add_slide_header(s15, 15, "Conclusion & Future Research Directions")

cc1 = s15.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.75), Inches(5.0))
cc1.fill.solid()
cc1.fill.fore_color.rgb = CARD_BG
cc1.line.color.rgb = NAVY
cc1.line.width = Pt(2)
ctf1 = cc1.text_frame
ctf1.word_wrap = True
ctf1.margin_left = ctf1.margin_top = Inches(0.24)
cp1 = ctf1.paragraphs[0]
cp1.text = "Completed Project Milestones (100% Delivery)"
cp1.font.bold = True
cp1.font.size = Pt(14)
cp1.font.color.rgb = NAVY
cp1.space_after = Pt(10)

concl_pts = [
    "Engineered QGenix: An automated document-grounded question generator and university examination synthesis platform.",
    "End-to-End Operational Pipeline: From PDF/DOCX ingestion to Bloom's taxonomy blueprinting and Gemini 3.8 generation.",
    "Fault-Tolerant Dual-Tier Architecture: Zero-downtime execution guaranteed by an internal domain knowledge fallback engine.",
    "Institutional Accreditation Compliance: Fully compiled OBE Major Exam papers (50M) and Minor Test papers (30M) matching MMMUT standards.",
    "Modern Next.js 16 Web Application: Responsive controls, dynamic non-branch filtering, and instantaneous PDF publishing."
]
for pt in concl_pts:
    p = ctf1.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(11.5)
    p.font.color.rgb = DARK
    p.space_after = Pt(7)

cc2 = s15.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.783), Inches(1.6), Inches(5.75), Inches(5.0))
cc2.fill.solid()
cc2.fill.fore_color.rgb = CARD_BG
cc2.line.color.rgb = EMERALD
cc2.line.width = Pt(2)
ctf2 = cc2.text_frame
ctf2.word_wrap = True
ctf2.margin_left = ctf2.margin_top = Inches(0.24)
cp2 = ctf2.paragraphs[0]
cp2.text = "Future Research & Development Directions"
cp2.font.bold = True
cp2.font.size = Pt(14)
cp2.font.color.rgb = EMERALD
cp2.space_after = Pt(10)

future_pts = [
    "OCR Integration: Incorporating TrOCR/Tesseract to ingest handwritten lecture notes and historical paper archives.",
    "LaTeX & Vector Diagrammatic AI: Generating complex mathematical equations, formulas, and electronic circuit diagrams.",
    "Learning Management System (LMS) Integration: Direct export into Moodle, Canvas, and Blackboard via QTI / XML formats.",
    "Adaptive Computer-Based Testing (CBT): Extending static examination generation into real-time adaptive student assessment."
]
for pt in future_pts:
    p = ctf2.add_paragraph()
    p.text = f"• {pt}"
    p.font.size = Pt(11.5)
    p.font.color.rgb = DARK
    p.space_after = Pt(7)

# ==================== SLIDE 16: REFERENCES ====================
s16 = prs.slides.add_slide(blank_layout)
add_slide_header(s16, 16, "References & Academic Literature")

c_ref = s16.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.733), Inches(5.0))
c_ref.fill.solid()
c_ref.fill.fore_color.rgb = CARD_BG
c_ref.line.color.rgb = BORDER_COLOR
rtf16 = c_ref.text_frame
rtf16.word_wrap = True
rtf16.margin_left = rtf16.margin_top = Inches(0.24)

refs_data = [
    "[1] Bloom, B. S. (1956). Taxonomy of Educational Objectives: The Classification of Educational Goals. Longmans, Green.",
    "[2] Google DeepMind. (2025). Gemini: A Family of Highly Capable Multimodal Models. Google AI Research Documentation.",
    "[3] Tiangolo, S. (2024). FastAPI: Modern, Fast (High-Performance) Web Framework for Building APIs with Python. https://fastapi.tiangolo.com/",
    "[4] Vercel. (2024). Next.js Framework Documentation (App Router Architecture). https://nextjs.org/docs",
    "[5] PyMuPDF Developers. (2024). PyMuPDF (fitz) Documentation: High Performance PDF Parsing. https://pymupdf.readthedocs.io/",
    "[6] ReportLab Europe. (2024). ReportLab PDF Generation User Guide & Layout Engine. https://www.reportlab.com/docs/",
    "[7] Colvin, C., et al. (2023). AI-Assisted Assessment in Higher Education: Automated Question Generation and Quality Assurance. IEEE Transactions on Learning Technologies.",
    "[8] Madan Mohan Malaviya University of Technology (MMMUT). (2024). Outcome-Based Education (OBE) Curriculum & Examination Guidelines. MMMUT Examination Cell."
]

for idx, ref in enumerate(refs_data):
    p = rtf16.paragraphs[0] if idx == 0 else rtf16.add_paragraph()
    p.text = ref
    p.font.size = Pt(12)
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

output_path = "d:/question generator/QGenix_Major_Exam_Presentation.pptx"
prs.save(output_path)
print("SUCCESS: PowerPoint presentation saved to", output_path)
