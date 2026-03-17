# ============================================================
# HUELLA DE DOCUMENTO - Analisis y limpieza de metadatos
# Archivo: metadata.py
# Desarrollado por STACK0VERKILL
# ============================================================

import os
import hashlib
import json
from datetime import datetime

try:
    import PyPDF2
    PYPDF2_DISPONIBLE = True
except ImportError:
    try:
        import pypdf as PyPDF2
        PYPDF2_DISPONIBLE = True
    except ImportError:
        PYPDF2_DISPONIBLE = False

try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    PIL_DISPONIBLE = True
except ImportError:
    PIL_DISPONIBLE = False


# ============================================================
# HASH DE INTEGRIDAD
# ============================================================

def calcular_hash_archivo(ruta: str) -> str:
    """Calcula el SHA256 del archivo completo."""
    sha = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            sha.update(bloque)
    return sha.hexdigest()


# ============================================================
# LECTURA DE METADATOS
# ============================================================

def leer_metadatos_pdf(ruta: str) -> dict:
    """Extrae todos los metadatos de un PDF."""
    resultado = {
        "tipo": "PDF",
        "archivo": os.path.basename(ruta),
        "tamano_bytes": os.path.getsize(ruta),
        "hash_sha256": calcular_hash_archivo(ruta),
        "metadatos": {},
        "paginas": None,
        "error": None
    }

    if not PYPDF2_DISPONIBLE:
        resultado["error"] = "PyPDF2 no disponible"
        return resultado

    try:
        with open(ruta, "rb") as f:
            lector = PyPDF2.PdfReader(f)
            resultado["paginas"] = len(lector.pages)
            info = lector.metadata or {}
            campos = {
                "/Title":        "Titulo",
                "/Author":       "Autor",
                "/Subject":      "Asunto",
                "/Creator":      "Creador",
                "/Producer":     "Productor",
                "/CreationDate": "Fecha creacion",
                "/ModDate":      "Fecha modificacion",
                "/Keywords":     "Palabras clave",
                "/Trapped":      "Atrapado",
            }
            for clave, nombre in campos.items():
                valor = info.get(clave)
                if valor:
                    resultado["metadatos"][nombre] = str(valor)

            # Campos extra no conocidos
            for clave, valor in info.items():
                nombre = clave.lstrip("/")
                if nombre not in [v for v in campos.values()]:
                    resultado["metadatos"][f"[Extra] {nombre}"] = str(valor)

    except Exception as e:
        resultado["error"] = str(e)

    return resultado


def leer_metadatos_imagen(ruta: str) -> dict:
    """Extrae metadatos EXIF y basicos de una imagen."""
    resultado = {
        "tipo": "Imagen",
        "archivo": os.path.basename(ruta),
        "tamano_bytes": os.path.getsize(ruta),
        "hash_sha256": calcular_hash_archivo(ruta),
        "metadatos": {},
        "error": None
    }

    if not PIL_DISPONIBLE:
        resultado["error"] = "Pillow no disponible"
        return resultado

    try:
        img = Image.open(ruta)
        resultado["metadatos"]["Formato"]    = img.format or "Desconocido"
        resultado["metadatos"]["Modo color"] = img.mode
        resultado["metadatos"]["Dimensiones"] = f"{img.width} x {img.height} px"

        exif_data = img._getexif() if hasattr(img, "_getexif") else None
        if exif_data:
            for tag_id, valor in exif_data.items():
                tag = TAGS.get(tag_id, str(tag_id))
                try:
                    resultado["metadatos"][f"EXIF: {tag}"] = str(valor)[:200]
                except Exception:
                    pass
        else:
            resultado["metadatos"]["EXIF"] = "Sin datos EXIF"

    except Exception as e:
        resultado["error"] = str(e)

    return resultado


