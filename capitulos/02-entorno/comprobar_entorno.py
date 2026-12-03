import os
from dotenv import load_dotenv

load_dotenv()

variables = [
    "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY",
    "MODEL_FAST", "MODEL_STRONG", "OPENAI_MODEL", "GEMINI_MODEL",
]
for nombre in variables:
    estado = "OK" if os.environ.get(nombre) else "FALTA"
    print(f"{nombre}: {estado}")
