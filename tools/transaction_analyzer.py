import json
import pandas as pd
from langchain_core.tools import tool


@tool
def analyze_transactions(customer_id: str) -> str:
    """
    Analyze the last 3 months of transaction data for a customer.
    Returns average salary inflow, EMI outflow, balance, EMI-to-income ratio,
    and number of transactions as a JSON object.
    """
    transactions = pd.read_csv("data/transactions.csv")
    cust_txns = transactions[transactions["customer_id"] == customer_id]

    if cust_txns.empty:
        return json.dumps({"error": f"No transactions found for {customer_id}"})

    summary = {
        "customer_id": customer_id,
        "avg_salary_inflow": round(cust_txns["salary_inflow"].mean(), 2),
        "avg_emi_outflow": round(cust_txns["emi_outflow"].mean(), 2),
        "avg_balance": round(cust_txns["avg_balance"].mean(), 2),
        "emi_to_income_ratio": round(cust_txns["emi_outflow"].mean() / cust_txns["salary_inflow"].mean(), 2),
        "avg_monthly_transactions": round(cust_txns["num_transactions"].mean(), 1),
    }
    return json.dumps(summary)
