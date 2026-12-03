"""Proyecto 3: asistente personal que combina varios servidores MCP propios (capítulo 21).

Uso: python asistente.py
Comandos: /prompts lista los prompts de los servidores; /nombre_del_prompt lo usa; «salir» termina.
"""
import asyncio
import json
import os
import sqlite3
import sys
from contextlib import AsyncExitStack
from datetime import datetime
from pathlib import Path

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import get_default_environment, stdio_client

load_dotenv()
BASE = Path(__file__).resolve().parent
SEP = "__"  # nombre completo de una herramienta: servidor__herramienta
INSTRUCCIONES = ("Eres un asistente personal. Usa las herramientas cuando necesites datos o acciones. "
                 "Si una acción se deniega o se bloquea, no la intentes por otra vía: díselo al usuario.")


class Auditoria:
    def __init__(self, ruta: Path):
        self.con = sqlite3.connect(ruta)
        self.con.execute("""CREATE TABLE IF NOT EXISTS auditoria (
            fecha TEXT, herramienta TEXT, argumentos TEXT, decision TEXT, error INTEGER)""")

    def anotar(self, herramienta: str, argumentos: dict, decision: str, error: bool = False) -> None:
        with self.con:
            self.con.execute("INSERT INTO auditoria VALUES (?, ?, ?, ?, ?)",
                             (datetime.now().isoformat(timespec="seconds"), herramienta,
                              json.dumps(argumentos, ensure_ascii=False), decision, int(error)))


class Asistente:
    def __init__(self, servidores: dict, politicas: dict, client=None, confirmar=input, bd: Path = BASE / "asistente.db"):
        self.config, self.politicas, self.confirmar = servidores, politicas, confirmar
        self.client = client or AsyncAnthropic()
        self.bd = bd
        self.auditoria = Auditoria(bd)
        self.sesiones: dict[str, ClientSession] = {}
        self.herramientas: list[dict] = []
        self.prompts: dict[str, tuple[str, str]] = {}  # nombre -> (servidor, nombre original)
        self.contexto = ""

    async def conectar(self, pila: AsyncExitStack) -> None:
        for nombre, cfg in self.config.items():
            entorno = get_default_environment() | {"ASISTENTE_BD": str(self.bd)} | cfg.get("env", {})
            parametros = StdioServerParameters(command=sys.executable, args=[str(BASE / cfg["script"])], env=entorno)
            lectura, escritura = await pila.enter_async_context(stdio_client(parametros))
            sesion = await pila.enter_async_context(ClientSession(lectura, escritura))
            await sesion.initialize()
            self.sesiones[nombre] = sesion
            for h in (await sesion.list_tools()).tools:
                self.herramientas.append({"name": f"{nombre}{SEP}{h.name}",
                                          "description": h.description or "", "input_schema": h.input_schema})
            for p in (await sesion.list_prompts()).prompts:
                self.prompts[p.name] = (nombre, p.name)
            for r in (await sesion.list_resources()).resources:
                contenido = await sesion.read_resource(str(r.uri))
                texto = "\n".join(c.text for c in contenido.contents if hasattr(c, "text"))
                self.contexto += f"\n<recurso uri=\"{r.uri}\">\n{texto}\n</recurso>"

    def politica(self, herramienta: str) -> str:
        return self.politicas["herramientas"].get(herramienta, self.politicas["por_defecto"])

    async def ejecutar(self, herramienta: str, argumentos: dict) -> tuple[str, bool]:
        politica = self.politica(herramienta)
        if politica == "bloqueada":
            self.auditoria.anotar(herramienta, argumentos, "bloqueada")
            return f"La herramienta {herramienta} está bloqueada por la política del asistente.", True
        decision = "libre"
        if politica == "confirmar":
            print(f"\n[Confirmación] {herramienta}\n{json.dumps(argumentos, ensure_ascii=False, indent=2)}")
            if self.confirmar("¿Autorizas esta acción? (s/n) ").strip().lower() != "s":
                self.auditoria.anotar(herramienta, argumentos, "denegada")
                return "El usuario ha denegado esta acción.", True
            decision = "aprobada"
        servidor, nombre = herramienta.split(SEP, 1)
        salida = await self.sesiones[servidor].call_tool(nombre, argumentos)
        texto = "\n".join(c.text for c in salida.content if c.type == "text")
        self.auditoria.anotar(herramienta, argumentos, decision, bool(salida.is_error))
        return texto, bool(salida.is_error)

    async def turno(self, mensajes: list, max_pasos: int = 10) -> str:
        sistema = INSTRUCCIONES + f"\nFecha de hoy: {datetime.now():%Y-%m-%d}." + \
            ("\nContexto inicial:" + self.contexto if self.contexto else "")
        for _ in range(max_pasos):
            r = await self.client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=2048,
                                                  system=sistema, tools=self.herramientas, messages=mensajes)
            mensajes.append({"role": "assistant", "content": r.content})
            if r.stop_reason != "tool_use":
                return "".join(b.text for b in r.content if b.type == "text")
            resultados = []
            for b in r.content:
                if b.type == "tool_use":
                    texto, error = await self.ejecutar(b.name, b.input)
                    resultados.append({"type": "tool_result", "tool_use_id": b.id, "content": texto, "is_error": error})
            mensajes.append({"role": "user", "content": resultados})
        return "(se alcanzó el límite de pasos)"

    async def texto_de_prompt(self, nombre: str) -> str | None:
        if nombre not in self.prompts:
            return None
        servidor, original = self.prompts[nombre]
        p = await self.sesiones[servidor].get_prompt(original)
        return "\n".join(m.content.text for m in p.messages if m.content.type == "text")


async def main() -> None:
    servidores = json.loads((BASE / "servidores.json").read_text(encoding="utf-8"))
    politicas = json.loads((BASE / "politicas.json").read_text(encoding="utf-8"))
    asistente = Asistente(servidores, politicas)
    async with AsyncExitStack() as pila:
        await asistente.conectar(pila)
        print(f"{len(asistente.herramientas)} herramientas de {len(asistente.sesiones)} servidores. «salir» para terminar.")
        mensajes = []
        while (entrada := (await asyncio.to_thread(input, "\nTú: ")).strip()).lower() != "salir":
            if entrada == "/prompts":
                print(", ".join(f"/{p}" for p in asistente.prompts) or "(ninguno)")
                continue
            if entrada.startswith("/"):
                entrada = await asistente.texto_de_prompt(entrada[1:]) or entrada
            mensajes.append({"role": "user", "content": entrada})
            print("\nAsistente:", await asistente.turno(mensajes))


if __name__ == "__main__":
    asyncio.run(main())
