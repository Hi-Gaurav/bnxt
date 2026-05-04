# Agentic AI for Banking CRM

An AI agent that helps a Relationship Manager (RM) identify high-potential customers for a personal loan and generate personalized WhatsApp outreach messages.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        RM (User)                            │
│   "Find high-value customers for a personal loan this       │
│    month and generate personalized WhatsApp messages."      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  LangChain Agent (GPT-4o-mini)              │
│              create_agent  +  system prompt                 │
│                                                             │
│   Reasons over tool results, decides next steps,           │
│   maintains conversation state across all tool calls       │
└──────┬──────────┬──────────┬──────────┬──────────┬─────────┘
       │          │          │          │          │
       ▼          ▼          ▼          ▼          ▼
┌──────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────────┐
│  get_    │ │analyze_│ │ score_ │ │recommend│ │ generate_  │
│customers │ │transac-│ │conver- │ │_product │ │  message   │
│          │ │tions   │ │sion    │ │         │ │            │
└────┬─────┘ └───┬────┘ └───┬────┘ └────┬───┘ └─────┬──────┘
     │           │          │           │            │
     ▼           ▼          ▼           ▼            ▼
┌──────────────────────────────────────────────────────────┐
│               Data Layer  /  OpenAI API                  │
│   customers.csv   transactions.csv   GPT-4o-mini (LLM)   │
└──────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                      Final Output                           │
│   Top 5 customers ranked by score, each with:              │
│   - Name, score, recommended product & limit               │
│   - Ready-to-send WhatsApp message                         │
└─────────────────────────────────────────────────────────────┘
```

---

## Execution Flow

```
RM Query
   │
   ▼
1. get_customers("personal loan")
   └─ Reads customers.csv
   └─ Filters out customers with active loans
   └─ Returns: list of candidate customer IDs + profiles
   │
   ▼
2. score_conversion(customer_id)  ← called per candidate
   └─ Reads customers.csv + transactions.csv
   └─ Applies heuristic rules (credit score, EMI ratio, balance, loan status)
   └─ Returns: score 0.0–1.0 + top reason
   │
   ▼
3. Filter: keep top 5 by score where score >= 0.4
   │
   ▼
4. recommend_product(customer_id, score)  ← per top-5
   └─ Reads avg salary from transactions
   └─ Maps to Starter / Standard / Premium Personal Loan
   └─ Returns: product name, loan limit, interest rate
   │
   ▼
5. generate_message(name, phone, product, limit, rate, reason)  ← per top-5
   └─ Calls GPT-4o-mini with a structured prompt
   └─ Returns: personalized WhatsApp message under 100 words
   │
   ▼
