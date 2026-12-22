
import os
import requests
from dotenv import load_dotenv

# Load environment variables from the project root.
load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model = os.getenv("DEEPSEEK_MODEL")

if not api_key:
    raise ValueError("DEEPSEEK_API_KEY was not found in .env")

if not base_url:
    raise ValueError("DEEPSEEK_BASE_URL was not found in .env")

if not model:
    raise ValueError("DEEPSEEK_MODEL was not found in .env")

# DeepSeek API configuration.
url = f"{base_url}/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": model,
    "messages": [
        {
            "role": "user",
            "content": "Hello DeepSeek. Briefly introduce yourself."
        }
    ],
    "stream": False
}

# Send request to DeepSeek.
response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=60
)

response.raise_for_status()

result = response.json()

print("\nAPI verification:")
print("Response ID:", result.get("id"))
print("Model returned:", result.get("model"))
print("Token usage:", result.get("usage"))

answer = result["choices"][0]["message"]["content"]

print("\nDeepSeek response:")
print(answer)
