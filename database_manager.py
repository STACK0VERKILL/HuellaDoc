# ============================================================
# HUELLA DE DOCUMENTO - Gestor de Backup de Base de Datos
# database_manager.py — STACK0VERKILL v2.2
#
# Exporta e importa database.json cifrada con AES-256-GCM
# usando una contrasena elegida por el usuario.
# Formato del archivo exportado: .hdb (HuellaDoc Backup)
# ============================================================

import os
import json
import hashlib
import struct
from datetime import datetime

# ── INTENTAR CRYPTOGRAPHY (AES-256-GCM) ─────────────────────
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    import secrets
    CRYPTO_OK = True
except ImportError:
    CRYPTO_OK = False

# ── FALLBACK: cifrado XOR con PBKDF2 puro (sin dependencias) ─
import hmac

# ─────────────────────────────────────────────────────────────
# CONSTANTES DEL FORMATO .hdb
# ─────────────────────────────────────────────────────────────
MAGIC        = b"HDBK"   # 4 bytes — cabecera de identificacion
VERSION      = 1          # 1 byte
SALT_SIZE    = 32         # bytes
NONCE_SIZE   = 12         # bytes (AES-GCM) / IV para fallback
PBKDF2_ITER  = 200_000    # iteraciones PBKDF2-SHA256
KEY_SIZE     = 32         # 256 bits


def _derivar_clave(contrasena: str, salt: bytes) -> bytes:
    """Deriva una clave AES-256 desde la contrasena usando PBKDF2-SHA256."""
    if CRYPTO_OK:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=KEY_SIZE,
            salt=salt,
            iterations=PBKDF2_ITER,
        )
        return kdf.derive(contrasena.encode("utf-8"))
    else:
        # Implementacion pura con hashlib
        return hashlib.pbkdf2_hmac(
            "sha256",
            contrasena.encode("utf-8"),
            salt,
            PBKDF2_ITER,
            dklen=KEY_SIZE,
        )


def _cifrar_datos(datos: bytes, clave: bytes, nonce: bytes) -> bytes:
    """Cifra los datos con AES-256-GCM o XOR+HMAC de fallback."""
    if CRYPTO_OK:
        aesgcm = AESGCM(clave)
        return aesgcm.encrypt(nonce, datos, None)
    else:
        # Fallback: XOR con keystream PBKDF2 + HMAC-SHA256 de autenticacion
        keystream = hashlib.pbkdf2_hmac("sha256", clave, nonce, 1, dklen=len(datos))
        cifrado   = bytes(a ^ b for a, b in zip(datos, keystream))
        mac       = hmac.new(clave, nonce + cifrado, hashlib.sha256).digest()
        return cifrado + mac


def _descifrar_datos(datos_cifrados: bytes, clave: bytes, nonce: bytes) -> bytes:
    """Descifra los datos. Lanza ValueError si la clave es incorrecta."""
    if CRYPTO_OK:
        try:
            aesgcm = AESGCM(clave)
            return aesgcm.decrypt(nonce, datos_cifrados, None)
        except Exception:
            raise ValueError("Contrasena incorrecta o archivo corrupto.")
    else:
        # Fallback: verificar MAC y descifrar XOR
        if len(datos_cifrados) < 32:
            raise ValueError("Archivo demasiado pequeno o corrupto.")
        cifrado, mac_almacenado = datos_cifrados[:-32], datos_cifrados[-32:]
        mac_calculado = hmac.new(clave, nonce + cifrado, hashlib.sha256).digest()
        if not hmac.compare_digest(mac_calculado, mac_almacenado):
            raise ValueError("Contrasena incorrecta o archivo corrupto.")
        keystream = hashlib.pbkdf2_hmac("sha256", clave, nonce, 1, dklen=len(cifrado))
        return bytes(a ^ b for a, b in zip(cifrado, keystream))


# ─────────────────────────────────────────────────────────────
# EXPORTAR DATABASE
# ─────────────────────────────────────────────────────────────

