# ============================================================
# HUELLA DE DOCUMENTO - Interfaz Grafica Principal
# gui.py — STACK0VERKILL v2.1
# ============================================================

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime

try:
    import customtkinter as ctk
    CTK_DISPONIBLE = True
except ImportError:
    CTK_DISPONIBLE = False

from utils import generar_identidad_completa, es_pdf, es_imagen

# ── COLORES ──────────────────────────────────────────────────
COLOR_FONDO        = "#0D1117"
COLOR_PANEL        = "#161B22"
COLOR_TARJETA      = "#1C2128"
COLOR_BORDE        = "#30363D"
COLOR_ACENTO       = "#238636"
COLOR_ACENTO_HOVER = "#2EA043"
COLOR_PELIGRO      = "#DA3633"
COLOR_ADVERTENCIA  = "#D29922"
COLOR_INFO         = "#1F6FEB"
COLOR_TEXTO        = "#E6EDF3"
COLOR_TEXTO_DIM    = "#8B949E"
COLOR_EXITO        = "#3FB950"
COLOR_BARRA        = "#21262D"
COLOR_PURPURA      = "#8957E5"
COLOR_PURPURA_H    = "#A371F7"
COLOR_NARANJA      = "#E16D2A"
COLOR_NARANJA_H    = "#F78A4A"
COLOR_ROJO         = "#B91C1C"
COLOR_ROJO_H       = "#DC2626"
COLOR_CIAN         = "#1BA8A8"
COLOR_CIAN_H       = "#22CCCC"

FUENTE_TITULO  = ("Courier New", 20, "bold")
FUENTE_SUBTIT  = ("Courier New", 12, "bold")
FUENTE_NORMAL  = ("Courier New", 11)
FUENTE_PEQUENA = ("Courier New", 9)
FUENTE_MONO    = ("Courier New", 10)
FUENTE_FIRMA   = ("Courier New", 8)


