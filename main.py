
import pandas as pd
import json
import os
import matplotlib.pyplot as plt

from dotenv import load_dotenv
from ollama import Client


# 1. Load environment variables
load_dotenv()

model = os.getenv("LLM_MODEL")
base_url = os.getenv("OLLAMA_BASE_URL")

# Connect to Ollama
client = Client(host=base_url)


# 2. Load system prompt
with open("prompts/system_prompt.txt", "r", encoding="utf-8") as file:
    system_prompt = file.read()


# 3. Read Excel data
file_path = "Customer_Purchase_analysis.xlsx"

customers_df = pd.read_excel(file_path, sheet_name="Sheet1")
orders_df = pd.read_excel(file_path, sheet_name="Sheet2")
orders_df["Date"] = pd.to_datetime(orders_df["Date"])

# Monthly Sales Analysis

orders_df["Month"] = orders_df["Date"].dt.strftime("%B")

monthly_sales = orders_df.groupby("Month")["Total_amount"].sum()

# Highest Sales Month

highest_sales_month = monthly_sales.idxmax()
highest_sales_amount = monthly_sales.max()

print("\n--- Highest Sales Month ---")
print("Month:", highest_sales_month)
print("Total Sales: ₹", highest_sales_amount)

print("\n--- Monthly Sales ---")
print(monthly_sales)

print("--- Customers (Sheet1) ---")
print(customers_df)

print("\n--- Orders (Sheet2) ---")
print(orders_df)

# Monthly Sales Graph

monthly_sales.plot(kind="bar", figsize=(10, 5))

