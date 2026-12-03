import os
from dotenv import load_dotenv

load_dotenv()

variables = [
    "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY",
    "MODEL_FAST", "MODEL_STRONG", "OPENAI_MODEL", "GEMINI_MODEL",
]
for name in variables:
    status = "OK" if os.environ.get(name) else "MISSING"
    print(f"{name}: {status}")
