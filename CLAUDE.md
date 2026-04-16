# TLB Artefacts

Streamlit app that generates Product & Tech artefacts for Talabat's Growth team.

## What it does

Three artifact generators that pull data from Jira OKR epics (Q2 Y26) and produce:
- **Google Slides** from a branded template (find-and-replace placeholders)
- **Slack messages** formatted for channel posting
- **Email drafts** for MD updates per market

It uses Claude API (Sonnet for analysis, Haiku for formatting) to parse PRDs, Eppo experiment data, and Jira fields into structured outputs.

## Stack

- **Python / Streamlit** — runs on `localhost:8501`
- **Claude API** (anthropic SDK) for AI analysis
- **Jira REST API** for OKR hierarchy (Objectives → KRs → Initiatives → Epics)
- **Google Workspace** (Slides, Drive, Docs, Gmail) via OAuth2
- **Slack** via webhook + bot token
- **Eppo** for experiment metrics

## Run

```bash
streamlit run app.py
```

## Project structure

```
app.py              — Main Streamlit app (all 3 generators)
config.py           — Constants: Jira IDs, Google folder IDs, API keys, market config
requirements.txt    — Python dependencies
.env                — Secrets (see .env.example)
prompts/            — Claude prompt templates per output type
services/           — Integration modules:
  jira_service.py   — Fetch OKR tree from Jira
  ai_service.py     — Claude API calls
  google_slides.py  — Slide generation from template
  google_drive.py   — Drive folder/file ops
  google_docs.py    — Doc creation
  gmail_service.py  — Draft/send emails
  slack_service.py  — Post to Slack channels
  eppo_service.py   — Pull experiment results
  sent_tracker.py   — Track what's been sent
  google_auth.py    — OAuth2 flow
data/               — Local cache / exported data
```

## Key config (config.py)

- OKR objectives: `TLBPT-252` through `TLBPT-259`, `TLBPT-317`
- Jira site: `deliveryhero.atlassian.net` (cloud ID `89647aba-...`)
- Google Slides template: `1SwH4X7Qf7lOVs7WPa3ihueEOfw9g3_1iHcXsUqX5AjE`
- Markets: UAE, KSA, Kuwait, Bahrain, Qatar, Oman, Jordan, Iraq, Egypt
- Qualifying statuses for artifact generation: `Done`, `Experiment`

## Owner

Miriam Velloso — Product Ops, Growth team (miriam.velloso@talabat.com)
