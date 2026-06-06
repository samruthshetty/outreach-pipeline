# Automated Outreach Pipeline

A fully automated cold-outreach pipeline that takes a single company domain as input and runs end-to-end — from finding lookalike companies to sending personalized emails — with zero manual steps in between.

## Pipeline Stages

| Stage | Tool | Description |
|-------|------|-------------|
| 1 | Apollo.io API | Enriches seed domain to find industry, then selects lookalike company domains |
| 2 | Prospeo API | Finds C-suite/VP decision-makers at each company |
| 3 | Prospeo API | Resolves verified work emails for each contact |
| 4 | Brevo API | Sends personalized outreach emails automatically |

## How to Run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/outreach-pipeline.git
cd outreach-pipeline

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# 3. Install dependencies
pip install requests python-dotenv

# 4. Set up API keys
cp .env.example .env
# Fill in your API keys in .env

# 5. Run the pipeline
python main.py
```

## Environment Variables

Create a `.env` file with the following keys: