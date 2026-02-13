# Customer Support Ticket Router

An AI-powered multi-agent system that analyzes, classifies, and routes customer support tickets using CrewAI and Groq LLM.

## Architecture

Three specialized agents work together in a sequential pipeline:

1. **Triage Specialist** — classifies department, assesses priority, detects sentiment, extracts entities
2. **Resolution Specialist** — searches the FAQ knowledge base and generates a personalized response
3. **QA Auditor** — logs decisions with reasoning and compiles the final structured JSON output

### Tools

| Tool | Purpose |
|------|---------|
| `classify_department` | Routes ticket to Technical, Billing, Sales, or General |
| `assess_priority` | Determines urgency — Low, Medium, High, Critical |
| `extract_entities` | Pulls error codes, versions, amounts, dates, account IDs |
| `analyze_sentiment` | Detects Frustrated, Angry, Anxious, Neutral, Satisfied |
| `search_faq` | Searches a mock knowledge base for matching solutions |
| `generate_response` | Crafts a personalized customer reply |
| `log_decision` | Logs routing reasoning for audit |

## Setup

```bash
git clone <repo-url>
cd ticket_router

uv sync

cp .env.example .env
# edit .env and paste your GROQ_API_KEY
```

## Usage

```bash
uv run python main.py
```

You'll be prompted to pick a ticket source:
- **Option 1** — 5 predefined edge-case test tickets
- **Option 2** — load N tickets from the CSV dataset
- **Option 3** — enter a custom ticket manually

## Output Format

Each processed ticket produces a JSON object:

```json
{
  "ticket_id": "TICKET-001",
  "department": "Billing",
  "priority": "High",
  "sentiment": "Frustrated",
  "entities": {
    "error_code": "PAY-403",
    "product": "Premium Subscription",
    "issue_type": "Payment Failure"
  },
  "suggested_response": "Dear Sarah...",
  "escalation_required": true,
  "reasoning": "Payment failure with error code, customer expresses urgency and frustration"
}
```

## Project Structure

```
ticket_router/
├── main.py                          # entry point
├── agent/
│   └── support_agent.py             # CrewAI agent orchestration
├── tools/
│   ├── classify_department.py       # department routing
│   ├── assess_priority.py           # urgency assessment
│   ├── extract_entities.py          # entity extraction
│   ├── analyze_sentiment.py         # sentiment detection
│   ├── search_faq.py                # FAQ knowledge base search
│   ├── generate_response.py         # response generation
│   └── log_decision.py              # audit logging
├── dataset/
│   └── customer_support_tickets.csv # 29,807 tickets
├── pyproject.toml
└── README.md
```

## Tech Stack

- **CrewAI** — multi-agent orchestration framework
- **Groq** (Llama 3.3 70B) — fast LLM inference
- **Pandas** — CSV dataset loading
- **python-dotenv** — environment variable management
