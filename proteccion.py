# ============================================================
# HUELLA DE DOCUMENTO - Proteccion de PDF
# proteccion.py — STACK0VERKILL v2.2
#
# Encriptacion: AES-256 bits (estandar PDF 2.0 / ISO 32000-2)
# Compatible con Adobe Reader, Chrome, LibreOffice, etc.
# ============================================================

import os
import hashlib

# ── INTENTAR PYMUPDF (AES-256 garantizado) ───────────────────
try:
    import fitz  # PyMuPDF
    FITZ_OK = True
except ImportError:
    FITZ_OK = False

# ── FALLBACK: PYPDF2 / PYPDF ─────────────────────────────────
try:
    import PyPDF2
    # Comprobar si soporta AES-256 (version >= 3.0)
    version = tuple(int(x) for x in PyPDF2.__version__.split(".")[:2])
    PYPDF2_AES = version >= (3, 0)
    PYPDF2_OK  = True
except ImportError:
    try:
        import pypdf as PyPDF2
        PYPDF2_AES = True
        PYPDF2_OK  = True
    except ImportError:
        PYPDF2_OK = False
        PYPDF2_AES = False


def _metodo_disponible() -> str:
    """Devuelve el metodo de encriptacion que se usara."""
    if FITZ_OK:
        return "AES-256 (PyMuPDF)"
    if PYPDF2_OK and PYPDF2_AES:
        return "AES-128 (PyPDF2 3.x)"
    if PYPDF2_OK:
        return "RC4-128 (PyPDF2 legacy)"
    return "No disponible"


def info_seguridad() -> dict:
    """Devuelve informacion sobre el nivel de seguridad disponible."""
    metodo = _metodo_disponible()
    return {
        "metodo":      metodo,
        "bits":        256 if "256" in metodo else 128,
        "estandar":    "PDF 2.0 / ISO 32000-2" if "256" in metodo else "PDF 1.7",
        "compatible":  "Adobe, Chrome, Firefox, LibreOffice, Edge, iOS, Android",
        "descripcion": (
            "AES-256 es el cifrado mas fuerte disponible en PDF. "
            "La NSA lo usa para documentos TOP SECRET. "
            "Con una contrasena de 12+ caracteres es practicamente irrompible."
            if "256" in metodo else
            "RC4-128 / AES-128 es cifrado estandar. Seguro para uso normal."
        )
    }


# ════════════════════════════════════════════════════════════
# PROTEGER PDF
# ════════════════════════════════════════════════════════════

def _proteger_con_fitz(ruta: str, contrasena: str) -> dict:
    """Protege usando PyMuPDF — AES-256 garantizado."""
    nombre, ext = os.path.splitext(ruta)
    ruta_salida = nombre + "_protegido" + ext

    doc = fitz.open(ruta)

    # Permisos: leer SI, copiar NO, modificar NO, imprimir SI
    permisos = (
        fitz.PDF_PERM_PRINT        |   # Permitir imprimir
        fitz.PDF_PERM_PRINT_HQ     |   # Imprimir alta calidad
        fitz.PDF_PERM_ACCESSIBILITY    # Lectores de pantalla
        # NO incluir: PDF_PERM_COPY, PDF_PERM_MODIFY, PDF_PERM_ANNOTATE
    )

    resultado = doc.save(
        ruta_salida,
        encryption=fitz.PDF_ENCRYPT_AES_256,   # AES-256
        user_pw=contrasena,                     # Contrasena para abrir
        owner_pw=contrasena + "_owner_sk",      # Contrasena de propietario
        permissions=permisos,
        garbage=4,
        deflate=True,
    )
    doc.close()

    return {
        "exito":          True,
        "ruta_protegido": ruta_salida,
        "nombre":         os.path.basename(ruta_salida),
        "tamano":         os.path.getsize(ruta_salida),
        "metodo":         "AES-256 (PyMuPDF)",
    }


