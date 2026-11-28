# Entorno en macOS

## 1. Python 3.10 o superior

```
python3 --version
```

Si la versión es menor o el comando no existe, instala Python desde <https://www.python.org/downloads/>, abre una terminal nueva y repite el comando.

## 2. Repositorio

Descomprime el ZIP de [`README.md`](README.md). En los pasos siguientes se supone `~/Downloads/agentes-ia-python-edicion-2`.

## 3. Cuenta, límite de gasto y clave de API

1. Crea una cuenta en <https://platform.claude.com> y añade saldo en la sección de facturación. Los programas de esta parte cuestan céntimos.
2. Fija un **límite mensual** en <https://platform.claude.com/settings/spend-limits> (**Set limit**). Elige una cifra baja: es tu tope si un bucle se descontrola.
3. Crea una clave en <https://platform.claude.com/settings/keys>. Cópiala al momento: no se vuelve a mostrar.

## 4. Entorno virtual y dependencias

Un **entorno virtual** aísla los paquetes del proyecto de los del sistema.

```
cd ~/Downloads/agentes-ia-python-edicion-2
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

El prompt muestra `(.venv)` mientras está activo. En cada terminal nueva repite `cd` y `source .venv/bin/activate`.

## 5. Clave en `.env`

```
cp .env.example .env
open -e .env
```

Pega la clave tras `ANTHROPIC_API_KEY=`, sin espacios ni comillas, y guarda con `Cmd + S`.

## 6. Comprobación

```
python 02_setup/check_setup.py
```

Debe responder `Todo listo.`
