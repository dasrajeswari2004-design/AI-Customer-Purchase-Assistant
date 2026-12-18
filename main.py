# Pandas library: Excel data read aur analyze karne ke liye
import pandas as pd

# JSON library: Chat history ko JSON file mein save aur load karne ke liye
import json

# OS library: Files aur folders check/create karne ke liye
import os

# Matplotlib library: Data visualization aur graphs banane ke liye
import matplotlib.pyplot as plt

# python-dotenv library se load_dotenv function import kar rahe hain.
# Iska use .env file ke environment variables load karne ke liye hota hai.
from dotenv import load_dotenv

# ollama library se Client class import kar rahe hain.
# Iska use local Ollama AI model ke saath connection establish karne ke liye hota hai.
from ollama import Client


# 1. Load environment variables from the .env file.
# load_dotenv() reads the .env file and makes its variables available to Python.
load_dotenv()

# Get the AI model name from the .env file.
# Example: LLM_MODEL=llama3.2:3b
model = os.getenv("LLM_MODEL")

# Get the Ollama server URL from the .env file.
# Example: OLLAMA_BASE_URL=http://localhost:11434
base_url = os.getenv("OLLAMA_BASE_URL")

# Connect to Ollama client to establish a connection with the local Ollama server.
# The base_url variable contains the Ollama server address loaded from the .env file.
client = Client(host=base_url)


# 2. Load system prompt prompt from the prompts folder.
# The system prompt contains instructions that define the AI assistant's role and behavior.

# Open the system_prompt.txt file in read mode using UTF-8 encoding.
with open("prompts/system_prompt.txt", "r", encoding="utf-8") as file:
    # Read the complete content of the file and store it in system_prompt.
    system_prompt = file.read()


# 3. Read Excel data
# Store the Excel file name in the file_path variable.
file_path = "Customer_Purchase_analysis.xlsx"

# Read customer details from Sheet1 of the Excel workbook.
# pd.read_excel() reads Excel data and converts it into a Pandas DataFrame.
customers_df = pd.read_excel(file_path, sheet_name="Sheet1")

#read order details from Sheet2 of the Excel workbook.
orders_df = pd.read_excel(file_path, sheet_name="Sheet2")

# Convert the Date column into Pandas datetime format.
# This allows us to perform date-based operations such as monthly sales analysis.
orders_df["Date"] = pd.to_datetime(orders_df["Date"])

# Monthly Sales Analysis

# Extract the month name from the Date column.
# dt.strftime("%B") converts dates into full month names, such as December and January.
orders_df["Month"] = orders_df["Date"].dt.strftime("%B")
# Group the order records by month and calculate the total sales amount for each month.
# groupby("Month") groups records month-wise.
# ["Total_amount"].sum() adds all purchase amounts within each month.
monthly_sales = orders_df.groupby("Month")["Total_amount"].sum()

# 5. Find the month with the highest total sales.

# idxmax() returns the index (month name) where the sales amount is highest.
highest_sales_month = monthly_sales.idxmax()
# max() returns the highest sales amount from the monthly sales data.
highest_sales_amount = monthly_sales.max()

# Display the month with the highest sales.
print("\n--- Highest Sales Month ---")
print("Month:", highest_sales_month)
print("Total Sales: ₹", highest_sales_amount)

# Display the complete monthly sales analysis.
print("\n--- Monthly Sales ---")
print(monthly_sales)

# Display all customer records from Sheet1.
print("--- Customers (Sheet1) ---")
print(customers_df)

# Display all order records from Sheet2.
print("\n--- Orders (Sheet2) ---")
print(orders_df)

# Monthly Sales Graph

# Plot monthly sales as a bar chart.
# figsize=(10, 5) sets the graph width to 10 inches and height to 5 inches.
monthly_sales.plot(kind="bar", figsize=(10, 5))

# Set the title of the graph.
plt.title("Monthly Sales Analysis")

# Set the label for the X-axis.
plt.xlabel("Month")

# Set the label for the Y-axis.
plt.ylabel("Total Sales (₹)")

# Rotate month names by 45 degrees for better readability.
plt.xticks(rotation=45)

# Adjust the graph layout to prevent labels from overlapping.
plt.tight_layout()

# Display the monthly sales graph.
plt.show()

# 4.Load previous conversation history from the JSON file.

# Store the path of the JSON file used to save chat history.
history_file = "chat_history/chat_history.json"

# Create the chat_history folder if it does not already exist.
# exist_ok=True prevents an error if the folder already exists.
os.makedirs("chat_history", exist_ok=True)

# Check whether the chat history JSON file already exists.
if os.path.exists(history_file):
     # Open the existing JSON file in read mode using UTF-8 encoding.
    with open(history_file, "r", encoding="utf-8") as file:
        # Read the JSON data and convert it into a Python object (list).
        chat_history = json.load(file)
else:
    # If the JSON file does not exist, initialize an empty chat history list.
    chat_history = []



# 5. Ask user questions continuously

# Display the welcome message when the AI assistant starts.
print("\n--- AI Customer Purchase Assistant ---")

# Tell the user how to stop the conversation.
print("Type 'exit' to stop the conversation.")

