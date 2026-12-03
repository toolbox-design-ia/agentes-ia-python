import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client()  # reads GEMINI_API_KEY

response = client.interactions.create(
    model=os.environ["GEMINI_MODEL"],
    input="Explain in three sentences what an AI agent does when it uses a tool.",
    generation_config={"max_output_tokens": 500},
)

print(response.output_text)
print("Status:", response.status)
print("Input tokens:", response.usage.total_input_tokens)
print("Output tokens:", response.usage.total_output_tokens)
