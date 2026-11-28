# 01 · Un chat responde, un agente actúa

## Qué hace

Esta carpeta no tiene programa propio. Te enseña la idea y te deja ver un agente trabajando.

## La idea en diez líneas

1. Un **chat** responde con lo que ya sabe. Tú preguntas y él contesta.
2. Un **agente** actúa: mira tus archivos, busca, calcula, y decide el siguiente paso.
3. Tiene tres piezas:
4. El **modelo**: el que piensa (Claude).
5. Las **herramientas**: funciones de tu código que el modelo puede pedir.
6. El **bucle**: repetir «piensa → usa una herramienta → mira el resultado» hasta acabar.
7. El modelo nunca toca tu ordenador. Pide, y tu código decide si lo hace.
8. Cada vuelta del bucle es una llamada nueva al modelo, con todo lo ocurrido hasta ese momento.
9. Un tope de pasos evita que dé vueltas sin fin.
10. Eso es todo. Lo demás es afinar estas tres piezas.

## El bucle

```mermaid
flowchart LR
    A[Tu tarea] --> B[El modelo piensa]
    B -->|pide una herramienta| C[Tu código la ejecuta]
    C -->|resultado| B
    B -->|ya tiene la respuesta| D[Respuesta final]
```

## Míralo en acción

Abre [`session_example.txt`](session_example.txt). Es la salida real del agente de la carpeta 07.

Para verlo en tu ordenador, termina primero [`03_setup/`](../03_setup/) y ejecuta:

```
python 07_agent_loop/agent.py
```
