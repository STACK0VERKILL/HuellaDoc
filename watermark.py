# ============================================================
# HUELLA DE DOCUMENTO - Sistema de Watermark Invisible
# Archivo: watermark.py
#
# ESTRATEGIA: bloques de 5x5 pixeles con dos tonos de gris
# muy proximos al blanco. Bit=1 -> valor 210, Bit=0 -> valor 180
# Los bloques sobreviven la compresion interna del PDF.
# Son imperceptibles en documentos con texto normal.
# ============================================================

import os
import numpy as np
from utils import hash_a_bits, es_pdf, es_imagen, obtener_nombre_salida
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

# ----------------------------------------------------------
# PARAMETROS DE LA MARCA (deben coincidir con detector.py)
# ----------------------------------------------------------
BLOQUE       = 5      # Tamano del bloque en pixeles
VALOR_1      = 210    # Valor RGB para bit=1 (gris muy claro)
VALOR_0      = 180    # Valor RGB para bit=0 (gris ligeramente mas oscuro)
UMBRAL       = (VALOR_0 + VALOR_1) // 2   # 195
MARGEN       = 50     # Margen desde los bordes
COLS_BITS    = 8      # Bits por fila en cada repeticion
SEPARACION   = 2      # Separacion entre bloques
REPETICIONES = 4      # Numero de copias de la marca


def _posicion_bloque(rep, i, alto, ancho):
    """Calcula la posicion (by, bx) del bloque i en la repeticion rep."""
    col_rep  = rep % 2
    fila_rep = rep // 2
    base_x   = MARGEN + col_rep  * (ancho // 2)
    base_y   = MARGEN + fila_rep * (alto  // 2)
    bx = base_x + (i % COLS_BITS) * (BLOQUE + SEPARACION)
    by = base_y + (i // COLS_BITS) * (BLOQUE + SEPARACION)
    if bx + BLOQUE < ancho and by + BLOQUE < alto:
        return (by, bx)
    return None


class InsercionWatermark:

    def __init__(self, callback_estado=None):
        self.callback = callback_estado or (lambda msg, prog: None)

    def _reportar(self, mensaje, progreso):
        self.callback(mensaje, progreso)

    def _insertar_en_imagen_array(self, array_img, bits):
        """Inserta la marca en un array numpy mediante bloques de color."""
        img  = array_img.copy()
        alto, ancho = img.shape[:2]

        for rep in range(REPETICIONES):
            for i, bit in enumerate(bits):
                pos = _posicion_bloque(rep, i, alto, ancho)
                if pos is None:
                    continue
                by, bx = pos
                valor = VALOR_1 if bit == 1 else VALOR_0
                img[by:by+BLOQUE, bx:bx+BLOQUE] = valor

        return img

    def _insertar_en_pil(self, imagen_pil, bits):
        if imagen_pil.mode not in ('RGB', 'L'):
            imagen_pil = imagen_pil.convert('RGB')
        array = np.array(imagen_pil)
        array_marcado = self._insertar_en_imagen_array(array, bits)
        return Image.fromarray(array_marcado)

    def _pdf_a_imagenes(self, ruta_pdf):
        if not PDF2IMAGE_DISPONIBLE:
            raise ImportError("pdf2image no esta disponible")
        kwargs = get_poppler_kwargs({"dpi": 200, "fmt": "RGB"})
        try:
            return convert_from_path(ruta_pdf, **kwargs)
        except Exception as e:
            raise RuntimeError(f"Error al convertir PDF a imagenes: {e}")

    def _imagenes_a_pdf(self, imagenes, ruta_salida):
        if not imagenes:
            raise ValueError("No hay imagenes")
        primera = imagenes[0].convert('RGB')
        resto   = [img.convert('RGB') for img in imagenes[1:]]
        primera.save(ruta_salida, save_all=True, append_images=resto, format="PDF", resolution=200)

    def insertar_en_pdf(self, ruta_pdf, identidad):
        if not PIL_DISPONIBLE:
            raise ImportError("Pillow no esta disponible")
        if not PDF2IMAGE_DISPONIBLE:
            raise ImportError("pdf2image no esta disponible")

        self._reportar("Convirtiendo paginas del PDF a imagenes...", 0.15)
        imagenes = self._pdf_a_imagenes(ruta_pdf)
        total    = len(imagenes)
        bits     = hash_a_bits(identidad["hash"])

        self._reportar(f"Insertando marca en {total} pagina(s)...", 0.35)
        marcadas = []
        for i, pagina in enumerate(imagenes):
            progreso = 0.35 + 0.45 * (i + 1) / total
            self._reportar(f"Procesando pagina {i+1} de {total}...", progreso)
            marcadas.append(self._insertar_en_pil(pagina, bits))

        self._reportar("Generando documento con huella...", 0.85)
        ruta_salida = obtener_nombre_salida(ruta_pdf)
        self._imagenes_a_pdf(marcadas, ruta_salida)
        return ruta_salida

    def insertar_en_imagen(self, ruta_imagen, identidad):
        if not PIL_DISPONIBLE:
            raise ImportError("Pillow no esta disponible")
        self._reportar("Cargando imagen...", 0.20)
        imagen = Image.open(ruta_imagen)
        bits   = hash_a_bits(identidad["hash"])
        self._reportar("Insertando marca invisible...", 0.50)
        marcada = self._insertar_en_pil(imagen, bits)
        self._reportar("Guardando imagen con huella...", 0.85)
        ruta_salida = obtener_nombre_salida(ruta_imagen)
        marcada.save(ruta_salida, format='PNG')
        return ruta_salida

    def procesar_documento(self, ruta_documento, identidad):
        if es_pdf(ruta_documento):
            return self.insertar_en_pdf(ruta_documento, identidad)
        elif es_imagen(ruta_documento):
            return self.insertar_en_imagen(ruta_documento, identidad)
        else:
            raise ValueError(f"Formato no soportado: {os.path.splitext(ruta_documento)[1]}")
