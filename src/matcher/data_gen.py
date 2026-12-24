"""Deterministic synthetic data generator for the Resume Matcher AI project.

Week 1 deliverable (Placement.pk Applied AI & Machine Learning virtual
internship): a seeded generator that produces byte-identical output on every
run and on every machine, so any teammate can clone the repository, run one
command, and reproduce the exact same dataset and test results.

The generator produces:

* 300 synthetic candidates
  (candidate_id, city, years_exp, raw_skills, resume_text)
* 60 synthetic job postings
  (job_id, title, required_skills, preferred_skills, created_at)
* 1,200 application outcomes
  (candidate_id, job_id, applied_at, shortlisted) spanning 6 months

Realistic messiness is baked in on purpose: mixed casing ("Python",
"python "), aliases ("Node.js" vs "NodeJS"), and sparse fresh-graduate
profiles with very few skills. Week 2 will normalise these strings; Week 1
only has to generate them reproducibly.

Usage:
    python -m src.matcher.data_gen            # writes data/synthetic/*.jsonl
    python -m src.matcher.data_gen --seed 42  # explicit seed (default: 42)
"""

from __future__ import annotations

import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path

# ---------------------------------------------------------------------------
# Fixed vocabularies. Everything below is a constant so that the only source
# of variation is the seeded RNG passed through generate_dataset().
# ---------------------------------------------------------------------------

CITIES = [
    "Karachi",
    "Lahore",
    "Islamabad",
    "Rawalpindi",
    "Faisalabad",
    "Multan",
    "Peshawar",
    "Quetta",
    "Hyderabad",
    "Sialkot",
]

