"""Contrato del agente de investigación (capítulo 19)."""
ESPECIFICACION = {
    "objetivo": "Responder una pregunta de investigación con cada afirmación ligada a su fuente.",
    "alcance": ["web abierta mediante la búsqueda web de Claude", "documentos locales indexados (capítulo 8), si existen"],
    "salida": "informe.md con resumen, hallazgos por subpregunta, desacuerdos entre fuentes y lista de fuentes; evidencias.json",
    "restricciones": [
        "toda afirmación lleva el identificador de la evidencia que la sostiene",
        "las inferencias se marcan como tales",
        "los desacuerdos entre fuentes se señalan; no se eligen en silencio",
    ],
    "parada": {
        "max_subpreguntas": 5,
        "min_evidencias_por_subpregunta": 2,
        "min_fuentes_distintas": 4,
        "max_rondas_por_subpregunta": 2,
        "max_busquedas_por_llamada": 3,
    },
    "dominios_bloqueados": [],       # p. ej. ["pinterest.com"]
    "informe": "informe.md",
}
