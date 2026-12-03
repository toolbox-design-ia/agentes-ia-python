"""El agente del capítulo 5 con traza de cada paso (capítulo 16)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "05-bucle-del-agente"))
from agente_minimo import SYSTEM_PROMPT, TOOLS, ejecutar_herramienta  # noqa: E402

from traza import Traza  # noqa: E402


def run_agent(peticion: str, client, traza: Traza, max_steps: int = 10) -> str:
    messages = [{"role": "user", "content": peticion}]
    for _ in range(max_steps):
        response = client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=4096,
                                          system=SYSTEM_PROMPT, tools=TOOLS, messages=messages)
        traza.evento("modelo", response.stop_reason, tokens_entrada=response.usage.input_tokens,
                     tokens_salida=response.usage.output_tokens)
        if response.stop_reason == "end_turn":
            texto = "".join(b.text for b in response.content if b.type == "text")
            traza.evento("final", "respuesta", salida=texto)
            return texto
        if response.stop_reason != "tool_use":
            traza.evento("parada", response.stop_reason)
            return f"[Parada] stop_reason={response.stop_reason}"
        messages.append({"role": "assistant", "content": response.content})
        resultados = []
        for block in response.content:
            if block.type == "tool_use":
                salida = ejecutar_herramienta(block.name, block.input)
                traza.evento("herramienta", block.name, entrada=block.input, salida=salida)
                resultados.append({"type": "tool_result", "tool_use_id": block.id, "content": salida})
        messages.append({"role": "user", "content": resultados})
    traza.evento("parada", "max_steps")
    return f"[Límite] {max_steps} pasos sin terminar"