def exportar_database(ruta_db: str, ruta_destino: str, contrasena: str) -> dict:
    """
    Lee database.json, la serializa, la cifra con AES-256 y la guarda
    en ruta_destino como archivo .hdb.

    Formato binario del .hdb:
        [MAGIC 4B][VERSION 1B][SALT 32B][NONCE 12B][DATOS CIFRADOS ...]

    Retorna dict con claves: exito, registros, tamano, metodo, error
    """
    if not os.path.isfile(ruta_db):
        return {"exito": False, "error": "No se encontro la base de datos."}
    if len(contrasena) < 4:
        return {"exito": False, "error": "La contrasena debe tener al menos 4 caracteres."}

    try:
        # Leer y serializar
        with open(ruta_db, "r", encoding="utf-8") as f:
            datos_json = json.load(f)

        num_registros = len(datos_json)

        # Empaquetar con metadatos de exportacion
        payload = {
            "version":    VERSION,
            "exportado":  datetime.now().isoformat(),
            "registros":  num_registros,
            "datos":      datos_json,
        }
        datos_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")

        # Generar salt y nonce aleatorios
        if CRYPTO_OK:
            salt  = secrets.token_bytes(SALT_SIZE)
            nonce = secrets.token_bytes(NONCE_SIZE)
        else:
            import os as _os
            salt  = _os.urandom(SALT_SIZE)
            nonce = _os.urandom(NONCE_SIZE)

        clave           = _derivar_clave(contrasena, salt)
        datos_cifrados  = _cifrar_datos(datos_bytes, clave, nonce)

        # Ensamblar el archivo .hdb
        with open(ruta_destino, "wb") as f:
            f.write(MAGIC)
            f.write(struct.pack("B", VERSION))
            f.write(salt)
            f.write(nonce)
            f.write(datos_cifrados)

        tamano = os.path.getsize(ruta_destino)
        metodo = "AES-256-GCM" if CRYPTO_OK else "XOR+HMAC-SHA256 (fallback)"

        return {
            "exito":      True,
            "registros":  num_registros,
            "tamano":     tamano,
            "metodo":     metodo,
            "exportado":  payload["exportado"],
        }

    except Exception as e:
        return {"exito": False, "error": str(e)}


# ─────────────────────────────────────────────────────────────
# IMPORTAR DATABASE
# ─────────────────────────────────────────────────────────────

def importar_database(ruta_hdb: str, ruta_db_destino: str, contrasena: str,
                      modo: str = "fusionar") -> dict:
    """
    Lee un archivo .hdb, lo descifra y lo importa como database.json.

    modo:
        "fusionar"   — Combina los registros del backup con los existentes
                       (los del backup ganan si el ID coincide).
        "reemplazar" — Sobrescribe completamente la base de datos actual.

    Retorna dict con claves: exito, registros_importados, registros_totales,
                             exportado, modo, error
    """
    if not os.path.isfile(ruta_hdb):
        return {"exito": False, "error": "No se encontro el archivo de backup."}
    if len(contrasena) < 4:
        return {"exito": False, "error": "La contrasena debe tener al menos 4 caracteres."}

    try:
        with open(ruta_hdb, "rb") as f:
            contenido = f.read()

        # Validar cabecera
        offset = 0
        magic = contenido[offset:offset+4]; offset += 4
        if magic != MAGIC:
            return {"exito": False,
                    "error": "El archivo no es una database de HuellaDoc (.hdb invalido)."}

        ver   = struct.unpack("B", contenido[offset:offset+1])[0]; offset += 1
        salt  = contenido[offset:offset+SALT_SIZE];  offset += SALT_SIZE
        nonce = contenido[offset:offset+NONCE_SIZE]; offset += NONCE_SIZE
        datos_cifrados = contenido[offset:]

        # Derivar clave y descifrar
        clave       = _derivar_clave(contrasena, salt)
        datos_bytes = _descifrar_datos(datos_cifrados, clave, nonce)  # ValueError si incorrecta

        payload = json.loads(datos_bytes.decode("utf-8"))
        datos_backup = payload.get("datos", {})
        num_backup   = len(datos_backup)
        exportado    = payload.get("exportado", "Desconocido")

        # Aplicar segun modo
        if modo == "reemplazar":
            datos_finales    = datos_backup
            registros_totales = num_backup
        else:  # fusionar
            datos_actuales = {}
            if os.path.isfile(ruta_db_destino):
                try:
                    with open(ruta_db_destino, "r", encoding="utf-8") as f:
                        datos_actuales = json.load(f)
                except Exception:
                    datos_actuales = {}
            datos_finales = {**datos_actuales, **datos_backup}  # backup tiene prioridad
            registros_totales = len(datos_finales)

        # Guardar
        os.makedirs(os.path.dirname(ruta_db_destino) or ".", exist_ok=True)
        with open(ruta_db_destino, "w", encoding="utf-8") as f:
            json.dump(datos_finales, f, ensure_ascii=False, indent=2)

        return {
            "exito":               True,
            "registros_importados": num_backup,
            "registros_totales":    registros_totales,
            "exportado":            exportado,
            "modo":                 modo,
        }

    except ValueError as e:
        return {"exito": False, "error": str(e)}
    except Exception as e:
        return {"exito": False, "error": str(e)}


def info_cifrado() -> dict:
    """Devuelve informacion sobre el nivel de cifrado disponible."""
    if CRYPTO_OK:
        return {
            "metodo":     "AES-256-GCM",
            "descripcion": "Cifrado autenticado de 256 bits. Estandar militar.",
            "color":      "exito",
        }
    else:
        return {
            "metodo":     "XOR + HMAC-SHA256 (sin cryptography)",
            "descripcion": "Instala 'cryptography' para AES-256-GCM completo.",
            "color":      "aviso",
        }
