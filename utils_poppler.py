# ============================================================
# HUELLA DE DOCUMENTO - Buscador de Poppler
# utils_poppler.py — STACK0VERKILL
# ============================================================

import os
import sys
import shutil


def encontrar_poppler() -> str:
    """
    Busca pdftoppm.exe en todas las ubicaciones posibles.
    Retorna la ruta a la carpeta bin, o None si no se encuentra.
    """

    # 1. Variable de entorno ya establecida (cache)
    env = os.environ.get("POPPLER_PATH", "").strip()
    if env and os.path.isfile(os.path.join(env, "pdftoppm.exe")):
        return env

    # 2. Directorio base del exe o script
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))

    # 3. Buscar recursivamente dentro de la carpeta base del proyecto
    #    Cubre: poppler\poppler-24.02.0\Library\bin\ y cualquier otra variante
    for root, dirs, files in os.walk(base):
        if "pdftoppm.exe" in files:
            return root
        # Limitar profundidad para no tardar demasiado
        nivel = root.replace(base, "").count(os.sep)
        if nivel >= 6:
            dirs.clear()

    # 4. Rutas absolutas tipicas de instalacion en Windows
    candidatos = [
        r"C:\Program Files\poppler\Library\bin",
        r"C:\Program Files\poppler\bin",
        r"C:\Program Files (x86)\poppler\Library\bin",
        r"C:\Program Files (x86)\poppler\bin",
        r"C:\poppler\Library\bin",
        r"C:\poppler\bin",
        r"C:\tools\poppler\Library\bin",
        r"C:\tools\poppler\bin",
    ]

    # Añadir rutas de AppData del usuario
    for var in ("LOCALAPPDATA", "APPDATA", "USERPROFILE"):
        d = os.environ.get(var, "")
        if d:
            candidatos += [
                os.path.join(d, "poppler", "Library", "bin"),
                os.path.join(d, "poppler", "bin"),
                os.path.join(d, "Pictures", "HuellaDoc_final", "poppler", "Library", "bin"),
            ]
            # Buscar cualquier subcarpeta poppler-X.X.X dentro de Pictures y Desktop
            for sub in ("Pictures", "Desktop", "Documents"):
                base_user = os.path.join(d.replace("AppData\\Local", "").replace("AppData\\Roaming", ""), sub)
                if os.path.isdir(base_user):
                    for item in os.listdir(base_user):
                        if "huelladoc" in item.lower() or "poppler" in item.lower():
                            ruta_cand = os.path.join(base_user, item, "poppler")
                            if os.path.isdir(ruta_cand):
                                for r2, d2, f2 in os.walk(ruta_cand):
                                    if "pdftoppm.exe" in f2:
                                        candidatos.insert(0, r2)

    for ruta in candidatos:
        if os.path.isfile(os.path.join(ruta, "pdftoppm.exe")):
            return ruta

    # 5. Buscar en todo Program Files recursivamente
    for base_dir in [r"C:\Program Files", r"C:\Program Files (x86)"]:
        if os.path.isdir(base_dir):
            for root, dirs, files in os.walk(base_dir):
                if "pdftoppm.exe" in files:
                    return root
                if root.count(os.sep) - base_dir.count(os.sep) > 5:
                    dirs.clear()

    # 6. PATH del sistema
    which = shutil.which("pdftoppm")
    if which:
        return os.path.dirname(which)

    return None


def get_poppler_kwargs(kwargs_base: dict) -> dict:
    """
    Añade poppler_path al dict de kwargs para convert_from_path.
    """
    ruta = encontrar_poppler()
    if ruta:
        kwargs_base["poppler_path"] = ruta
        os.environ["POPPLER_PATH"] = ruta  # cache para proximas llamadas
    return kwargs_base
