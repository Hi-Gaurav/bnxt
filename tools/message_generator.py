import json
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage


@tool
def generate_message(customer_name: str, phone: str, product: str, limit: str, interest_rate: str, reason: str) -> str:
    """
    Generate a personalized WhatsApp message for a customer promoting a loan product.
    Uses the customer's name, product details, and the key reason they are a good fit.
    Returns the message text ready to send.
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    prompt = f"""Write a short, friendly WhatsApp message (under 100 words) for a bank relationship manager to send to a customer.

Customer name: {customer_name}
Product: {product}
Loan limit: {limit}
Interest rate: {interest_rate}
Key reason they qualify: {reason}

Rules:
- Address the customer by first name only
- Mention the product, limit, and rate
- Include one line about why they qualify
- End with a call to action to reply or call back
- Do not use emojis
- Keep it warm but professional
"""

    response = llm.invoke([HumanMessage(content=prompt)])
    message_text = response.content.strip()

    return json.dumps({
        "customer_name": customer_name,
        "phone": phone,
        "message": message_text,
    })
