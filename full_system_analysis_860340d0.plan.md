---
name: Full System Analysis
overview: "Complete structured analysis of the AI Hiring Agent system: architecture, strengths, gaps, scoring/risk logic issues, code quality, production readiness, and differentiation opportunities."
todos:
  - id: scoring-fix
    content: "Fix scorer: remove hardcoded React bonus, add experience/project scoring, use job priorities"
    status: pending
  - id: error-handling
    content: Add try/except around LLM calls, PDF loading, and JSON validation with graceful skip-on-failure
    status: pending
  - id: prompt-engineering
    content: "Improve goal_parser and resume_parser prompts: add one-shot examples, experience_years field, stricter output instructions"
    status: pending
  - id: risk-upgrade
    content: Add domain-mismatch and overqualification risks, use parsed experience_years instead of regex
    status: pending
  - id: batch-evaluator
    content: Batch all candidates into one evaluator LLM call for comparative ranking
    status: pending
  - id: config-extract
    content: Extract hardcoded values (model name, resume dir, extensions, weights) into config
    status: pending
  - id: tests
    content: Add pytest tests for normalizers, scorer, risk analyzer, skill_utils
    status: pending
  - id: web-ui
    content: Add Streamlit/Gradio frontend for non-CLI usage
    status: pending
isProject: false
---

# Complete System Analysis: AI Hiring Agent

---

## 1. System Understanding (End-to-End)

The system is a **single-agent, multi-tool CLI pipeline** that takes a natural-language hiring request, reads resumes from disk (TXT/PDF), uses an LLM (Groq / Llama 3.3 70B) to extract structured data from each resume and the hiring goal, then applies **rule-based scoring**, **risk analysis**, and **strength extraction** before ranking candidates. A final pass sends each candidate back through the LLM for a **rubric-based evaluation report**.

```mermaid
flowchart TD
    UserInput["User enters hiring goal"] --> GoalParser["goal_parser: LLM extracts role/skills/priorities"]
    GoalParser --> Job["job dict"]
    Job --> Loop["For each resume file"]
    Loop --> FileLoader["file_loader: read TXT/PDF"]
    FileLoader --> ResumeParser["resume_parser: LLM extracts name/skills/exp/projects"]
    ResumeParser --> Normalize["candidate_normalize: flatten skills/experience/projects"]
    Normalize --> Scorer["scorer: rule-based skill match score"]
    Normalize --> RiskAnalyzer["risk_analyzer: flag missing skills, low exp, instability"]
    Normalize --> Strengths["strengths: identify matched skills"]
    Scorer --> ResultRow["Result row: name, score, skills, exp, strengths, risks"]
    RiskAnalyzer --> ResultRow
    Strengths --> ResultRow
    ResultRow --> Sort["Sort by score descending"]
    Sort --> QuickOutput["Print TOP CANDIDATES summary"]
    QuickOutput --> Evaluator["hiring_evaluator: LLM rubric evaluation per candidate"]
    Evaluator --> FinalOutput["Print detailed rubric reports"]
```



**LLM call count per run:** 1 (goal) + N (resumes) + N (evaluations) = **2N + 1** calls.

---

## 2. Architecture Breakdown

### Agent role ([agent.py](ai-hiring-agent/agent.py))

- Orchestrates the entire pipeline sequentially
- Owns the file-discovery loop, normalization, and result assembly
- Returns `(job, results)` to the caller

### Tool responsibilities


| Tool          | File                                                                   | Input                  | Output                                 | LLM? |
| ------------- | ---------------------------------------------------------------------- | ---------------------- | -------------------------------------- | ---- |
| Goal Parser   | [goal_parser.py](ai-hiring-agent/tools/goal_parser.py)                 | user string            | `{role, skills, priorities}`           | Yes  |
| File Loader   | [file_loader.py](ai-hiring-agent/tools/file_loader.py)                 | file path              | raw text                               | No   |
| Resume Parser | [resume_parser.py](ai-hiring-agent/tools/resume_parser.py)             | raw text               | `{name, skills, experience, projects}` | Yes  |
| Normalizer    | [candidate_normalize.py](ai-hiring-agent/tools/candidate_normalize.py) | raw LLM output         | clean str/list                         | No   |
| Scorer        | [scorer.py](ai-hiring-agent/tools/scorer.py)                           | candidate + job        | int score                              | No   |
| Risk Analyzer | [risk_analyzer.py](ai-hiring-agent/tools/risk_analyzer.py)             | candidate + job        | list of risk strings                   | No   |
| Strengths     | [strengths.py](ai-hiring-agent/tools/strengths.py)                     | candidate + job        | list of strength strings               | No   |
| Evaluator     | [hiring_evaluator.py](ai-hiring-agent/tools/hiring_evaluator.py)       | goal + job + candidate | rubric text block                      | Yes  |
| Skill Utils   | [skill_utils.py](ai-hiring-agent/tools/skill_utils.py)                 | skill strings          | bool match                             | No   |


### Data flow

- `main.py` calls `run_agent` then `evaluate_candidate` per result
- `run_agent` calls tools in strict sequence (no parallelism, no branching)
- All LLM communication goes through `utils/groq_client.py` -> `utils/llm_json.py`

