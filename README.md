# COP 922 — Database Systems Exam Mastery Dashboard

**MSc Data Science | Loughborough University | Resit Exam Preparation**

A local Streamlit dashboard for written-exam training in COP 922 Database Systems. Designed for near-flawless exam performance through active recall, model answers, timed practice, and examiner-style self-marking.

---

## Installation

```bash
cd "path/to/database_exam_dashboard"
pip install -r requirements.txt
```

## Running

```bash
streamlit run app.py
```

The dashboard opens at `http://localhost:8501`.

---

## Project Structure

```
database_exam_dashboard/
├── app.py                        # Main entry point
├── requirements.txt
├── data/
│   ├── topics.json               # All examinable topics with definitions, examples, model paragraphs
│   ├── definitions.json          # Formal + plain-English definitions
│   ├── sql_questions.json        # SQL practice questions (grounded in mock exam schema)
│   ├── er_questions.json         # ER design + schema conversion questions
│   ├── normalisation_questions.json  # FD, candidate key, BCNF decomposition questions
│   ├── transaction_questions.json    # ACID, concurrency, performance questions
│   ├── model_answers.json        # Distinction-level model answers
│   ├── flashcards.json           # Active recall cards (35 cards across all topics)
│   ├── checklists.json           # Per-topic self-marking checklists
│   ├── weak_vs_strong_answers.json  # Graded answer comparisons (weak → distinction)
│   └── exam_plan.json            # Priority table, grade-level differences, 24-hr plan
├── pages/
│   ├── 1_Executive_Strategy.py
│   ├── 2_Topic_Command_Centre.py
│   ├── 3_SQL_Drill_Engine.py
│   ├── 4_ER_Schema_Trainer.py
│   ├── 5_Normalisation_Gym.py
│   ├── 6_Transactions_Concurrency.py
│   ├── 7_Model_Answer_Bank.py
│   ├── 8_Flashcards_Active_Recall.py
│   ├── 9_Timed_Mock_Mode.py
│   ├── 10_Mark_Maximising_Checklists.py
│   └── 11_Final_24_Hour_Plan.py
├── utils/
│   ├── data_loader.py            # JSON loading helpers
│   ├── scoring.py                # Self-marking score calculation + interpretation
│   ├── text_checks.py            # SQL keyword auto-detection
│   ├── timers.py                 # Mock exam timer utilities
│   └── progress.py               # Session + persistent progress tracking
└── assets/
    └── css_style.css
```

---

## How to Add New Questions

All questions live in JSON files under `data/`. Each question follows the same schema.

### Adding a SQL Question (`data/sql_questions.json`)

```json
{
  "id": "sql_q_new",
  "title": "Your question title",
  "topic": "LEFT JOIN, Aggregation",
  "difficulty": "Medium",
  "source": "Lab Week X",
  "schema": "Table1(col1 PK, col2)\nTable2(col1 PK, col3)",
  "question": "Write a SQL query to...",
  "expected_concepts": ["LEFT JOIN", "GROUP BY"],
  "model_sql": "SELECT ...\nFROM ...",
  "explanation": "Explanation of the model answer.",
  "checklist": ["Item 1", "Item 2"],
  "common_errors": ["Error 1"],
  "high_mark_note": "Distinction-level addition."
}
```

### Adding a Normalisation Question (`data/normalisation_questions.json`)

Follow the existing structure: `flat_relation`, `business_rules`, `questions`, `model_answers`, `checklist`, `common_errors`.

### Adding a Flashcard (`data/flashcards.json`)

```json
{
  "id": "fc_new",
  "category": "SQL Patterns",
  "front": "Question front",
  "back": "Answer back",
  "difficulty": "Medium"
}
```

---

## Adding NotebookLM Explanations Safely

NotebookLM materials are **supporting explanations only** — they do not override university material.

To add a NotebookLM explanation to a topic:
1. Open `data/topics.json`
2. Find the topic by `id`
3. Add a `"notebooklm_explanation"` field with the plain-English summary
4. The dashboard's "Plain-English Explanation" tab will display it

**Do NOT:**
- Change `definition`, `model_paragraph`, or `checklist` fields with NotebookLM content
- Add new topics to `topics.json` from NotebookLM unless they appear in lecture slides/lab sheets

---

## How to Use for Intensive Revision

### 7+ Days Before Exam
- Pages 1 → 2 → 3 → 5 → 4 → 6
- Understand every concept, study model paragraphs
- Do at least 2-3 SQL drills per session

### 3-5 Days Before Exam
- Pages 3 → 5 → 7 → 8
- Active practice on every question type
- Study weak vs strong answers for your weakest topics

### Final 48 Hours
- Page 9 (full timed mock) → Page 10 (checklists) → Page 11 (24-hour plan)
- Only active recall — no passive reading
- Rewrite model answers from memory

---

## Progress Tracking

Progress is saved automatically to `data/progress.json`. This includes:
- Attempted questions and scores
- Weak topics (scored below 70%)
- Wrong flashcards
- Mock exams completed

To reset progress: delete `data/progress.json`.

---

## Content Sources

All exam-core content is grounded in:
- **Mock Exam (COP 922)** — research schema SQL + hospital ER + library normalisation + grocery concurrency
- **Lab Solutions** — academic system schema, SQL queries weeks 1-7
- **Week 10 Transactions Lecture** — ACID, concurrency levels, WAL
- **Week 9 Normalisation Notes** — HM Land Registry 2NF example
- **Week 8 Tutorial** — Functional Dependencies and Keys

NotebookLM PDFs are referenced only for plain-English explanation support.

---

## Assumptions and Limitations

- Progress tracking uses session state + local file (`data/progress.json`). Not suitable for multi-user deployment.
- SQL auto-detection checks for keyword presence only — it cannot parse SQL for semantic correctness.
- ER diagram practice uses text-based planning (no diagramming tool) — draw on paper.
- Timer in mock mode runs in browser time; page refresh resets the timer display (answers are preserved in session state).
