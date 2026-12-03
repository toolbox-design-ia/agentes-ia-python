"""Registro de evidencias: cada fragmento con su fuente y su identificador (capítulo 19)."""
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Evidencia:
    id: str
    subpregunta: str
    fuente: str          # URL o "archivo.pdf, p. 12"
    titulo: str
    fragmento: str       # texto literal citado
    tipo: str            # "web" o "local"
    contradice: list[str] = field(default_factory=list)


class Registro:
    def __init__(self):
        self.evidencias: list[Evidencia] = []

    def anadir(self, subpregunta: str, fuente: str, titulo: str, fragmento: str, tipo: str) -> Evidencia | None:
        """Añade una evidencia nueva; ignora el mismo fragmento de la misma fuente."""
        if any(e.fuente == fuente and e.fragmento == fragmento for e in self.evidencias):
            return None
        ev = Evidencia(f"E{len(self.evidencias) + 1}", subpregunta, fuente, titulo, fragmento, tipo)
        self.evidencias.append(ev)
        return ev

    def de(self, subpregunta: str) -> list[Evidencia]:
        return [e for e in self.evidencias if e.subpregunta == subpregunta]

    def fuentes(self) -> set[str]:
        return {e.fuente for e in self.evidencias}

    def guardar(self, ruta: str | Path) -> None:
        Path(ruta).write_text(json.dumps([asdict(e) for e in self.evidencias], ensure_ascii=False, indent=2),
                              encoding="utf-8")
