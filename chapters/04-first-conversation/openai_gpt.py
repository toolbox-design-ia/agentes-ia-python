import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()  # reads OPENAI_API_KEY

response = client.responses.create(
    model=os.environ["OPENAI_MODEL"],
    input="Explain in three sentences what an AI agent does when it uses a tool.",
    max_output_tokens=500,
)

print(response.output_text)
print("Status:", response.status)
print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)
