"""Plan con estado, dependencias, presupuesto y condiciones de parada (capítulo 14)."""
import json
import os
import time
from dataclasses import asdict, dataclass, field

ESTADOS = ("pendiente", "en_curso", "bloqueado", "hecho", "descartado")


@dataclass
class Paso:
    id: str
    accion: str            # verbo y objeto: "extraer la licencia de cada framework"
    herramienta: str       # "busqueda_web", "leer_documento", "ninguna"...
    salida: str            # qué debe existir al terminar
    cierre: str            # condición comprobable que lo da por hecho
    modelo: str = "fast"   # "fast" o "strong": se traduce a MODEL_FAST / MODEL_STRONG
    depende_de: list[str] = field(default_factory=list)
    estado: str = "pendiente"
    nota: str = ""


@dataclass
class Presupuesto:
    max_pasos: int = 20
    max_tokens: int = 200_000
    max_segundos: int = 600
    max_errores_seguidos: int = 3
    aviso_fraccion: float = 0.7   # avisar al gastar el 70 % sin llegar a la mitad del plan


@dataclass
class Plan:
    objetivo: str
    pasos: list[Paso]
    presupuesto: Presupuesto = field(default_factory=Presupuesto)
    tokens: int = 0
    ejecutados: int = 0
    errores_seguidos: int = 0
    inicio: float = field(default_factory=time.monotonic)

    def paso(self, id_: str) -> Paso:
        return next(p for p in self.pasos if p.id == id_)

    def ejecutables(self) -> list[Paso]:
        """Pasos pendientes cuyas dependencias están hechas o descartadas."""
        cerrados = {p.id for p in self.pasos if p.estado in ("hecho", "descartado")}
        return [p for p in self.pasos if p.estado == "pendiente" and set(p.depende_de) <= cerrados]

    def marcar(self, id_: str, estado: str, nota: str = "") -> None:
        if estado not in ESTADOS:
            raise ValueError(f"estado no válido: {estado}")
        p = self.paso(id_)
        p.estado, p.nota = estado, nota or p.nota
        if estado in ("hecho", "bloqueado"):
            self.ejecutados += 1
            self.errores_seguidos = self.errores_seguidos + 1 if estado == "bloqueado" else 0

    def avance(self) -> float:
        utiles = [p for p in self.pasos if p.estado != "descartado"]
        return sum(p.estado == "hecho" for p in utiles) / max(len(utiles), 1)

    def motivo_de_parada(self) -> str | None:
        """Comprobación en código, no en el prompt: se llama después de cada paso."""
        b = self.presupuesto
        if all(p.estado in ("hecho", "descartado") for p in self.pasos):
            return "plan completado"
        if self.errores_seguidos >= b.max_errores_seguidos:
            return f"{self.errores_seguidos} pasos seguidos bloqueados"
        if self.ejecutados >= b.max_pasos:
            return "máximo de pasos alcanzado"
        if self.tokens >= b.max_tokens:
            return "presupuesto de tokens agotado"
        if time.monotonic() - self.inicio >= b.max_segundos:
            return "tiempo máximo alcanzado"
        if not self.ejecutables() and not any(p.estado == "en_curso" for p in self.pasos):
            return "no queda ningún paso ejecutable (dependencias bloqueadas)"
        return None

    def debe_consultar(self) -> bool:
        """Punto de consulta: se ha gastado mucho y se ha avanzado poco."""
        gasto = self.tokens / self.presupuesto.max_tokens
        return gasto >= self.presupuesto.aviso_fraccion and self.avance() < 0.5

    def resumen(self) -> str:
        """Texto que se envía al modelo en cada vuelta: así no depende del historial."""
        lineas = [f"Objetivo: {self.objetivo}", f"Tokens usados: {self.tokens}/{self.presupuesto.max_tokens}"]
        lineas += [f"[{p.estado}] {p.id}: {p.accion} -> {p.salida}" + (f" ({p.nota})" if p.nota else "")
                   for p in self.pasos]
        return "\n".join(lineas)


ESQUEMA_PLAN = {
    "type": "object",
    "properties": {
        "pasos": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "accion": {"type": "string"},
                    "herramienta": {"type": "string"},
                    "salida": {"type": "string"},
                    "cierre": {"type": "string"},
                    "modelo": {"type": "string", "enum": ["fast", "strong"]},
                    "depende_de": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["id", "accion", "herramienta", "salida", "cierre", "modelo", "depende_de"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["pasos"],
    "additionalProperties": False,
}

PROMPT_PLAN = """Convierte este objetivo en un plan de 3 a 8 pasos.
Objetivo: {objetivo}
Herramientas disponibles: {herramientas}
Cada paso debe tener una acción concreta (verbo y objeto), la herramienta que usa,
la salida que produce, una condición de cierre comprobable, el modelo (fast para
extraer, clasificar o reformatear; strong para planificar, sintetizar o juzgar) y
los ids de los pasos de los que depende."""


def crear_plan(client, objetivo: str, herramientas: list[str]) -> Plan:
    """Pide el plan al modelo con salida JSON garantizada por esquema."""
    respuesta = client.messages.create(
        model=os.environ["MODEL_STRONG"], max_tokens=4096,
        messages=[{"role": "user", "content": PROMPT_PLAN.format(objetivo=objetivo, herramientas=", ".join(herramientas))}],
        output_config={"format": {"type": "json_schema", "schema": ESQUEMA_PLAN}},
    )
    datos = json.loads(next(b.text for b in respuesta.content if b.type == "text"))
    plan = Plan(objetivo, [Paso(**p) for p in datos["pasos"]])
    ids = {p.id for p in plan.pasos}
    for p in plan.pasos:  # el esquema no puede comprobar que las dependencias existen
        desconocidas = set(p.depende_de) - ids
        if desconocidas:
            raise ValueError(f"El paso {p.id} depende de pasos inexistentes: {desconocidas}")
    return plan


if __name__ == "__main__":
    from anthropic import Anthropic
    from dotenv import load_dotenv
    load_dotenv()
    plan = crear_plan(Anthropic(), "Comparar cinco frameworks de agentes: ejecución, proveedores y licencia",
                      ["busqueda_web", "leer_documento", "ninguna"])
    print(json.dumps([asdict(p) for p in plan.pasos], ensure_ascii=False, indent=2))
