# ============================================================
# HUELLA DE DOCUMENTO - Lanzador PowerShell
# ============================================================

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

$dirBase = Split-Path -Parent $MyInvocation.MyCommand.Path
$Host.UI.RawUI.WindowTitle = "Administrador: Analizador de Huellas de Documentos"
Clear-Host

Write-Host ""
Write-Host " ================================================" -ForegroundColor Cyan
Write-Host "   ANALIZADOR DE HUELLAS DE DOCUMENTOS"          -ForegroundColor White
Write-Host "   Sistema de Fingerprinting Forense v1.0"       -ForegroundColor Gray
Write-Host " ================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host " Iniciando sistema..." -ForegroundColor Gray
Write-Host ""

# ----------------------------------------------------------
# PASO 1: Buscar / Instalar Python
# ----------------------------------------------------------
Write-Host " [1/6] Comprobando instalacion de Python..." -ForegroundColor Yellow

$pythonCmd = $null
foreach ($cmd in @("python", "python3", "py")) {
    try {
        $ver = & $cmd --version 2>&1
        if ($LASTEXITCODE -eq 0) { $pythonCmd = $cmd; Write-Host "       Python encontrado: $ver" -ForegroundColor Green; break }
    } catch {}
}

if ($null -eq $pythonCmd) {
    Write-Host "       Python no encontrado. Instalando automaticamente..." -ForegroundColor Yellow
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if ($winget) {
        winget install --id Python.Python.3.12 -e --silent --accept-source-agreements --accept-package-agreements
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" +
                    [System.Environment]::GetEnvironmentVariable("Path","User")
        foreach ($cmd in @("python","python3","py")) {
            try { $ver = & $cmd --version 2>&1; if ($LASTEXITCODE -eq 0) { $pythonCmd = $cmd; break } } catch {}
        }
    }
    if ($null -eq $pythonCmd) {
        Write-Host " [ERROR] No se pudo instalar Python." -ForegroundColor Red
        Write-Host "   Ve a https://www.python.org/downloads/ e instala Python 3 marcando 'Add Python to PATH'" -ForegroundColor White
        Read-Host "   Pulsa INTRO para salir"; exit 1
    }
    Write-Host "       Python instalado correctamente." -ForegroundColor Green
}

# ----------------------------------------------------------
# PASO 2: Instalar Poppler (necesario para pdf2image)
# ----------------------------------------------------------
Write-Host " [2/6] Comprobando Poppler (conversor de PDF)..." -ForegroundColor Yellow

$popplerOk = $false

# Comprobar si pdftoppm ya esta en PATH
$pdftoppm = Get-Command pdftoppm -ErrorAction SilentlyContinue
if ($pdftoppm) {
    Write-Host "       Poppler ya disponible en PATH." -ForegroundColor Green
    $popplerOk = $true
}

# Comprobar si ya lo instalamos antes en la carpeta del proyecto
$popplerDir = Join-Path $dirBase "poppler"
$popplerBin = Join-Path $popplerDir "Library\bin"
if (-Not $popplerOk -and (Test-Path (Join-Path $popplerBin "pdftoppm.exe"))) {
    $env:Path = $popplerBin + ";" + $env:Path
    Write-Host "       Poppler encontrado en carpeta del proyecto." -ForegroundColor Green
    $popplerOk = $true
}

if (-Not $popplerOk) {
    Write-Host "       Poppler no encontrado. Instalando automaticamente..." -ForegroundColor Yellow

    # Intentar con winget primero
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if ($winget) {
        Write-Host "       Instalando Poppler via winget..." -ForegroundColor Gray
        winget install --id ossia.poppler -e --silent --accept-source-agreements --accept-package-agreements 2>&1 | Out-Null
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" +
                    [System.Environment]::GetEnvironmentVariable("Path","User")
        $pdftoppm = Get-Command pdftoppm -ErrorAction SilentlyContinue
        if ($pdftoppm) { $popplerOk = $true; Write-Host "       Poppler instalado via winget." -ForegroundColor Green }
    }

    # Si winget no funciono, descargar manualmente el zip de Poppler
    if (-Not $popplerOk) {
        Write-Host "       Descargando Poppler manualmente..." -ForegroundColor Gray
        $popplerZip = Join-Path $dirBase "poppler_temp.zip"
        $popplerUrl = "https://github.com/oschwartz10612/poppler-windows/releases/download/v24.02.0-0/Release-24.02.0-0.zip"

        try {
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            Invoke-WebRequest -Uri $popplerUrl -OutFile $popplerZip -UseBasicParsing
            Write-Host "       Extrayendo Poppler..." -ForegroundColor Gray
            Expand-Archive -Path $popplerZip -DestinationPath $popplerDir -Force
            Remove-Item $popplerZip -Force

            # Buscar la carpeta bin dentro del zip extraido
            $binEncontrado = Get-ChildItem -Path $popplerDir -Recurse -Filter "pdftoppm.exe" | Select-Object -First 1
            if ($binEncontrado) {
                $binDir = $binEncontrado.DirectoryName
                $env:Path = $binDir + ";" + $env:Path
                # Guardar ruta para proximas ejecuciones
                "$binDir" | Out-File (Join-Path $popplerDir "bin_path.txt") -Encoding utf8
                $popplerOk = $true
                Write-Host "       Poppler instalado correctamente en: $binDir" -ForegroundColor Green
            }
        } catch {
            Write-Host "       [AVISO] No se pudo descargar Poppler: $_" -ForegroundColor Yellow
        }
    }

    if (-Not $popplerOk) {
        Write-Host ""
        Write-Host " [ERROR] No se pudo instalar Poppler automaticamente." -ForegroundColor Red
        Write-Host "   Instala Poppler manualmente:" -ForegroundColor Yellow
        Write-Host "   1. Ve a: https://github.com/oschwartz10612/poppler-windows/releases" -ForegroundColor White
        Write-Host "   2. Descarga el ZIP mas reciente y extrae la carpeta 'bin'" -ForegroundColor White
        Write-Host "   3. Agrega esa carpeta al PATH del sistema" -ForegroundColor White
        Write-Host ""
        Read-Host "   Pulsa INTRO para salir"; exit 1
    }
}

