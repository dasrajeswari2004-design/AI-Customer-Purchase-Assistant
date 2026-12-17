import os
from dotenv import load_dotenv
from ollama import Client

# Read system prompt
with open("prompts/system_prompt.txt", "r", encoding="utf-8") as file:
    system_prompt = file.read()

# Load environment variables
load_dotenv()

# Read settings
provider = os.getenv("LLM_PROVIDER")
model = os.getenv("LLM_MODEL")
base_url = os.getenv("OLLAMA_BASE_URL")

print("LLM Provider:", provider)
print("LLM Model:", model)
print("Ollama URL:", base_url)

# Connect to Ollama
client = Client(host=base_url)

# Send a message to AI
response = client.chat(
    model=model,
    messages=[
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": "Show the top 5 customers based on their total purchase amount."
        }
    ]
)

# Display AI response
print("\nAI Response:")
print(response["message"]["content"])