class AplicacionHuella:

    def __init__(self):
        if CTK_DISPONIBLE:
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("dark-blue")
            self.ventana = ctk.CTk()
        else:
            self.ventana = tk.Tk()

        self._configurar_ventana()
        self._construir_interfaz()

        # Rutas activas por pestaña
        self.ruta_documento_gen   = None
        self.ruta_documento_anal  = None
        self.ruta_documento_meta  = None
        self.ruta_documento_integ = None
        self.ruta_documento_prot  = None
        self.proceso_en_curso     = False

        # Ultimo resultado del analisis (para "Ver resultados" y "Guardar TXT")
        self._ultimo_resultado_anal = None
        # Ultimo documento generado (para "Usar mismo documento")
        self._ultimo_doc_generado   = None

    # ── VENTANA ──────────────────────────────────────────────
    def _configurar_ventana(self):
        self.ventana.title("Analizador de Huellas de Documentos — STACK0VERKILL")
        self.ventana.geometry("960x750")
        self.ventana.minsize(860, 650)
        self.ventana.configure(bg=COLOR_FONDO)
        self.ventana.update_idletasks()
        w, h = 960, 750
        x = (self.ventana.winfo_screenwidth()  - w) // 2
        y = (self.ventana.winfo_screenheight() - h) // 2
        self.ventana.geometry(f"{w}x{h}+{x}+{y}")

    def _construir_interfaz(self):
        self._construir_cabecera()
        self._construir_pestanas()
        self._construir_pie()

    # ── CABECERA ─────────────────────────────────────────────
    def _construir_cabecera(self):
        frame = tk.Frame(self.ventana, bg=COLOR_PANEL, height=90)
        frame.pack(fill="x"); frame.pack_propagate(False)
        tk.Frame(frame, bg=COLOR_ACENTO, height=3).pack(fill="x")
        c = tk.Frame(frame, bg=COLOR_PANEL)
        c.pack(fill="both", expand=True, padx=20, pady=6)
        izq = tk.Frame(c, bg=COLOR_PANEL); izq.pack(side="left", fill="y")
        tk.Label(izq, text="ANALIZADOR DE HUELLAS DE DOCUMENTOS",
                 font=FUENTE_TITULO, bg=COLOR_PANEL, fg=COLOR_TEXTO).pack(anchor="w")
        tk.Label(izq, text="Sistema de Fingerprinting Forense  |  Deteccion · Metadatos · Integridad",
                 font=FUENTE_PEQUENA, bg=COLOR_PANEL, fg=COLOR_TEXTO_DIM).pack(anchor="w")
        der = tk.Frame(c, bg=COLOR_PANEL); der.pack(side="right", fill="y")
        self.lbl_estado = tk.Label(der, text="SISTEMA LISTO",
                                   font=FUENTE_PEQUENA, bg=COLOR_PANEL, fg=COLOR_EXITO)
        self.lbl_estado.pack(anchor="e")
        tk.Label(der, text="by STACK0VERKILL",
                 font=FUENTE_FIRMA, bg=COLOR_PANEL, fg=COLOR_PURPURA).pack(anchor="e", pady=(4,0))

    # ── PESTANAS ─────────────────────────────────────────────
    def _construir_pestanas(self):
        if CTK_DISPONIBLE:
            self.tabs = ctk.CTkTabview(
                self.ventana, fg_color=COLOR_PANEL,
                segmented_button_fg_color=COLOR_BARRA,
                segmented_button_selected_color=COLOR_ACENTO,
                segmented_button_selected_hover_color=COLOR_ACENTO_HOVER,
                segmented_button_unselected_color=COLOR_BARRA,
                text_color=COLOR_TEXTO)
            self.tabs.pack(fill="both", expand=True, padx=15, pady=8)
            ns = ["  Generar Huella  ","  Analizar  ","  Metadatos  ","  Integridad  ","  Proteger PDF  ","  Base de Datos  "]
            for n in ns: self.tabs.add(n)
            self._tab_generar(self.tabs.tab(ns[0]))
            self._tab_analizar(self.tabs.tab(ns[1]))
            self._tab_metadatos(self.tabs.tab(ns[2]))
            self._tab_integridad(self.tabs.tab(ns[3]))
            self._tab_proteger(self.tabs.tab(ns[4]))
            self._tab_database(self.tabs.tab(ns[5]))
        else:
            from tkinter import ttk
            self.tabs = ttk.Notebook(self.ventana)
            self.tabs.pack(fill="both", expand=True, padx=15, pady=8)
            fs = [tk.Frame(self.tabs, bg=COLOR_FONDO) for _ in range(6)]
            for f, n in zip(fs, ["Generar","Analizar","Metadatos","Integridad","Proteger","Base Datos"]):
                self.tabs.add(f, text=n)
            self._tab_generar(fs[0]); self._tab_analizar(fs[1])
            self._tab_metadatos(fs[2]); self._tab_integridad(fs[3])
            self._tab_proteger(fs[4]); self._tab_database(fs[5])

    # ── TAB 1: GENERAR ───────────────────────────────────────
    def _tab_generar(self, parent):
        _, frame = self._scroll_frame(parent)
        self._h(frame, "01", "SELECCION DE DOCUMENTO")
        t1 = self._card(frame)
        self._btn(t1, "Seleccionar documento", self._sel_gen)
        self.lbl_arch_gen = self._lbl_file(t1)
        self._h(frame, "02", "DATOS DEL DESTINATARIO")
        t2 = self._card(frame)
        tk.Label(t2, text="Nombre del destinatario:", font=FUENTE_NORMAL,
                 bg=COLOR_TARJETA, fg=COLOR_TEXTO).pack(pady=(10,4), padx=20, anchor="w")
        self.campo_nombre = tk.Entry(t2, font=FUENTE_MONO, bg=COLOR_BARRA,
                                     fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                     relief="flat", bd=5, width=50)
        self.campo_nombre.pack(pady=(0,12), padx=20, anchor="w", ipady=6)
        self._h(frame, "03", "GENERAR DOCUMENTO CON HUELLA")
        t3 = self._card(frame)
        fila_gen = tk.Frame(t3, bg=COLOR_TARJETA)
        fila_gen.pack(pady=10, padx=20, anchor="w")
        self.btn_generar  = self._btn_inline(fila_gen, "Generar documento con huella",
                                             self._run_gen, COLOR_ACENTO, COLOR_ACENTO_HOVER)
        self.btn_guardar_gen = self._btn_inline(fila_gen, "Guardar",
                                                self._run_guardar_gen, COLOR_CIAN, COLOR_CIAN_H)
        self.barra_gen = self._barra(t3)
        self.log_gen   = self._log_area(t3)
        self._h(frame, "04", "RESULTADO")
        t4 = self._card(frame)
        self.lbl_res_gen = tk.Label(t4, text="Los datos del documento generado apareceran aqui.",
                                    font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
                                    justify="left", wraplength=750)
        self.lbl_res_gen.pack(pady=15, padx=20, anchor="w")

    # ── TAB 2: ANALIZAR ──────────────────────────────────────
    def _tab_analizar(self, parent):
        _, frame = self._scroll_frame(parent)
        self._h(frame, "01", "SELECCION DE DOCUMENTO A ANALIZAR")
        t1 = self._card(frame)
        # Fila con dos opciones de seleccion
        fila_sel = tk.Frame(t1, bg=COLOR_TARJETA)
        fila_sel.pack(pady=10, padx=20, anchor="w")
        self._btn_inline(fila_sel, "Seleccionar documento", self._sel_anal)
        self._btn_inline(fila_sel, "Usar mismo documento",
                         lambda: self._usar_mismo("anal"), COLOR_CIAN, COLOR_CIAN_H)
        self.lbl_arch_anal = self._lbl_file(t1)
        self._h(frame, "02", "ESCANEO Y ANALISIS DE HUELLA")
        t2 = self._card(frame)
        fila_anal = tk.Frame(t2, bg=COLOR_TARJETA)
        fila_anal.pack(pady=10, padx=20, anchor="w")
        self.btn_analizar     = self._btn_inline(fila_anal, "Analizar documento",
                                                 self._run_anal, COLOR_INFO, "#2678C2")
        self.btn_ver_res      = self._btn_inline(fila_anal, "Ver resultados",
                                                 self._run_ver_resultados, COLOR_CIAN, COLOR_CIAN_H)
        self.btn_guardar_txt  = self._btn_inline(fila_anal, "Guardar en TXT",
                                                 self._run_guardar_txt, COLOR_PURPURA, COLOR_PURPURA_H)
        self.barra_anal = self._barra(t2)
        self.log_anal   = self._log_area(t2)
        self._h(frame, "03", "PROPIETARIO IDENTIFICADO")
        t3 = self._card(frame)
        self.lbl_res_anal = tk.Label(t3, text="El resultado aparecera aqui.",
                                     font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
                                     justify="left", wraplength=750)
        self.lbl_res_anal.pack(pady=15, padx=20, anchor="w")

    # ── TAB 3: METADATOS ─────────────────────────────────────
    def _tab_metadatos(self, parent):
        _, frame = self._scroll_frame(parent)
        self._h(frame, "01", "SELECCION DE DOCUMENTO")
        t1 = self._card(frame)
        fila_sel = tk.Frame(t1, bg=COLOR_TARJETA)
        fila_sel.pack(pady=10, padx=20, anchor="w")
        self._btn_inline(fila_sel, "Seleccionar documento", self._sel_meta)
        self._btn_inline(fila_sel, "Usar mismo documento",
                         lambda: self._usar_mismo("meta"), COLOR_CIAN, COLOR_CIAN_H)
        self.lbl_arch_meta = self._lbl_file(t1)
        self._h(frame, "02", "ACCIONES DE METADATOS")
        t2 = self._card(frame)
        fila = tk.Frame(t2, bg=COLOR_TARJETA)
        fila.pack(pady=10, padx=20, anchor="w")
        self.btn_ver_meta    = self._btn_inline(fila, "Ver metadatos",
                                                self._run_ver_meta, COLOR_PURPURA, COLOR_PURPURA_H)
        self.btn_borrar_meta = self._btn_inline(fila, "Borrar metadatos",
                                                self._run_borrar_meta, COLOR_PELIGRO, "#FF6B68")
        self.btn_guardar_doc = self._btn_inline(fila, "Guardar documento",
                                                self._run_guardar_doc_meta, COLOR_ACENTO, COLOR_ACENTO_HOVER)
        self.log_meta = self._log_area(t2, 4)
        self._h(frame, "03", "METADATOS DEL DOCUMENTO")
        t3 = self._card(frame)
        fm = tk.Frame(t3, bg=COLOR_TARJETA)
        fm.pack(fill="both", padx=20, pady=10)
        sb = tk.Scrollbar(fm); sb.pack(side="right", fill="y")
        self.txt_meta = tk.Text(fm, height=18, font=FUENTE_MONO, bg="#0D1117",
                                fg=COLOR_TEXTO, relief="flat", bd=5,
                                state="disabled", wrap="none", yscrollcommand=sb.set)
        self.txt_meta.pack(fill="both")
        sb.config(command=self.txt_meta.yview)
        for tag, col in [("clave",COLOR_INFO),("valor",COLOR_TEXTO),("titulo",COLOR_ACENTO),
                          ("hash",COLOR_ADVERTENCIA),("aviso",COLOR_ADVERTENCIA),
                          ("exito",COLOR_EXITO),("dim",COLOR_TEXTO_DIM)]:
            self.txt_meta.tag_configure(tag, foreground=col)
        self.txt_meta.tag_configure("titulo", font=FUENTE_SUBTIT)

    # ── TAB 4: INTEGRIDAD ────────────────────────────────────
    def _tab_integridad(self, parent):
        _, frame = self._scroll_frame(parent)
        self._h(frame, "01", "SELECCION DE DOCUMENTO A VERIFICAR")
        t1 = self._card(frame)
        fila_sel = tk.Frame(t1, bg=COLOR_TARJETA)
        fila_sel.pack(pady=10, padx=20, anchor="w")
        self._btn_inline(fila_sel, "Seleccionar documento", self._sel_integ)
        self._btn_inline(fila_sel, "Usar mismo documento",
                         lambda: self._usar_mismo("integ"), COLOR_CIAN, COLOR_CIAN_H)
        self.lbl_arch_integ = self._lbl_file(t1)
        self._h(frame, "02", "ID DEL DOCUMENTO REGISTRADO")
        t2 = self._card(frame)
        tk.Label(t2, text="ID del documento (ejemplo: DOC-A2C24):",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(10,4), padx=20, anchor="w")
        self.campo_id_integ = tk.Entry(t2, font=FUENTE_MONO, bg=COLOR_BARRA,
                                       fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                       relief="flat", bd=5, width=30)
        self.campo_id_integ.pack(pady=(0,12), padx=20, anchor="w", ipady=6)
        self._h(frame, "03", "VERIFICACION DE INTEGRIDAD")
        t3 = self._card(frame)
        self.btn_verificar = self._btn(t3, "Verificar integridad del documento",
                                       self._run_verificar, COLOR_NARANJA, COLOR_NARANJA_H)
        self.barra_integ = self._barra(t3)
        self.log_integ   = self._log_area(t3, 5)
        self._h(frame, "04", "RESULTADO")
        t4 = self._card(frame)
        self.lbl_res_integ = tk.Label(t4, text="El resultado de la verificacion aparecera aqui.",
                                      font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
                                      justify="left", wraplength=750)
        self.lbl_res_integ.pack(pady=15, padx=20, anchor="w")

    # ── TAB 5: PROTEGER PDF ─────────────────────────────────
    def _tab_proteger(self, parent):
        _, frame = self._scroll_frame(parent)
        self._h(frame, "01", "SELECCION DE PDF A PROTEGER / DESPROTEGER")
        t1 = self._card(frame)
        fila_sel = tk.Frame(t1, bg=COLOR_TARJETA)
        fila_sel.pack(pady=10, padx=20, anchor="w")
        self._btn_inline(fila_sel, "Seleccionar PDF", self._sel_prot)
        self._btn_inline(fila_sel, "Usar mismo documento",
                         lambda: self._usar_mismo("prot"), COLOR_CIAN, COLOR_CIAN_H)
        self.lbl_arch_prot = self._lbl_file(t1)

        # Mostrar nivel de seguridad disponible
        t_info = tk.Frame(frame, bg=COLOR_BARRA, padx=15, pady=8)
        t_info.pack(fill="x", padx=20, pady=(0,4))
        from proteccion import info_seguridad
        info = info_seguridad()
        bits_color = COLOR_EXITO if info["bits"] == 256 else COLOR_ADVERTENCIA
        tk.Label(t_info,
                 text=f"  Nivel de seguridad: {info['metodo']}  |  Estandar: {info['estandar']}",
                 font=FUENTE_PEQUENA, bg=COLOR_BARRA, fg=bits_color).pack(anchor="w")
        tk.Label(t_info,
                 text=f"  Compatible con: {info['compatible']}",
                 font=FUENTE_PEQUENA, bg=COLOR_BARRA, fg=COLOR_TEXTO_DIM).pack(anchor="w")

        self._h(frame, "02", "CONTRASENA")
        t2 = self._card(frame)
        tk.Label(t2, text="Contrasena para el PDF:",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(12,4), padx=20, anchor="w")
        fila_pass = tk.Frame(t2, bg=COLOR_TARJETA)
        fila_pass.pack(padx=20, anchor="w", pady=(0,4))
        self.campo_pass_prot = tk.Entry(fila_pass, font=FUENTE_MONO, bg=COLOR_BARRA,
                                        fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                        relief="flat", bd=5, width=35, show="*")
        self.campo_pass_prot.pack(side="left", ipady=6)
        # Boton mostrar/ocultar contrasena
        self.btn_ojo = tk.Button(fila_pass, text="Mostrar", font=FUENTE_PEQUENA,
                                 bg="#30363D", fg=COLOR_TEXTO, relief="flat", bd=0,
                                 padx=10, cursor="hand2",
                                 command=self._toggle_pass)
        self.btn_ojo.pack(side="left", padx=(8,0), ipady=6)
        tk.Label(t2, text="Confirmar contrasena:",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(8,4), padx=20, anchor="w")
        self.campo_pass_confirm = tk.Entry(t2, font=FUENTE_MONO, bg=COLOR_BARRA,
                                           fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                           relief="flat", bd=5, width=35, show="*")
        self.campo_pass_confirm.pack(pady=(0,12), padx=20, anchor="w", ipady=6)

        self._h(frame, "03", "ACCIONES")
        t3 = self._card(frame)
        fila_acc = tk.Frame(t3, bg=COLOR_TARJETA)
        fila_acc.pack(pady=10, padx=20, anchor="w")
        self.btn_proteger   = self._btn_inline(fila_acc, "Proteger PDF con contrasena",
                                               self._run_proteger, COLOR_ROJO, COLOR_ROJO_H)
        self.btn_desproteger = self._btn_inline(fila_acc, "Quitar proteccion",
                                                self._run_desproteger, "#30363D", "#3D444D")
        self.log_prot = self._log_area(t3, 5)

        self._h(frame, "04", "RESULTADO")
        t4 = self._card(frame)
        self.lbl_res_prot = tk.Label(t4,
            text="El resultado de la operacion aparecera aqui.",
            font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
            justify="left", wraplength=750)
        self.lbl_res_prot.pack(pady=15, padx=20, anchor="w")

    # ── PIE ──────────────────────────────────────────────────
    def _construir_pie(self):
        tk.Frame(self.ventana, bg=COLOR_BORDE, height=1).pack(fill="x")
        pie = tk.Frame(self.ventana, bg=COLOR_PANEL, height=28)
        pie.pack(fill="x", side="bottom"); pie.pack_propagate(False)
        tk.Label(pie, text="Sistema de Fingerprinting Forense  |  Desarrollado por STACK0VERKILL  |  v2.2",
                 font=FUENTE_FIRMA, bg=COLOR_PANEL, fg=COLOR_TEXTO_DIM).pack(side="left", padx=20)
        self.lbl_hora = tk.Label(pie, text="", font=FUENTE_FIRMA, bg=COLOR_PANEL, fg=COLOR_TEXTO_DIM)
        self.lbl_hora.pack(side="right", padx=20)
        # Boton desinstalar — pequeno y discreto en el pie
        btn_desinstalar = tk.Button(
            pie, text="Desinstalar",
            command=self._desinstalar_programa,
            font=FUENTE_FIRMA, bg=COLOR_PANEL, fg="#555555",
            activebackground=COLOR_PELIGRO, activeforeground=COLOR_TEXTO,
            relief="flat", bd=0, padx=8, cursor="hand2"
        )
        btn_desinstalar.pack(side="right", padx=(0,5))
        btn_desinstalar.bind("<Enter>", lambda e: btn_desinstalar.configure(fg=COLOR_PELIGRO))
        btn_desinstalar.bind("<Leave>", lambda e: btn_desinstalar.configure(fg="#555555"))
        self._tick()

    def _desinstalar_programa(self):
        """Lanza el desinstalador oficial de NSIS."""
        import subprocess, sys, os

        msg = ("Vas a desinstalar HuellaDoc del sistema." + chr(10)*2 +
               "Se eliminaran el programa y todos sus archivos." + chr(10) +
               "Los documentos que hayas generado se conservaran." + chr(10)*2 +
               "Continuar con la desinstalacion?")
        if not messagebox.askyesno("Desinstalar HuellaDoc", msg, icon="warning"):
            return

        desinstalador = self._buscar_desinstalador()

        if desinstalador:
            subprocess.Popen([desinstalador])
            self.ventana.destroy()
        else:
            messagebox.showinfo(
                "Desinstalar",
                "Se abrira Agregar y Quitar Programas." + chr(10) +
                "Busca HuellaDoc y haz clic en Desinstalar.")
            subprocess.Popen(["control", "appwiz.cpl"])

    def _buscar_desinstalador(self) -> str:
        """Busca Desinstalar.exe en todas las ubicaciones posibles."""
        import os, sys

        candidatos = []

        # 1. Junto al propio exe
        if getattr(sys, "frozen", False):
            candidatos.append(os.path.join(os.path.dirname(sys.executable), "Desinstalar.exe"))

        # 2. Registro de Windows — UninstallString puesto por NSIS
        try:
            import winreg
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                try:
                    reg_path = "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\HuellaDoc"
                    clave = winreg.OpenKey(hive, reg_path)
                    ruta, _ = winreg.QueryValueEx(clave, "UninstallString")
                    winreg.CloseKey(clave)
                    if ruta:
                        candidatos.insert(0, ruta.strip('"'))
                except Exception:
                    pass
        except Exception:
            pass

        # 3. Registro STACK0VERKILL
        try:
            import winreg
            clave = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                   "Software\\STACK0VERKILL\\HuellaDoc")
            install_dir, _ = winreg.QueryValueEx(clave, "InstallDir")
            winreg.CloseKey(clave)
            if install_dir:
                candidatos.append(os.path.join(install_dir, "Desinstalar.exe"))
        except Exception:
            pass

        # 4. Rutas tipicas
        for base in ("C:\\Program Files", "C:\\Program Files (x86)"):
            candidatos.append(os.path.join(base, "HuellaDoc", "Desinstalar.exe"))

        for c in candidatos:
            if c and os.path.isfile(c):
                return c
        return None

    # ── COMPONENTES ──────────────────────────────────────────
    def _scroll_frame(self, parent):
        c = tk.Canvas(parent, bg=COLOR_FONDO, highlightthickness=0)
        c.pack(fill="both", expand=True)
        f = tk.Frame(c, bg=COLOR_FONDO)
        win = c.create_window((0,0), window=f, anchor="nw")
        f.bind("<Configure>", lambda e: c.configure(scrollregion=c.bbox("all")))
        c.bind("<Configure>", lambda e: c.itemconfig(win, width=e.width))
        sb = tk.Scrollbar(parent, orient="vertical", command=c.yview)
        c.configure(yscrollcommand=sb.set)
        c.bind_all("<MouseWheel>", lambda e: c.yview_scroll(int(-1*(e.delta/120)),"units"))
        return c, f

    def _h(self, parent, num, txt):
        f = tk.Frame(parent, bg=COLOR_FONDO)
        f.pack(fill="x", padx=20, pady=(14,3))
        tk.Label(f, text=f"[{num}]", font=FUENTE_SUBTIT, bg=COLOR_FONDO, fg=COLOR_ACENTO).pack(side="left")
        tk.Label(f, text=f"  {txt}", font=FUENTE_SUBTIT, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")
        tk.Frame(parent, bg=COLOR_BORDE, height=1).pack(fill="x", padx=20, pady=(0,4))

    def _card(self, parent):
        t = tk.Frame(parent, bg=COLOR_TARJETA, relief="flat", bd=1,
                     highlightbackground=COLOR_BORDE, highlightthickness=1)
        t.pack(fill="x", padx=20, pady=4)
        return t

    def _btn(self, parent, txt, cmd, color="#30363D", hover="#3D444D"):
        b = tk.Button(parent, text=txt, command=cmd, font=FUENTE_NORMAL,
                      bg=color, fg=COLOR_TEXTO, activebackground=hover,
                      activeforeground=COLOR_TEXTO, relief="flat", bd=0,
                      padx=20, pady=8, cursor="hand2")
        b.pack(pady=10, padx=20, anchor="w")
        b.bind("<Enter>", lambda e: b.configure(bg=hover))
        b.bind("<Leave>", lambda e: b.configure(bg=color))
        return b

    def _btn_inline(self, parent, txt, cmd, color="#30363D", hover="#3D444D"):
        b = tk.Button(parent, text=txt, command=cmd, font=FUENTE_NORMAL,
                      bg=color, fg=COLOR_TEXTO, activebackground=hover,
                      activeforeground=COLOR_TEXTO, relief="flat", bd=0,
                      padx=14, pady=7, cursor="hand2")
        b.pack(side="left", padx=(0,8))
        b.bind("<Enter>", lambda e: b.configure(bg=hover))
        b.bind("<Leave>", lambda e: b.configure(bg=color))
        return b

    def _lbl_file(self, parent):
        l = tk.Label(parent, text="Ningun documento seleccionado",
                     font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
                     wraplength=700, justify="left")
        l.pack(pady=(2,10), padx=20, anchor="w")
        return l

    def _barra(self, parent):
        f = tk.Frame(parent, bg=COLOR_TARJETA)
        f.pack(fill="x", padx=20, pady=(0,4))
        tk.Label(f, text="Progreso:", font=FUENTE_PEQUENA,
                 bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM).pack(anchor="w")
        c = tk.Canvas(f, height=12, bg=COLOR_BARRA,
                      highlightthickness=1, highlightbackground=COLOR_BORDE)
        c.pack(fill="x", pady=(2,4))
        return c

    def _log_area(self, parent, h=7):
        f = tk.Frame(parent, bg=COLOR_TARJETA)
        f.pack(fill="both", padx=20, pady=(0,10))
        tk.Label(f, text="Registro de actividad:", font=FUENTE_PEQUENA,
                 bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM).pack(anchor="w")
        a = tk.Text(f, height=h, font=FUENTE_MONO, bg="#0D1117", fg=COLOR_TEXTO,
                    relief="flat", bd=5, state="disabled", wrap="word")
        a.pack(fill="both", pady=(2,0))
        for tag, col in [("ok",COLOR_EXITO),("error",COLOR_PELIGRO),("aviso",COLOR_ADVERTENCIA),
                          ("info",COLOR_INFO),("dim",COLOR_TEXTO_DIM),("normal",COLOR_TEXTO)]:
            a.tag_configure(tag, foreground=col)
        return a

    # ── HELPERS ──────────────────────────────────────────────
    def _upd_barra(self, c, pct):
        self.ventana.update_idletasks()
        w = c.winfo_width(); c.delete("all")
        c.create_rectangle(0,0,w,12,fill=COLOR_BARRA,outline="")
        px = int(w*min(1.0,max(0.0,pct)))
        if px>0: c.create_rectangle(0,0,px,12,fill=COLOR_ACENTO,outline="")
        c.create_text(w//2,6,text=f"{int(pct*100)}%",fill=COLOR_TEXTO,font=FUENTE_PEQUENA)

    def _add_log(self, area, msg, tipo="normal"):
        area.configure(state="normal")
        h = datetime.now().strftime("%H:%M:%S")
        pref = {"ok":"[OK]","error":"[!!]","aviso":"[! ]","info":"[i ]",
                "dim":"   ","normal":"[> ]"}.get(tipo,"[>]")
        area.insert("end", f"{h} {pref} {msg}\n", tipo)
        area.see("end"); area.configure(state="disabled"); self.ventana.update()

    def _clear_log(self, area):
        area.configure(state="normal"); area.delete("1.0","end"); area.configure(state="disabled")

    def _clear_txt(self, w):
        w.configure(state="normal"); w.delete("1.0","end"); w.configure(state="disabled")

    def _ins_txt(self, w, txt, tag="normal"):
        w.configure(state="normal"); w.insert("end", txt, tag); w.configure(state="disabled")

    def _tick(self):
        self.lbl_hora.configure(text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.ventana.after(1000, self._tick)

    def _file_dlg(self, titulo="Seleccionar"):
        return filedialog.askopenfilename(title=titulo, filetypes=[
            ("Documentos","*.pdf *.png *.jpg *.jpeg *.bmp *.tiff"),
            ("PDF","*.pdf"),("Imagen","*.png *.jpg *.jpeg *.bmp *.tiff"),("Todos","*.*")])

    def _set_ruta(self, destino, ruta, lbl):
        """Establece una ruta en la variable y etiqueta correspondiente."""
        if destino == "anal":
            self.ruta_documento_anal  = ruta
        elif destino == "meta":
            self.ruta_documento_meta  = ruta
        elif destino == "integ":
            self.ruta_documento_integ = ruta
        elif destino == "prot":
            self.ruta_documento_prot  = ruta
        lbl.configure(text=f"OK  {os.path.basename(ruta)}", fg=COLOR_EXITO)

    # ── "USAR MISMO DOCUMENTO" ───────────────────────────────
    def _usar_mismo(self, destino):
        """
        Carga automáticamente el último documento generado/trabajado.
        Busca primero el archivo _huella en la carpeta documents/.
        """
        # Prioridad 1: el archivo generado mas reciente
        if self._ultimo_doc_generado and os.path.isfile(self._ultimo_doc_generado):
            ruta = self._ultimo_doc_generado
        # Prioridad 2: el documento que se usó en Generar
        elif self.ruta_documento_gen:
            from utils import obtener_nombre_salida
            ruta_huella = obtener_nombre_salida(self.ruta_documento_gen)
            if os.path.isfile(ruta_huella):
                ruta = ruta_huella
            elif os.path.isfile(self.ruta_documento_gen):
                ruta = self.ruta_documento_gen
            else:
                messagebox.showwarning("Sin documento",
                    "No se encontro el documento generado.\n"
                    "Genera primero una huella o selecciona manualmente.")
                return
        else:
            messagebox.showwarning("Sin documento",
                "Todavia no hay ningun documento activo.\n"
                "Genera primero una huella o selecciona manualmente.")
            return

        lbl = {"anal":  self.lbl_arch_anal,
               "meta":  self.lbl_arch_meta,
               "integ": self.lbl_arch_integ,
               "prot":  self.lbl_arch_prot}.get(destino)

        self._set_ruta(destino, ruta, lbl)
        self._add_log(
            {"anal": self.log_anal, "meta": self.log_meta,
             "integ": self.log_integ, "prot": self.log_prot}.get(destino, self.log_anal),
            f"Documento cargado automaticamente: {os.path.basename(ruta)}", "info"
        )

        # Si es integridad y tenemos el ID, rellenarlo automaticamente
        if destino == "integ" and self._ultimo_resultado_anal:
            res = self._ultimo_resultado_anal.get("resultado", {})
            id_doc = res.get("id", "")
            if id_doc:
                self.campo_id_integ.delete(0, "end")
                self.campo_id_integ.insert(0, id_doc)

    # ── SELECCION MANUAL ─────────────────────────────────────
    def _sel_gen(self):
        r = self._file_dlg("Seleccionar documento para marcar")
        if r: self.ruta_documento_gen = r; self.lbl_arch_gen.configure(text=f"OK  {os.path.basename(r)}", fg=COLOR_EXITO)

    def _sel_anal(self):
        r = self._file_dlg("Seleccionar documento a analizar")
        if r: self.ruta_documento_anal = r; self.lbl_arch_anal.configure(text=f"OK  {os.path.basename(r)}", fg=COLOR_EXITO)

    def _sel_meta(self):
        r = self._file_dlg("Seleccionar documento")
        if r: self.ruta_documento_meta = r; self.lbl_arch_meta.configure(text=f"OK  {os.path.basename(r)}", fg=COLOR_EXITO)

    def _sel_integ(self):
        r = self._file_dlg("Seleccionar documento a verificar")
        if r: self.ruta_documento_integ = r; self.lbl_arch_integ.configure(text=f"OK  {os.path.basename(r)}", fg=COLOR_EXITO)

    # ── HILO: GENERAR ─────────────────────────────────────────
    def _sel_prot(self):
        r = self._file_dlg("Seleccionar PDF a proteger")
        if r:
            if not r.lower().endswith(".pdf"):
                messagebox.showerror("Error","Solo se pueden proteger archivos PDF.")
                return
            self.ruta_documento_prot = r
            self.lbl_arch_prot.configure(text=f"OK  {os.path.basename(r)}", fg=COLOR_EXITO)

    def _toggle_pass(self):
        """Alterna mostrar/ocultar la contrasena."""
        if self.campo_pass_prot.cget("show") == "*":
            self.campo_pass_prot.configure(show="")
            self.campo_pass_confirm.configure(show="")
            self.btn_ojo.configure(text="Ocultar")
        else:
            self.campo_pass_prot.configure(show="*")
            self.campo_pass_confirm.configure(show="*")
            self.btn_ojo.configure(text="Mostrar")

    def _run_gen(self):
        if self.proceso_en_curso: messagebox.showwarning("Espere","Hay un proceso en curso."); return
        if not self.ruta_documento_gen: messagebox.showerror("Error","Seleccione un documento."); return
        nombre = self.campo_nombre.get().strip()
        if len(nombre) < 2: messagebox.showerror("Error","Introduce el nombre del destinatario."); return
        threading.Thread(target=self._hilo_gen, args=(self.ruta_documento_gen, nombre), daemon=True).start()

    def _hilo_gen(self, ruta, nombre):
        self.proceso_en_curso = True
        self.btn_generar.configure(state="disabled", text="Procesando...")
        try:
            self._clear_log(self.log_gen); self._upd_barra(self.barra_gen, 0)
            self._add_log(self.log_gen, "Generando ID unico...", "info")
            identidad = generar_identidad_completa(nombre)
            self._add_log(self.log_gen, f"ID: {identidad['id']}   Hash: {identidad['hash']}", "dim")
            self._upd_barra(self.barra_gen, 0.15)
            self._add_log(self.log_gen, "Insertando marca invisible...", "info")
            from watermark import InsercionWatermark
            wm = InsercionWatermark(callback_estado=lambda m,p:(
                self._add_log(self.log_gen,m,"dim"), self._upd_barra(self.barra_gen,p)))
            ruta_salida = wm.procesar_documento(ruta, identidad)
            self._add_log(self.log_gen, "Guardando en base de datos...", "info")
            self._upd_barra(self.barra_gen, 0.90)
            from database import BaseDatosHuellas
            BaseDatosHuellas().registrar_huella(identidad, ruta_salida)
            self._upd_barra(self.barra_gen, 1.0)
            # Guardar el ultimo documento generado para "Usar mismo documento"
            self._ultimo_doc_generado = ruta_salida
            self._add_log(self.log_gen, "Proceso completado correctamente.", "ok")
            self._add_log(self.log_gen, f"Guardado: {os.path.basename(ruta_salida)}", "ok")
            self.lbl_res_gen.configure(fg=COLOR_EXITO, text=(
                f"  Destinatario : {identidad['nombre']}\n"
                f"  ID unico     : {identidad['id']}\n"
                f"  Numero serie : {identidad['serie']}\n"
                f"  Hash SHA256  : {identidad['hash']}\n"
                f"  Archivo      : {os.path.basename(ruta_salida)}\n"
                f"  Timestamp    : {identidad['timestamp']}"))
        except Exception as e:
            self._add_log(self.log_gen, f"Error: {e}", "error")
            self.lbl_res_gen.configure(text=f"Error: {e}", fg=COLOR_PELIGRO)
        finally:
            self.proceso_en_curso = False
            self.btn_generar.configure(state="normal", text="Generar documento con huella")

    # ── GUARDAR DOCUMENTO GENERADO ───────────────────────────
    def _run_guardar_gen(self):
        """Guarda el documento generado en la ubicacion que elija el usuario."""
        if not self._ultimo_doc_generado or not os.path.isfile(self._ultimo_doc_generado):
            messagebox.showwarning(
                "Sin documento",
                "Todavia no hay ningun documento generado." + chr(10) +
                "Genera primero un documento con huella.")
            return

        nombre_sugerido = os.path.basename(self._ultimo_doc_generado)
        ext = os.path.splitext(nombre_sugerido)[1].lower()

        tipos = [("PDF", "*.pdf")] if ext == ".pdf" else [
            ("Imagenes", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("Todos", "*.*")]

        ruta_destino = filedialog.asksaveasfilename(
            title="Guardar documento con huella en...",
            initialfile=nombre_sugerido,
            defaultextension=ext,
            filetypes=tipos
        )
        if not ruta_destino:
            return

        threading.Thread(target=self._hilo_guardar_gen,
                         args=(self._ultimo_doc_generado, ruta_destino), daemon=True).start()

    def _hilo_guardar_gen(self, ruta_origen, ruta_destino):
        self.btn_guardar_gen.configure(state="disabled", text="Guardando...")
        try:
            import shutil
            shutil.copy2(ruta_origen, ruta_destino)
            self._add_log(self.log_gen, "Documento guardado correctamente.", "ok")
            self._add_log(self.log_gen, "En: " + ruta_destino, "dim")
            carpeta = os.path.dirname(ruta_destino)
            if messagebox.askyesno(
                "Guardado",
                "Documento guardado correctamente." + chr(10)*2 +
                "Archivo: " + os.path.basename(ruta_destino) + chr(10) +
                "Carpeta: " + carpeta + chr(10)*2 +
                "Abrir la carpeta ahora?"
            ):
                import subprocess
                subprocess.Popen(["explorer", carpeta])
        except Exception as e:
            self._add_log(self.log_gen, "Error al guardar: " + str(e), "error")
            messagebox.showerror("Error", "No se pudo guardar:" + chr(10) + str(e))
        finally:
            self.btn_guardar_gen.configure(state="normal", text="Guardar")

    # ── HILO: ANALIZAR ────────────────────────────────────────
    def _run_anal(self):
        if self.proceso_en_curso: messagebox.showwarning("Espere","Hay un proceso en curso."); return
        if not self.ruta_documento_anal: messagebox.showerror("Error","Seleccione un documento."); return
        threading.Thread(target=self._hilo_anal, args=(self.ruta_documento_anal,), daemon=True).start()

    def _hilo_anal(self, ruta):
        self.proceso_en_curso = True
        self.btn_analizar.configure(state="disabled", text="Analizando...")
        try:
            self._clear_log(self.log_anal); self._upd_barra(self.barra_anal, 0)
            from detector import DetectorHuella
            det = DetectorHuella(callback_estado=lambda m,p:(
                self._add_log(self.log_anal,m,"dim"), self._upd_barra(self.barra_anal,p)))
            resultado = det.analizar_y_buscar(ruta)
            self._ultimo_resultado_anal = {"resultado": resultado, "ruta": ruta}
            self._upd_barra(self.barra_anal, 1.0)
            if resultado.get("exito") and resultado.get("encontrado"):
                self._add_log(self.log_anal, f"Propietario: {resultado['nombre']}", "ok")
                self.lbl_res_anal.configure(fg=COLOR_EXITO, text=(
                    f"  DOCUMENTO IDENTIFICADO\n\n"
                    f"  Destinatario : {resultado['nombre']}\n"
                    f"  ID unico     : {resultado['id']}\n"
                    f"  Numero serie : {resultado['serie']}\n"
                    f"  Hash SHA256  : {resultado['hash']}\n"
                    f"  Registrado   : {resultado.get('timestamp','N/A')}"))
            elif resultado.get("exito"):
                self._add_log(self.log_anal, "Hash detectado pero no registrado.", "aviso")
                self.lbl_res_anal.configure(fg=COLOR_ADVERTENCIA, text=(
                    f"  HUELLA DETECTADA (no registrada)\n\n"
                    f"  Hash: {resultado.get('hash','N/A')}\n"
                    f"  Tiene huella pero no esta en la base de datos."))
            else:
                err = resultado.get("error","Error desconocido")
                self._add_log(self.log_anal, f"Sin huella: {err}", "error")
                self.lbl_res_anal.configure(fg=COLOR_PELIGRO, text=(
                    f"  SIN HUELLA DETECTABLE\n\n  {err}\n\n"
                    f"  Posibles causas:\n"
                    f"  - No tiene huella insertada\n"
                    f"  - Fue modificado o muy comprimido"))
        except Exception as e:
            self._add_log(self.log_anal, f"Error: {e}", "error")
            self.lbl_res_anal.configure(text=f"Error: {e}", fg=COLOR_PELIGRO)
        finally:
            self.proceso_en_curso = False
            self.btn_analizar.configure(state="normal", text="Analizar documento")

    # ── VER RESULTADOS (ventana emergente con copiar) ─────────
    def _run_ver_resultados(self):
        if not self._ultimo_resultado_anal:
            messagebox.showwarning("Sin datos",
                "Primero analiza un documento para ver los resultados.")
            return
        res = self._ultimo_resultado_anal.get("resultado", {})
        if not res.get("exito") or not res.get("encontrado"):
            messagebox.showwarning("Sin identificacion",
                "Solo se pueden ver resultados de documentos identificados correctamente.")
            return
        self._ventana_resultados(res, self._ultimo_resultado_anal.get("ruta",""))

    def _ventana_resultados(self, res, ruta_doc):
        """Abre una ventana emergente con los datos y botones de copiar."""
        win = tk.Toplevel(self.ventana)
        win.title("Resultados del Analisis — HuellaDoc")
        win.configure(bg=COLOR_FONDO)
        win.resizable(False, False)
        win.grab_set()  # Modal

        # Centrar sobre la ventana principal
        win.update_idletasks()
        w, h = 560, 480
        px = self.ventana.winfo_x() + (self.ventana.winfo_width()  - w) // 2
        py = self.ventana.winfo_y() + (self.ventana.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{px}+{py}")

        # Cabecera
        cab = tk.Frame(win, bg=COLOR_PANEL)
        cab.pack(fill="x")
        tk.Frame(cab, bg=COLOR_ACENTO, height=3).pack(fill="x")
        tk.Label(cab, text="  DOCUMENTO IDENTIFICADO",
                 font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_EXITO).pack(anchor="w", pady=8, padx=15)

        # Funcion para crear una fila con campo y boton copiar
        def fila_copiar(parent, etiqueta, valor, color_val=COLOR_TEXTO):
            f = tk.Frame(parent, bg=COLOR_TARJETA)
            f.pack(fill="x", padx=15, pady=3)
            tk.Label(f, text=f"{etiqueta:<20}", font=FUENTE_MONO,
                     bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM, width=20, anchor="w"
                     ).pack(side="left", padx=(10,5), pady=6)
            lbl_val = tk.Label(f, text=valor, font=FUENTE_MONO,
                               bg=COLOR_BARRA, fg=color_val,
                               anchor="w", padx=8, pady=4)
            lbl_val.pack(side="left", fill="x", expand=True, pady=4)

            def copiar():
                win.clipboard_clear()
                win.clipboard_append(valor)
                btn_copy.configure(text="Copiado!", bg=COLOR_EXITO)
                win.after(1500, lambda: btn_copy.configure(text="Copiar", bg="#30363D"))

            btn_copy = tk.Button(f, text="Copiar", command=copiar,
                                 font=FUENTE_PEQUENA, bg="#30363D", fg=COLOR_TEXTO,
                                 activebackground=COLOR_ACENTO, relief="flat",
                                 bd=0, padx=10, pady=4, cursor="hand2")
            btn_copy.pack(side="right", padx=(5,10), pady=4)
            btn_copy.bind("<Enter>", lambda e: btn_copy.configure(bg=COLOR_ACENTO))
            btn_copy.bind("<Leave>", lambda e: btn_copy.configure(bg="#30363D"))

        # Contenido
        contenido = tk.Frame(win, bg=COLOR_FONDO)
        contenido.pack(fill="both", expand=True, pady=10)

        tk.Label(contenido, text="  DATOS DEL PROPIETARIO",
                 font=FUENTE_PEQUENA, bg=COLOR_FONDO, fg=COLOR_TEXTO_DIM).pack(anchor="w", padx=15, pady=(5,2))

        fila_copiar(contenido, "Destinatario",    res.get("nombre","N/A"),    COLOR_EXITO)
        fila_copiar(contenido, "ID unico",        res.get("id","N/A"),        COLOR_INFO)
        fila_copiar(contenido, "Numero de serie", res.get("serie","N/A"),     COLOR_TEXTO)
        fila_copiar(contenido, "Hash SHA256",     res.get("hash","N/A"),      COLOR_ADVERTENCIA)
        fila_copiar(contenido, "Fecha registro",  res.get("timestamp","N/A"), COLOR_TEXTO_DIM)
        fila_copiar(contenido, "Archivo",         os.path.basename(ruta_doc) if ruta_doc else "N/A", COLOR_TEXTO_DIM)

        # Boton copiar todo
        def copiar_todo():
            ahora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            texto = (
                f"HUELLADOC — Resultado del Analisis ({ahora})\n"
                f"{'='*50}\n"
                f"Destinatario  : {res.get('nombre','N/A')}\n"
                f"ID unico      : {res.get('id','N/A')}\n"
                f"Numero serie  : {res.get('serie','N/A')}\n"
                f"Hash SHA256   : {res.get('hash','N/A')}\n"
                f"Fecha registro: {res.get('timestamp','N/A')}\n"
                f"Archivo       : {os.path.basename(ruta_doc)}\n"
            )
            win.clipboard_clear()
            win.clipboard_append(texto)
            btn_todo.configure(text="Todo copiado!", bg=COLOR_EXITO)
            win.after(2000, lambda: btn_todo.configure(text="Copiar todo", bg=COLOR_PURPURA))

        pie_win = tk.Frame(win, bg=COLOR_PANEL)
        pie_win.pack(fill="x", side="bottom")
        tk.Frame(pie_win, bg=COLOR_BORDE, height=1).pack(fill="x")
        fila_pie = tk.Frame(pie_win, bg=COLOR_PANEL)
        fila_pie.pack(pady=8, padx=15)

        btn_todo = tk.Button(fila_pie, text="Copiar todo", command=copiar_todo,
                             font=FUENTE_NORMAL, bg=COLOR_PURPURA, fg=COLOR_TEXTO,
                             activebackground=COLOR_PURPURA_H, relief="flat",
                             bd=0, padx=20, pady=7, cursor="hand2")
        btn_todo.pack(side="left", padx=(0,10))
        btn_todo.bind("<Enter>", lambda e: btn_todo.configure(bg=COLOR_PURPURA_H))
        btn_todo.bind("<Leave>", lambda e: btn_todo.configure(bg=COLOR_PURPURA))

        tk.Button(fila_pie, text="Cerrar", command=win.destroy,
                  font=FUENTE_NORMAL, bg="#30363D", fg=COLOR_TEXTO,
                  activebackground="#3D444D", relief="flat",
                  bd=0, padx=20, pady=7, cursor="hand2").pack(side="left")

    # ── GUARDAR TXT ───────────────────────────────────────────
    def _run_guardar_txt(self):
        if not self._ultimo_resultado_anal:
            messagebox.showwarning("Sin datos","Primero analiza un documento."); return
        res = self._ultimo_resultado_anal.get("resultado",{})
        if not res.get("exito") or not res.get("encontrado"):
            messagebox.showwarning("Sin identificacion",
                "Solo se pueden guardar resultados de documentos identificados."); return
        threading.Thread(target=self._hilo_guardar_txt,
                         args=(self._ultimo_resultado_anal,), daemon=True).start()

    def _hilo_guardar_txt(self, datos):
        self.btn_guardar_txt.configure(state="disabled", text="Guardando...")
        try:
            import shutil
            from utils import obtener_dir_documentos
            res      = datos["resultado"]
            ruta_doc = datos["ruta"]
            nombre_doc = os.path.splitext(os.path.basename(ruta_doc))[0]
            carpeta    = os.path.join(obtener_dir_documentos(), nombre_doc)
            os.makedirs(carpeta, exist_ok=True)
            ahora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            sep = "=" * 60
            lineas = [
                sep,"  ANALIZADOR DE HUELLAS DE DOCUMENTOS",
                "  Sistema de Fingerprinting Forense - by STACK0VERKILL",
                sep,"",
                "  Fecha del analisis  : " + ahora,
                "  Archivo analizado   : " + os.path.basename(ruta_doc),
                "", sep,"  DATOS DEL PROPIETARIO IDENTIFICADO", sep,"",
                "  Destinatario        : " + res.get("nombre","N/A"),
                "  ID unico            : " + res.get("id","N/A"),
                "  Numero de serie     : " + res.get("serie","N/A"),
                "  Hash SHA256 (huella): " + res.get("hash","N/A"),
                "  Fecha de registro   : " + res.get("timestamp","N/A"),
                "", sep,"  INFORMACION DEL ARCHIVO", sep,"",
                "  Ruta original       : " + ruta_doc,
                "  Carpeta de analisis : " + carpeta,
                "", sep,
                "  Generado automaticamente por el sistema.",
                "  STACK0VERKILL - Fingerprinting Forense v2.1", sep,
            ]
            contenido_txt = chr(10).join(lineas) + chr(10)
            ruta_txt = os.path.join(carpeta, f"{nombre_doc}_resultado.txt")
            with open(ruta_txt, "w", encoding="utf-8") as f:
                f.write(contenido_txt)
            destino_doc = os.path.join(carpeta, os.path.basename(ruta_doc))
            if os.path.abspath(ruta_doc) != os.path.abspath(destino_doc):
                shutil.copy2(ruta_doc, destino_doc)
            self._add_log(self.log_anal, "Resultados guardados correctamente.", "ok")
            self._add_log(self.log_anal, f"Carpeta: {nombre_doc}/", "ok")
            try:
                import subprocess; subprocess.Popen(f'explorer "{carpeta}"')
            except Exception: pass
            messagebox.showinfo("Guardado",
                f"Guardado en:\n{carpeta}\n\n"
                f"Archivos:\n  - {os.path.basename(destino_doc)}\n  - {os.path.basename(ruta_txt)}")
        except Exception as e:
            self._add_log(self.log_anal, f"Error al guardar: {e}", "error")
        finally:
            self.btn_guardar_txt.configure(state="normal", text="Guardar en TXT")

    # ── VER METADATOS ─────────────────────────────────────────
    def _run_guardar_doc_meta(self):
        """Guarda el documento actual (original o sin metadatos) donde el usuario elija."""
        # Determinar que archivo ofrecer guardar
        ruta_origen = self._ultimo_doc_meta or self.ruta_documento_meta

        if not ruta_origen or not os.path.isfile(ruta_origen):
            messagebox.showwarning(
                "Sin documento",
                "No hay ningun documento para guardar." + chr(10) +
                "Selecciona un documento o borra sus metadatos primero.")
            return

        nombre_sugerido = os.path.basename(ruta_origen)
        ext = os.path.splitext(nombre_sugerido)[1].lower()

        # Dialogo para elegir donde guardar
        if ext == ".pdf":
            tipos = [("PDF", "*.pdf"), ("Todos", "*.*")]
        else:
            tipos = [("Imagenes", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("Todos", "*.*")]

        ruta_destino = filedialog.asksaveasfilename(
            title="Guardar documento en...",
            initialfile=nombre_sugerido,
            defaultextension=ext,
            filetypes=tipos
        )

        if not ruta_destino:
            return  # Usuario cancelo

        threading.Thread(
            target=self._hilo_guardar_doc_meta,
            args=(ruta_origen, ruta_destino),
            daemon=True
        ).start()

    def _hilo_guardar_doc_meta(self, ruta_origen, ruta_destino):
        self.btn_guardar_doc.configure(state="disabled", text="Guardando...")
        try:
            import shutil
            shutil.copy2(ruta_origen, ruta_destino)
            self._add_log(self.log_meta, "Documento guardado correctamente.", "ok")
            self._add_log(self.log_meta, "En: " + ruta_destino, "dim")

            # Actualizar la referencia al documento activo
            self._ultimo_doc_meta = ruta_destino

            # Ofrecer abrir la carpeta donde se guardo
            carpeta = os.path.dirname(ruta_destino)
            if messagebox.askyesno(
                "Guardado",
                "Documento guardado correctamente." + chr(10)*2 +
                "Archivo: " + os.path.basename(ruta_destino) + chr(10) +
                "Carpeta: " + carpeta + chr(10)*2 +
                "¿Abrir la carpeta ahora?"
            ):
                import subprocess
                subprocess.Popen(["explorer", carpeta])

        except Exception as e:
            self._add_log(self.log_meta, "Error al guardar: " + str(e), "error")
            messagebox.showerror("Error", "No se pudo guardar el documento:" + chr(10) + str(e))
        finally:
            self.btn_guardar_doc.configure(state="normal", text="Guardar documento")

    def _run_ver_meta(self):
        if not self.ruta_documento_meta: messagebox.showerror("Error","Seleccione un documento."); return
        threading.Thread(target=self._hilo_ver_meta, args=(self.ruta_documento_meta,), daemon=True).start()

    def _hilo_ver_meta(self, ruta):
        self.btn_ver_meta.configure(state="disabled")
        try:
            self._clear_log(self.log_meta); self._clear_txt(self.txt_meta)
            self._add_log(self.log_meta, "Leyendo metadatos...", "info")
            from metadata import leer_metadatos
            datos = leer_metadatos(ruta)
            if datos.get("error"): self._add_log(self.log_meta,f"Error: {datos['error']}","error"); return
            self._add_log(self.log_meta, "Metadatos obtenidos correctamente.", "ok")
            self._ultimo_doc_meta = ruta  # Guardar referencia para el boton guardar
            tam = datos.get("tamano_bytes",0)
            self._ins_txt(self.txt_meta, f"  ARCHIVO: {datos['archivo']}\n","titulo")
            self._ins_txt(self.txt_meta, f"  Tipo     : {datos['tipo']}\n","valor")
            self._ins_txt(self.txt_meta, f"  Tamano   : {tam:,} bytes  ({tam/1024:.1f} KB)\n","valor")
            if datos.get("paginas"): self._ins_txt(self.txt_meta,f"  Paginas  : {datos['paginas']}\n","valor")
            self._ins_txt(self.txt_meta,f"\n  HASH SHA256 DEL ARCHIVO:\n","titulo")
            self._ins_txt(self.txt_meta,f"  {datos.get('hash_sha256','N/A')}\n\n","hash")
            self._ins_txt(self.txt_meta,"  METADATOS EMBEBIDOS:\n","titulo")
            self._ins_txt(self.txt_meta,"  "+"-"*58+"\n","dim")
            meta = datos.get("metadatos",{})
            if meta:
                for k,v in meta.items():
                    self._ins_txt(self.txt_meta, f"  {k:<30}: ","clave")
                    self._ins_txt(self.txt_meta, f"{v}\n","valor")
            else:
                self._ins_txt(self.txt_meta,"  Sin metadatos embebidos detectados.\n","aviso")
        except Exception as e:
            self._add_log(self.log_meta, f"Error: {e}", "error")
        finally:
            self.btn_ver_meta.configure(state="normal")

    # ── BORRAR METADATOS ──────────────────────────────────────
    def _run_borrar_meta(self):
        if not self.ruta_documento_meta: messagebox.showerror("Error","Seleccione un documento."); return
        if not messagebox.askyesno("Confirmar",
            "Se creara una COPIA limpia sin metadatos.\nEl original no se modifica.\n\n¿Continuar?"): return
        threading.Thread(target=self._hilo_borrar_meta, args=(self.ruta_documento_meta,), daemon=True).start()

    def _hilo_borrar_meta(self, ruta):
        self.btn_borrar_meta.configure(state="disabled")
        try:
            self._clear_log(self.log_meta)
            self._add_log(self.log_meta, "Eliminando metadatos...", "info")
            from metadata import limpiar_metadatos
            from utils import obtener_dir_documentos
            nombre,ext = os.path.splitext(os.path.basename(ruta))
            ruta_sal   = os.path.join(obtener_dir_documentos(), f"{nombre}_sinmeta{ext}")
            res = limpiar_metadatos(ruta, ruta_sal)
            if res.get("exito"):
                self._add_log(self.log_meta, "Metadatos eliminados.", "ok")
                self._add_log(self.log_meta, f"Guardado: {res['archivo_limpio']}", "ok")
                self._add_log(self.log_meta, "Usa 'Guardar documento' para elegir donde guardarlo.", "info")
                self._ultimo_doc_meta = ruta_sal  # Guardar referencia para el boton
                self._clear_txt(self.txt_meta)
                self._ins_txt(self.txt_meta,"  METADATOS ELIMINADOS CORRECTAMENTE" + chr(10)*2,"exito")
                self._ins_txt(self.txt_meta,"  Original  : " + os.path.basename(ruta) + chr(10),"valor")
                self._ins_txt(self.txt_meta,"  Limpio    : " + res["archivo_limpio"] + chr(10)*2,"valor")
                self._ins_txt(self.txt_meta,"  Hash orig : " + res["hash_original"] + chr(10),"hash")
                self._ins_txt(self.txt_meta,"  Hash limp : " + res["hash_limpio"] + chr(10),"hash")
                self._ins_txt(self.txt_meta,chr(10) + "  Haz clic en 'Guardar documento' para elegir donde guardarlo." + chr(10),"dim")
            else:
                self._add_log(self.log_meta, f"Error: {res.get('error')}", "error")
        except Exception as e:
            self._add_log(self.log_meta, f"Error: {e}", "error")
        finally:
            self.btn_borrar_meta.configure(state="normal")

    # ── INTEGRIDAD ────────────────────────────────────────────
    def _run_verificar(self):
        if self.proceso_en_curso: messagebox.showwarning("Espere","Hay un proceso en curso."); return
        if not self.ruta_documento_integ: messagebox.showerror("Error","Seleccione un documento."); return
        id_doc = self.campo_id_integ.get().strip().upper()
        if not id_doc.startswith("DOC-"): messagebox.showerror("Error","Introduce el ID (formato: DOC-XXXXX)."); return
        threading.Thread(target=self._hilo_verificar, args=(self.ruta_documento_integ, id_doc), daemon=True).start()

    def _hilo_verificar(self, ruta, id_doc):
        self.proceso_en_curso = True
        self.btn_verificar.configure(state="disabled", text="Verificando...")
        try:
            self._clear_log(self.log_integ); self._upd_barra(self.barra_integ, 0.1)
            self._add_log(self.log_integ, f"Verificando {id_doc}...", "info")
            from metadata import verificar_integridad
            from utils import obtener_ruta_database
            self._upd_barra(self.barra_integ, 0.4)
            res = verificar_integridad(ruta, id_doc, obtener_ruta_database())
            self._upd_barra(self.barra_integ, 1.0)
            if not res.get("verificado"):
                err = res.get("error","Error")
                self._add_log(self.log_integ, f"No verificado: {err}", "error")
                self.lbl_res_integ.configure(fg=COLOR_PELIGRO, text=(
                    f"  VERIFICACION FALLIDA\n\n  {err}\n\n"
                    f"  Comprueba que el ID es correcto y el documento\n"
                    f"  fue generado con este sistema."))
                return
            if not res.get("modificado"):
                self._add_log(self.log_integ, "Documento INTEGRO. Sin modificaciones.", "ok")
                self.lbl_res_integ.configure(fg=COLOR_EXITO, text=(
                    f"  DOCUMENTO INTEGRO\n\n"
                    f"  El archivo NO ha sido modificado.\n\n"
                    f"  Hash registrado : {res['hash_original']}\n"
                    f"  Hash actual     : {res['hash_actual']}\n"
                    f"  Verificado      : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"))
            else:
                cambios = res.get("cambios",[])
                self._add_log(self.log_integ, "ALERTA: Documento MODIFICADO.", "error")
                for c in cambios: self._add_log(self.log_integ, c, "aviso")
                lista = chr(10).join(f"  >> {c}" for c in cambios)
                self.lbl_res_integ.configure(fg=COLOR_PELIGRO, text=(
                    f"  DOCUMENTO MODIFICADO\n\n"
                    f"  El archivo ha sido alterado.\n\n"
                    f"  CAMBIOS DETECTADOS:\n{lista}\n\n"
                    f"  Hash original : {res['hash_original']}\n"
                    f"  Hash actual   : {res['hash_actual']}"))
        except Exception as e:
            self._add_log(self.log_integ, f"Error: {e}", "error")
            self.lbl_res_integ.configure(text=f"Error: {e}", fg=COLOR_PELIGRO)
        finally:
            self.proceso_en_curso = False
            self.btn_verificar.configure(state="normal", text="Verificar integridad del documento")

    # ── HILO: PROTEGER PDF ───────────────────────────────────
    def _run_proteger(self):
        if self.proceso_en_curso:
            messagebox.showwarning("Espere","Hay un proceso en curso."); return
        if not self.ruta_documento_prot:
            messagebox.showerror("Error","Selecciona un PDF primero."); return
        pwd = self.campo_pass_prot.get()
        pwd2 = self.campo_pass_confirm.get()
        if len(pwd) < 4:
            messagebox.showerror("Error","La contrasena debe tener al menos 4 caracteres."); return
        if pwd != pwd2:
            messagebox.showerror("Error","Las contrasenas no coinciden."); return
        threading.Thread(target=self._hilo_proteger,
                         args=(self.ruta_documento_prot, pwd), daemon=True).start()

    def _hilo_proteger(self, ruta, pwd):
        self.proceso_en_curso = True
        self.btn_proteger.configure(state="disabled", text="Protegiendo...")
        try:
            self._clear_log(self.log_prot)
            self._add_log(self.log_prot, "Aplicando proteccion con contrasena...", "info")
            from proteccion import proteger_pdf
            res = proteger_pdf(ruta, pwd)
            if res.get("exito"):
                self._add_log(self.log_prot, "PDF protegido correctamente.", "ok")
                self._add_log(self.log_prot, f"Archivo: {res['nombre']}", "ok")
                tam = res.get("tamano", 0)
                self.lbl_res_prot.configure(fg=COLOR_EXITO, text=("  PDF PROTEGIDO CON CONTRASENA" + chr(10)*2 +"  Original    : " + os.path.basename(ruta) + chr(10) +"  Protegido   : " + res["nombre"] + chr(10) +"  Tamano      : " + str(tam) + " bytes" + chr(10)*2 +"  El PDF pedira contrasena al abrirse en cualquier lector." + chr(10)*2 +"  IMPORTANTE: Guarda la contrasena en lugar seguro." + chr(10) +"  Sin ella no podras abrir el archivo."))
                # Limpiar campos de contrasena por seguridad
                self.campo_pass_prot.delete(0, "end")
                self.campo_pass_confirm.delete(0, "end")
            else:
                err = res.get("error","Error desconocido")
                self._add_log(self.log_prot, f"Error: {err}", "error")
                self.lbl_res_prot.configure(fg=COLOR_PELIGRO, text="  ERROR" + chr(10)*2 + "  " + str(err))
        except Exception as e:
            self._add_log(self.log_prot, f"Error: {e}", "error")
            self.lbl_res_prot.configure(text=f"Error: {e}", fg=COLOR_PELIGRO)
        finally:
            self.proceso_en_curso = False
            self.btn_proteger.configure(state="normal", text="Proteger PDF con contrasena")

    def _run_desproteger(self):
        if self.proceso_en_curso:
            messagebox.showwarning("Espere","Hay un proceso en curso."); return
        if not self.ruta_documento_prot:
            messagebox.showerror("Error","Selecciona un PDF protegido primero."); return
        pwd = self.campo_pass_prot.get()
        if not pwd:
            messagebox.showerror("Error","Introduce la contrasena del PDF protegido."); return
        threading.Thread(target=self._hilo_desproteger,
                         args=(self.ruta_documento_prot, pwd), daemon=True).start()

    def _hilo_desproteger(self, ruta, pwd):
        self.proceso_en_curso = True
        self.btn_desproteger.configure(state="disabled", text="Quitando proteccion...")
        try:
            self._clear_log(self.log_prot)
            self._add_log(self.log_prot, "Verificando contrasena...", "info")
            from proteccion import desproteger_pdf
            res = desproteger_pdf(ruta, pwd)
            if res.get("exito"):
                self._add_log(self.log_prot, "Proteccion eliminada correctamente.", "ok")
                self._add_log(self.log_prot, f"Archivo: {res['nombre']}", "ok")
                self.lbl_res_prot.configure(fg=COLOR_EXITO, text=("  PROTECCION ELIMINADA" + chr(10)*2 +"  Original    : " + os.path.basename(ruta) + chr(10) +"  Sin protec. : " + res["nombre"] + chr(10)*2 +"  El archivo ya se puede abrir sin contrasena."))
                self.campo_pass_prot.delete(0, "end")
                self.campo_pass_confirm.delete(0, "end")
            else:
                err = res.get("error","Error desconocido")
                self._add_log(self.log_prot, f"Error: {err}", "error")
                self.lbl_res_prot.configure(fg=COLOR_PELIGRO, text="  ERROR" + chr(10)*2 + "  " + str(err))
        except Exception as e:
            self._add_log(self.log_prot, f"Error: {e}", "error")
            self.lbl_res_prot.configure(text=f"Error: {e}", fg=COLOR_PELIGRO)
        finally:
            self.proceso_en_curso = False
            self.btn_desproteger.configure(state="normal", text="Quitar proteccion")

    # ── TAB 6: BASE DE DATOS ─────────────────────────────────
    def _tab_database(self, parent):
        _, frame = self._scroll_frame(parent)

        # Cabecera informativa con nivel de cifrado
        from database_manager import info_cifrado
        info = info_cifrado()
        t_info = tk.Frame(frame, bg=COLOR_BARRA, padx=15, pady=8)
        t_info.pack(fill="x", padx=20, pady=(14, 4))
        color_info = COLOR_EXITO if info["color"] == "exito" else COLOR_ADVERTENCIA
        tk.Label(t_info,
                 text=f"  Cifrado del backup: {info['metodo']}",
                 font=FUENTE_PEQUENA, bg=COLOR_BARRA, fg=color_info).pack(anchor="w")
        tk.Label(t_info,
                 text=f"  {info['descripcion']}",
                 font=FUENTE_PEQUENA, bg=COLOR_BARRA, fg=COLOR_TEXTO_DIM).pack(anchor="w")

        # ── EXPORTAR ──────────────────────────────────────────
        self._h(frame, "01", "EXPORTAR DATABASE")
        t1 = self._card(frame)
        tk.Label(t1,
                 text="Guarda una copia cifrada de todos los registros de huellas generadas.",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
                 wraplength=700, justify="left").pack(pady=(12, 6), padx=20, anchor="w")

        tk.Label(t1, text="Contrasena para el backup:",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(4, 4), padx=20, anchor="w")
        fila_exp_pass = tk.Frame(t1, bg=COLOR_TARJETA)
        fila_exp_pass.pack(padx=20, anchor="w", pady=(0, 4))
        self.campo_pass_exp = tk.Entry(fila_exp_pass, font=FUENTE_MONO, bg=COLOR_BARRA,
                                       fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                       relief="flat", bd=5, width=35, show="*")
        self.campo_pass_exp.pack(side="left", ipady=6)
        self.btn_ojo_exp = tk.Button(fila_exp_pass, text="Mostrar", font=FUENTE_PEQUENA,
                                     bg="#30363D", fg=COLOR_TEXTO, relief="flat", bd=0,
                                     padx=10, cursor="hand2",
                                     command=lambda: self._toggle_campo(self.campo_pass_exp, self.btn_ojo_exp))
        self.btn_ojo_exp.pack(side="left", padx=(8, 0), ipady=6)

        tk.Label(t1, text="Confirmar contrasena:",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(8, 4), padx=20, anchor="w")
        fila_exp_conf = tk.Frame(t1, bg=COLOR_TARJETA)
        fila_exp_conf.pack(padx=20, anchor="w", pady=(0, 12))
        self.campo_pass_exp_confirm = tk.Entry(fila_exp_conf, font=FUENTE_MONO, bg=COLOR_BARRA,
                                               fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                               relief="flat", bd=5, width=35, show="*")
        self.campo_pass_exp_confirm.pack(side="left", ipady=6)
        self.btn_ojo_exp_c = tk.Button(fila_exp_conf, text="Mostrar", font=FUENTE_PEQUENA,
                                       bg="#30363D", fg=COLOR_TEXTO, relief="flat", bd=0,
                                       padx=10, cursor="hand2",
                                       command=lambda: self._toggle_campo(self.campo_pass_exp_confirm, self.btn_ojo_exp_c))
        self.btn_ojo_exp_c.pack(side="left", padx=(8, 0), ipady=6)

        self.btn_exportar_db = self._btn(t1, "Guardar Database (exportar backup)",
                                         self._run_exportar_db, COLOR_ACENTO, COLOR_ACENTO_HOVER)
        self.log_exp = self._log_area(t1, 4)

        self._h(frame, "02", "RESULTADO DE EXPORTACION")
        t2 = self._card(frame)
        self.lbl_res_exp = tk.Label(t2,
            text="El resultado de la exportacion aparecera aqui.",
            font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
            justify="left", wraplength=750)
        self.lbl_res_exp.pack(pady=15, padx=20, anchor="w")

        # ── IMPORTAR ──────────────────────────────────────────
        self._h(frame, "03", "IMPORTAR DATABASE")
        t3 = self._card(frame)
        tk.Label(t3,
                 text="Restaura registros desde un backup previamente exportado (.hdb).",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
                 wraplength=700, justify="left").pack(pady=(12, 6), padx=20, anchor="w")

        fila_imp_sel = tk.Frame(t3, bg=COLOR_TARJETA)
        fila_imp_sel.pack(pady=(4, 4), padx=20, anchor="w")
        self._btn_inline(fila_imp_sel, "Seleccionar archivo .hdb", self._sel_hdb)
        self.lbl_arch_hdb = self._lbl_file(t3)

        tk.Label(t3, text="Contrasena del backup:",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(8, 4), padx=20, anchor="w")
        fila_imp_pass = tk.Frame(t3, bg=COLOR_TARJETA)
        fila_imp_pass.pack(padx=20, anchor="w", pady=(0, 12))
        self.campo_pass_imp = tk.Entry(fila_imp_pass, font=FUENTE_MONO, bg=COLOR_BARRA,
                                       fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                                       relief="flat", bd=5, width=35, show="*")
        self.campo_pass_imp.pack(side="left", ipady=6)
        self.btn_ojo_imp = tk.Button(fila_imp_pass, text="Mostrar", font=FUENTE_PEQUENA,
                                     bg="#30363D", fg=COLOR_TEXTO, relief="flat", bd=0,
                                     padx=10, cursor="hand2",
                                     command=lambda: self._toggle_campo(self.campo_pass_imp, self.btn_ojo_imp))
        self.btn_ojo_imp.pack(side="left", padx=(8, 0), ipady=6)

        # Selector de modo
        tk.Label(t3, text="Modo de importacion:",
                 font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO
                 ).pack(pady=(4, 4), padx=20, anchor="w")
        fila_modo = tk.Frame(t3, bg=COLOR_TARJETA)
        fila_modo.pack(padx=20, anchor="w", pady=(0, 12))
        self.var_modo_imp = tk.StringVar(value="fusionar")
        tk.Radiobutton(fila_modo, text="Fusionar (combina con los registros actuales)",
                       variable=self.var_modo_imp, value="fusionar",
                       font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_TEXTO,
                       selectcolor=COLOR_BARRA, activebackground=COLOR_TARJETA,
                       activeforeground=COLOR_TEXTO).pack(anchor="w")
        tk.Radiobutton(fila_modo, text="Reemplazar (sobrescribe toda la database actual)",
                       variable=self.var_modo_imp, value="reemplazar",
                       font=FUENTE_NORMAL, bg=COLOR_TARJETA, fg=COLOR_ADVERTENCIA,
                       selectcolor=COLOR_BARRA, activebackground=COLOR_TARJETA,
                       activeforeground=COLOR_ADVERTENCIA).pack(anchor="w")

        self.btn_importar_db = self._btn(t3, "Importar Database (restaurar backup)",
                                         self._run_importar_db, COLOR_PURPURA, COLOR_PURPURA_H)
        self.log_imp = self._log_area(t3, 4)

        self._h(frame, "04", "RESULTADO DE IMPORTACION")
        t4 = self._card(frame)
        self.lbl_res_imp = tk.Label(t4,
            text="El resultado de la importacion aparecera aqui.",
            font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
            justify="left", wraplength=750)
        self.lbl_res_imp.pack(pady=15, padx=20, anchor="w")

        # Estado actual de la database
        self._h(frame, "05", "ESTADO ACTUAL DE LA DATABASE")
        t5 = self._card(frame)
        fila_estado = tk.Frame(t5, bg=COLOR_TARJETA)
        fila_estado.pack(pady=10, padx=20, anchor="w")
        self._btn_inline(fila_estado, "Actualizar estado", self._actualizar_estado_db, COLOR_CIAN, COLOR_CIAN_H)
        self.lbl_estado_db = tk.Label(t5,
            text="Haz clic en 'Actualizar estado' para ver la informacion actual.",
            font=FUENTE_MONO, bg=COLOR_TARJETA, fg=COLOR_TEXTO_DIM,
            justify="left", wraplength=750)
        self.lbl_estado_db.pack(pady=(4, 15), padx=20, anchor="w")

        # Ruta del hdb seleccionado (estado interno)
        self._ruta_hdb = None

    # ── HELPERS DE CONTRASENA ────────────────────────────────
    def _toggle_campo(self, campo, boton):
        if campo.cget("show") == "*":
            campo.configure(show="")
            boton.configure(text="Ocultar")
        else:
            campo.configure(show="*")
            boton.configure(text="Mostrar")

    # ── SELECCION ARCHIVO HDB ────────────────────────────────
    def _sel_hdb(self):
        r = filedialog.askopenfilename(
            title="Seleccionar backup de HuellaDoc",
            filetypes=[("HuellaDoc Backup", "*.hdb"), ("Todos", "*.*")])
        if r:
            self._ruta_hdb = r
            self.lbl_arch_hdb.configure(
                text=f"OK  {os.path.basename(r)}", fg=COLOR_EXITO)

    # ── ESTADO DE LA DATABASE ────────────────────────────────
    def _actualizar_estado_db(self):
        try:
            from database import BaseDatosHuellas
            from utils import obtener_ruta_database
            db   = BaseDatosHuellas()
            total = db.total_registros()
            ruta  = obtener_ruta_database()
            tam   = os.path.getsize(ruta) if os.path.isfile(ruta) else 0
            self.lbl_estado_db.configure(fg=COLOR_TEXTO, text=(
                f"  Total de registros : {total}" + chr(10) +
                f"  Tamano del archivo : {tam:,} bytes  ({tam/1024:.1f} KB)" + chr(10) +
                f"  Ubicacion          : {ruta}"))
        except Exception as e:
            self.lbl_estado_db.configure(fg=COLOR_PELIGRO, text=f"  Error: {e}")

    # ── HILO: EXPORTAR DATABASE ──────────────────────────────
    def _run_exportar_db(self):
        if self.proceso_en_curso:
            messagebox.showwarning("Espere", "Hay un proceso en curso."); return

        pwd  = self.campo_pass_exp.get()
        pwd2 = self.campo_pass_exp_confirm.get()

        if len(pwd) < 4:
            messagebox.showerror("Error", "La contrasena debe tener al menos 4 caracteres."); return
        if pwd != pwd2:
            messagebox.showerror("Error", "Las contrasenas no coinciden."); return

        ruta_destino = filedialog.asksaveasfilename(
            title="Guardar backup de la database",
            defaultextension=".hdb",
            filetypes=[("HuellaDoc Backup", "*.hdb"), ("Todos", "*.*")],
            initialfile=f"HuellaDoc_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.hdb"
        )
        if not ruta_destino:
            return

        threading.Thread(
            target=self._hilo_exportar_db,
            args=(ruta_destino, pwd),
            daemon=True
        ).start()

    def _hilo_exportar_db(self, ruta_destino, pwd):
        self.proceso_en_curso = True
        self.btn_exportar_db.configure(state="disabled", text="Exportando...")
        try:
            self._clear_log(self.log_exp)
            self._add_log(self.log_exp, "Leyendo database...", "info")
            from database_manager import exportar_database
            from utils import obtener_ruta_database
            ruta_db = obtener_ruta_database()
            self._add_log(self.log_exp, "Cifrando con AES-256...", "info")
            res = exportar_database(ruta_db, ruta_destino, pwd)
            if res.get("exito"):
                self._add_log(self.log_exp, "Exportacion completada.", "ok")
                self._add_log(self.log_exp,
                    "Registros: " + str(res["registros"]) +
                    "  |  Tamano: " + str(res["tamano"]) + " bytes", "dim")
                self.lbl_res_exp.configure(fg=COLOR_EXITO, text=(
                    "  BACKUP EXPORTADO CORRECTAMENTE" + chr(10)*2 +
                    "  Archivo     : " + os.path.basename(ruta_destino) + chr(10) +
                    "  Registros   : " + str(res["registros"]) + chr(10) +
                    "  Tamano      : " + str(res["tamano"]) + " bytes" + chr(10) +
                    "  Cifrado     : " + str(res["metodo"]) + chr(10) +
                    "  Exportado   : " + str(res["exportado"]) + chr(10)*2 +
                    "  Guarda la contrasena en un lugar seguro." + chr(10) +
                    "  Sin ella no podras restaurar el backup."))
                self.campo_pass_exp.delete(0, "end")
                self.campo_pass_exp_confirm.delete(0, "end")
                carpeta = os.path.dirname(ruta_destino)
                if messagebox.askyesno("Backup guardado",
                    "Database exportada correctamente." + chr(10)*2 +
                    "Archivo: " + os.path.basename(ruta_destino) + chr(10) +
                    "Registros: " + str(res["registros"]) + chr(10)*2 +
                    "Abrir carpeta?"):
                    import subprocess
                    subprocess.Popen(["explorer", carpeta])
            else:
                err = res.get("error", "Error desconocido")
                self._add_log(self.log_exp, "Error: " + str(err), "error")
                self.lbl_res_exp.configure(fg=COLOR_PELIGRO,
                    text="  ERROR EN LA EXPORTACION" + chr(10)*2 + "  " + str(err))
        except Exception as e:
            self._add_log(self.log_exp, "Error: " + str(e), "error")
            self.lbl_res_exp.configure(fg=COLOR_PELIGRO, text="  Error: " + str(e))
        finally:
            self.proceso_en_curso = False
            self.btn_exportar_db.configure(state="normal",
                text="Guardar Database (exportar backup)")

    # ── HILO: IMPORTAR DATABASE ──────────────────────────────
    def _run_importar_db(self):
        if self.proceso_en_curso:
            messagebox.showwarning("Espere", "Hay un proceso en curso."); return
        if not self._ruta_hdb:
            messagebox.showerror("Error", "Selecciona primero el archivo .hdb."); return
        pwd = self.campo_pass_imp.get()
        if not pwd:
            messagebox.showerror("Error", "Introduce la contrasena del backup."); return
        modo = self.var_modo_imp.get()
        if modo == "reemplazar":
            if not messagebox.askyesno("Confirmar",
                "ATENCION: Esto REEMPLAZARA completamente la database actual." + chr(10)*2 +
                "Todos los registros existentes seran eliminados" + chr(10) +
                "y sustituidos por los del backup." + chr(10)*2 +
                "Esta accion no se puede deshacer. Continuar?",
                icon="warning"):
                return
        threading.Thread(
            target=self._hilo_importar_db,
            args=(self._ruta_hdb, pwd, modo),
            daemon=True
        ).start()

    def _hilo_importar_db(self, ruta_hdb, pwd, modo):
        self.proceso_en_curso = True
        self.btn_importar_db.configure(state="disabled", text="Importando...")
        try:
            self._clear_log(self.log_imp)
            self._add_log(self.log_imp, "Verificando archivo de backup...", "info")
            from database_manager import importar_database
            from utils import obtener_ruta_database
            ruta_db = obtener_ruta_database()
            self._add_log(self.log_imp, "Descifrando y verificando contrasena...", "info")
            res = importar_database(ruta_hdb, ruta_db, pwd, modo)
            if res.get("exito"):
                self._add_log(self.log_imp, "Importacion completada correctamente.", "ok")
                self._add_log(self.log_imp,
                    "Importados: " + str(res["registros_importados"]) +
                    "  |  Total: " + str(res["registros_totales"]), "dim")
                modo_txt = "Fusion" if res["modo"] == "fusionar" else "Reemplazo completo"
                self.lbl_res_imp.configure(fg=COLOR_EXITO, text=(
                    "  DATABASE IMPORTADA CORRECTAMENTE" + chr(10)*2 +
                    "  Registros importados : " + str(res["registros_importados"]) + chr(10) +
                    "  Registros en total   : " + str(res["registros_totales"]) + chr(10) +
                    "  Modo                 : " + modo_txt + chr(10) +
                    "  Backup del           : " + str(res["exportado"]) + chr(10)*2 +
                    "  Los registros ya estan disponibles en el programa."))
                self.campo_pass_imp.delete(0, "end")
                self._ruta_hdb = None
                self.lbl_arch_hdb.configure(
                    text="Ningun archivo seleccionado", fg=COLOR_TEXTO_DIM)
                self._actualizar_estado_db()
                messagebox.showinfo("Importacion exitosa",
                    "Database restaurada correctamente." + chr(10)*2 +
                    "Registros importados: " + str(res["registros_importados"]) + chr(10) +
                    "Total de registros: " + str(res["registros_totales"]))
            else:
                err = res.get("error", "Error desconocido")
                self._add_log(self.log_imp, "Error: " + str(err), "error")
                self.lbl_res_imp.configure(fg=COLOR_PELIGRO,
                    text="  ERROR EN LA IMPORTACION" + chr(10)*2 + "  " + str(err))
        except Exception as e:
            self._add_log(self.log_imp, "Error: " + str(e), "error")
            self.lbl_res_imp.configure(fg=COLOR_PELIGRO, text="  Error: " + str(e))
        finally:
            self.proceso_en_curso = False
            self.btn_importar_db.configure(state="normal",
                text="Importar Database (restaurar backup)")

    def ejecutar(self):
        self.ventana.mainloop()
