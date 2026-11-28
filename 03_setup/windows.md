# Prepara tu PC con Windows, paso a paso

Tardas unos 15 minutos. Hazlo una sola vez.

## 1. Instala Python

1. Abre **PowerShell**: pulsa la tecla Windows, escribe `PowerShell` y pulsa Intro.
2. Escribe `python --version` y pulsa Intro.
3. Si ves `Python 3.10` o un número mayor, sáltate al paso 2.
4. Si no, descarga el instalador de <https://www.python.org/downloads/> y ábrelo.
5. **Marca la casilla «Add python.exe to PATH»** antes de pulsar Install. Sin ella, `python` no funcionará.
6. Cierra PowerShell, ábrelo de nuevo y repite `python --version`.

## 2. Crea tu cuenta y pon un límite de gasto

1. Entra en <https://platform.claude.com> y crea una cuenta.
2. Añade saldo en la sección de facturación. Los programas de esta parte cuestan céntimos.
3. Pon un límite mensual en <https://platform.claude.com/settings/spend-limits> (**Set limit**). Elige una cantidad pequeña. Así, aunque algo falle, nunca gastarás más de lo que decidas.

## 3. Crea tu clave de API

1. Entra en <https://platform.claude.com/settings/keys> y crea una clave nueva.
2. Cópiala ahora: después no podrás volver a verla.
3. Una clave es como una contraseña. No la compartas ni la subas a ningún sitio.

## 4. Abre PowerShell en la carpeta del libro

Supón que descomprimiste los materiales en Descargas ([`02_materials/`](../02_materials/README.md)):

```
cd $HOME\Downloads\agentes-ia-python-edicion-2
```

## 5. Crea el entorno virtual e instala los paquetes

Un **entorno virtual** es una caja que guarda los paquetes de este proyecto sin mezclarlos con el resto de tu PC.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si PowerShell dice que la ejecución de scripts está deshabilitada, escribe esto una vez y repite la activación:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Al activarlo verás `(.venv)` al principio de la línea. Cada vez que abras PowerShell, repite solo `cd` y `.venv\Scripts\Activate.ps1`.

## 6. Pon tu clave en el archivo .env

1. Copia la plantilla: `copy .env.example .env`
2. Ábrela: `notepad .env`
3. Pega tu clave justo después de `ANTHROPIC_API_KEY=`, sin espacios ni comillas.
4. Guarda con `Ctrl + S` y cierra.

## 7. Comprueba que todo funciona

```
python 03_setup/check_setup.py
```

Debes ver `Todo listo.` Si no, el programa te dice qué falta.
