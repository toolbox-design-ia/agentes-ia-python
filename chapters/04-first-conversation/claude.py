import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()  # reads ANTHROPIC_API_KEY

response = client.messages.create(
    model=os.environ["MODEL_FAST"],
    max_tokens=1024,
    messages=[{
        "role": "user",
        "content": "Explain in three sentences what an AI agent does when it uses a tool.",
    }],
)

for block in response.content:
    if block.type == "text":
        print(block.text)
print("Stop reason:", response.stop_reason)
print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)
