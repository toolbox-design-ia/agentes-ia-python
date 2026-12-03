"""Los tres almacenes del agente: configuración, memoria y diario de ejecuciones (capítulo 20)."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def leer(nombre: str, por_defecto):
    ruta = BASE / nombre
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else por_defecto


def escribir(nombre: str, datos) -> None:
    ruta = BASE / nombre
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(ruta)  # escritura atómica: o el archivo viejo o el nuevo, nunca a medias


def config() -> dict:
    return leer("config.json", leer("config.example.json", {}))


def memoria() -> dict:
    """Preferencias aprendidas, p. ej. {"remitentes_ignorar": [...], "notas": [...]}. La editas tú."""
    return leer("memory.json", {"remitentes_ignorar": [], "remitentes_importantes": [], "notas": []})


def ultima_ejecucion() -> dict:
    ejecuciones = leer("runs.json", [])
    return ejecuciones[-1] if ejecuciones else {}


def anotar_ejecucion(registro: dict) -> None:
    ejecuciones = leer("runs.json", [])
    ejecuciones.append(registro)
    escribir("runs.json", ejecuciones)