def leer_metadatos(ruta: str) -> dict:
    """Punto de entrada: detecta el tipo y lee los metadatos."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".pdf":
        return leer_metadatos_pdf(ruta)
    elif ext in (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"):
        return leer_metadatos_imagen(ruta)
    else:
        return {"error": f"Formato no soportado: {ext}"}


# ============================================================
# LIMPIEZA DE METADATOS
# ============================================================

def limpiar_metadatos_pdf(ruta: str, ruta_salida: str) -> dict:
    """Elimina todos los metadatos de un PDF y guarda una copia limpia."""
    if not PYPDF2_DISPONIBLE:
        return {"exito": False, "error": "PyPDF2 no disponible"}

    try:
        with open(ruta, "rb") as f:
            lector = PyPDF2.PdfReader(f)
            escritor = PyPDF2.PdfWriter()

            for pagina in lector.pages:
                escritor.add_page(pagina)

            # Escribir metadatos vacios
            escritor.add_metadata({
                "/Producer": "",
                "/Creator":  "",
                "/Author":   "",
                "/Title":    "",
                "/Subject":  "",
                "/Keywords": "",
            })

            with open(ruta_salida, "wb") as f_out:
                escritor.write(f_out)

        return {
            "exito": True,
            "archivo_limpio": os.path.basename(ruta_salida),
            "hash_original": calcular_hash_archivo(ruta),
            "hash_limpio":   calcular_hash_archivo(ruta_salida),
        }

    except Exception as e:
        return {"exito": False, "error": str(e)}


def limpiar_metadatos_imagen(ruta: str, ruta_salida: str) -> dict:
    """Elimina metadatos EXIF de una imagen guardando una copia limpia."""
    if not PIL_DISPONIBLE:
        return {"exito": False, "error": "Pillow no disponible"}

    try:
        img = Image.open(ruta)
        # Crear imagen nueva sin EXIF
        img_limpia = Image.new(img.mode, img.size)
        img_limpia.putdata(list(img.getdata()))

        ext = os.path.splitext(ruta_salida)[1].lower()
        fmt = "PNG" if ext == ".png" else "JPEG"
        img_limpia.save(ruta_salida, format=fmt)

        return {
            "exito": True,
            "archivo_limpio": os.path.basename(ruta_salida),
            "hash_original": calcular_hash_archivo(ruta),
            "hash_limpio":   calcular_hash_archivo(ruta_salida),
        }

    except Exception as e:
        return {"exito": False, "error": str(e)}


def limpiar_metadatos(ruta: str, ruta_salida: str) -> dict:
    """Punto de entrada: detecta tipo y limpia metadatos."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".pdf":
        return limpiar_metadatos_pdf(ruta, ruta_salida)
    elif ext in (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"):
        return limpiar_metadatos_imagen(ruta, ruta_salida)
    else:
        return {"exito": False, "error": f"Formato no soportado: {ext}"}


# ============================================================
# DETECCION DE MODIFICACIONES
# ============================================================

def registrar_hash_documento(ruta: str, id_doc: str, ruta_db: str):
    """
    Guarda el hash SHA256 del documento en la base de datos
    para poder detectar modificaciones futuras.
    """
    try:
        db = {}
        if os.path.exists(ruta_db):
            with open(ruta_db, "r", encoding="utf-8") as f:
                db = json.load(f)

        if id_doc in db:
            db[id_doc]["hash_archivo"] = calcular_hash_archivo(ruta)
            db[id_doc]["hash_archivo_fecha"] = datetime.now().isoformat()

        with open(ruta_db, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)

        return True
    except Exception:
        return False


def verificar_integridad(ruta: str, id_doc: str, ruta_db: str) -> dict:
    """
    Compara el hash actual del archivo con el hash registrado
    para detectar si fue modificado.
    """
    try:
        if not os.path.exists(ruta_db):
            return {"verificado": False, "error": "Base de datos no encontrada"}

        with open(ruta_db, "r", encoding="utf-8") as f:
            db = json.load(f)

        if id_doc not in db:
            return {"verificado": False, "error": "ID no encontrado en la base de datos"}

        registro = db[id_doc]
        hash_registrado = registro.get("hash_archivo")

        if not hash_registrado:
            return {"verificado": False, "error": "No hay hash registrado para este documento"}

        hash_actual = calcular_hash_archivo(ruta)

        if hash_actual == hash_registrado:
            return {
                "verificado":    True,
                "modificado":    False,
                "hash_original": hash_registrado,
                "hash_actual":   hash_actual,
                "fecha_registro": registro.get("hash_archivo_fecha", "N/A"),
            }
        else:
            # Analizar que cambio comparando metadatos
            meta_actual = leer_metadatos(ruta)
            cambios = _detectar_cambios(registro, meta_actual)
            return {
                "verificado":    True,
                "modificado":    True,
                "hash_original": hash_registrado,
                "hash_actual":   hash_actual,
                "fecha_registro": registro.get("hash_archivo_fecha", "N/A"),
                "cambios":       cambios,
            }

    except Exception as e:
        return {"verificado": False, "error": str(e)}


def _detectar_cambios(registro_original: dict, meta_actual: dict) -> list:
    """Compara metadatos para intentar identificar que cambio."""
    cambios = []

    meta_orig = registro_original.get("metadatos_snapshot", {})
    meta_now  = meta_actual.get("metadatos", {})

    # Comparar campos conocidos
    for campo in ["Titulo", "Autor", "Asunto", "Creador", "Productor",
                  "Fecha creacion", "Fecha modificacion"]:
        v_orig = meta_orig.get(campo)
        v_now  = meta_now.get(campo)
        if v_orig != v_now:
            if v_orig and not v_now:
                cambios.append(f"Campo '{campo}' eliminado (era: {v_orig})")
            elif not v_orig and v_now:
                cambios.append(f"Campo '{campo}' agregado: {v_now}")
            else:
                cambios.append(f"Campo '{campo}' modificado: '{v_orig}' → '{v_now}'")

    tam_orig = registro_original.get("tamano_bytes_snapshot")
    tam_now  = meta_actual.get("tamano_bytes")
    if tam_orig and tam_now and tam_orig != tam_now:
        diff = tam_now - tam_orig
        signo = "+" if diff > 0 else ""
        cambios.append(f"Tamano del archivo cambio: {tam_orig:,} → {tam_now:,} bytes ({signo}{diff:,})")

    if not cambios:
        cambios.append("El contenido del archivo fue modificado (diferencia detectada en hash SHA256)")

    return cambios


def guardar_snapshot(ruta: str, id_doc: str, ruta_db: str):
    """
    Guarda un snapshot completo del estado del documento
    (hash + metadatos + tamaño) para comparacion futura.
    """
    try:
        db = {}
        if os.path.exists(ruta_db):
            with open(ruta_db, "r", encoding="utf-8") as f:
                db = json.load(f)

        if id_doc not in db:
            return False

        meta = leer_metadatos(ruta)
        db[id_doc]["hash_archivo"]          = calcular_hash_archivo(ruta)
        db[id_doc]["hash_archivo_fecha"]    = datetime.now().isoformat()
        db[id_doc]["metadatos_snapshot"]    = meta.get("metadatos", {})
        db[id_doc]["tamano_bytes_snapshot"] = meta.get("tamano_bytes")

        with open(ruta_db, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)

        return True
    except Exception:
        return False
