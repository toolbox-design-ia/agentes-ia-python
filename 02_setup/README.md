# 02 · El entorno de trabajo: Python, clave de API y repositorio

## Qué hace

Deja listo el entorno: repositorio descargado, entorno virtual con las dependencias, clave de API con límite de gasto y una comprobación que lo valida todo. `check_setup.py` revisa la versión de Python, los paquetes y la clave, y hace una llamada mínima al modelo.

## Ejecútalo

1. Descarga el repositorio como ZIP, sin git: <https://github.com/toolbox-design-ia/agentes-ia-python/archive/refs/heads/edicion-2.zip>. Descomprímelo: obtienes `agentes-ia-python-edicion-2/`.
2. Sigue la guía de tu sistema: [`macos.md`](macos.md) o [`windows.md`](windows.md).
3. Con el entorno virtual activado, desde la raíz del repositorio:

```
python 02_setup/check_setup.py
```

Todos los programas del libro se ejecutan igual: desde la raíz del repositorio, con `python carpeta/archivo.py`.

## Qué debes ver

```
All set.
```

## Cómo funciona

- Líneas 7–9: versión de Python (3.10 o superior).
- Líneas 11–16: paquetes instalados.
- Líneas 18–24: `ANTHROPIC_API_KEY` y `MODEL`, leídas del archivo `.env`.
- Líneas 26–42: llamada mínima al modelo; cada excepción se traduce a una frase.
- Líneas 44–50: lista los problemas o escribe «All set.».

## Límites y errores frecuentes

- **«Missing packages»**: el entorno virtual no está activo. Debe verse `(.venv)` en el prompt; actívalo y repite `pip install -r requirements.txt`.
- **Clave rechazada**: pégala de nuevo en `.env`, sin espacios ni comillas.
- **Error 400 que menciona límites de uso**: has alcanzado tu límite mensual de gasto o no tienes saldo. Revísalo en la consola.
- `.env` contiene tu clave: no lo subas a git ni lo compartas. Ya está en `.gitignore`.
