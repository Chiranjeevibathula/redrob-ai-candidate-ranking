# 🚀 Redrob AI Candidate Ranking System

> Intelligent recruiter-style candidate discovery and ranking for the Redrob India.Runs Data & AI Challenge.

---

## Overview

Traditional recruitment systems rely heavily on keyword matching.

A candidate who repeatedly mentions "LLM", "RAG", or "Vector Database" may rank highly, even if they have never built production systems. At the same time, strong candidates are often missed because their experience is described differently.

This project addresses that problem by building a multi-signal candidate ranking engine that evaluates candidates the way an experienced recruiter would:

- Technical skill fit
- Retrieval and ranking expertise
- Production engineering experience
- Product/startup background
- Recruiter engagement signals
- Candidate availability
- Risk and profile quality indicators

The system processes candidate profiles and produces a ranked shortlist of the top candidates for a Senior AI Engineer role.

---

# Challenge Objective

Given:

- A job description
- 100,000 candidate profiles
- Candidate career history
- Skills
- Education
- Redrob behavioral signals

The objective is to identify and rank the most relevant candidates instead of relying on keyword matching.

The final output is a ranked list of the Top 100 candidates.

---

# Solution Philosophy

Recruiters do not hire based on keywords.

Recruiters evaluate:

- Has this candidate built similar systems?
- Can they operate production workloads?
- Do they have relevant domain expertise?
- Are they responsive and actively looking?
- Can they realistically join?
- Is their profile trustworthy?

This solution mirrors that process.

---

# Ranking Methodology

The ranking engine combines multiple independent signals.

## 1. Technical Skill Fit

Candidates receive positive scores for demonstrated expertise in:

### Retrieval & Search

- Retrieval Systems
- Semantic Search
- Hybrid Search
- BM25
- Ranking Systems
- Re-ranking
- Learning-to-Rank
- Recommendation Systems

### Vector Search & Embeddings

- FAISS
- Pinecone
- Weaviate
- Qdrant
- Milvus
- Elasticsearch
- OpenSearch
- Embedding Models
- Vector Databases

### AI / LLM Engineering

- LLMs
- RAG Pipelines
- Fine-Tuning
- LoRA
- QLoRA
- PEFT

### Core Engineering

- Python
- Data Processing
- Production Backend Systems

---

## 2. Experience Fit

The target role expects experienced hands-on engineers.

The ranking engine rewards candidates whose experience falls within an optimal range:

- Ideal: 5–9 years
- Acceptable: 4–11 years
- Reduced score outside target range

This prevents over-ranking junior candidates or highly mismatched senior profiles.

---

## 3. Production Engineering Evidence

The system searches career history for evidence that candidates have built and operated real systems.

Positive indicators include:

- Production deployments
- Large-scale systems
- Customer-facing products
- Ownership
- On-call responsibilities
- System implementation
- Performance optimization
- Metrics-driven engineering

Signals such as:

```
built
implemented
deployed
launched
production
scale
owned
on-call
customer
metrics
```

increase ranking confidence.

---

## 4. Product & Startup Experience

Candidates with product-building backgrounds often perform better in AI product organizations.

Additional credit is given for:

- Product companies
- SaaS organizations
- AI-focused companies
- Early-stage startups
- Founding teams
- Series-A environments
- 0-to-1 product building

---

## 5. Retrieval & Ranking Relevance

Since the target role focuses heavily on candidate discovery and ranking systems, additional weight is assigned to:

- Search systems
- Matching engines
- Recommendation engines
- Ranking pipelines
- Retrieval infrastructure

This helps identify candidates with directly transferable experience.

---

## 6. Evaluation & Measurement Signals

Strong AI engineers understand how to evaluate systems.

The ranking engine detects experience with:

- NDCG
- MAP
- MRR
- Offline Evaluation
- Benchmarking
- A/B Testing

Candidates demonstrating evaluation knowledge receive additional ranking weight.

---

## 7. Redrob Behavioral Signals

Technical skills alone do not guarantee hiring success.

The system incorporates platform engagement and recruiter interaction signals.

### Activity Signals

- Recent profile activity
- Profile completeness
- Open-to-work status

### Recruiter Signals

- Recruiter response rate
- Response speed
- Recruiter saves

### Hiring Signals

- Interview completion rate
- Offer acceptance rate

### Trust Signals

- Verified email
- Verified phone

### Engineering Signals

- GitHub activity score

These signals help prioritize candidates who are more likely to engage and convert successfully.

---

# Risk Detection Layer

A major differentiator of this solution is the risk penalty system.

Many profiles appear relevant at first glance but become weaker after deeper inspection.

The engine reduces scores for:

### Profile Mismatch

- Research-only careers
- Academic-only backgrounds
- Non-relevant professions

Examples:

- Lecturer
- Professor
- HR Manager
- Recruiter
- Sales
- Marketing

---

### Keyword Stuffing

Candidates listing many AI keywords without corresponding production evidence are penalized.

Example:

- High AI skill count
- Low production history

This helps prevent inflated rankings.

---

### Services-Only Backgrounds

Profiles dominated by IT services organizations with little product exposure receive a modest penalty.

Examples:

- TCS
- Infosys
- Wipro
- Cognizant
- Capgemini

The goal is not to reject these candidates but to prioritize stronger product-aligned profiles.

---

### Non-Relevant AI Domains

Heavy specialization in unrelated areas such as:

- Computer Vision
- Robotics
- Speech Processing

without retrieval/search experience receives a relevance penalty.

---

### Candidate Availability Risks

Additional penalties are applied for:

- Long notice periods
- Low recruiter responsiveness
- Extended inactivity

---

# Scoring Formula

Final score combines:

```
Technical Skill Score
+ Retrieval Relevance
+ Vector Database Experience
+ Evaluation Knowledge
+ Python Proficiency
+ Production Evidence
+ Experience Fit
+ Startup/Product Fit
+ Behavioral Signals
- Risk Penalties
```

Candidates are then sorted by final score.

The Top 100 candidates are selected for submission.

---

# System Workflow

```text
Job Requirements
        │
        ▼
Candidate Profile Parsing
        │
        ▼
Feature Extraction
        │
        ├── Technical Skills
        ├── Retrieval Signals
        ├── Production Signals
        ├── Startup Signals
        ├── Behavioral Signals
        └── Risk Indicators
        │
        ▼
Weighted Scoring Engine
        │
        ▼
Risk Adjustment Layer
        │
        ▼
Final Candidate Score
        │
        ▼
Rank Candidates
        │
        ▼
Top 100 Output
```

---

# Performance

### Dataset Scale

- 100,000 candidate profiles

### Runtime

- CPU Only
- No GPU Required
- Deterministic Execution

### Output

Produces:

```csv
candidate_id
rank
score
reasoning
```

Compatible with the official challenge validator.

---

# Repository Structure

```text
redrob-ai-candidate-ranking/
│
├── README.md
├── requirements.txt
├── rank_candidates.py
├── submission.csv
│
└── outputs/
    └── diagnostics_top250.csv
```

---

# Submission Validation

The generated output successfully passes the official validation script.

```bash
python3 validate_submission.py submission.csv
```

Output:

```text
Submission is valid.
```

---

# Key Differentiators

✅ Multi-signal ranking instead of keyword matching

✅ Retrieval & ranking focused evaluation

✅ Production engineering evidence scoring

✅ Recruiter behavior modeling

✅ Candidate availability awareness

✅ Risk detection and quality control

✅ Deterministic and explainable rankings

✅ Scalable to 100k candidate profiles

---

# Author

Chiranjeevi Bathula

Redrob India.Runs Data & AI Challenge Submission