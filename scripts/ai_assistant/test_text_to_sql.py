
import os
import requests
from schema_context import SCHEMA_CONTEXT
from dotenv import load_dotenv
from sql_validator import validate_sql

# Load project environment variables.
load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model = os.getenv("DEEPSEEK_MODEL")

if not api_key or not base_url or not model:
    raise ValueError("Check the DeepSeek settings in .env")

schema_context = SCHEMA_CONTEXT


# The question we want DeepSeek to answer with SQL.
user_question = (
    "What was the average daily precipitation in each Ghanaian "
    "region during 2024? Show the regions from highest to lowest "
    "average precipitation."
)

system_prompt = f"""
You are a Text-to-SQL assistant for the AgroLens analytics warehouse.

Generate SQL for Amazon Redshift.

Use only the tables and columns documented in this schema:

{schema_context}

Rules:
- Return only a SQL query.
- Do not use Markdown code fences.
- Use only documented tables and columns.
- Follow the documented join relationships.
- Do not invent data or schema details.
- Always include LIMIT 500 in the generated query.
- Never generate more than 500 rows.
"""

url = f"{base_url}/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": model,
    "messages": [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_question
        }
    ],
    "stream": False
}

# Request SQL generation from DeepSeek.
response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=60
)

response.raise_for_status()

result = response.json()

generated_sql = result["choices"][0]["message"]["content"]

print("\nUser question:")
print(user_question)

print("\nGenerated SQL:")
print(generated_sql)

# Validate the generated SQL.
is_valid, message = validate_sql(generated_sql)

print("\nSQL validation:")
print("Valid:", is_valid)
print("Message:", message)

print("\nToken usage:")
print(result.get("usage"))