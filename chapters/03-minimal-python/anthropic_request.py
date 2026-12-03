import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = "https://api.anthropic.com/v1/messages"
headers = {
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
}
payload = {
    "model": os.environ["MODEL_FAST"],
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "What is an AI agent?"}],
}

response = requests.post(url, headers=headers, json=payload, timeout=30)

if response.status_code == 200:
    for block in response.json()["content"]:
        if block["type"] == "text":
            print(block["text"])
else:
    print(f"Error {response.status_code}: {response.text}")
