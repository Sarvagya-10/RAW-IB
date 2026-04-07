# Autonomous Personal Intelligence System (Personal RAW/IB)

An event-driven personal automation system that ingests unstructured data (emails, university portals) and converts it into structured, actionable daily execution plans.

---

## Overview

This system eliminates manual planning by automatically:
1. Collecting data from multiple sources (Gmail, university portals)
2. Extracting actionable tasks
3. Prioritizing them
4. Generating a daily execution strategy
5. Delivering tasks via WhatsApp

---

## Architecture

Pipeline:
Data Ingestion → Parsing → Task Extraction → Prioritization → Scheduling → Delivery


---

## Core Components

### 1. Data Ingestion
- `gmail_fetcher.py` → Pulls emails using Gmail API
- `ums_auto.py` → Fetches university updates

### 2. Processing Pipeline
- `extractor.py` → Converts raw data into tasks
- `categoriser.py` → Classifies tasks (academic, admin, etc.)
- `strategist.py` → Prioritizes + schedules tasks

### 3. Intelligence Layer
- Stores intermediate and refined outputs in:
  - `intel.json`
  - `refined_intel.json`

### 4. Execution Layer
- `dhurandhar.py` → Central controller (runs full pipeline)
- `sender.py` → Sends tasks via WhatsApp

---

## Workflow

1. Fetch data from sources
2. Store raw inputs (`info/`)
3. Extract and structure tasks
4. Generate prioritized execution plan
5. Save final strategy (`current_strategy.txt`)
6. Deliver tasks via WhatsApp

---

## Features

- Fully automated daily planning
- Event-driven pipeline
- Multi-source data ingestion
- Real-time task delivery via messaging APIs
- Modular and extensible architecture

---

## Tech Stack

- Python
- Gmail API (IMAP / REST)
- Web automation (for portal scraping)
- WhatsApp Web / API integration
- JSON-based lightweight storage

---

## How to Run
```python interface/dhurandhar.py```

## Future Improvements
- Add ML-based prioritization
- Replace JSON with database (PostgreSQL / Redis)
- Introduce async processing (Celery / Kafka)
- Add feedback loop for adaptive scheduling
- Build dashboard for monitoring + control
I
## Impact
Reduced manual planning effort by ~80%
Enabled consistent, structured daily execution
Converted unstructured inputs into actionable intelligence


## Author

Sarvagya Singh
