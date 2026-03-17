# HuellaDoc
Desarrollado por STACK0VERKILL · v2.2 HuellaDoc es una aplicación de escritorio para Windows que permite marcar, rastrear y proteger documentos mediante técnicas de fingerprinting invisible. Está diseñada para identificar quién filtró un documento, verificar si fue modificado y protegerlo con cifrado robusto.


<img width="1920" height="1080" alt="Captura de pantalla (24)" src="https://github.com/user-attachments/assets/2b5f0740-cd0b-45b2-ad13-ba0299c484d7" />
<img width="1920" height="1080" alt="Captura de pantalla (23)" src="https://github.com/user-attachments/assets/cc40db00-d873-4f00-ba68-8b44560044ae" />


  

¿Qué es HuellaDoc?
HuellaDoc es una herramienta de análisis forense documental que combina watermarking esteganográfico, hashing criptográfico y cifrado de archivos en una interfaz gráfica unificada. Permite al usuario:
Insertar una huella invisible (marca de agua a nivel de píxel) en PDFs e imágenes, vinculada a la identidad de un destinatario concreto.
Detectar y decodificar esa huella en cualquier copia del documento, incluso si ha sido impresa y reescaneada.
Analizar y limpiar los metadatos embebidos en el archivo.
Verificar la integridad del documento comparando hashes SHA-256 contra los registros de la base de datos.
Proteger PDFs con cifrado AES-256 mediante contraseña.
Todo queda registrado en una base de datos local (`database.json`) que actúa como libro de registro forense.
---
Funciones del programa
1. Generar Huella (Watermark Invisible)
Inserta una marca imperceptible a simple vista en el documento, codificada a nivel de píxel mediante bloques de 5×5 píxeles con dos tonos de gris muy próximos al blanco (valores 180 y 210 en escala RGB). El proceso es el siguiente:
Se genera una identidad completa para el destinatario: ID único (`DOC-XXXXX`), número de serie de 6 dígitos y hash SHA-256 derivado del nombre + ID + serie.
La huella se codifica como una secuencia de 64 bits distribuida en 4 repeticiones a lo largo del documento para mayor robustez frente a compresión o reescalado.
Para PDFs: el documento se convierte a imágenes a 200 DPI, se marca cada página y se reensambla como PDF.
Para imágenes: se procesa directamente y se guarda en formato PNG.
El resultado se guarda automáticamente en la carpeta `documents/` y se registra en la base de datos junto con un snapshot de integridad (hash SHA-256 del archivo completo, metadatos y tamaño).
El documento generado puede guardarse en la ubicación que elija el usuario.
2. Analizar / Escanear Huella
Permite identificar al destinatario original de cualquier copia de un documento marcado:
Carga el documento (PDF o imagen) y extrae la secuencia de bits de la huella usando votación por mayoría entre las 4 repeticiones de la marca, siendo tolerante a variaciones por compresión o conversión.
Reconstruye el hash de 16 caracteres hexadecimales y lo busca en la base de datos local.
Devuelve el nombre del destinatario, el ID único, el número de serie, el hash y la fecha de registro.
Si la huella existe pero no está en la base de datos, lo informa diferenciándolo de un documento sin marca.
El resultado puede visualizarse en una ventana emergente interactiva con botón de copia individual por campo o copia total del informe.
El análisis puede exportarse como archivo TXT, guardando también una copia del documento analizado en una carpeta con su nombre.
3. Metadatos
Permite inspeccionar y limpiar los metadatos técnicos de cualquier PDF o imagen:
Ver metadatos: muestra título, autor, asunto, creador, productor, fechas de creación y modificación, palabras clave y campos extra no estándar (PDFs); en imágenes muestra formato, modo de color, dimensiones y datos EXIF completos.
Calcula y muestra el hash SHA-256 del archivo como referencia de identidad.
Borrar metadatos: genera una copia limpia del documento sin ningún metadato embebido, sin modificar el archivo original. Muestra los hashes del archivo original y del archivo limpio para comparación.
El documento resultante puede guardarse en cualquier ubicación elegida por el usuario.
4. Integridad
Permite verificar si un documento ha sido modificado desde que fue generado con HuellaDoc:
Compara el hash SHA-256 actual del archivo con el hash registrado en el momento de la generación.
Si el hash coincide, confirma que el documento no ha sido alterado.
Si el hash difiere, detalla los cambios detectados: campos de metadatos eliminados, añadidos o modificados, y variaciones en el tamaño del archivo en bytes.
Requiere el ID del documento (formato `DOC-XXXXX`), que puede introducirse manualmente o se rellena automáticamente si se usa el botón "Usar mismo documento" tras un análisis previo.
5. Proteger PDF (Cifrado)
Protege documentos PDF con contraseña usando el nivel de cifrado más fuerte disponible en el sistema:
AES-256 (estándar PDF 2.0 / ISO 32000-2) si PyMuPDF está disponible — el mismo nivel que usa la NSA para documentos TOP SECRET.
AES-128 como alternativa si se usa PyPDF2 versión 3.x.
RC4-128 como último recurso en instalaciones antiguas.
Los permisos configurados permiten abrir e imprimir el documento, pero bloquean la copia y modificación del contenido.
Compatible con Adobe Reader, Chrome, Firefox, LibreOffice, Edge, iOS y Android.
También permite quitar la protección de un PDF conociendo su contraseña, generando una copia sin cifrado.
La interfaz informa en tiempo real del nivel de seguridad disponible en la instalación concreta.
6. Guardado de resultados
El documento con huella generado puede guardarse con diálogo de guardado estándar en cualquier ruta del sistema.
Los resultados de análisis se exportan como TXT estructurado, junto con una copia del documento analizado, en una subcarpeta con el nombre del archivo.
Los documentos sin metadatos se guardan igualmente mediante diálogo de guardado.
El programa ofrece abrir automáticamente la carpeta de destino en el Explorador de Windows tras cada guardado.
7. Flujo de trabajo integrado (Usar mismo documento)
El botón "Usar mismo documento" presente en todas las pestañas permite cargar automáticamente el último documento generado o trabajado, sin necesidad de buscarlo manualmente. Si se pasa a la pestaña de Integridad, también rellena automáticamente el campo del ID si se realizó un análisis previo.
8. Base de datos local
Todos los registros se almacenan en `database.json`, un archivo JSON local que incluye:
Nombre del destinatario, ID único, número de serie, hash de la huella y timestamp de generación.
Hash SHA-256 del archivo completo en el momento de la generación.
Snapshot de metadatos y tamaño del archivo para comparación de integridad futura.
La base de datos se ubica en la carpeta de instalación o, si no hay permisos de escritura (por ejemplo, en `C:\\Program Files`), se redirige automáticamente a `%APPDATA%\\HuellaDoc`.
9. Registro de actividad en tiempo real
Cada pestaña dispone de un panel de log con marcas de tiempo que registra cada paso del proceso (carga, inserción, análisis, guardado, errores), con codificación por colores según el tipo de evento.
10. Desinstalación integrada
El pie de la ventana incluye un botón discreto de desinstalación que lanza el desinstalador oficial de NSIS o, si no se encuentra, abre el panel de "Agregar y quitar programas" de Windows.
---
Para qué está diseñado
HuellaDoc está orientado a tres casos de uso principales:
Control de filtraciones (DLP): Cuando se distribuye un documento confidencial a varios destinatarios, cada copia puede llevar una huella única. Si el documento se filtra, el análisis de la copia filtrada identifica inmediatamente quién la recibió.
Auditoría y cadena de custodia: El registro de generación (quién recibió qué y cuándo) y la verificación de integridad (si el documento fue alterado) conforman una trazabilidad completa del ciclo de vida del documento.
Protección activa: El cifrado AES-256 impide el acceso no autorizado a los PDFs, y la limpieza de metadatos evita la exposición involuntaria de información del autor, software utilizado o historial de edición.
---
Perfil de usuario
HuellaDoc está pensado para:
Profesionales jurídicos y notariales que necesitan acreditar la autenticidad e integridad de documentos.
Departamentos de seguridad corporativa e inteligencia competitiva que gestionan documentos confidenciales o bajo NDA.
Investigadores y periodistas que trabajan con fuentes y necesitan controlar la distribución de documentación sensible.
Auditores y peritos informáticos forenses que deben analizar si un documento ha sido manipulado.
Equipos de IT y CISO que implementan políticas de prevención de pérdida de datos (DLP).
No requiere conocimientos técnicos avanzados: la interfaz guía al usuario paso a paso mediante pestañas numeradas y registros de actividad en tiempo real.
---
Requisitos técnicos
Sistema operativo: Windows 10 / 11 (64 bits)
Instalación: Instalador NSIS incluido (`.exe`). No requiere Python ni dependencias externas; todo está empaquetado con PyInstaller.
Formatos soportados: PDF, PNG, JPG/JPEG, BMP, TIFF
Dependencias incluidas en el instalador: Pillow, pdf2image, numpy, PyMuPDF (fitz), PyPDF2/pypdf, Poppler (para conversión PDF), customtkinter
---
Arquitectura del código
Módulo	Función
`main.py`	Punto de entrada; resolución de rutas de instalación (exe / registro / variable de entorno)
`gui.py`	Interfaz gráfica completa con tkinter / customtkinter; 5 pestañas + cabecera + pie
`watermark.py`	Inserción de la huella invisible en imágenes y PDFs mediante bloques de píxeles
`detector.py`	Extracción y decodificación de la huella; votación por mayoría entre repeticiones
`metadata.py`	Lectura de metadatos PDF/EXIF, limpieza, hashing y verificación de integridad
`proteccion.py`	Cifrado y descifrado AES-256 / AES-128 / RC4-128 de PDFs
`database.py`	CRUD sobre `database.json`; búsqueda por hash, ID o nombre
`utils.py`	Generación de identidades, conversión hash↔bits, gestión de rutas del sistema
`utils\_poppler.py`	Localización y configuración de Poppler para conversión PDF→imagen
---
Licencia
Consulta el archivo `LICENSE.txt` incluido en el repositorio.
---
STACK0VERKILL — Sistema de Fingerprinting Forense v2.2
