# ============================================================
# HUELLA DE DOCUMENTO - Gestion de base de datos
# Archivo: database.py
# Desarrollado por STACK0VERKILL
# ============================================================

import json
import os
from utils import obtener_ruta_database


class BaseDatosHuellas:

    def __init__(self):
        self.ruta = obtener_ruta_database()
        self._inicializar()

    def _inicializar(self):
        if not os.path.exists(self.ruta):
            self._guardar_datos({})

    def _cargar_datos(self) -> dict:
        try:
            with open(self.ruta, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _guardar_datos(self, datos: dict):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)

    def registrar_huella(self, identidad: dict, ruta_archivo: str = None) -> bool:
        try:
            datos = self._cargar_datos()
            id_doc = identidad["id"]

            datos[id_doc] = {
                "nombre":    identidad["nombre"],
                "serie":     identidad["serie"],
                "hash":      identidad["hash"],
                "timestamp": identidad.get("timestamp", ""),
            }

            # Si se pasa la ruta, guardar snapshot de integridad
            if ruta_archivo and os.path.exists(ruta_archivo):
                from metadata import leer_metadatos, calcular_hash_archivo
                meta = leer_metadatos(ruta_archivo)
                datos[id_doc]["hash_archivo"]          = calcular_hash_archivo(ruta_archivo)
                datos[id_doc]["hash_archivo_fecha"]    = identidad.get("timestamp", "")
                datos[id_doc]["metadatos_snapshot"]    = meta.get("metadatos", {})
                datos[id_doc]["tamano_bytes_snapshot"] = meta.get("tamano_bytes")

            self._guardar_datos(datos)
            return True
        except Exception as e:
            print(f"[ERROR DB] {e}")
            return False

    def buscar_por_id(self, id_doc: str) -> dict | None:
        datos = self._cargar_datos()
        if id_doc in datos:
            r = datos[id_doc].copy()
            r["id"] = id_doc
            return r
        return None

    def buscar_por_hash(self, hash_buscado: str) -> dict | None:
        datos = self._cargar_datos()
        for id_doc, registro in datos.items():
            if registro.get("hash") == hash_buscado:
                r = registro.copy()
                r["id"] = id_doc
                return r
        return None

    def buscar_por_nombre(self, nombre: str) -> list:
        datos = self._cargar_datos()
        resultados = []
        nombre_lower = nombre.lower()
        for id_doc, registro in datos.items():
            if nombre_lower in registro.get("nombre", "").lower():
                r = registro.copy()
                r["id"] = id_doc
                resultados.append(r)
        return resultados

    def obtener_todos(self) -> list:
        datos = self._cargar_datos()
        return [{**v, "id": k} for k, v in datos.items()]

    def total_registros(self) -> int:
        return len(self._cargar_datos())