plt.title("Monthly Sales Analysis")
plt.xlabel("Month")
plt.ylabel("Total Sales (₹)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 4. Load chat history
history_file = "chat_history/chat_history.json"

os.makedirs("chat_history", exist_ok=True)

if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as file:
        chat_history = json.load(file)
else:
    chat_history = []


# 5. Ask user questions continuously

print("\n--- AI Customer Purchase Assistant ---")
print("Type 'exit' to stop the conversation.")

while True:

    question = input("\nAsk your question: ")

    if question.lower() == "exit":
        print("Thank you for using AI Customer Purchase Assistant!")
        break

    assistant_response = ""
    print("Question received:", question)

    chat_history.append({
        "role": "user",
        "message": question
    })


# 6. Merge customer and order data
    merged_data = pd.merge(
        customers_df,
        orders_df,
        left_on="Customer_id",
        right_on="customer_id"
    )


# 7. Calculate total purchase amount
    customer_purchase = merged_data.groupby(
        "Customer_name"
    )["Total_amount"].sum()


# 8. Top 5 customers
    if "top 5" in question.lower():

        top_5_customers = customer_purchase.sort_values(
            ascending=False
        ).head(5)

        print("\n--- Top 5 Customers ---")
        print(top_5_customers)

        assistant_response = top_5_customers.to_string()

        # Create graph
        plt.figure(figsize=(8, 5))

        top_5_customers.plot(kind="bar")

        plt.title("Top 5 Customers by Purchase Amount")
        plt.xlabel("Customer Name")
        plt.ylabel("Total Purchase Amount (₹)")

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()


    # 9. Customers spending more than ₹50,000
    elif "50000" in question.lower() or "50,000" in question.lower():

        customer_count = customer_purchase[
            customer_purchase > 50000
        ]

        print("\n--- Customers spending more than ₹50,000 ---")
        print(customer_count)

        print("\nTotal number of customers:", len(customer_count))

        assistant_response = (
            f"Customers spending more than ₹50,000:\n"
            f"{customer_count.to_string()}\n"
            f"Total number of customers: {len(customer_count)}"
        )


    # 10. Highest purchase customer
    elif (
        "highest total purchase" in question.lower()
        or "highest purchase" in question.lower()
    ):

        highest_customer = customer_purchase.idxmax()
        highest_amount = customer_purchase.max()

        print("\n--- Highest Purchase Customer ---")
        print("Customer Name:", highest_customer)
        print("Total Purchase Amount: ₹", highest_amount)

        assistant_response = (
            f"Customer Name: {highest_customer}, "
            f"Total Purchase Amount: ₹{highest_amount}"
        )


    # 11. Customer and product graph
    elif "graph" in question.lower() and "product" in question.lower():

        customer_product = merged_data.groupby(
            ["Customer_name", "product_name"]
        )["Quantity"].sum().unstack(fill_value=0)

        print("\n--- Customer Product Details ---")
        print(customer_product)

        assistant_response = customer_product.to_string()

        # Create graph
        customer_product.plot(
            kind="bar",
            figsize=(12, 6)
        )

        plt.title("Products Purchased by Each Customer")
        plt.xlabel("Customer Name")
        plt.ylabel("Quantity Purchased")

        plt.xticks(rotation=45)
        plt.legend(title="Products")
        plt.tight_layout()
        plt.show()


    # 12. Highest demand product
    elif "highest demand" in question.lower():

        product_demand = orders_df.groupby(
            "product_name"
        )["Quantity"].sum()

        highest_product = product_demand.idxmax()
        highest_quantity = product_demand.max()

        print("\n--- Highest Demand Product ---")
        print("Product Name:", highest_product)
        print("Total Quantity Sold:", highest_quantity)

        assistant_response = (
            f"Product Name: {highest_product}, "
            f"Total Quantity Sold: {highest_quantity}"
        )

        # Create graph
        product_demand.sort_values(
            ascending=False
        ).plot(
            kind="bar",
            figsize=(10, 5)
        )

        plt.title("Product Demand Analysis")
        plt.xlabel("Product Name")
        plt.ylabel("Total Quantity Sold")

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    # 12. Monthly Sales Analysis

    elif "monthly sales" in question or "month wise sales" in question:

        print("\n--- Monthly Sales Analysis ---")
        print(monthly_sales)

        assistant_response = (
            f"Monthly sales analysis: {monthly_sales.to_dict()}"
        )

        monthly_sales.plot(kind="bar", figsize=(10, 5))
        plt.title("Monthly Sales Analysis")
        plt.xlabel("Month")
        plt.ylabel("Total Sales (₹)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    # 13. Unknown question
    else:
        assistant_response = (
            "No new Excel analysis was performed. "
            "Answer using the previous conversation if the answer "
            "is available there. Do not invent any information."
        )

    # 14. Send chat history and actual analysis results to LLM

    if assistant_response:

        messages = [
            {
                "role": "system",
                "content": (
                    system_prompt
                    + "\nUse only the actual Excel analysis results provided. "
                    + "Never invent customer names, products, or numbers. "
                    + "If information is missing, say so. "
                    + "Use previous conversation for follow-up questions."
                )
            }
        ]

        # Add previous conversation
        for chat in chat_history[:-1]:
            messages.append({
                "role": chat["role"],
                "content": chat["message"]
            })

        # Add current question and analysis result
        messages.append({
            "role": "user",
            "content": (
                f"Question: {question}\n\n"
                f"Actual Excel analysis results:\n{assistant_response}\n\n"
                "Explain these results in simple English."
            )
        })

        response = client.chat(
            model=model,
            messages=messages
        )

        assistant_response = response["message"]["content"]

        print("\n--- AI Assistant Response ---")
        print(assistant_response)

    # 15. Save assistant response in chat history
    chat_history.append({
        "role": "assistant",
        "message": assistant_response
    })

    with open(history_file, "w", encoding="utf-8") as file:
        json.dump(chat_history, file, indent=4, ensure_ascii=False)

    print("\nChat history saved successfully!")

    # Save chat history in text file

    text_history_file = "chat_history/chat_history.txt"

    with open(text_history_file, "a", encoding="utf-8") as file:
        file.write(f"Question: {question}\n")
        file.write(f"Answer: {assistant_response}\n")
        file.write("-" * 50 + "\n\n")

    print("Text chat history saved successfully!")
