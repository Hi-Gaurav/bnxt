import json
import pandas as pd
from langchain_core.tools import tool


@tool
def recommend_product(customer_id: str, score: float) -> str:
    """
    Recommend a suitable loan product for a customer based on their conversion score
    and financial profile. Returns product name, variant, and recommendation rationale.
    Only recommends if score >= 0.4.
    """
    if score < 0.4:
        return json.dumps({
            "customer_id": customer_id,
            "recommended": False,
            "reason": "Score too low for a personal loan recommendation at this time.",
        })

    customers = pd.read_csv("data/customers.csv")
    transactions = pd.read_csv("data/transactions.csv")

    cust = customers[customers["customer_id"] == customer_id].iloc[0]
    txns = transactions[transactions["customer_id"] == customer_id]
    avg_salary = txns["salary_inflow"].mean()

    if avg_salary >= 100000:
        product = "Premium Personal Loan"
        limit = "up to ₹25 lakhs"
        rate = "10.5% p.a."
    elif avg_salary >= 60000:
        product = "Standard Personal Loan"
        limit = "up to ₹10 lakhs"
        rate = "12% p.a."
    else:
        product = "Starter Personal Loan"
        limit = "up to ₹3 lakhs"
        rate = "14% p.a."

    return json.dumps({
        "customer_id": customer_id,
        "name": cust["name"],
        "recommended": True,
        "product": product,
        "limit": limit,
        "interest_rate": rate,
        "rationale": f"Based on a monthly income of ₹{avg_salary:,.0f} and a conversion score of {score}.",
    })
