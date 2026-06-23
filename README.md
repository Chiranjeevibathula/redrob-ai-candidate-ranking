# Redrob AI Candidate Ranker

CPU-only hybrid ranker for the India Runs Data & AI Challenge.

## Current version

`rank_candidates.py` is the improved deterministic ranker. It scores candidates using:

- JD skill fit: retrieval, ranking, embeddings, vector DBs, Python, evaluation metrics.
- Production evidence: shipped systems, scale, recruiter/product language, on-call and latency signals.
- Product/startup fit: product-company and early-stage experience.
- Redrob behavior: recency, open-to-work, recruiter response rate, response speed, GitHub activity, recruiter saves, interview completion, offer acceptance, verified contact.
- Trap penalties: services-only background, research-heavy/non-hands-on titles, keyword stuffing, non-IR AI focus, inactive profiles, low response rate, long notice periods, and career-duration mismatch.

## Run

```bash
python rank_candidates.py --input candidates.jsonl --output submission.csv
python validate_submission.py submission.csv
```

The ranking step is CPU-only, uses no network, no GPU, and completed on the full 100k candidate file in about 26 seconds in this environment.

## Files

- `rank_candidates.py` — improved production-ready ranker.
- `rank_candidates_baseline.py` — earlier baseline kept for comparison.
- `submission_improved.csv` — latest valid top-100 submission candidate file.
- `submission_baseline.csv` — earlier baseline output.