---

## 3. What Is Already Good

### Engineering

- **Clean separation of concerns**: each tool is a single file with a single responsibility. No god-module.
- **Normalized skill matching** via `skill_utils.py` is shared across scorer, risks, and strengths -- avoids "next.js vs nextjs" drift.
- `**llm_json.py`** handles markdown fences, leading prose, and `raw_decode` -- much more robust than raw `json.loads`.
- `**candidate_normalize.py`** handles dict/list/str/None experience variants from the LLM -- real-world defensive code.
- `**json_response=True`** on Groq steers the model toward valid JSON, reducing parse failures.
- **System prompt** for the evaluator is well-structured and rubric-specific.
- **Lazy import** for `python-docx` means PDF-only users don't need it installed.

### Product

- Two-phase output (quick summary + detailed rubric) gives both a glanceable ranking and deep justification.
- Risk and strength analysis makes the output *decision-useful*, not just a score dump.
- The evaluator rubric (Skill Match / Experience / Depth / Project / Risk) is a defensible, weighted framework.

---

## 4. Gaps and Weaknesses

### 4a. Missing edge cases

- `**candidate["name"]` KeyError**: `agent.py` line 55 uses `candidate["name"]` (not `.get()`). If the LLM omits `name`, the whole run crashes.
- `**data/resumes/` missing**: `os.listdir(resume_dir)` with no existence check -- `FileNotFoundError` if dir is absent.
- **Empty resume dir**: silently returns empty results with no user feedback.
- **Corrupt/password-protected PDF**: `pdfplumber.open()` will throw; no try/except.
- **Groq network/rate-limit errors**: `client.chat.completions.create()` has zero exception handling. A 429 or timeout kills the run mid-pipeline.
- **LLM returns partial JSON**: e.g. `{"name": "X", "skills": "React"}` (skills as string, not list). `normalize_skills` handles this, but `name` being a list or missing is not handled.

### 4b. Weak logic

- **Scorer is hardcoded for React**: `scorer.py` line 22-23 gives `+1` bonus specifically for React regardless of the hiring goal. If you search for "Python backend developers", React still gets a bonus.
- `**job["role"]` and `job["priorities"]` are never used**: the goal parser extracts them, but scorer/risk/strengths only look at `job["skills"]`. The `priorities` field is dead weight.
- **Scorer has no experience component**: a 10-year React expert and a fresher with React on a tutorial project get the same skill-match score.
- **Risk analyzer `"0" in exp_str` regex**: now tightened to `\b0\s+years?\b`, but the entire experience-based risk depends on `_extract_years` finding "X years" in text. Many real PDFs say "Feb 2025 -- Present" with no explicit year count, so `years` is `None` and the candidate gets no experience risk or credit.
- **Strengths "Good React experience"**: suppressed when React is the *only* matched skill, but the logic is confusing -- `skill_matches("react", matched_labels)` is checking if "react" matches a list of *job skill labels*, not candidate skills.

### 4c. Potential bugs

