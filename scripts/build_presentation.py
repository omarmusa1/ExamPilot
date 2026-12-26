"""Build the ExamPilot final presentation as a PowerPoint file."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "deliverables" / "ExamPilot-final-presentation.pptx"

NAVY = RGBColor(23, 48, 66)
BLUE = RGBColor(41, 120, 148)
CYAN = RGBColor(70, 180, 180)
CREAM = RGBColor(246, 244, 238)
WHITE = RGBColor(255, 255, 255)
DARK = RGBColor(35, 42, 46)
MUTED = RGBColor(95, 105, 110)
GREEN = RGBColor(52, 145, 102)
RED = RGBColor(188, 78, 78)


def add_text(slide, text, x, y, w, h, size=24, color=DARK, bold=False,
             align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.name = "Aptos"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    paragraph.alignment = align
    return box


def add_title(slide, title, number):
    add_text(slide, title, 0.75, 0.45, 11.3, 0.65, 28, NAVY, True)
    add_text(slide, f"{number:02}", 12.15, 0.48, 0.55, 0.45, 15, BLUE, True,
             PP_ALIGN.RIGHT)
    line = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.75), Inches(1.15),
        Inches(12.0), Inches(0.04)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = CYAN
    line.line.fill.background()


def add_footer(slide):
    add_text(slide, "ExamPilot • AI-assisted self-study exams", 0.75, 7.08,
             6.0, 0.25, 9, MUTED)


def add_bullet_list(slide, items, x=1.0, y=1.55, w=11.5, h=4.9,
                    size=21, color=DARK):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = item
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = color
        paragraph.level = 0
        paragraph.space_after = Pt(14)
        paragraph.text = f"•  {item}"


def add_card(slide, x, y, w, h, heading, body, accent=BLUE):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
        Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = RGBColor(220, 225, 227)
    accent_shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(y),
        Inches(0.12), Inches(h)
    )
    accent_shape.fill.solid()
    accent_shape.fill.fore_color.rgb = accent
    accent_shape.line.fill.background()
    add_text(slide, heading, x + 0.35, y + 0.28, w - 0.55, 0.45,
             20, NAVY, True)
    add_text(slide, body, x + 0.35, y + 0.86, w - 0.55, h - 1.05,
             15, MUTED)


def add_metric(slide, x, value, label, color=BLUE):
    add_text(slide, value, x, 2.15, 2.7, 0.75, 36, color, True, PP_ALIGN.CENTER)
    add_text(slide, label, x, 3.02, 2.7, 0.55, 15, MUTED, False,
             PP_ALIGN.CENTER)


def add_architecture_box(slide, x, label, subtitle, color):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.55),
        Inches(2.25), Inches(1.25)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    add_text(slide, label, x + 0.12, 2.78, 2.01, 0.38, 18, WHITE, True,
             PP_ALIGN.CENTER)
    add_text(slide, subtitle, x + 0.12, 3.23, 2.01, 0.28, 11, WHITE,
             False, PP_ALIGN.CENTER)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1 - Title
    slide = prs.slides.add_slide(blank)
    background = slide.background
    background.fill.solid()
    background.fill.fore_color.rgb = NAVY
    add_text(slide, "ExamPilot", 0.85, 1.4, 11.6, 1.15, 46, WHITE, True)
    add_text(slide, "AI-assisted self-study exams", 0.9, 2.55, 11.2, 0.7,
             27, CYAN, True)
    add_text(slide, "Omar Musa • Nadhem Zribi • Hedi Ben Daoud • Youssef Jemaa",
             0.9, 4.55, 11.2, 0.45, 17, WHITE)
    add_text(slide, "Final project presentation", 0.9, 5.15, 8.0, 0.35,
             14, RGBColor(190, 205, 212))

    # 2 - Problem
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "The problem", 2)
    add_card(slide, 0.75, 1.55, 3.75, 4.7, "Student struggle",
             "Course PDFs and notes are long, but practice questions are slow to write.",
             RED)
    add_card(slide, 4.75, 1.55, 3.75, 4.7, "Weak feedback",
             "Re-reading notes does not show which concepts are understood or missing.",
             BLUE)
    add_card(slide, 8.75, 1.55, 3.75, 4.7, "ExamPilot answer",
             "Turn a student's own material into a graded practice exam in minutes.",
             GREEN)
    add_footer(slide)

    # 3 - Project proposal and user stories
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Project proposal and core stories", 3)
    add_bullet_list(slide, [
        "As a student, I can register and keep my quizzes and progress.",
        "I can upload or paste course material.",
        "I can generate, edit and take a practice exam.",
        "I can review explanations and retry only missed questions.",
        "I can track attempts, average, best and latest scores.",
    ], 1.0, 1.55, 7.2, 5.0, 21)
    add_card(slide, 8.65, 1.75, 3.65, 3.9, "Primary user",
             "A university or high-school student who wants to test understanding and revise weak concepts.",
             CYAN)
    add_footer(slide)

    # 4 - Prioritized backlog
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Prioritized product backlog", 4)
    add_card(slide, 0.75, 1.55, 3.75, 4.55, "Must — MVP",
             "US-1 to US-6\nRegistration, upload, generation, take exam,\nresults and question editing.",
             RED)
    add_card(slide, 4.75, 1.55, 3.75, 4.55, "Should — progress",
             "US-7 to US-11\nMissed-only retry, full retake, dashboard,\nquestion difficulty and demo mode.",
             BLUE)
    add_card(slide, 8.75, 1.55, 3.75, 4.55, "Could — future",
             "US-12 to US-17\nMore questions, short answers, timer,\nOCR, sharing and export.",
             GREEN)
    add_footer(slide)

    # 5 - Acceptance criteria and NFRs
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Acceptance criteria and NFRs", 5)
    add_card(slide, 0.75, 1.55, 5.75, 4.75, "Acceptance criteria",
             "Each story has testable conditions:\n"
             "• Valid registration and ownership\n"
             "• Upload and question persistence\n"
             "• Exact retry and retake behavior\n"
             "• Dashboard and demo-mode results",
             BLUE)
    add_card(slide, 6.85, 1.55, 5.75, 4.75, "Non-functional requirements",
             "Portability • secret security • responsive UI\n"
             "Testability • CI • 60% coverage\n"
             "Reliability • 8 MB limit • session security\n"
             "Authorization and data protection",
             CYAN)
    add_footer(slide)

    # 6 - Methodology
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Methodology: Scrum", 6)
    add_bullet_list(slide, [
        "Two-week sprints",
        "Small team and fixed final deadline",
        "Incremental delivery: auth → generation → attempts → retries → analytics",
        "Sprint review and acceptance criteria",
        "Human validation of AI estimates and generated changes",
    ], 0.95, 1.55, 7.1, 5.0, 20)
    add_card(slide, 8.55, 1.7, 3.8, 4.2, "Why Scrum?",
             "The product has independent, testable increments and a fixed deadline. Scrum provides a predictable cadence and frequent review.",
             GREEN)
    add_footer(slide)

    # 7 - Architecture
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Architecture and rationale", 7)
    add_architecture_box(slide, 0.75, "Browser", "HTML + CSS", NAVY)
    add_architecture_box(slide, 3.45, "Flask", "app.py", BLUE)
    add_architecture_box(slide, 6.15, "AI / DB", "ai.py • db.py", CYAN)
    add_architecture_box(slide, 8.85, "Groq or Demo", "SQLite", GREEN)
    add_text(slide, "HTTP forms", 2.95, 2.95, 0.55, 0.25, 10, MUTED, False,
             PP_ALIGN.CENTER)
    add_text(slide, "routes", 5.65, 2.95, 0.55, 0.25, 10, MUTED, False,
             PP_ALIGN.CENTER)
    add_text(slide, "provider / storage", 8.35, 2.95, 0.55, 0.25, 10,
             MUTED, False, PP_ALIGN.CENTER)
    add_text(slide,
             "Groq is optional. Demo mode keeps generation and use-case grading usable without an API key.",
             1.2, 4.55, 10.9, 0.85, 18, NAVY, True, PP_ALIGN.CENTER)
    add_footer(slide)

    # 8 - UML
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "UML and design views", 8)
    add_card(slide, 0.75, 1.55, 3.75, 2.05, "Use case",
             "Student, quiz generation, attempts, retries and dashboard.", BLUE)
    add_card(slide, 4.75, 1.55, 3.75, 2.05, "Class / data model",
             "User, Quiz, Question, Attempt and Answer relationships.", CYAN)
    add_card(slide, 8.75, 1.55, 3.75, 2.05, "Sequence",
             "Generation and take/retry flows with Groq fallback.", GREEN)
    add_card(slide, 0.75, 4.15, 3.75, 2.05, "Component",
             "Browser, Flask, AI, database, Groq and demo engine.", RED)
    add_card(slide, 4.75, 4.15, 7.75, 2.05, "Rationale",
             "Flask and SQLite keep the MVP local and simple; Groq is optional; "
             "deterministic grading and validation improve reliability.",
             NAVY)
    add_footer(slide)

    # 9 - Design decisions
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Key design decisions", 9)
    add_card(slide, 0.75, 1.55, 3.75, 2.05, "Reliable grading",
             "Multiple-choice answers are graded by deterministic code.", BLUE)
    add_card(slide, 4.75, 1.55, 3.75, 2.05, "Validated AI",
             "Strict JSON validation prevents malformed questions.", CYAN)
    add_card(slide, 8.75, 1.55, 3.75, 2.05, "Offline fallback",
             "The demo engine keeps the core flow usable.", GREEN)
    add_card(slide, 0.75, 4.15, 3.75, 2.05, "Per-user security",
             "Ownership checks and CSRF protect user records.", RED)
    add_card(slide, 4.75, 4.15, 3.75, 2.05, "Simple local storage",
             "SQLite is appropriate for the single-server MVP.", NAVY)
    add_card(slide, 8.75, 4.15, 3.75, 2.05, "Human review",
             "Students can edit or delete generated questions.", BLUE)
    add_footer(slide)

    # 10 - Implementation
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Implementation and code repository", 10)
    add_card(slide, 0.75, 1.55, 3.75, 4.5, "Application",
             "`app.py`\nRoutes, authentication, CSRF,\nquiz and attempt flows.",
             BLUE)
    add_card(slide, 4.75, 1.55, 3.75, 4.5, "AI and database",
             "`ai.py`\nGroq, validation and demo fallback\n\n"
             "`db.py`\nSQLite schema and connections.",
             CYAN)
    add_card(slide, 8.75, 1.55, 3.75, 4.5, "Interface and tests",
             "`templates/` and `static/`\nServer-rendered UI\n\n"
             "`tests/`\nAutomated integration and unit tests.",
             GREEN)
    add_footer(slide)

    # 11 - Demo
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Live demonstration", 11)
    add_bullet_list(slide, [
        "Register and create a quiz from a short lesson",
        "Generate questions and edit one",
        "Take the exam and intentionally miss one",
        "Review score, correct answer and explanation",
        "Retry missed questions",
        "Show dashboard progress",
    ], 0.95, 1.55, 8.1, 5.1, 21)
    add_card(slide, 9.35, 2.0, 3.0, 3.4, "Demo flow",
             "The full flow is designed to run without a Groq key.", GREEN)
    add_footer(slide)

    # 12 - Quality
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Quality and CI", 12)
    add_metric(slide, 0.75, "16", "automated tests", GREEN)
    add_metric(slide, 3.65, "66%", "coverage", BLUE)
    add_metric(slide, 6.55, "0", "Ruff issues", CYAN)
    add_metric(slide, 9.45, "2", "Python CI versions", NAVY)
    add_text(slide,
             "GitHub Actions runs Ruff and pytest on Python 3.10 and 3.12.",
             1.1, 4.45, 11.1, 0.65, 19, NAVY, True, PP_ALIGN.CENTER)
    add_footer(slide)

    # 13 - Refactoring
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Refactoring and optimization", 13)
    add_card(slide, 0.75, 1.55, 3.75, 3.7, "Before",
             "3 failing tests, 8 teardown errors, 55% coverage, 4 lint findings.",
             RED)
    add_card(slide, 4.75, 1.55, 3.75, 3.7, "After",
             "16 passing tests, 66% coverage, 0 lint findings.", GREEN)
    add_card(slide, 8.75, 1.55, 3.75, 3.7, "Optimization",
             "Demo generation improved from 98.71 ms to 61.44 ms per 100 runs.",
             BLUE)
    add_text(slide,
             "Extracted grading and question builders; reduced complexity in the main route and AI parser.",
             1.15, 5.75, 11.0, 0.55, 16, MUTED, False, PP_ALIGN.CENTER)
    add_footer(slide)

    # 14 - Documentation
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Documentation and user guide", 14)
    add_bullet_list(slide, [
        "README: purpose, setup, run steps and credentials",
        "API and route reference",
        "Developer guide: architecture, setup, style and CI",
        "User guide: registration, quiz creation, attempts and troubleshooting",
        "Deployment guide: environment, backup and production considerations",
        "Proposal, requirements, UML, refactor report and AI usage log",
    ], 0.95, 1.55, 7.35, 5.15, 19)
    add_card(slide, 8.65, 2.0, 3.7, 3.65, "Curated documentation",
             "AI-generated drafts are reviewed and corrected by the team.",
             CYAN)
    add_footer(slide)

    # 15 - Ethics
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Ethics and responsible AI", 15)
    add_bullet_list(slide, [
        "AI can hallucinate facts or produce ambiguous questions.",
        "Course text may contain private or copyrighted material.",
        "Strict validation and explanations reduce—but do not remove—risk.",
        "Students can edit or delete generated questions.",
        "The original course remains the source of truth.",
        "Secrets are excluded from version control.",
    ], 0.95, 1.55, 7.15, 5.15, 19)
    add_card(slide, 8.55, 1.85, 3.8, 3.75, "Human review",
             "AI-generated code and documentation are reviewed, tested and edited by the team.",
             CYAN)
    add_footer(slide)

    # 16 - Limitations
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Limitations and next steps", 16)
    add_card(slide, 0.75, 1.55, 5.6, 4.6, "Current limitations",
             "No OCR for scanned PDFs\nNo distributed database\nNo password reset\nSingle-server SQLite",
             RED)
    add_card(slide, 6.95, 1.55, 5.6, 4.6, "Future improvements",
             "OCR support\nStronger provider testing\nQuiz sharing\nProduction key encryption",
             GREEN)
    add_footer(slide)

    # 17 - Team and repository
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Team, repository and submission package", 17)
    add_card(slide, 0.75, 1.55, 5.75, 4.8, "Team roles",
             "Omar Musa — Backend Developer\n"
             "Nadhem Zribi — Database Manager\n"
             "Hedi Ben Daoud — Frontend Designer\n"
             "Youssef Jemaa — Tester and Documentation",
             BLUE)
    add_card(slide, 6.85, 1.55, 5.75, 4.8, "Repository",
             "https://github.com/omarmusa1/ExamPilot\n\n"
             "Submission package:\n"
             "Proposal PDF • requirements artifact • UML sources/images\n"
             "Code • tests • CI • refactor report • documentation\n"
             "Presentation • demo script • AI log • honesty statement",
             CYAN)
    add_footer(slide)

    # 18 - Traceability
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Requirements traceability", 18)
    add_card(slide, 0.75, 1.55, 3.75, 4.55, "Stories",
             "US-1 to US-11 have explicit acceptance criteria.\n"
             "US-12 to US-17 are prioritized future work.",
             BLUE)
    add_card(slide, 4.75, 1.55, 3.75, 4.55, "Functional evidence",
             "Authentication and ownership tests\n"
             "Quiz-generation and grading tests\n"
             "Retry, retake and unanswered tests",
             CYAN)
    add_card(slide, 8.75, 1.55, 3.75, 4.55, "NFR evidence",
             "Ruff and pytest CI\n"
             "60% coverage threshold\n"
             "Fallback, upload limit and security code\n"
             "Responsive templates and CSS",
             GREEN)
    add_footer(slide)

    # 19 - Refactor metrics
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Measured refactor metrics", 19)
    add_card(slide, 0.75, 1.55, 3.75, 4.45, "take_quiz",
             "Cyclomatic complexity\n15 → 8\n\n"
             "Submission grading extracted into a focused helper.",
             RED)
    add_card(slide, 4.75, 1.55, 3.75, 4.45, "parse_ai_json",
             "Cyclomatic complexity\n16 → 8\n\n"
             "MCQ, True/False and use-case parsing separated.",
             BLUE)
    add_card(slide, 8.75, 1.55, 3.75, 4.45, "_generate_demo",
             "Cyclomatic complexity\n12 → 8\n\n"
             "Question builders isolated for clarity.",
             GREEN)
    add_footer(slide)

    # 20 - Risks and success
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Risks and success criteria", 20)
    add_card(slide, 0.75, 1.55, 5.75, 4.8, "Risks and mitigation",
             "Wrong/ambiguous AI output → validation, explanations and editing\n"
             "Provider outage → demo fallback\n"
             "Long course → text truncation and chunking backlog\n"
             "Scanned PDF → documented OCR limitation\n"
             "Demo quality → provider key recommended",
             RED)
    add_card(slide, 6.85, 1.55, 5.75, 4.8, "Success criteria",
             "Upload to graded exam in under two minutes\n"
             "Run by following the README\n"
             "Core flows covered by automated tests\n"
             "Measurable improvement across attempts",
             GREEN)
    add_footer(slide)

    # 21 - Submission checklist
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CREAM
    add_title(slide, "Final submission checklist", 21)
    add_bullet_list(slide, [
        "Git repository URL and commit/PR history — repository available",
        "Project proposal PDF and prioritized requirements — complete",
        "UML sources and rendered images — complete",
        "Working code, tests and CI — complete",
        "Refactor and optimization report — complete",
        "README, API, developer, deployment and user docs — complete",
        "Ethics reflection and AI usage log — complete",
        "Presentation slides — complete",
        "Recorded demo — demo script complete; recording pending",
        "Signed academic-honesty statement — template complete; signatures pending",
    ], 0.95, 1.45, 11.55, 5.45, 16)
    add_footer(slide)

    # 22 - Defense
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    add_text(slide, "Questions and defense", 0.85, 1.55, 11.6, 0.9,
             38, WHITE, True, PP_ALIGN.CENTER)
    add_text(slide,
             "Requirements • UML • Implementation • Tests • Refactoring • Ethics",
             1.0, 3.15, 11.3, 0.55, 20, CYAN, True, PP_ALIGN.CENTER)
    add_text(slide, "Thank you", 1.0, 4.55, 11.3, 0.55, 28, WHITE, True,
             PP_ALIGN.CENTER)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