Final Summary printed to terminal
```

---

## Tool Design and Usage

| Tool | File | Input | Output |
|------|------|-------|--------|
| `get_customers` | `tools/customer_lookup.py` | `product: str` | JSON list of eligible customers |
| `analyze_transactions` | `tools/transaction_analyzer.py` | `customer_id: str` | Avg salary, EMI, balance, EMI ratio |
| `score_conversion` | `tools/conversion_scorer.py` | `customer_id: str` | Score (0–1) + reasons |
| `recommend_product` | `tools/product_recommender.py` | `customer_id: str, score: float` | Product variant + rationale |
| `generate_message` | `tools/message_generator.py` | `name, phone, product, limit, rate, reason` | WhatsApp message text |

All tools use the `@tool` decorator from `langchain_core.tools` and return JSON strings so the agent can parse and reason over structured outputs.

### Conversion Scoring Rules

| Signal | Condition | Score Contribution |
|--------|-----------|-------------------|
| Credit score | ≥ 750 | +0.35 |
| Credit score | 700–749 | +0.20 |
| EMI-to-income ratio | < 20% | +0.30 |
| EMI-to-income ratio | 20–35% | +0.15 |
| Average balance | ≥ ₹1,00,000 | +0.20 |
| Average balance | ₹40,000–₹99,999 | +0.10 |
| No active loan | True | +0.15 |

Score is capped at 1.0. The top contributing signal is returned as the `top_reason` and used to personalize the WhatsApp message.

### Product Tiers

| Monthly Salary | Product | Limit | Rate |
|----------------|---------|-------|------|
| ≥ ₹1,00,000 | Premium Personal Loan | ₹25 lakhs | 10.5% p.a. |
| ₹60,000–₹99,999 | Standard Personal Loan | ₹10 lakhs | 12% p.a. |
| < ₹60,000 | Starter Personal Loan | ₹3 lakhs | 14% p.a. |

---

## Key Design Decisions

**1. LangChain `create_agent` over a hand-rolled LangGraph graph**
The workflow is a sequential loop over a list of customers — this maps naturally to a tool-calling agent, not a custom graph. `create_agent` (LangChain 1.0) gives us the reasoning loop, state management, and tool dispatch without boilerplate. LangGraph is the runtime underneath but we don't need to wire it manually for this scope.

**2. Heuristic scoring over an ML model**
A trained model would require labelled historical conversion data, a train/test pipeline, and retraining infrastructure — all of which are out of scope for a demo. Heuristic rules based on credit score, EMI burden, and balance are transparent, explainable, and directly map to what a bank RM would reason about. The reasons are surfaced in the WhatsApp message, making the output defensible rather than a black box.

**3. Synthetic data via CSV**
No real CRM data is available. A seeder script (`data_seeder.py`) generates reproducible, realistic Indian customer profiles and 3-month transaction summaries. CSVs are read directly — no database overhead needed for a 20-customer demo.

**4. One file per tool**
Keeps each capability independently readable and testable. The agent imports all tools as a flat list — easy to add or remove a tool without touching agent logic.

**5. System prompt drives workflow**
Rather than hardcoding the sequence in Python, the system prompt instructs the agent on the steps. This means the agent can handle variations in the RM query ("only customers in Mumbai", "top 3 instead of 5") without code changes.

---

## Trade-offs and Limitations

| Trade-off | Detail |
|-----------|--------|
| Synthetic data | Labels and scores are based on rules applied to randomly generated data. Real conversion rates would differ. |
| No real WhatsApp send | The system generates message text only. Integration with WhatsApp Business API is out of scope. |
| Hand-tuned scoring rules | Rule weights are based on general lending logic, not calibrated on historical data. |
| Single-agent design | A multi-agent setup (e.g., a separate scoring agent and a messaging agent) would be more scalable but is unnecessary for this scope. |
| No persistence | Results are printed to terminal. A production system would write to a CRM or database. |
| GPT-4o-mini | Used for cost efficiency in the demo. GPT-4o or a fine-tuned model would produce better personalization. |

---

## Setup and Run

### Prerequisites
- Python 3.10+
- `pipenv` installed (`pip install pipenv`)
- OpenAI API key

### 1. Clone and enter the project
```bash
git clone <repo-url>
cd bnxt
```

### 2. Install dependencies
```bash
PIPENV_IGNORE_VIRTUALENVS=1 pipenv install
```

### 3. Set your API key
```bash
cp .env.example .env
# Edit .env and add your OpenAI key:
# OPENAI_API_KEY=sk-...
```

### 4. Seed the data
```bash
PIPENV_IGNORE_VIRTUALENVS=1 pipenv run python data_seeder.py
```

### 5. Run the agent
```bash
PIPENV_IGNORE_VIRTUALENVS=1 pipenv run python main.py
```

Or with a custom RM query:
```bash
PIPENV_IGNORE_VIRTUALENVS=1 pipenv run python main.py "Find customers in Mumbai likely to take a personal loan"
```

---

## Tech Stack

| Component | Library | Version |
|-----------|---------|---------|
| Agent framework | `langchain` | 1.2.17 |
| Agent runtime | `langgraph` | 1.1.10 |
| LLM provider | `langchain-openai` | 1.2.1 |
| LLM model | GPT-4o-mini | — |
| Data | `pandas` | 3.0.2 |
| Env config | `python-dotenv` | 1.2.2 |
| Package manager | `pipenv` | 2024.0.2 |

---

## Project Structure

```
bnxt/
├── .env                        # API keys (not committed)
├── .env.example                # Template for env setup
├── Pipfile                     # Dependency definitions
├── Pipfile.lock                # Locked dependency versions
├── README.md
├── data_seeder.py              # Generates synthetic CSV data
├── main.py                     # Agent entry point
├── data/
│   ├── customers.csv           # 20 synthetic customers
│   └── transactions.csv        # 3-month transaction summaries
└── tools/
    ├── customer_lookup.py      # get_customers tool
    ├── transaction_analyzer.py # analyze_transactions tool
    ├── conversion_scorer.py    # score_conversion tool
    ├── product_recommender.py  # recommend_product tool
    └── message_generator.py    # generate_message tool
```
