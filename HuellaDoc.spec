# -*- mode: python ; coding: utf-8 -*-
# HuellaDoc.spec — STACK0VERKILL
# Modo onedir: abre instantaneamente (no descomprime cada vez)

from PyInstaller.utils.hooks import collect_all

ctk_datas, ctk_binaries, ctk_hiddenimports = collect_all('customtkinter')

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=ctk_binaries,
    datas=[
        ('database.json',   '.'),
        ('gui.py',          '.'),
        ('utils.py',        '.'),
        ('database.py',     '.'),
        ('watermark.py',    '.'),
        ('detector.py',     '.'),
        ('metadata.py',     '.'),
        ('utils_poppler.py','.'),
        ('proteccion.py',   '.'),
    ] + ctk_datas,
    hiddenimports=[
        'customtkinter',
        'tkinter', 'tkinter.filedialog', 'tkinter.messagebox', 'tkinter.ttk',
        'PIL', 'PIL.Image', 'PIL.ImageTk', 'PIL.ExifTags',
        'numpy', 'cv2',
        'PyPDF2', 'pypdf',
        'pdf2image', 'pdf2image.pdf2image',
        'scipy', 'scipy.signal',
        'gui', 'utils', 'database', 'watermark', 'detector', 'metadata',
        'utils_poppler',
        'proteccion',
        'fitz',
    ] + ctk_hiddenimports,
    excludes=['matplotlib', 'pandas', 'IPython', 'jupyter'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],                   # <-- vacio en onedir (no incluye binaries/datas aqui)
    exclude_binaries=True,# <-- clave para onedir
    name='HuellaDoc',
    debug=False,
    strip=False,
    upx=True,
    console=False,
    icon=None,
)

# COLLECT agrupa exe + librerias en una carpeta dist/HuellaDoc/
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='HuellaDoc',
)
