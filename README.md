# Survey Data Cleaning & Analytics ETL Pipeline

A containerized Python ETL pipeline that cleans raw survey exports, enforces opt-in consent filtering, normalizes mixed-format metrics, maps open-text tokens via codebooks, and exports analysis-ready datasets.

## Privacy & Data Protection (Datenschutz)
The original university survey workbook is omitted from this repository in compliance with data protection (*Datenschutz*) requirements. A synthetic dataset (`data/sample_data.xlsx`) matching the exact schema and edge cases is included so the pipeline and unit tests can be executed safely.

## Key Analytical Findings (Original Dataset)
- **Strict Opt-In Consent Filtering:** Removed 26 non-consenting or unanswered records alongside duplicate IDs and empty ghost rows to uphold data ethics and analytical validity.
- **Self vs. Peer Perception Gap:** 56.8% of respondents cited `SCHEDULE` as their own primary motivation, whereas they estimated only 38.6% of their peers chose `SCHEDULE` (~18.2 percentage-point gap).

## Project Structure
- `src/cleaning_pipeline.py` — Modular ETL pipeline (`load_workbook`, `clean_responses`, `normalize_features`, `run_pipeline`).
- `tests/test_pipeline.py` — Automated `pytest` suite verifying deduplication, ghost filtering, percentage normalization, and regex extraction.
- `data/sample_data.xlsx` — Synthetic multi-sheet Excel dataset for testing.
- `Dockerfile` — Reproducible Python 3.12 container running `pytest` and the ETL script.
- `.github/workflows/ci.yml` — Continuous integration workflow running `pytest` automatically on every push.

## Quick Start with Docker
Build the Docker image:
```bash
docker build -t survey-etl-pipeline .
```

Run the test suite and ETL pipeline on the sample dataset:
```bash
docker run --rm -v "$(pwd)/output:/app/output" survey-etl-pipeline
```
