"""Proyecto 1: agente de investigación con evidencias citadas (capítulo 19).

Uso: python agente.py "pregunta"
Escribe informe.md y evidencias.json en la carpeta actual.
"""
import json
import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from busqueda import buscar_local, buscar_web
from config import ESPECIFICACION
from evidencias import Registro

load_dotenv()


def json_estructurado(client, modelo: str, prompt: str, esquema: dict, max_tokens: int = 2048) -> dict:
    r = client.messages.create(model=os.environ[modelo], max_tokens=max_tokens,
                               messages=[{"role": "user", "content": prompt}],
                               output_config={"format": {"type": "json_schema", "schema": esquema}})
    return json.loads(next(b.text for b in r.content if b.type == "text"))


def planificar(client, pregunta: str, maximo: int) -> list[str]:
    esquema = {"type": "object", "properties": {"subpreguntas": {"type": "array", "items": {"type": "string"}}},
               "required": ["subpreguntas"], "additionalProperties": False}
    datos = json_estructurado(client, "MODEL_STRONG", (
        f"Descompón esta pregunta en como mucho {maximo} subpreguntas concretas y comprobables, "
        f"cada una con una respuesta que se pueda encontrar en una fuente.\n\nPregunta: {pregunta}"), esquema)
    return datos["subpreguntas"][:maximo]


def detectar_desacuerdos(client, registro: Registro, subpregunta: str) -> None:
    evidencias = registro.de(subpregunta)
    if len(evidencias) < 2:
        return
    esquema = {"type": "object", "properties": {"pares": {"type": "array", "items": {
        "type": "object", "properties": {"a": {"type": "string"}, "b": {"type": "string"}},
        "required": ["a", "b"], "additionalProperties": False}}}, "required": ["pares"], "additionalProperties": False}
    listado = "\n".join(f"[{e.id}] ({e.fuente}) {e.fragmento}" for e in evidencias)
    datos = json_estructurado(client, "MODEL_FAST", (
        f"Subpregunta: {subpregunta}\nEvidencias:\n{listado}\n\n"
        "Lista los pares de evidencias que se contradicen sobre un mismo dato (fecha, cifra, hecho). "
        "Si no hay ninguno, devuelve una lista vacía."), esquema, 512)
    ids = {e.id: e for e in evidencias}
    for par in datos["pares"]:
        if par["a"] in ids and par["b"] in ids:
            ids[par["a"]].contradice.append(par["b"])
            ids[par["b"]].contradice.append(par["a"])


def escribir_informe(client, pregunta: str, subpreguntas: list[str], registro: Registro) -> str:
    bloques = []
    for sp in subpreguntas:
        lineas = [f"[{e.id}] {e.fragmento} (fuente: {e.fuente}"
                  + (f"; contradice a {', '.join(e.contradice)}" if e.contradice else "") + ")"
                  for e in registro.de(sp)]
        bloques.append(f"## {sp}\n" + ("\n".join(lineas) or "(sin evidencias)"))
    prompt = (
        f"Pregunta: {pregunta}\n\nEvidencias por subpregunta:\n\n" + "\n\n".join(bloques) + "\n\n"
        "Redacta un informe en Markdown con: un resumen de cinco líneas, una sección por subpregunta y una "
        "sección «Desacuerdos entre fuentes». Usa SOLO estas evidencias. Pon tras cada afirmación el "
        "identificador entre corchetes, por ejemplo [E3]. Si deduces algo que ninguna evidencia dice, "
        "márcalo con (inferencia). Si una subpregunta no tiene evidencias, dilo.")
    r = client.messages.create(model=os.environ["MODEL_STRONG"], max_tokens=4096,
                               messages=[{"role": "user", "content": prompt}])
    texto = "".join(b.text for b in r.content if b.type == "text")
    fuentes = "\n".join(f"- [{e.id}] {e.titulo}: {e.fuente}" for e in registro.evidencias)
    return texto + "\n\n## Fuentes\n\n" + fuentes + "\n"


def suficiente(registro: Registro, subpregunta: str, parada: dict) -> bool:
    return len(registro.de(subpregunta)) >= parada["min_evidencias_por_subpregunta"]


def investigar(pregunta: str, client=None, spec: dict = ESPECIFICACION) -> str:
    client = client or Anthropic()
    parada = spec["parada"]
    subpreguntas = planificar(client, pregunta, parada["max_subpreguntas"])
    registro = Registro()
    for sp in subpreguntas:
        for item in buscar_local(sp):
            registro.anadir(sp, **item)
        rondas = 0
        while not suficiente(registro, sp, parada) and rondas < parada["max_rondas_por_subpregunta"]:
            consulta = sp if rondas == 0 else f"{sp} (busca fuentes distintas de las anteriores)"
            for item in buscar_web(client, consulta, parada["max_busquedas_por_llamada"], spec["dominios_bloqueados"]):
                registro.anadir(sp, **item)
            rondas += 1
        detectar_desacuerdos(client, registro, sp)
    aviso = ""
    if len(registro.fuentes()) < parada["min_fuentes_distintas"]:
        aviso = (f"> Aviso: solo se encontraron {len(registro.fuentes())} fuentes distintas "
                 f"(mínimo previsto: {parada['min_fuentes_distintas']}).\n\n")
    informe = aviso + escribir_informe(client, pregunta, subpreguntas, registro)
    with open(spec["informe"], "w", encoding="utf-8") as f:
        f.write(informe)
    registro.guardar("evidencias.json")
    return informe


if __name__ == "__main__":
    print(investigar(" ".join(sys.argv[1:]) or input("Pregunta: ")))
