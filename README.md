# Resume Matcher AI

Smart resume-to-job matching, built week by week during the Placement.pk
Applied AI & Machine Learning virtual internship.

**Week 1 — Project Setup & Skill Data Plan:** a clean Python ML repository
with a deterministic synthetic data generator. Clone it, run one command,
and reproduce the exact same dataset and test results on any normal laptop
CPU — with zero paid API keys.

## Quick start (3 steps)

```bash
# 1. Clone and enter the repository
git clone https://github.com/Rohitghoshrg/resume-matcher-ai.git
cd resume-matcher-ai

# 2. Create a virtual environment and install pinned dependencies
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Generate the dataset and run the tests
python -m src.matcher.data_gen
python -m pytest
```

Expected output of step 3:

```text
candidates: 300 records -> .../data/synthetic/candidates.jsonl
jobs: 60 records -> .../data/synthetic/jobs.jsonl
outcomes: 1200 records -> .../data/synthetic/outcomes.jsonl

9 passed
```

## Sample output counts (seed = 42)

| Dataset    | Records | Notes                                            |
|------------|---------|--------------------------------------------------|
| Candidates | 300     | 58 fresh graduates (0 years), 28 sparse profiles |
| Jobs       | 60      | 3–5 required skills, 1–3 preferred skills        |
| Outcomes   | 1,200   | 308 shortlisted (25.7%), Jan–Jun 2026 (6 months) |

Running the generator twice produces **byte-identical** JSONL files:
the seed is fixed (`random.Random(42)`), all timestamps come from a fixed
2026-01-01 → 2026-06-30 window, and no wall clock or network is involved.

## Repository layout

```text
resume-matcher-ai/
├── src/matcher/
│   ├── __init__.py
│   ├── data_gen.py      # Seeded synthetic candidates, jobs, outcomes
│   ├── taxonomy/        # Week 2: skill normaliser
│   ├── ranking/         # Week 3: hybrid matcher
│   ├── safety/          # Week 4: fairness & prompt guardrails
│   └── api/             # Week 3: FastAPI routes
├── tests/
│   └── test_data_gen.py # Proves two seed=42 runs are identical
├── data/synthetic/      # Generated JSONL files
├── requirements.txt     # Pinned versions (fastapi, pydantic, pytest)
├── .env.example         # Placeholder config only — never real secrets
└── README.md
```

## Synthetic data design

- **Candidates** — `candidate_id`, `city`, `years_exp`, `raw_skills`,
  `resume_text`. Raw skills are deliberately messy: mixed casing
  (`"Python"`, `"python "`, `"PYTHON"`), aliases (`"Node.js"` vs
  `"NodeJS"`, `"ML"` vs `"Machine Learning"`), and sparse fresh-graduate
  profiles with 0–2 skills. Week 2 will normalise them.
- **Jobs** — `job_id`, `title`, `required_skills`, `preferred_skills`,
  `created_at`.
- **Outcomes** — `candidate_id`, `job_id`, `applied_at`, `shortlisted`
  (0/1). One application per candidate per job; applications always fall
  after the job's `created_at` and inside the 6-month window.
  Shortlisting probability rises with skill overlap and experience but
  stays noisy, like real hiring data.

## Roadmap

- **Week 1:** Repository setup + deterministic synthetic data ✅
- **Week 2:** SQL features + skill taxonomy/normaliser
- **Week 3:** Hybrid ranking + FastAPI service
- **Week 4:** Fairness audit + prompt guardrails

## Pull Request summary (Week 1)

Branch: `feat/w1-repo-bootstrap`

- Bootstrapped the `resume-matcher-ai` repository with a clean
  `src/` + `tests/` layout, pinned `requirements.txt`, `.gitignore`,
  and a placeholder-only `.env.example` (zero secrets, zero paid APIs).
- Implemented `generate_dataset(seed=42)` producing 300 candidates,
  60 jobs, and 1,200 application outcomes with realistic messy skill
  strings, sparse fresh-graduate profiles, and 6 months of timestamps.
- Added 9 pytest tests, including the reproducibility proof that two
  `seed=42` runs are identical and that the written JSONL files are
  byte-identical across runs.