# Canonical skill -> messy surface forms seen on real resumes.
# The Week 2 taxonomy/normaliser will map every variant back to the key.
SKILL_VARIANTS = {
    "Python": ["Python", "python ", "PYTHON", "Py"],
    "JavaScript": ["JavaScript", "javascript", "JS", "java script"],
    "TypeScript": ["TypeScript", "typescript", "TS"],
    "Node.js": ["Node.js", "NodeJS", "node", "Node"],
    "React": ["React", "react.js", "ReactJS", "REACT"],
    "SQL": ["SQL", "sql", "Sql"],
    "PostgreSQL": ["PostgreSQL", "postgres", "Postgres"],
    "Machine Learning": ["Machine Learning", "machine learning", "ML"],
    "Data Analysis": ["Data Analysis", "data analysis", "data analytics"],
    "Pandas": ["Pandas", "pandas"],
    "NumPy": ["NumPy", "numpy", "NUMPY"],
    "scikit-learn": ["scikit-learn", "sklearn", "Scikit Learn"],
    "TensorFlow": ["TensorFlow", "tensorflow", "TF"],
    "PyTorch": ["PyTorch", "pytorch", "torch"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Django": ["Django", "django"],
    "Docker": ["Docker", "docker"],
    "Git": ["Git", "git", "GIT"],
    "AWS": ["AWS", "aws", "Amazon Web Services"],
    "Excel": ["Excel", "excel", "MS Excel"],
    "Communication": ["Communication", "communication", "comms"],
    "Java": ["Java", "java", "JAVA"],
    "C++": ["C++", "c++", "cpp"],
    "HTML": ["HTML", "html", "HTML5"],
    "CSS": ["CSS", "css", "CSS3"],
}

CANONICAL_SKILLS = sorted(SKILL_VARIANTS)

JOB_TITLES = [
    "Junior Python Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Data Analyst",
    "Machine Learning Intern",
    "AI Engineer",
    "Software Engineer",
    "React Developer",
    "Node.js Developer",
    "Data Scientist",
    "ML Engineer",
]

# All timestamps live inside this fixed 6-month window so repeated runs are
# identical regardless of the calendar date on which they are executed.
WINDOW_START = date(2026, 1, 1)
WINDOW_DAYS = 181  # 2026-01-01 .. 2026-06-30 inclusive (6 months)

NUM_CANDIDATES = 300
NUM_JOBS = 60
NUM_OUTCOMES = 1200


def _messy(rng: random.Random, canonical_skill: str) -> str:
    """Return one messy surface form of a canonical skill."""
    return rng.choice(SKILL_VARIANTS[canonical_skill])


def _resume_text(rng: random.Random, city: str, years_exp: int,
                 skills: list[str]) -> str:
    """Build a short synthetic resume summary (sparse for fresh graduates)."""
    if years_exp == 0 and len(skills) <= 2:
        # Sparse / fresh-graduate profile: deliberately thin.
        return rng.choice([
            f"Fresh graduate based in {city}. Looking for an internship.",
            f"Recent graduate from {city} seeking a first role in tech.",
            f"Entry-level candidate in {city}. Eager to learn.",
        ])
    skill_text = ", ".join(skills) if skills else "general software tools"
    return (
        f"Software professional based in {city} with {years_exp} years of "
        f"experience. Skills include {skill_text}. "
        f"Interested in building practical, data-driven products."
    )


def _generate_candidates(rng: random.Random) -> list[dict]:
    candidates = []
    for index in range(1, NUM_CANDIDATES + 1):
        city = rng.choice(CITIES)
        # Weighted experience: many juniors, fewer seniors.
        years_exp = rng.choices(
            population=list(range(0, 13)),
            weights=[18, 16, 14, 12, 10, 8, 6, 5, 4, 3, 2, 1, 1],
            k=1,
        )[0]

        if years_exp == 0 and rng.random() < 0.45:
            # Sparse fresh-graduate profile: 0-2 raw skills.
            skill_count = rng.randint(0, 2)
        else:
            skill_count = rng.randint(3, 8)

        canonical = rng.sample(CANONICAL_SKILLS, skill_count)
        raw_skills = [_messy(rng, skill) for skill in canonical]

        candidates.append({
            "candidate_id": f"CAND-{index:04d}",
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": _resume_text(rng, city, years_exp, raw_skills),
            # Kept out of the written JSONL; used only to score outcomes
            # realistically before the record is finalised.
            "_canonical_skills": canonical,
        })
    return candidates


def _generate_jobs(rng: random.Random) -> list[dict]:
    jobs = []
    for index in range(1, NUM_JOBS + 1):
        title = rng.choice(JOB_TITLES)
        required_count = rng.randint(3, 5)
        preferred_count = rng.randint(1, 3)
        picked = rng.sample(CANONICAL_SKILLS, required_count + preferred_count)
        required = picked[:required_count]
        preferred = picked[required_count:]

        # Jobs are posted in the first four months so applications can
        # realistically follow them inside the 6-month window.
        created = WINDOW_START + timedelta(days=rng.randint(0, 119))

        jobs.append({
            "job_id": f"JOB-{index:03d}",
            "title": title,
            "required_skills": required,
            "preferred_skills": preferred,
            "created_at": created.isoformat(),
            "_created_date": created,
        })
    return jobs


def _generate_outcomes(rng: random.Random, candidates: list[dict],
                       jobs: list[dict]) -> list[dict]:
    outcomes = []
    seen_pairs: set[tuple[str, str]] = set()

    while len(outcomes) < NUM_OUTCOMES:
        candidate = rng.choice(candidates)
        job = rng.choice(jobs)
        pair = (candidate["candidate_id"], job["job_id"])
        if pair in seen_pairs:
            continue  # one application per candidate per job
        seen_pairs.add(pair)

        # Applications arrive after the job is posted, within the window.
        latest_offset = WINDOW_DAYS - 1 - (job["_created_date"] - WINDOW_START).days
        applied = job["_created_date"] + timedelta(
            days=rng.randint(0, max(0, min(60, latest_offset)))
        )

        # Shortlisting is more likely when skills overlap and experience is
        # higher, but never guaranteed: outcomes stay realistically noisy.
        overlap = len(
            set(candidate["_canonical_skills"]) & set(job["required_skills"])
        )
        probability = 0.08 + 0.16 * overlap + 0.015 * candidate["years_exp"]
        probability = min(probability, 0.92)
        shortlisted = 1 if rng.random() < probability else 0

        outcomes.append({
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied.isoformat(),
            "shortlisted": shortlisted,
        })

    # Stable order independent of sampling order.
    outcomes.sort(key=lambda row: (row["applied_at"], row["candidate_id"],
                                   row["job_id"]))
    return outcomes


def generate_dataset(seed: int = 42) -> dict[str, list[dict]]:
    """Generate the full synthetic dataset deterministically.

    Two calls with the same seed return equal datasets, and the JSONL files
    written from them are byte-identical across runs and machines. No wall
    clock, no global RNG state, and no paid API keys are involved.

    Returns:
        {"candidates": [...300...], "jobs": [...60...],
         "outcomes": [...1200...]}
    """
    rng = random.Random(seed)

    candidates = _generate_candidates(rng)
    jobs = _generate_jobs(rng)
    outcomes = _generate_outcomes(rng, candidates, jobs)

    # Strip internal helper fields before returning the public records.
    for candidate in candidates:
        candidate.pop("_canonical_skills", None)
    for job in jobs:
        job.pop("_created_date", None)

    return {
        "candidates": candidates,
        "jobs": jobs,
        "outcomes": outcomes,
    }


def write_dataset(dataset: dict[str, list[dict]], output_dir: Path) -> dict[str, Path]:
    """Write the dataset as JSONL files and return the paths written."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written = {}
    for name in ("candidates", "jobs", "outcomes"):
        path = output_dir / f"{name}.jsonl"
        lines = [
            json.dumps(record, ensure_ascii=False, sort_keys=True)
            for record in dataset[name]
        ]
        # Fixed "\n" line endings keep files byte-identical across platforms.
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        written[name] = path
    return written


def _default_output_dir() -> Path:
    """data/synthetic/ relative to the repository root."""
    return Path(__file__).resolve().parents[2] / "data" / "synthetic"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate the deterministic synthetic resume-matcher dataset."
    )
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed (default: 42)")
    parser.add_argument("--output-dir", type=Path, default=_default_output_dir(),
                        help="Directory for the JSONL files "
                             "(default: data/synthetic)")
    args = parser.parse_args()

    dataset = generate_dataset(seed=args.seed)
    written = write_dataset(dataset, args.output_dir)

    for name, path in written.items():
        print(f"{name}: {len(dataset[name])} records -> {path}")


if __name__ == "__main__":
    main()
