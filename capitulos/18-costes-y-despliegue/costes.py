"""Coste real de cada llamada, registro de uso y detección de bucles (capítulo 18)."""
import json
import time
from collections import deque
from pathlib import Path

PRECIOS = json.loads((Path(__file__).parent / "precios.json").read_text(encoding="utf-8"))


def coste_llamada(modelo: str, usage, precios: dict = PRECIOS) -> float:
    """Coste en dólares de una respuesta de Anthropic a partir de su objeto usage.

    Los tokens de razonamiento ya van incluidos en output_tokens."""
    p = precios[modelo]
    lectura = getattr(usage, "cache_read_input_tokens", 0) or 0
    escritura = getattr(usage, "cache_creation_input_tokens", 0) or 0
    return (usage.input_tokens * p["entrada"] + usage.output_tokens * p["salida"]
            + lectura * p["lectura_cache"] + escritura * p["escritura_cache"]) / 1_000_000


class RegistroUso:
    """Una línea JSON por llamada al modelo, con su coste. Permite sumar por día, tarea o modelo."""
    def __init__(self, ruta: str | Path = "uso.jsonl", tope_usd: float | None = None):
        self.ruta, self.tope_usd, self.gastado = Path(ruta), tope_usd, 0.0

    def anotar(self, tarea: str, modelo: str, usage, precios: dict = PRECIOS) -> float:
        coste = coste_llamada(modelo, usage, precios)
        self.gastado += coste
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "tarea": tarea, "modelo": modelo,
                "entrada": usage.input_tokens, "salida": usage.output_tokens,
                "cache_lectura": getattr(usage, "cache_read_input_tokens", 0) or 0,
                "cache_escritura": getattr(usage, "cache_creation_input_tokens", 0) or 0,
                "usd": round(coste, 6)}) + "\n")
        return coste

    def superado(self) -> bool:
        return self.tope_usd is not None and self.gastado >= self.tope_usd


def resumen_por_dia(ruta: str | Path = "uso.jsonl") -> dict[str, float]:
    total: dict[str, float] = {}
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        r = json.loads(linea)
        total[r["t"][:10]] = round(total.get(r["t"][:10], 0) + r["usd"], 6)
    return total


class DetectorRepeticion:
    """Avisa si el agente pide la misma herramienta con los mismos argumentos varias veces seguidas."""
    def __init__(self, maximo: int = 3):
        self.ultimas: deque[str] = deque(maxlen=maximo)

    def repetida(self, herramienta: str, argumentos: dict) -> bool:
        self.ultimas.append(herramienta + json.dumps(argumentos, sort_keys=True))
        return len(self.ultimas) == self.ultimas.maxlen and len(set(self.ultimas)) == 1
