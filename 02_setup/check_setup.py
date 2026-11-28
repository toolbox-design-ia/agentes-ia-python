# Comprueba que el entorno está listo para los programas del libro.
import os
import sys

problems = []  # lista de lo que falta

# 1. Versión de Python
if sys.version_info < (3, 10):
    problems.append("Python " + sys.version.split()[0] + " found. Version 3.10 or newer is required.")

# 2. Paquetes instalados
try:
    import anthropic
    from dotenv import load_dotenv
except ImportError:
    problems.append("Missing packages. Activate the environment and run: pip install -r requirements.txt")

# 3. Clave y modelo, leídos del archivo .env
if not problems:
    load_dotenv()
    if not os.getenv("ANTHROPIC_API_KEY"):
        problems.append("Missing API key. Copy .env.example to .env and set ANTHROPIC_API_KEY=")
    if not os.getenv("MODEL"):
        problems.append("Missing MODEL= line in .env (see .env.example).")

# 4. Una llamada mínima a Anthropic
if not problems:
    try:
        client = anthropic.Anthropic()
        client.messages.create(
            model=os.environ["MODEL"],
            max_tokens=20,
            messages=[{"role": "user", "content": "Reply only: ok"}],
        )
    except anthropic.AuthenticationError:
        problems.append("The API key was rejected. Copy it again into .env, without spaces.")
    except anthropic.NotFoundError:
        problems.append("Unknown model '" + os.environ["MODEL"] + "'. Check MODEL in .env.")
    except anthropic.APIConnectionError:
        problems.append("Cannot reach the API. Check the internet connection.")
    except anthropic.APIStatusError as error:
        problems.append("The API returned error " + str(error.status_code) + ": " + error.message)

if problems:
    print("Setup incomplete:")
    for problem in problems:
        print("- " + problem)
    sys.exit(1)

print("All set.")
