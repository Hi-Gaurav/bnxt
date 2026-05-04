import pandas as pd
import random
from pathlib import Path

random.seed(42)

NAMES = [
    "Amit Sharma", "Priya Patel", "Rahul Verma", "Sneha Iyer", "Vikram Nair",
    "Anjali Mehta", "Rohit Singh", "Kavya Reddy", "Suresh Kumar", "Deepa Joshi",
    "Arjun Gupta", "Neha Mishra", "Kiran Rao", "Pooja Desai", "Manish Tiwari",
    "Ritu Agarwal", "Sanjay Bose", "Lakshmi Pillai", "Nikhil Malhotra", "Divya Nambiar",
]

ACCOUNT_TYPES = ["savings", "current", "salary"]
CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Pune", "Kolkata"]

def generate_customers(n=20):
    customers = []
    for i, name in enumerate(NAMES[:n]):
        customers.append({
            "customer_id": f"CUST{i+1:03d}",
            "name": name,
            "age": random.randint(24, 58),
            "city": random.choice(CITIES),
            "account_type": random.choice(ACCOUNT_TYPES),
            "credit_score": random.randint(600, 850),
            "has_active_loan": random.choice([True, False, False]),  # 1/3 have loan
            "phone": f"+91 98{random.randint(10,99)} {random.randint(100000,999999)}",
        })
    return pd.DataFrame(customers)


def generate_transactions(customers_df):
    transactions = []
    for _, cust in customers_df.iterrows():
        # 3 months of monthly summaries per customer
        for month_offset in range(3):
            salary = random.randint(40000, 150000)
            emi = random.randint(0, int(salary * 0.5)) if cust["has_active_loan"] else random.randint(0, int(salary * 0.15))
            avg_balance = random.randint(5000, 200000)
            transactions.append({
                "customer_id": cust["customer_id"],
                "month_offset": month_offset,  # 0 = current month
                "salary_inflow": salary,
                "emi_outflow": emi,
                "avg_balance": avg_balance,
                "num_transactions": random.randint(10, 60),
            })
    return pd.DataFrame(transactions)


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    customers = generate_customers()
    transactions = generate_transactions(customers)
    customers.to_csv("data/customers.csv", index=False)
    transactions.to_csv("data/transactions.csv", index=False)
    print(f"Seeded {len(customers)} customers and {len(transactions)} transaction records.")
