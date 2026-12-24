"""Tests for the deterministic synthetic data generator (Week 1).

The headline test proves reproducibility: two runs with seed=42 produce
exactly the same dataset, so a reviewer cloning this repo gets identical
data and identical test results on any machine.
"""

import json
from datetime import date

from src.matcher.data_gen import generate_dataset, write_dataset


def test_two_runs_with_seed_42_are_identical():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)
    assert run1 == run2


def test_dataset_counts():
    dataset = generate_dataset(seed=42)
    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["outcomes"]) == 1200


def test_candidate_schema():
    dataset = generate_dataset(seed=42)
    for candidate in dataset["candidates"]:
        assert set(candidate) == {
            "candidate_id", "city", "years_exp", "raw_skills", "resume_text",
        }
        assert candidate["candidate_id"].startswith("CAND-")
        assert 0 <= candidate["years_exp"] <= 12
        assert isinstance(candidate["raw_skills"], list)
        assert candidate["resume_text"]


def test_job_schema():
    dataset = generate_dataset(seed=42)
    for job in dataset["jobs"]:
        assert set(job) == {
            "job_id", "title", "required_skills", "preferred_skills",
            "created_at",
        }
        assert job["job_id"].startswith("JOB-")
        assert 3 <= len(job["required_skills"]) <= 5
        assert 1 <= len(job["preferred_skills"]) <= 3
        date.fromisoformat(job["created_at"])  # valid ISO date


def test_outcome_schema_and_references():
    dataset = generate_dataset(seed=42)
    candidate_ids = {c["candidate_id"] for c in dataset["candidates"]}
    job_ids = {j["job_id"] for j in dataset["jobs"]}
    pairs = set()
    for outcome in dataset["outcomes"]:
        assert set(outcome) == {
            "candidate_id", "job_id", "applied_at", "shortlisted",
        }
        assert outcome["candidate_id"] in candidate_ids
        assert outcome["job_id"] in job_ids
        assert outcome["shortlisted"] in (0, 1)
        date.fromisoformat(outcome["applied_at"])
        pair = (outcome["candidate_id"], outcome["job_id"])
        assert pair not in pairs  # no duplicate applications
        pairs.add(pair)


def test_outcomes_span_six_months():
    dataset = generate_dataset(seed=42)
    applied = [date.fromisoformat(o["applied_at"]) for o in dataset["outcomes"]]
    assert min(applied) >= date(2026, 1, 1)
    assert max(applied) <= date(2026, 6, 30)
    # Applications genuinely spread across the window, not one burst.
    months = {d.month for d in applied}
    assert len(months) >= 5


def test_messy_skills_and_sparse_profiles_exist():
    dataset = generate_dataset(seed=42)
    all_raw = [s for c in dataset["candidates"] for s in c["raw_skills"]]
    # Mixed casing / alias messiness is present for Week 2 to normalise.
    assert any(s != s.strip() or s.islower() or s.isupper() for s in all_raw)
    # Sparse fresh-graduate profiles exist.
    assert any(len(c["raw_skills"]) <= 2 for c in dataset["candidates"])


def test_written_jsonl_is_byte_identical(tmp_path):
    dataset = generate_dataset(seed=42)
    first = write_dataset(dataset, tmp_path / "run1")
    second = write_dataset(generate_dataset(seed=42), tmp_path / "run2")
    for name in ("candidates", "jobs", "outcomes"):
        assert first[name].read_bytes() == second[name].read_bytes()
        lines = first[name].read_text(encoding="utf-8").splitlines()
        assert len(lines) == len(dataset[name])
        for line in lines:
            json.loads(line)  # every line is valid JSON


def test_different_seed_gives_different_data():
    assert generate_dataset(seed=42) != generate_dataset(seed=7)
