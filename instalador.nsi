; ============================================================
; HuellaDoc - Script NSIS para instalador profesional
; Desarrollado por STACK0VERKILL
; ============================================================

Unicode True

; --- Informacion del programa ---
!define APPNAME        "HuellaDoc"
!define APPVERSION     "2.0"
!define PUBLISHER      "STACK0VERKILL"
!define APPEXE         "HuellaDoc.exe"
!define INSTALLEREXE   "HuellaDoc_Instalador_v2.0.exe"
!define REGKEY         "Software\${PUBLISHER}\${APPNAME}"
!define UNINSTKEY      "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
!define DESCRIPTION    "Sistema de Fingerprinting Forense para documentos"

; --- Configuracion general ---
Name                   "${APPNAME} v${APPVERSION}"
OutFile                "${INSTALLEREXE}"
InstallDir             "$PROGRAMFILES64\${APPNAME}"
InstallDirRegKey       HKLM "${REGKEY}" "InstallDir"
RequestExecutionLevel  admin
SetCompressor          /SOLID lzma
BrandingText           "by ${PUBLISHER}"

; --- Includes NSIS ---
!include "MUI2.nsh"
!include "LogicLib.nsh"

; --- Apariencia del instalador ---
!define MUI_ABORTWARNING
!define MUI_HEADERIMAGE
!define MUI_BGCOLOR                      "0D1117"
!define MUI_TEXTCOLOR                    "E6EDF3"

!define MUI_WELCOMEPAGE_TITLE            "Bienvenido a HuellaDoc v${APPVERSION}"
!define MUI_WELCOMEPAGE_TEXT             "Este asistente instalara HuellaDoc en tu equipo.$\r$\n$\r$\nSistema de Fingerprinting Forense para detectar y gestionar marcas invisibles en documentos PDF e imagenes.$\r$\n$\r$\nDesarrollado por STACK0VERKILL.$\r$\n$\r$\nHaz clic en Siguiente para continuar."

!define MUI_FINISHPAGE_TITLE             "Instalacion completada"
!define MUI_FINISHPAGE_TEXT              "HuellaDoc v${APPVERSION} ha sido instalado correctamente.$\r$\n$\r$\nHaz clic en Finalizar para cerrar el asistente."
!define MUI_FINISHPAGE_RUN               "$INSTDIR\${APPEXE}"
!define MUI_FINISHPAGE_RUN_TEXT          "Ejecutar HuellaDoc ahora"
!define MUI_FINISHPAGE_SHOWREADME        ""
!define MUI_FINISHPAGE_SHOWREADME_NOTCHECKED

; --- Paginas del instalador ---
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE            "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; --- Paginas del desinstalador ---
!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; --- Idioma ---
!insertmacro MUI_LANGUAGE "Spanish"

; ============================================================
; SECCION: Instalar el programa
; ============================================================
Section "HuellaDoc (requerido)" SecMain
    SectionIn RO   ; No se puede desmarcar

    SetOutPath "$INSTDIR"

    ; Copiar base de datos inicial
    File "database.json"

    ; Copiar toda la carpeta compilada (exe + librerias)
    ; El modo onedir genera dist\HuellaDoc\ con todo dentro
    File /r "dist\HuellaDoc\*.*"

    ; Copiar Poppler - buscar en subcarpetas (poppler-X.X.X)
    IfFileExists "poppler\*.*" 0 +4
        SetOutPath "$INSTDIR\poppler"
        File /nonfatal /r "poppler\*.*"
        SetOutPath "$INSTDIR"

    ; Crear carpeta documents para los archivos generados
    CreateDirectory "$INSTDIR\documents"

    ; Guardar ruta de instalacion en el registro
    WriteRegStr HKLM "${REGKEY}" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "${REGKEY}" "Version"    "${APPVERSION}"
    WriteRegStr HKLM "${REGKEY}" "Publisher"  "${PUBLISHER}"

    ; Crear entrada en Agregar/Quitar programas
    WriteRegStr   HKLM "${UNINSTKEY}" "DisplayName"          "${APPNAME} v${APPVERSION}"
    WriteRegStr   HKLM "${UNINSTKEY}" "DisplayVersion"       "${APPVERSION}"
    WriteRegStr   HKLM "${UNINSTKEY}" "Publisher"            "${PUBLISHER}"
    WriteRegStr   HKLM "${UNINSTKEY}" "InstallLocation"      "$INSTDIR"
    WriteRegStr   HKLM "${UNINSTKEY}" "UninstallString"      "$INSTDIR\Desinstalar.exe"
    WriteRegStr   HKLM "${UNINSTKEY}" "DisplayIcon"          "$INSTDIR\${APPEXE}"
    WriteRegStr   HKLM "${UNINSTKEY}" "Comments"             "${DESCRIPTION}"
    WriteRegDWORD HKLM "${UNINSTKEY}" "NoModify"             1
    WriteRegDWORD HKLM "${UNINSTKEY}" "NoRepair"             1

    ; Crear el desinstalador
    WriteUninstaller "$INSTDIR\Desinstalar.exe"

    ; Acceso directo en Menu Inicio
    CreateDirectory "$SMPROGRAMS\${APPNAME}"
    CreateShortcut  "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" \
                    "$INSTDIR\${APPEXE}" "" "$INSTDIR\${APPEXE}" 0
    CreateShortcut  "$SMPROGRAMS\${APPNAME}\Desinstalar ${APPNAME}.lnk" \
                    "$INSTDIR\Desinstalar.exe"

SectionEnd

; ============================================================
; SECCION OPCIONAL: Acceso directo en el escritorio
; ============================================================
Section "Acceso directo en el escritorio" SecDesktop
    CreateShortcut "$DESKTOP\${APPNAME}.lnk" \
                   "$INSTDIR\${APPEXE}" "" "$INSTDIR\${APPEXE}" 0
SectionEnd

; ============================================================
; DESCRIPCIONES de las secciones (tooltip al pasar el raton)
; ============================================================
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecMain}    "Instala HuellaDoc y todos sus componentes. Requerido."
    !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} "Crea un acceso directo en el escritorio de Windows."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; ============================================================
; SECCION: Desinstalar
; ============================================================
Section "Uninstall"

    ; Borrar archivos del programa
    Delete "$INSTDIR\${APPEXE}"
    Delete "$INSTDIR\database.json"
    Delete "$INSTDIR\Desinstalar.exe"
    ; Borrar librerias del modo onedir
    RMDir /r "$INSTDIR\_internal"

    ; Borrar carpeta poppler si fue instalada
    RMDir /r "$INSTDIR\poppler"

    ; Preguntar si borrar documentos generados
    MessageBox MB_YESNO "¿Deseas borrar tambien los documentos generados por HuellaDoc?$\r$\n(carpeta documents con los PDFs marcados y archivos TXT)" \
        IDNO +2
    RMDir /r "$INSTDIR\documents"

    ; Borrar carpeta de instalacion si queda vacia
    RMDir "$INSTDIR"

    ; Borrar accesos directos
    Delete "$DESKTOP\${APPNAME}.lnk"
    Delete "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk"
    Delete "$SMPROGRAMS\${APPNAME}\Desinstalar ${APPNAME}.lnk"
    RMDir  "$SMPROGRAMS\${APPNAME}"

    ; Borrar entradas del registro
    DeleteRegKey HKLM "${UNINSTKEY}"
    DeleteRegKey HKLM "${REGKEY}"

    MessageBox MB_ICONINFORMATION "HuellaDoc ha sido desinstalado correctamente."

SectionEnd