# Guardar ruta de poppler en bin para usarla desde Python si hace falta
$popplerBinFinal = $null
$binEncontrado = Get-ChildItem -Path $popplerDir -Recurse -Filter "pdftoppm.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($binEncontrado) { $popplerBinFinal = $binEncontrado.DirectoryName }
if (-not $popplerBinFinal) {
    $pdftoppmCmd = Get-Command pdftoppm -ErrorAction SilentlyContinue
    if ($pdftoppmCmd) { $popplerBinFinal = Split-Path $pdftoppmCmd.Source }
}
if ($popplerBinFinal) { $env:POPPLER_PATH = $popplerBinFinal }

# ----------------------------------------------------------
# PASO 3: Crear entorno virtual
# ----------------------------------------------------------
Write-Host " [3/6] Preparando entorno virtual..." -ForegroundColor Yellow

$rutaVenv   = Join-Path $dirBase "venv"
$pythonVenv = Join-Path $rutaVenv "Scripts\python.exe"
$pipVenv    = Join-Path $rutaVenv "Scripts\pip.exe"

if (-Not (Test-Path $rutaVenv)) {
    Write-Host "       Creando entorno virtual..." -ForegroundColor Gray
    & $pythonCmd -m venv $rutaVenv
    if ($LASTEXITCODE -ne 0) {
        Write-Host " [ERROR] No se pudo crear el entorno virtual." -ForegroundColor Red
        Read-Host "Pulsa INTRO para salir"; exit 1
    }
    Write-Host "       Entorno virtual creado." -ForegroundColor Green
} else {
    Write-Host "       Entorno virtual existente. Reutilizando..." -ForegroundColor Green
}

# ----------------------------------------------------------
# PASO 4: Instalar dependencias Python
# ----------------------------------------------------------
Write-Host " [4/6] Comprobando dependencias Python..." -ForegroundColor Yellow

$archivoControl = Join-Path $rutaVenv "deps_instaladas.flag"

if (-Not (Test-Path $archivoControl)) {
    Write-Host "       Instalando dependencias (puede tardar unos minutos)..." -ForegroundColor Gray
    & $pythonVenv -m pip install --upgrade pip --quiet

    $dependencias = @(
        "customtkinter",
        "opencv-python",
        "pillow",
        "numpy",
        "PyPDF2",
        "PyMuPDF",
        "pdf2image",
        "scipy"
    )

    foreach ($dep in $dependencias) {
        Write-Host "       Instalando: $dep" -ForegroundColor Gray
        & $pipVenv install $dep --quiet
        if ($LASTEXITCODE -ne 0) {
            Write-Host "       [AVISO] No se pudo instalar: $dep" -ForegroundColor Yellow
        }
    }

    "instalado" | Out-File -FilePath $archivoControl -Encoding utf8
    Write-Host "       Dependencias instaladas correctamente." -ForegroundColor Green
} else {
    Write-Host "       Dependencias ya instaladas." -ForegroundColor Green
}

# ----------------------------------------------------------
# PASO 5: Preparar directorios y base de datos
# ----------------------------------------------------------
Write-Host " [5/6] Preparando estructura de directorios..." -ForegroundColor Yellow

$dirDocuments = Join-Path $dirBase "documents"
if (-Not (Test-Path $dirDocuments)) {
    New-Item -ItemType Directory -Path $dirDocuments | Out-Null
    Write-Host "       Directorio 'documents' creado." -ForegroundColor Gray
}

$dbPath = Join-Path $dirBase "database.json"
if (-Not (Test-Path $dbPath)) {
    "{}" | Out-File -FilePath $dbPath -Encoding utf8
    Write-Host "       Base de datos inicializada." -ForegroundColor Gray
}

Write-Host "       Directorios listos." -ForegroundColor Green

# ----------------------------------------------------------
# PASO 6: Ejecutar la aplicacion
# ----------------------------------------------------------
Write-Host " [6/6] Iniciando aplicacion..." -ForegroundColor Yellow
Write-Host ""

$mainPy = Join-Path $dirBase "main.py"
if (-Not (Test-Path $mainPy)) {
    Write-Host " [ERROR] No se encontro main.py en: $dirBase" -ForegroundColor Red
    Read-Host "Pulsa INTRO para salir"; exit 1
}

$env:HUELLA_DIR_BASE = $dirBase
& $pythonVenv $mainPy

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host " [ERROR] La aplicacion termino con errores. Codigo: $LASTEXITCODE" -ForegroundColor Red
    Read-Host "Pulsa INTRO para salir"; exit 1
}
