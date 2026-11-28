# Entorno en Windows

Los comandos se ejecutan en PowerShell.

## 1. Python 3.10 o superior

```
python --version
```

Si la versión es menor o el comando no existe, instala Python desde <https://www.python.org/downloads/>. Marca **«Add python.exe to PATH»** antes de instalar. Abre un PowerShell nuevo y repite el comando.

## 2. Repositorio

Descomprime el ZIP de [`README.md`](README.md) (clic derecho → **Extraer todo**). En los pasos siguientes se supone `$HOME\Downloads\agentes-ia-python-edicion-2`.

## 3. Cuenta, límite de gasto y clave de API

1. Crea una cuenta en <https://platform.claude.com> y añade saldo en la sección de facturación. Los programas de esta parte cuestan céntimos.
2. Fija un **límite mensual** en <https://platform.claude.com/settings/spend-limits> (**Set limit**). Elige una cifra baja: es tu tope si un bucle se descontrola.
3. Crea una clave en <https://platform.claude.com/settings/keys>. Cópiala al momento: no se vuelve a mostrar.

## 4. Entorno virtual y dependencias

Un **entorno virtual** aísla los paquetes del proyecto de los del sistema.

```
cd $HOME\Downloads\agentes-ia-python-edicion-2
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si PowerShell bloquea la activación («la ejecución de scripts está deshabilitada»), permítela una vez y repite:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

El prompt muestra `(.venv)` mientras está activo. En cada PowerShell nuevo repite `cd` y `.venv\Scripts\Activate.ps1`.

## 5. Clave en `.env`

```
copy .env.example .env
notepad .env
```

Pega la clave tras `ANTHROPIC_API_KEY=`, sin espacios ni comillas, y guarda con `Ctrl + S`.

## 6. Comprobación

```
python 02_setup/check_setup.py
```

Debe responder `Todo listo.`
