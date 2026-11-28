# 03 · Prepara tu ordenador

## Qué hace

`check_setup.py` comprueba que tienes Python, los paquetes y la clave. Hace una llamada mínima al modelo. Si todo va bien, responde «Todo listo». Si no, te dice qué falta.

## Ejecútalo

1. Sigue la guía de tu sistema: [`macos.md`](macos.md) o [`windows.md`](windows.md).
2. Con el entorno activado, desde la carpeta principal:

```
python 03_setup/check_setup.py
```

## Qué debes ver

```
Todo listo.
```

## Cómo funciona

- Líneas 7–9: mira la versión de Python.
- Líneas 11–16: comprueba que los paquetes están instalados.
- Líneas 18–24: lee tu clave y el modelo del archivo `.env`.
- Líneas 26–42: hace una llamada de prueba y traduce cada error a una frase clara.
- Líneas 44–50: si hubo problemas los lista; si no, escribe «Todo listo.».

## Si falla

1. **«Faltan paquetes»**: el entorno virtual no está activado. Debe verse `(.venv)` al principio de la línea de la terminal. Actívalo y ejecuta `pip install -r requirements.txt`.
2. **«Falta la clave»** o **«Anthropic no acepta tu clave»**: copia de nuevo la clave en `.env`, sin espacios ni comillas. Guarda el archivo.
3. **Error 400 que habla de límites de uso o de saldo**: has llegado a tu límite de gasto o no tienes saldo. Revísalo en la consola de Anthropic (pasos 2 y 3 de la guía).
