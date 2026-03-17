# ============================================================
# HUELLA DE DOCUMENTO - Sistema de Deteccion de Huellas
# Archivo: detector.py
# ============================================================

import os
import numpy as np
from utils import bits_a_hash, es_pdf, es_imagen
from utils_poppler import get_poppler_kwargs

try:
    from PIL import Image
    PIL_DISPONIBLE = True
except ImportError:
    PIL_DISPONIBLE = False

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_DISPONIBLE = True
except ImportError:
    PDF2IMAGE_DISPONIBLE = False

# Debe coincidir EXACTAMENTE con watermark.py
BLOQUE       = 5
VALOR_1      = 210
VALOR_0      = 180
UMBRAL       = (VALOR_0 + VALOR_1) // 2   # 195
MARGEN       = 50
COLS_BITS    = 8
SEPARACION   = 2
REPETICIONES = 4
LONGITUD_HASH = 16
BITS_POR_HEX  = 4
TOTAL_BITS    = LONGITUD_HASH * BITS_POR_HEX  # 64


def _posicion_bloque(rep, i, alto, ancho):
    col_rep  = rep % 2
    fila_rep = rep // 2
    base_x   = MARGEN + col_rep  * (ancho // 2)
    base_y   = MARGEN + fila_rep * (alto  // 2)
    bx = base_x + (i % COLS_BITS) * (BLOQUE + SEPARACION)
    by = base_y + (i // COLS_BITS) * (BLOQUE + SEPARACION)
    if bx + BLOQUE < ancho and by + BLOQUE < alto:
        return (by, bx)
    return None


class DetectorHuella:

    def __init__(self, callback_estado=None):
        self.callback = callback_estado or (lambda msg, prog: None)

    def _reportar(self, mensaje, progreso):
        self.callback(mensaje, progreso)

    def _extraer_bits_de_array(self, array_img, alto_orig, ancho_orig):
        """
        Extrae los bits leyendo el centro de cada bloque.
        alto_orig / ancho_orig son las dimensiones con las que se inserto la marca.
        Si la imagen fue escalada (PDF -> imagen), se ajustan las coordenadas.
        """
        alto_rec, ancho_rec = array_img.shape[:2]
        es_rgb = len(array_img.shape) == 3

        scale_y = alto_rec  / alto_orig
        scale_x = ancho_rec / ancho_orig

        votos = [[] for _ in range(TOTAL_BITS)]

        for rep in range(REPETICIONES):
            for i in range(TOTAL_BITS):
                pos = _posicion_bloque(rep, i, alto_orig, ancho_orig)
                if pos is None:
                    votos[i].append(0)
                    continue
                by, bx = pos
                # Centro del bloque, escalado a la imagen recuperada
                cy = min(int((by + BLOQUE // 2) * scale_y), alto_rec - 1)
                cx = min(int((bx + BLOQUE // 2) * scale_x), ancho_rec - 1)
                v = float(array_img[cy, cx, 0]) if es_rgb else float(array_img[cy, cx])
                votos[i].append(1 if v > UMBRAL else 0)

        return [1 if sum(v) > len(v) / 2 else 0 for v in votos]

    def _analizar_imagen_pil(self, imagen_pil, alto_orig=None, ancho_orig=None):
        if imagen_pil.mode not in ('RGB', 'L'):
            imagen_pil = imagen_pil.convert('RGB')
        array = np.array(imagen_pil)
        h, w  = array.shape[:2]
        # Si no conocemos las dimensiones originales, usamos las actuales
        bits  = self._extraer_bits_de_array(array, alto_orig or h, ancho_orig or w)
        if len(bits) >= TOTAL_BITS:
            return bits_a_hash(bits[:TOTAL_BITS])
        return ""

    def _pdf_a_primera_pagina(self, ruta_pdf):
        if not PDF2IMAGE_DISPONIBLE:
            return None, None, None
        try:
            kwargs = get_poppler_kwargs({"dpi": 200, "first_page": 1, "last_page": 1})
            imagenes = convert_from_path(ruta_pdf, **kwargs)
            if imagenes:
                img = imagenes[0]
                # Las dimensiones originales de insercion son a 200dpi tambien,
                # pero convertidas desde PIL (72dpi base de PIL).
                # Devolvemos la imagen y dejamos que _extraer_bits use las dims reales.
                return img, img.height, img.width
        except Exception as e:
            print(f"[ERROR] No se pudo convertir PDF: {e}")
        return None, None, None

    def analizar_documento(self, ruta_documento):
        self._reportar("Cargando documento para analisis...", 0.10)
        hash_detectado = ""

        if es_pdf(ruta_documento):
            self._reportar("Convirtiendo pagina del PDF a imagen...", 0.25)
            imagen, alto_orig, ancho_orig = self._pdf_a_primera_pagina(ruta_documento)
            if imagen is None:
                return {"hash_detectado": "", "exito": False,
                        "error": "No se pudo leer el PDF. Verifica que Poppler este instalado."}
            self._reportar("Escaneando patron de marca...", 0.55)
            hash_detectado = self._analizar_imagen_pil(imagen, alto_orig, ancho_orig)

        elif es_imagen(ruta_documento):
            self._reportar("Analizando imagen...", 0.35)
            if PIL_DISPONIBLE:
                imagen = Image.open(ruta_documento)
                self._reportar("Escaneando patron de marca...", 0.55)
                hash_detectado = self._analizar_imagen_pil(imagen)
        else:
            return {"hash_detectado": "", "exito": False,
                    "error": "Formato de archivo no soportado"}

        self._reportar("Decodificando identificador...", 0.80)

        # Descartar hashes triviales
        if hash_detectado and hash_detectado not in ("0" * 16, "f" * 16):
            return {"hash_detectado": hash_detectado, "exito": True}
        else:
            return {"hash_detectado": "", "exito": False,
                    "error": "No se detecto ninguna huella valida en el documento"}

    def buscar_en_base_datos(self, hash_detectado):
        from database import BaseDatosHuellas
        return BaseDatosHuellas().buscar_por_hash(hash_detectado)

    def analizar_y_buscar(self, ruta_documento):
        resultado = self.analizar_documento(ruta_documento)
        if not resultado["exito"]:
            return resultado

        hash_detectado = resultado["hash_detectado"]
        self._reportar("Buscando en la base de datos...", 0.92)
        registro = self.buscar_en_base_datos(hash_detectado)

        if registro:
            return {
                "exito":      True,
                "encontrado": True,
                "nombre":     registro.get("nombre", "Desconocido"),
                "id":         registro.get("id", ""),
                "serie":      registro.get("serie", ""),
                "hash":       hash_detectado,
                "timestamp":  registro.get("timestamp", "")
            }
        else:
            return {
                "exito":      True,
                "encontrado": False,
                "hash":       hash_detectado,
                "mensaje":    "Hash detectado pero no registrado en la base de datos"
            }
