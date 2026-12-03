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

try:
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
except requests.exceptions.Timeout:
    print("The server took too long. Try again.")
except requests.exceptions.HTTPError:
    print(f"Error {response.status_code}: {response.text}")
except requests.exceptions.ConnectionError:
    print("Could not connect. Check your connection and the URL.")
else:
    for block in data["content"]:
        if block["type"] == "text":
            print(block["text"])
