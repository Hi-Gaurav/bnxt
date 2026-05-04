import json
import pandas as pd
from langchain_core.tools import tool


@tool
def score_conversion(customer_id: str) -> str:
    """
    Score a customer's likelihood of converting for a personal loan (0.0 to 1.0).
    Uses heuristic rules based on credit score, EMI-to-income ratio, average balance,
    and whether they have an active loan. Returns score and the top reason driving it.
    """
    customers = pd.read_csv("data/customers.csv")
    transactions = pd.read_csv("data/transactions.csv")

    cust = customers[customers["customer_id"] == customer_id]
    txns = transactions[transactions["customer_id"] == customer_id]

    if cust.empty or txns.empty:
        return json.dumps({"error": f"Data not found for {customer_id}"})

    cust = cust.iloc[0]
    avg_salary = txns["salary_inflow"].mean()
    avg_emi = txns["emi_outflow"].mean()
    avg_balance = txns["avg_balance"].mean()
    emi_ratio = avg_emi / avg_salary if avg_salary > 0 else 1.0

    score = 0.0
    reasons = []

    if cust["credit_score"] >= 750:
        score += 0.35
        reasons.append(f"excellent credit score of {cust['credit_score']}")
    elif cust["credit_score"] >= 700:
        score += 0.20
        reasons.append(f"good credit score of {cust['credit_score']}")

    if emi_ratio < 0.20:
        score += 0.30
        reasons.append("very low EMI burden")
    elif emi_ratio < 0.35:
        score += 0.15
        reasons.append("manageable EMI burden")

    if avg_balance >= 100000:
        score += 0.20
        reasons.append("strong average balance")
    elif avg_balance >= 40000:
        score += 0.10
        reasons.append("decent average balance")

    if not cust["has_active_loan"]:
        score += 0.15
        reasons.append("no existing active loan")

    score = round(min(score, 1.0), 2)
    top_reason = reasons[0] if reasons else "moderate financial profile"

    return json.dumps({
        "customer_id": customer_id,
        "score": score,
        "top_reason": top_reason,
        "all_reasons": reasons,
    })
