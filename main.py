import sys
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from tools.customer_lookup import get_customers
from tools.transaction_analyzer import analyze_transactions
from tools.conversion_scorer import score_conversion
from tools.product_recommender import recommend_product
from tools.message_generator import generate_message

load_dotenv()

SYSTEM_PROMPT = """You are a banking CRM assistant helping a Relationship Manager (RM) identify
high-potential customers and generate personalized outreach messages.

When the RM asks about customers for a product, follow this workflow strictly:
1. Call get_customers to retrieve eligible candidates for the product.
2. For each candidate, call score_conversion to get their conversion likelihood score.
3. Filter to the top 5 customers with the highest scores (score >= 0.4 only).
4. For each of the top 5, call recommend_product to get the right product variant.
5. For each of the top 5, call generate_message to create a personalized WhatsApp message.
6. Present a clean summary: for each customer show their name, score, product, and the WhatsApp message.

Be concise in your final summary. Do not repeat tool outputs verbatim — synthesize them."""

tools = [
    get_customers,
    analyze_transactions,
    score_conversion,
    recommend_product,
    generate_message,
]


def run_agent(query: str):
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    agent = create_agent(model, tools=tools, system_prompt=SYSTEM_PROMPT)

    print(f"\nRM Query: {query}")
    print("-" * 60)

    result = agent.invoke({"messages": [HumanMessage(content=query)]})

    final_message = result["messages"][-1].content
    print(final_message)
    print("-" * 60)


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
        "Find high-value customers likely to convert for a personal loan this month and generate personalized WhatsApp messages."
    run_agent(query)
