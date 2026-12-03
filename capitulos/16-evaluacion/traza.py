"""Traza de un agente en formato JSON Lines: una línea por evento (capítulo 16)."""
import json
import time
from pathlib import Path


class Traza:
    def __init__(self, ruta: str | Path, ejecucion: str):
        self.ruta, self.ejecucion = Path(ruta), ejecucion
        self.inicio = time.monotonic()

    def evento(self, tipo: str, nombre: str, entrada=None, salida=None, tokens_entrada: int = 0, tokens_salida: int = 0) -> None:
        registro = {
            "ejecucion": self.ejecucion,
            "t": round(time.monotonic() - self.inicio, 3),
            "tipo": tipo,            # "modelo", "herramienta", "final", "parada"
            "nombre": nombre,
            "entrada": entrada,
            "salida": salida if not isinstance(salida, str) else salida[:500],
            "tokens_entrada": tokens_entrada,
            "tokens_salida": tokens_salida,
        }
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False, default=str) + "\n")


def leer(ruta: str | Path, ejecucion: str | None = None) -> list[dict]:
    eventos = [json.loads(l) for l in Path(ruta).read_text(encoding="utf-8").splitlines() if l.strip()]
    return [e for e in eventos if ejecucion is None or e["ejecucion"] == ejecucion]


def herramientas_usadas(eventos: list[dict]) -> list[str]:
    return [e["nombre"] for e in eventos if e["tipo"] == "herramienta"]