def _proteger_con_pypdf2(ruta: str, contrasena: str) -> dict:
    """Protege usando PyPDF2 — AES-128 o RC4-128."""
    nombre, ext = os.path.splitext(ruta)
    ruta_salida = nombre + "_protegido" + ext

    with open(ruta, "rb") as f:
        lector = PyPDF2.PdfReader(f)

        if lector.is_encrypted:
            return {"exito": False, "error": "El PDF ya esta protegido con contrasena."}

        escritor = PyPDF2.PdfWriter()
        for pagina in lector.pages:
            escritor.add_page(pagina)
        if lector.metadata:
            escritor.add_metadata(dict(lector.metadata))

        if PYPDF2_AES:
            # PyPDF2 >= 3.0: AES-128
            escritor.encrypt(
                user_password=contrasena,
                owner_password=contrasena + "_owner_sk",
                use_128bit=True,
            )
        else:
            # Legacy: RC4-128
            escritor.encrypt(contrasena)

        with open(ruta_salida, "wb") as f_out:
            escritor.write(f_out)

    metodo = "AES-128 (PyPDF2 3.x)" if PYPDF2_AES else "RC4-128 (PyPDF2 legacy)"
    return {
        "exito":          True,
        "ruta_protegido": ruta_salida,
        "nombre":         os.path.basename(ruta_salida),
        "tamano":         os.path.getsize(ruta_salida),
        "metodo":         metodo,
    }


def proteger_pdf(ruta: str, contrasena: str) -> dict:
    """
    Punto de entrada: protege un PDF con la mejor encriptacion disponible.
    Orden de preferencia: PyMuPDF (AES-256) > PyPDF2 (AES-128) > PyPDF2 (RC4-128)
    """
    if not os.path.isfile(ruta):
        return {"exito": False, "error": f"Archivo no encontrado: {ruta}"}
    if not ruta.lower().endswith(".pdf"):
        return {"exito": False, "error": "Solo se pueden proteger archivos PDF."}
    if len(contrasena) < 4:
        return {"exito": False, "error": "La contrasena debe tener al menos 4 caracteres."}
    if not FITZ_OK and not PYPDF2_OK:
        return {"exito": False, "error": "No hay libreria de PDF disponible. Reinstala la aplicacion."}

    try:
        if FITZ_OK:
            return _proteger_con_fitz(ruta, contrasena)
        else:
            return _proteger_con_pypdf2(ruta, contrasena)
    except Exception as e:
        return {"exito": False, "error": str(e)}


# ════════════════════════════════════════════════════════════
# QUITAR PROTECCION
# ════════════════════════════════════════════════════════════

def desproteger_pdf(ruta: str, contrasena: str, ruta_salida: str = None) -> dict:
    """Elimina la proteccion de un PDF usando la contrasena correcta."""
    if not os.path.isfile(ruta):
        return {"exito": False, "error": "Archivo no encontrado."}

    nombre_base = os.path.splitext(ruta)[0].replace("_protegido", "")
    if not ruta_salida:
        ruta_salida = nombre_base + "_sinproteccion.pdf"

    try:
        if FITZ_OK:
            doc = fitz.open(ruta)
            if not doc.is_pdf:
                return {"exito": False, "error": "El archivo no es un PDF valido."}
            if doc.needs_pass:
                if not doc.authenticate(contrasena):
                    if not doc.authenticate(contrasena + "_owner_sk"):
                        doc.close()
                        return {"exito": False, "error": "Contrasena incorrecta."}
            doc.save(ruta_salida, encryption=fitz.PDF_ENCRYPT_NONE, garbage=4)
            doc.close()

        elif PYPDF2_OK:
            with open(ruta, "rb") as f:
                lector = PyPDF2.PdfReader(f)
                if not lector.is_encrypted:
                    return {"exito": False, "error": "El PDF no esta protegido."}
                ok = lector.decrypt(contrasena)
                if not ok:
                    ok = lector.decrypt(contrasena + "_owner_sk")
                if not ok:
                    return {"exito": False, "error": "Contrasena incorrecta."}
                escritor = PyPDF2.PdfWriter()
                for p in lector.pages:
                    escritor.add_page(p)
                with open(ruta_salida, "wb") as f_out:
                    escritor.write(f_out)
        else:
            return {"exito": False, "error": "No hay libreria de PDF disponible."}

        return {
            "exito":   True,
            "ruta":    ruta_salida,
            "nombre":  os.path.basename(ruta_salida),
        }

    except Exception as e:
        return {"exito": False, "error": str(e)}


def esta_protegido(ruta: str) -> bool:
    """Comprueba si un PDF tiene contrasena."""
    try:
        if FITZ_OK:
            doc = fitz.open(ruta)
            resultado = doc.needs_pass
            doc.close()
            return resultado
        elif PYPDF2_OK:
            with open(ruta, "rb") as f:
                return PyPDF2.PdfReader(f).is_encrypted
    except Exception:
        pass
    return False
