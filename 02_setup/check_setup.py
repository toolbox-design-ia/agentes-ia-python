# Comprueba que tu ordenador está listo para los programas del libro.
import os
import sys

problems = []  # aquí apuntamos todo lo que falte

# 1. Versión de Python
if sys.version_info < (3, 10):
    problems.append("Tu Python es la " + sys.version.split()[0] + ". Necesitas la 3.10 o una más nueva.")

# 2. Paquetes instalados
try:
    import anthropic
    from dotenv import load_dotenv
except ImportError:
    problems.append("Faltan paquetes. Con el entorno activado, ejecuta: pip install -r requirements.txt")

# 3. Clave y modelo, leídos del archivo .env
if not problems:
    load_dotenv()
    if not os.getenv("ANTHROPIC_API_KEY"):
        problems.append("Falta la clave. Copia .env.example como .env y pega tu clave en ANTHROPIC_API_KEY=")
    if not os.getenv("MODEL"):
        problems.append("Falta la línea MODEL= en el archivo .env (mira .env.example).")

# 4. Una llamada mínima a Anthropic
if not problems:
    try:
        client = anthropic.Anthropic()
        client.messages.create(
            model=os.environ["MODEL"],
            max_tokens=20,
            messages=[{"role": "user", "content": "Responde solo: ok"}],
        )
    except anthropic.AuthenticationError:
        problems.append("Anthropic no acepta tu clave. Cópiala de nuevo en .env, sin espacios.")
    except anthropic.NotFoundError:
        problems.append("Anthropic no conoce el modelo '" + os.environ["MODEL"] + "'. Revisa MODEL en .env.")
    except anthropic.APIConnectionError:
        problems.append("No consigo conectar con Anthropic. Revisa tu conexión a internet.")
    except anthropic.APIStatusError as error:
        problems.append("Anthropic respondió con el error " + str(error.status_code) + ": " + error.message)

if problems:
    print("Todavía falta algo:")
    for problem in problems:
        print("- " + problem)
    sys.exit(1)

print("Todo listo.")