# Run an infinite loop to allow the user to ask multiple questions.
while True:

    # Accept a question from the user and store it in the question variable.
    question = input("\nAsk your question: ")

    # Check whether the user wants to exit the application.
    # lower() makes the comparison case-insensitive.
    if question.lower() == "exit":

        # Display a thank-you message before stopping the conversation.
        print("Thank you for using AI Customer Purchase Assistant!")

        # Stop the while loop.
        break

    # Initialize an empty string to store the assistant's response.
    assistant_response = ""

    # Display the question received from the user.
    print("Question received:", question)

    # Add the user's question to the conversation history.
    chat_history.append({
        "role": "user",
        "message": question
    })


    # 6. Merge customer and order data

    # Combine customer details and order details using their matching IDs.
    # left_on specifies the customer ID column in customers_df.
    # right_on specifies the customer ID column in orders_df.
    merged_data = pd.merge(
        customers_df,
        orders_df,
        left_on="Customer_id",
        right_on="customer_id"
    )


    # 7. Calculate total purchase amount

    # Group the merged data by customer name.
    # Select the Total_amount column and calculate each customer's total spending.
    customer_purchase = merged_data.groupby(
        "Customer_name"
    )["Total_amount"].sum()


    # 8. Top 5 customers

    # Check whether the user's question asks for the top 5 customers.
    if "top 5" in question.lower():

        # Sort customer purchase amounts in descending order
        # and select the first five customers.
        top_5_customers = customer_purchase.sort_values(
            ascending=False
        ).head(5)

        # Display the top five customers and their purchase amounts.
        print("\n--- Top 5 Customers ---")
        print(top_5_customers)

        # Convert the Pandas result into a string for the AI prompt.
        assistant_response = top_5_customers.to_string()

        # Create a new figure with the specified width and height.
        plt.figure(figsize=(8, 5))

        # Create a bar graph showing the top five customers.
        top_5_customers.plot(kind="bar")

        # Add a title and labels to the graph.
        plt.title("Top 5 Customers by Purchase Amount")
        plt.xlabel("Customer Name")
        plt.ylabel("Total Purchase Amount (₹)")

        # Rotate customer names for better readability.
        plt.xticks(rotation=45)

        # Adjust the graph layout to prevent overlapping labels.
        plt.tight_layout()

        # Display the graph.
        plt.show()


    # 9. Customers spending more than ₹50,000

    # Check whether the question contains the spending limit of ₹50,000.
    elif "50000" in question.lower() or "50,000" in question.lower():

        # Filter customers whose total purchase amount is greater than ₹50,000.
        customer_count = customer_purchase[
            customer_purchase > 50000
        ]

        # Display the customers who spent more than ₹50,000.
        print("\n--- Customers spending more than ₹50,000 ---")
        print(customer_count)

        # Count the number of customers who satisfy the condition.
        print("\nTotal number of customers:", len(customer_count))

        # Store the filtered customer details and count as a string.
        # This result will be provided to the AI model.
        assistant_response = (
            f"Customers spending more than ₹50,000:\n"
            f"{customer_count.to_string()}\n"
            f"Total number of customers: {len(customer_count)}"
        )


    # 10. Highest purchase customer

    # Check whether the user asks for the customer with the highest purchase.
    elif (
        "highest total purchase" in question.lower()
        or "highest purchase" in question.lower()
    ):

        # Find the customer name associated with the highest purchase amount.
        highest_customer = customer_purchase.idxmax()

        # Find the highest purchase amount.
        highest_amount = customer_purchase.max()

        # Display the highest purchasing customer and their total amount.
        print("\n--- Highest Purchase Customer ---")
        print("Customer Name:", highest_customer)
        print("Total Purchase Amount: ₹", highest_amount)

        # Store the actual analysis result for the AI model.
        assistant_response = (
            f"Customer Name: {highest_customer}, "
            f"Total Purchase Amount: ₹{highest_amount}"
        )


    # 11. Customer and product graph

    # Check whether the question asks for a graph involving products.
    elif "graph" in question.lower() and "product" in question.lower():

        # Group the data by customer name and product name.
        # Calculate the total quantity of each product purchased by each customer.
        # unstack() converts product names into separate columns.
        # fill_value=0 replaces missing values with zero.
        customer_product = merged_data.groupby(
            ["Customer_name", "product_name"]
        )["Quantity"].sum().unstack(fill_value=0)

        # Display the customer-wise product purchase details.
        print("\n--- Customer Product Details ---")
        print(customer_product)

        # Convert the analysis result into a string for the AI prompt.
        assistant_response = customer_product.to_string()

        # Create a bar graph showing products purchased by each customer.
        customer_product.plot(
            kind="bar",
            figsize=(12, 6)
        )

        # Add the graph title and axis labels.
        plt.title("Products Purchased by Each Customer")
        plt.xlabel("Customer Name")
        plt.ylabel("Quantity Purchased")

        # Rotate customer names for better readability.
        plt.xticks(rotation=45)

        # Display the product legend.
        plt.legend(title="Products")

        # Adjust the graph layout.
        plt.tight_layout()

        # Display the graph.
        plt.show()


    # 12. Highest demand product

    # Check whether the user asks for the product with the highest demand.
    elif "highest demand" in question.lower():

        # Group orders by product name and calculate the total quantity sold.
        product_demand = orders_df.groupby(
            "product_name"
        )["Quantity"].sum()

        # Find the product with the highest total quantity sold.
        highest_product = product_demand.idxmax()

        # Find the highest quantity sold.
        highest_quantity = product_demand.max()

        # Display the highest demand product and its total quantity.
        print("\n--- Highest Demand Product ---")
        print("Product Name:", highest_product)
        print("Total Quantity Sold:", highest_quantity)

        # Store the actual analysis result for the AI model.
        assistant_response = (
            f"Product Name: {highest_product}, "
            f"Total Quantity Sold: {highest_quantity}"
        )

        # Sort product demand in descending order and create a bar graph.
        product_demand.sort_values(
            ascending=False
        ).plot(
            kind="bar",
            figsize=(10, 5)
        )

        # Add the graph title and axis labels.
        plt.title("Product Demand Analysis")
        plt.xlabel("Product Name")
        plt.ylabel("Total Quantity Sold")

        # Rotate product names for better readability.
        plt.xticks(rotation=45)

        # Adjust the graph layout.
        plt.tight_layout()

        # Display the graph.
        plt.show()


    # 13. Monthly Sales Analysis

    # Check whether the user asks for monthly or month-wise sales analysis.
    elif "monthly sales" in question.lower() or "month wise sales" in question.lower():

        # Display the monthly sales heading and calculated sales data.
        print("\n--- Monthly Sales Analysis ---")
        print(monthly_sales)

        # Convert the monthly sales result into a dictionary string for the AI prompt.
        assistant_response = (
            f"Monthly sales analysis: {monthly_sales.to_dict()}"
        )

        # Create a bar graph to visualize monthly sales.
        monthly_sales.plot(kind="bar", figsize=(10, 5))

        # Add the graph title and axis labels.
        plt.title("Monthly Sales Analysis")
        plt.xlabel("Month")
        plt.ylabel("Total Sales (₹)")

        # Rotate month names for better readability.
        plt.xticks(rotation=45)

        # Adjust the graph layout.
        plt.tight_layout()

        # Display the monthly sales graph.
        plt.show()


    # 14. Handle unknown questions

    # Execute this block when none of the predefined conditions match.
    else:

        # Inform the AI model that no new Excel analysis was performed.
        # It can use previous conversation context if the answer is available.
        # It must not invent customer, product, or sales information.
        assistant_response = (
            "No new Excel analysis was performed. "
            "Answer using the previous conversation if the answer "
            "is available there. Do not invent any information."
        )


    # 15. Send chat history and actual analysis results to the LLM

    # Check whether an assistant response is available.
    if assistant_response:

        # Create the message list that will be sent to the AI model.
        messages = [
            {
                # Define the system role and provide instructions to the AI.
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

        # Add previous conversation messages to maintain conversational context.
        # chat_history[:-1] excludes the current question because it was already appended.
        for chat in chat_history[:-1]:

            # Add each previous user or assistant message to the messages list.
            messages.append({
                "role": chat["role"],
                "content": chat["message"]
            })

        # Add the current question and actual Excel analysis results.
        messages.append({
            "role": "user",
            "content": (
                f"Question: {question}\n\n"
                f"Actual Excel analysis results:\n{assistant_response}\n\n"
                "Explain these results in simple English."
            )
        })

        # Send the conversation and analysis results to the selected Ollama model.
        response = client.chat(
            model=model,
            messages=messages
        )

        # Extract the AI-generated answer from the response.
        assistant_response = response["message"]["content"]

        # Display the AI assistant's final answer.
        print("\n--- AI Assistant Response ---")
        print(assistant_response)


    # 16. Save assistant response in JSON chat history

    # Add the assistant's answer to the conversation history.
    chat_history.append({
        "role": "assistant",
        "message": assistant_response
    })

    # Open the JSON history file in write mode to save the updated conversation.
    with open(history_file, "w", encoding="utf-8") as file:

        # Convert the Python chat history list into JSON format.
        # indent=4 makes the JSON file readable.
        # ensure_ascii=False preserves characters such as ₹.
        json.dump(chat_history, file, indent=4, ensure_ascii=False)

    # Confirm that the JSON chat history was saved successfully.
    print("\nChat history saved successfully!")


    # 17. Save chat history in a text file

    # Store the path of the text file used to save conversation history.
    text_history_file = "chat_history/chat_history.txt"

    # Open the text history file in append mode.
    # Append mode adds new conversations without deleting previous records.
    with open(text_history_file, "a", encoding="utf-8") as file:

        # Write the user's question into the text file.
        file.write(f"Question: {question}\n")

        # Write the assistant's answer into the text file.
        file.write(f"Answer: {assistant_response}\n")

        # Add a separator line between conversations.
        file.write("-" * 50 + "\n\n")

    # Confirm that the text chat history was saved successfully.
    print("Text chat history saved successfully!")
