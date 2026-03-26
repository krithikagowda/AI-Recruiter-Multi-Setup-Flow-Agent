# AI-Recruiter-Multi-Setup-Flow-Agent

A single-agent, multi-tool AI system that evaluates job candidates against natural-language hiring goals. Drop in resumes (PDF or TXT), describe what you're looking for, and get ranked candidates with scores, strengths, risks, and detailed rubric-based evaluations.

---

## How It Works

1. **You describe a hiring goal** in plain English (e.g. *"Find frontend developers with React and Next.js"*).
2. The system **parses** your goal into structured requirements using an LLM (Groq / Llama 3.3 70B).
3. It **reads every resume** from `data/resumes/` (PDF and TXT supported).
4. Each resume is **parsed by the LLM** into structured candidate data (name, skills, experience, projects).
5. Candidates are **scored, analyzed for risks, and evaluated for strengths** using rule-based logic.
6. Results are **ranked by score** and printed.
7. A **detailed rubric evaluation** (Skill Match, Experience, Depth, Project/Impact, Risk Penalty) is generated per candidate via a second LLM pass.

---

## Architecture

```
main.py                  CLI entry point
agent.py                 Orchestrates the full pipeline
tools/
  goal_parser.py         LLM: natural language → {role, skills, priorities}
  file_loader.py         Reads TXT and PDF resume files
  resume_parser.py       LLM: raw text → {name, skills, experience, projects}
  candidate_normalize.py Flattens LLM output to consistent types
  scorer.py              Rule-based skill-match scoring
  risk_analyzer.py       Flags missing skills, low experience, instability
  strengths.py           Identifies matched and relevant skills
  hiring_evaluator.py    LLM: weighted rubric evaluation per candidate
  skill_utils.py         Normalized skill comparison (next.js ≈ nextjs)
utils/
  groq_client.py         Groq API wrapper (supports JSON mode + system prompts)
  llm_json.py            Robust JSON extraction from LLM text
data/
  resumes/               Place resume files here (*.pdf, *.txt)
```

---

## Setup

### Prerequisites

- Python 3.10+
- A [Groq API key](https://console.groq.com/)

### Installation

```bash
# Clone the project
cd ai-hiring-agent

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate    # macOS / Linux
# venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_api_key_here
```

### Add Resumes

Place PDF or TXT resume files in `data/resumes/`. The system reads all supported files from this directory on each run.

---

## Usage

```bash
python main.py
```

You'll be prompted to enter a hiring goal:

```
Enter hiring goal: Find frontend developers with React and Next.js
```

### Sample Output

```
=== TOP CANDIDATES ===

1. Rahul Sharma
   Score: 5
   Skills: React, Next.js, TypeScript
   Experience: 3 years
   Strengths: Strong in Next.js, React, Good React experience
   Risks: None

2. Priya Singh
   Score: 3
   Skills: React, Node.js
   Experience: 2 years
   Strengths: Strong in React
   Risks: Missing skills: next.js

3. Ankit Verma
   Score: 0
   Skills: HTML, CSS
   Experience: 1 year
   Strengths: None
   Risks: Missing skills: next.js, react, Low experience

=== HIRING EVALUATIONS (rubric) ===

Candidate Name: Rahul Sharma
Final Score: 4.5/5
Breakdown:
- Skill Match: 2/2 → Has both React and Next.js
- Experience: 1.0/1.25 → 3 years of relevant frontend work
- Depth: 0.6/0.75 → TypeScript is a strong supporting skill
- Project: 0.4/0.5 → Built scalable SaaS dashboard
- Risk: 0 → None
Final Verdict: IDEAL CANDIDATE
```

---

## Evaluation Rubric

Each candidate is scored out of **5 points** across five weighted parameters:

| Parameter | Weight | Max Points | What It Measures |
|-----------|--------|------------|------------------|
| Skill Match | 40% | 2.0 | Required skills (e.g. React, Next.js) present |
| Experience Relevance | 25% | 1.25 | Frontend / stack-relevant work history |
| Skill Depth | 15% | 0.75 | Supporting skills (JS, TS, APIs, CSS) |
| Project / Impact | 10% | 0.5 | Real shipped work or measurable outcomes |
| Risk Penalty | -10% | -0.5 | Missing skills, fresher risk, domain mismatch |

### Final Verdicts

- **IDEAL CANDIDATE** — strong match across all parameters
- **GOOD BUT RISKY** — has potential but missing key areas
- **NOT SUITABLE** — significant skill or experience gaps

---

## Supported File Formats

| Format | Status | Requirement |
|--------|--------|-------------|
| `.txt` | Supported | None |
| `.pdf` | Supported | `pdfplumber` (included) |
| `.docx` | Ready (disabled) | Uncomment `python-docx` in `requirements.txt` and add `".docx"` to `SUPPORTED_RESUME_EXTENSIONS` in `agent.py` |

---

## Tech Stack

- **Python 3.10+**
- **Groq API** with Llama 3.3 70B Versatile
- **pdfplumber** for PDF text extraction
- **python-dotenv** for environment variable management

---

## Project Structure

```
ai-hiring-agent/
├── main.py                    # Entry point
├── agent.py                   # Pipeline orchestrator
├── requirements.txt           # Dependencies
├── .env                       # API key (not committed)
├── .gitignore
├── data/
│   └── resumes/               # Input resume files
├── tools/
│   ├── goal_parser.py         # Parse hiring goal
│   ├── file_loader.py         # Load TXT/PDF/DOCX
│   ├── resume_parser.py       # Extract candidate data
│   ├── candidate_normalize.py # Normalize LLM output
│   ├── scorer.py              # Skill-match scoring
│   ├── risk_analyzer.py       # Risk detection
│   ├── strengths.py           # Strength extraction
│   ├── hiring_evaluator.py    # Rubric evaluation
│   └── skill_utils.py         # Skill comparison utils
└── utils/
    ├── groq_client.py         # Groq LLM client
    └── llm_json.py            # JSON parsing from LLM text
```

---

## License

This project is for evaluation and demonstration purposes.
