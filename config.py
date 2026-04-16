"""TLB Artefacts — Configuration constants."""

import os
from dotenv import load_dotenv

load_dotenv()

# --- Jira ---
JIRA_CLOUD_ID = "89647aba-aaa1-4669-9f6d-a9ad8db6435e"
JIRA_SITE = "deliveryhero.atlassian.net"
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN", "")
# Q2Y26 Objectives — each contains Key Results → Initiatives → Epics
OKR_OBJECTIVES = {
    "TLBPT-252": "[Q2Y26] O1. Grow G&R",
    "TLBPT-253": "[Q2Y26] O2. Redefine Customer and Partner peace of mind",
    "TLBPT-254": "[Q2Y26] O3. Boost MAUs",
    "TLBPT-255": "[Q2Y26] O4. Grow tPro",
    "TLBPT-256": "[Q2Y26] O5. Drive sustainable topline growth",
    "TLBPT-317": "[Q2Y26] O6. Establish a personalisation engine",
    "TLBPT-257": "[Q2Y26] O7. Best new growth initiatives",
    "TLBPT-258": "[Q2Y26] O8. Grow NMR & NCR",
    "TLBPT-259": "[Q2Y26] O9. Global migrations and Foundations",
}
OKR_DEFAULT_KEY = "TLBPT-317"  # Default to O6 (personalisation)

# Jira custom fields
FIELD_EPPO_LINK = "customfield_10513"      # Dashboard / Eppo Link
FIELD_PRD_LINK = "customfield_10364"       # Link to Documentation / PRD

# Statuses that qualify for artifact generation
QUALIFYING_STATUSES = {"Done", "Experiment"}

# --- Google Workspace ---
GOOGLE_EMAIL = "miriam.velloso@talabat.com"
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

# Google Slides template
SLIDES_TEMPLATE_ID = "1SwH4X7Qf7lOVs7WPa3ihueEOfw9g3_1iHcXsUqX5AjE"
SLIDES_DEST_FOLDER = "13DiB-pcXICYWI4SDSyT_egjIYFk5nQf7"
MONTHLY_FOLDER_PARENT = "1pzqdqARkevioox29zvLDY1tQQ_zsm4re"  # Q2Y26 parent

# Pre-existing OKR subfolders under Q2Y26
OKR_FOLDERS = {
    "TLBPT-252": "1Yei01HXBqzC_YlDl2ECFuB_nMhmJDK2t",  # OKR1
    "TLBPT-253": "13cwhWXWCvtkInvOPDHqOzoFC3BrvOhxI",  # OKR2
    "TLBPT-254": "10-3lRQPnhAKGjC__vDaPyhxSU0RBmo01",  # OKR3
    "TLBPT-255": "1AzBvZKf3H2SPDln3fgCFeFF49Q2T48nO",  # OKR4
    "TLBPT-256": "1KzVsFG7o5suiIeShfUAlaPO6jOOiaQ39",  # OKR5
    "TLBPT-317": "1khpXt2Ir4_XexpblFwaIclYezutMsIsk",  # OKR6
    "TLBPT-257": "1FRETBaZZRDn1UIFMe6uOrGciH6NYKwCU",  # OKR7
    "TLBPT-258": "1DAzCWNpXrKnQzW8TnwpVUV0aFpGnt8CL",  # OKR8
}

# Slide placeholder keys (text to find-and-replace in the template)
SLIDE_PLACEHOLDERS = {
    "title": "Title",
    "problem": "[Define the customer problem you're solving]",
    "solution": "[Brief description of the solution]",
    "status": "[Experiment, Shipped, etc + Expected dates]",
    "impact": "[Either estimated or actual impact on the key metric]",
    "eppo_link": "[Eppo Link]",
    "prd_link": "[PRD link]",
}

# --- Anthropic ---
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL_FAST = "claude-haiku-4-5-20251001"
MODEL_DEFAULT = "claude-sonnet-4-6"

# --- Slack ---
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN", "")
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL", "")

# --- Eppo ---
EPPO_API_KEY = os.getenv("EPPO_API_KEY", "")
EPPO_BASE_URL = "https://eppo.cloud/api/v1"

# --- Gmail ---
GMAIL_RECIPIENTS_MD = os.getenv("GMAIL_RECIPIENTS_MD", "")  # comma-separated

# --- Markets & MD contacts ---
# Map market name → MD email address
# Update these with actual MD emails for each market
MARKETS_MD_EMAILS = {
    "UAE": os.getenv("MD_EMAIL_UAE", ""),
    "KSA": os.getenv("MD_EMAIL_KSA", ""),
    "Kuwait": os.getenv("MD_EMAIL_KUWAIT", ""),
    "Bahrain": os.getenv("MD_EMAIL_BAHRAIN", ""),
    "Qatar": os.getenv("MD_EMAIL_QATAR", ""),
    "Oman": os.getenv("MD_EMAIL_OMAN", ""),
    "Jordan": os.getenv("MD_EMAIL_JORDAN", ""),
    "Iraq": os.getenv("MD_EMAIL_IRAQ", ""),
    "Egypt": os.getenv("MD_EMAIL_EGYPT", ""),
}

# Keywords to detect market from epic/experiment titles
MARKET_KEYWORDS = {
    "UAE": ["uae", "united arab", "dubai", "abu dhabi"],
    "KSA": ["ksa", "saudi", "riyadh", "jeddah"],
    "Kuwait": ["kuwait", "kwt"],
    "Bahrain": ["bahrain", "bhr"],
    "Qatar": ["qatar", "qat", "doha"],
    "Oman": ["oman", "omn"],
    "Jordan": ["jordan", "jor", "amman"],
    "Iraq": ["iraq", "irq"],
    "Egypt": ["egypt", "egy", "cairo"],
}