- `**main.py` line 2 indentation**: `from tools.hiring_evaluator import evaluate_candidate` has leading whitespace in the actual file -- this could cause `IndentationError` if whitespace is inconsistent (currently works because Python ignores it at module level, but it's fragile).
- `**risk_analyzer._looks_like_current_role`** only checks for "present"/"current"/"ongoing" in `exp_str`. If experience is a list of jobs where *one* is "present", it won't flag missing years on others.
- `**normalize_experience` calls `str(value)` on dicts**: if a dict doesn't match `_format_work_entry`'s expected keys, you get an empty string and lose all experience data silently.

### 4d. Scalability

- **Serial LLM calls**: 2N+1 Groq requests run sequentially. With 50 resumes, that's 101 API calls one-at-a-time.
- **No caching**: re-running with the same resumes re-parses everything.
- **All resumes in memory**: for hundreds of large PDFs this could be an issue, though unlikely at current scale.
- **No database**: results are printed and lost. No way to compare across runs.

---

## 5. Improvements (HIGH PRIORITY)

### 5a. Scoring logic

- **Remove the hardcoded React bonus** in `scorer.py`. Instead, use `job["priorities"]` to weight certain skills higher.
- **Add experience scoring**: parse years and add points for relevant experience (e.g. +1 per 2 years, capped).
- **Add project scoring**: if `projects` mention the required stack, add points.
- **Normalize the final score to 0-10 or 0-5** so it's comparable across different job requirements.

### 5b. Risk analysis

- **Use the LLM for experience extraction**: instead of regex, ask the resume parser to return `experience_years: number | null` explicitly. The prompt already guides structure -- add the field.
- **Domain mismatch risk**: if `job["role"]` is "frontend" but candidate skills are all backend/data, flag it.
- **Overqualification risk**: if a candidate has 15 years and you asked for junior, flag it.

### 5c. Prompt engineering

- `**goal_parser`**: the prompt should specify that `skills` must be an array of *individual technology names*, not phrases. Add a one-shot example.
- `**resume_parser`**: add `experience_years` (number or null) to the schema. Add a one-shot example of expected output for a sample resume. This dramatically reduces format drift.
- **Both parsers**: add `"Do not include any text outside the JSON object"` as the final instruction line.
- `**hiring_evaluator`**: consider sending all candidates in one call (batched) instead of N separate calls. This halves API usage and lets the model compare candidates against each other for relative scoring.

### 5d. Error handling

- Wrap `parse_resume` and `parse_goal` calls in try/except with meaningful error messages (skip resume on failure, don't crash the whole run).
- Wrap `pdfplumber.open()` in try/except for corrupt files.
- Add retry logic (exponential backoff) around `call_llm` for transient Groq failures.
- Validate that `parse_llm_json` output contains required keys (`name` at minimum) before proceeding.

---

## 6. Code Quality Review

### Folder structure

```
ai-hiring-agent/
  main.py          -- CLI entry
  agent.py         -- orchestrator
  test.py          -- ad-hoc smoke test (not a real test)
  requirements.txt
  .env / .gitignore
  tools/           -- all domain tools
  utils/           -- LLM client + JSON parser
  data/resumes/    -- input files
```

**Verdict**: clean and intuitive. Minor nit: `candidate_normalize.py` is in `tools/` but it's really a utility -- could live in `utils/`. Not a big deal at this scale.

### Modularity

- Good: each tool is independently testable.
- Missing: **no `__init__.py`** files in `tools/` or `utils/`. Works because Python 3 treats them as namespace packages, but explicit `__init__.py` is better practice for packaging.
- `agent.py` does too much normalization inline. Consider a `normalize_candidate(raw_dict)` function that does all three normalizations in one call.

### Naming

- Generally clear. `strengths.py` exporting `extract_strengths` is good.
- `skill_utils.py` is fine but `skill_matching.py` would be more descriptive.
- `candidate_normalize.py` -> `normalize.py` or `normalizers.py` would be shorter.

### Best practices gaps

- **No type hints on most functions**: `agent.py`, `main.py`, `goal_parser.py` have no annotations. `risk_analyzer`, `strengths`, `scorer` have some.
- **No docstrings** on most public functions.
- **No automated tests**: `test.py` is a manual print. No pytest, no CI.
- `**__pycache__/` exists in repo**: `.gitignore` lists it but it's already tracked (visible in file listing).
- `**.DS_Store` tracked**: same issue -- in `.gitignore` but already committed.
- **No logging**: all output is `print()`. No log levels, no structured logging.

---

## 7. Production Readiness

To move from "demo" to "production":

- **Configuration**: extract model name, resume directory, supported extensions, scoring weights into a `config.py` or `config.yaml`. Don't hardcode `"llama-3.3-70b-versatile"` in `groq_client.py`.
- **Error handling**: every external call (Groq API, file I/O, PDF parsing) needs try/except with graceful degradation.
- **Retry logic**: Groq rate limits and transient failures need exponential backoff.
- **Validation layer**: after `parse_llm_json`, validate required keys exist and have expected types. Use Pydantic models or simple dict checks.
- **Logging**: replace `print()` with Python `logging` module. Add log levels (DEBUG for LLM responses, INFO for pipeline steps, ERROR for failures).
- **Tests**: unit tests for normalizers, scorer, risk analyzer, skill matching. Integration test with mocked LLM responses.
- **Async / parallel**: use `asyncio` + Groq async client to parse resumes concurrently.
- **Persistence**: save results to JSON/SQLite/CSV so evaluations are not lost.
- **Rate limiting**: track Groq usage and throttle if approaching limits.
- **Security**: `.env` with API key is fine for dev; for prod, use environment variables or a secrets manager. Never log API keys.
- **Docker**: add a `Dockerfile` for reproducible deployment.

---

## 8. Suggestions for Differentiation

These are features that would make this project stand out competitively:

- **Semantic / embedding-based matching**: instead of substring skill matching, embed job requirements and candidate skills using a sentence-transformer and compute cosine similarity. This catches "React Native" vs "React.js" vs "ReactJS" without regex heuristics.
- **Comparative ranking**: send all candidates to the LLM in one batch and ask it to *rank* them against each other with justification. This produces better relative assessments than independent evaluations.
- **Structured PDF extraction with layout awareness**: use `pdfplumber`'s table/section detection to identify resume sections (Education, Experience, Skills) before sending to the LLM. This improves parse quality for complex layouts.
- **Feedback loop**: let the recruiter accept/reject candidates and store those decisions. Over time, use this to tune scoring weights.
- **Multi-role support**: allow batch evaluation against multiple job descriptions in one run.
- **Export to PDF/HTML report**: generate a polished, shareable hiring report with charts (skill coverage radar, score distribution).
- **Web UI**: even a simple Streamlit or Gradio frontend turns this from a CLI tool into a product demo that non-technical stakeholders can use.
- **Resume deduplication**: detect if the same person appears twice (different file names, same content).
- **Bias detection**: flag if the system is inadvertently penalizing candidates based on non-skill factors.
- **Configurable rubric**: let the user define their own scoring weights and risk thresholds per job posting.

