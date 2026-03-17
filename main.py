# ============================================================
# HUELLA DE DOCUMENTO - Punto de entrada principal
# STACK0VERKILL
# ============================================================

import sys
import os


def obtener_dir_base() -> str:
    """
    Busca el directorio base en este orden:
    1. Junto al propio .exe (siempre funciona, portable y instalado)
    2. Registro de Windows (puesto por el instalador NSIS)
    3. Variable de entorno HUELLA_DIR_BASE
    4. Directorio del script .py
    """

    # 1. Si corre como .exe, el directorio del exe ES el dir base
    #    (NSIS instala todo en la misma carpeta)
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)

    # 2. Leer del registro de Windows (instalacion NSIS)
    try:
        import winreg
        clave = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"Software\STACK0VERKILL\HuellaDoc")
        valor, _ = winreg.QueryValueEx(clave, "InstallDir")
        winreg.CloseKey(clave)
        if valor and os.path.isdir(valor):
            return valor
    except Exception:
        pass

    # 3. Variable de entorno
    env = os.environ.get("HUELLA_DIR_BASE", "").strip()
    if env and os.path.isdir(env):
        return env

    # 4. Directorio del script
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = obtener_dir_base()

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ["HUELLA_DIR_BASE"] = BASE_DIR


def main():
    try:
        from gui import AplicacionHuella
        app = AplicacionHuella()
        app.ejecutar()
    except ImportError as e:
        _mostrar_error(f"No se pudo cargar un modulo necesario:\n{e}\n\nReinstala la aplicacion.")
        sys.exit(1)
    except Exception as e:
        import traceback
        _mostrar_error(f"{e}\n\n{traceback.format_exc()[:800]}")
        sys.exit(1)


def _mostrar_error(msg: str):
    try:
        import tkinter as tk
        from tkinter import messagebox
        r = tk.Tk()
        r.withdraw()
        messagebox.showerror("HuellaDoc — Error", msg)
        r.destroy()
    except Exception:
        print(f"[ERROR] {msg}")


if __name__ == "__main__":
    main()
