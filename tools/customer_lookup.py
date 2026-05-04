import json
import pandas as pd
from langchain_core.tools import tool


@tool
def get_customers(product: str) -> str:
    """
    Retrieve candidate customers who may be eligible for the given product.
    Filters out customers who already have an active loan for personal loan products.
    Returns a JSON list of candidates with basic profile info.
    """
    customers = pd.read_csv("data/customers.csv")

    if "personal loan" in product.lower():
        candidates = customers[customers["has_active_loan"] == False]
    else:
        candidates = customers.copy()

    result = candidates[["customer_id", "name", "age", "city", "credit_score", "phone", "account_type"]].to_dict(orient="records")
    return json.dumps(result)
