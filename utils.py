# ============================================================
# HUELLA DE DOCUMENTO - Utilidades generales
# utils.py — STACK0VERKILL
# ============================================================

import hashlib
import random
import string
import os
import sys
import json
from datetime import datetime


def generar_id_unico() -> str:
    sufijo = ''.join(random.choices(string.hexdigits.upper()[:16], k=5))
    return f"DOC-{sufijo}"


def generar_numero_serie() -> str:
    return str(random.randint(100000, 999999))


def generar_hash_sha256(nombre: str, id_doc: str, serie: str) -> str:
    datos = f"{nombre}{id_doc}{serie}"
    return hashlib.sha256(datos.encode('utf-8')).hexdigest()[:16]


def generar_identidad_completa(nombre: str) -> dict:
    id_doc   = generar_id_unico()
    serie    = generar_numero_serie()
    hash_doc = generar_hash_sha256(nombre, id_doc, serie)
    return {
        "id":        id_doc,
        "serie":     serie,
        "hash":      hash_doc,
        "nombre":    nombre,
        "timestamp": datetime.now().isoformat()
    }


# ----------------------------------------------------------
# RUTAS DEL PROYECTO
# ----------------------------------------------------------

def obtener_dir_base() -> str:
    """Directorio de instalacion (donde esta el exe o los scripts)."""
    env = os.environ.get("HUELLA_DIR_BASE", "").strip()
    if env and os.path.isdir(env):
        return env
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _dir_datos_usuario() -> str:
    """
    Directorio de datos del usuario — siempre tiene permisos de escritura.
    En Windows: C:\\Users\\<usuario>\\AppData\\Roaming\\HuellaDoc
    Esto evita el error Permission Denied en C:\\Program Files\\
    """
    # Intentar AppData\Roaming (siempre escribible en Windows)
    appdata = os.environ.get("APPDATA", "")
    if appdata:
        ruta = os.path.join(appdata, "HuellaDoc")
        os.makedirs(ruta, exist_ok=True)
        return ruta

    # Fallback: carpeta del usuario
    home = os.path.expanduser("~")
    ruta = os.path.join(home, "HuellaDoc")
    os.makedirs(ruta, exist_ok=True)
    return ruta


def _puede_escribir(directorio: str) -> bool:
    """Comprueba si se puede escribir en un directorio."""
    try:
        test = os.path.join(directorio, ".write_test")
        with open(test, "w") as f:
            f.write("test")
        os.remove(test)
        return True
    except Exception:
        return False


def obtener_dir_documentos() -> str:
    """
    Carpeta donde se guardan los documentos generados.
    Primero intenta <instalacion>/documents/, si no tiene permisos
    usa C:\\Users\\<usuario>\\AppData\\Roaming\\HuellaDoc\\documents\\
    """
    # Intentar en el directorio de instalacion
    ruta_local = os.path.join(obtener_dir_base(), "documents")
    try:
        os.makedirs(ruta_local, exist_ok=True)
        if _puede_escribir(ruta_local):
            return ruta_local
    except Exception:
        pass

    # Fallback: AppData del usuario (siempre funciona)
    ruta_user = os.path.join(_dir_datos_usuario(), "documents")
    os.makedirs(ruta_user, exist_ok=True)
    return ruta_user


def obtener_ruta_database() -> str:
    """
    Ruta del archivo database.json.
    Igual que documentos: primero instalacion, luego AppData.
    """
    # Intentar en el directorio de instalacion
    ruta_local = os.path.join(obtener_dir_base(), "database.json")
    dir_local  = os.path.dirname(ruta_local)
    try:
        if _puede_escribir(dir_local):
            return ruta_local
    except Exception:
        pass

    # Fallback: AppData del usuario
    return os.path.join(_dir_datos_usuario(), "database.json")


# ----------------------------------------------------------
# CONVERSION DE DATOS PARA WATERMARK
# ----------------------------------------------------------

def hash_a_bits(hash_str: str) -> list:
    bits = []
    for char in hash_str:
        valor = int(char, 16)
        bits_char = format(valor, '04b')
        bits.extend([int(b) for b in bits_char])
    return bits


def bits_a_hash(bits: list) -> str:
    resultado = ""
    for i in range(0, len(bits), 4):
        grupo = bits[i:i+4]
        if len(grupo) == 4:
            valor = int(''.join(str(b) for b in grupo), 2)
            resultado += hex(valor)[2:]
    return resultado


# ----------------------------------------------------------
# UTILIDADES DE ARCHIVO
# ----------------------------------------------------------

def es_pdf(ruta_archivo: str) -> bool:
    return ruta_archivo.lower().endswith('.pdf')


def es_imagen(ruta_archivo: str) -> bool:
    extensiones = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif']
    _, ext = os.path.splitext(ruta_archivo.lower())
    return ext in extensiones


def obtener_nombre_salida(ruta_original: str, sufijo: str = "_huella") -> str:
    nombre_base   = os.path.basename(ruta_original)
    nombre, ext   = os.path.splitext(nombre_base)
    nombre_salida = f"{nombre}{sufijo}{ext}"
    return os.path.join(obtener_dir_documentos(), nombre_salida)
