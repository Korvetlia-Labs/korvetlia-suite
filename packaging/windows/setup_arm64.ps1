# Korvetlia Suite - preparacao de dependencias nativas para Windows ARM64.
#
# Kivy nao publica wheels win_arm64 (nem kivy_deps.*). Este script compila o
# Kivy 2.3.2 a partir do sdist oficial usando:
#   - SDL2/SDL2_ttf/SDL2_image/SDL2_mixer/GLEW compilados para ARM64 via vcpkg
#   - GStreamer MSVC ARM64 oficial (gstreamer.freedesktop.org, 1.28.0)
#   - pkgconf para resolver os .pc do GStreamer
# Nenhum binario x64 e usado como ARM64; tudo e compilado/instalado para arm64.
#
# Uso: pwsh -File packaging/windows/setup_arm64.ps1
# Requer: runner windows-11-arm (VS 2022 com ferramentas ARM64 + vcpkg).

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$GstVersion = "1.28.0"
$KivyVersion = "2.3.2"
$Triplet = "arm64-windows"

$root = Join-Path $env:RUNNER_TEMP "korvetlia-win-arm64"
New-Item -ItemType Directory -Force -Path $root | Out-Null
$root = (Resolve-Path $root).Path

function Step([string]$name) {
    Write-Host ""
    Write-Host "==> $name"
}

function Fail([string]$message) {
    Write-Error $message
    exit 1
}

# ---------------------------------------------------------------------------
Step "Localizando vcpkg"
$vcpkgRoot = $env:VCPKG_INSTALLATION_ROOT
if (-not $vcpkgRoot) { $vcpkgRoot = "C:\vcpkg" }
$vcpkgExe = Join-Path $vcpkgRoot "vcpkg.exe"
if (-not (Test-Path $vcpkgExe)) { Fail "vcpkg.exe nao encontrado em $vcpkgRoot" }
$installed = Join-Path $vcpkgRoot "installed\$Triplet"

# ---------------------------------------------------------------------------
Step "vcpkg: SDL2 + SDL2_ttf + SDL2_image + SDL2_mixer + GLEW + pkgconf ($Triplet)"
# Host x64: as ferramentas de build do vcpkg rodam em emulacao no Windows ARM64.
$env:VCPKG_DEFAULT_HOST_TRIPLET = "x64-windows"
& $vcpkgExe install sdl2 sdl2-ttf "sdl2-image[libjpeg-turbo,libwebp]" `
    "sdl2-mixer[mpg123,opusfile,libflac]" glew pkgconf `
    --triplet $Triplet --clean-after-build
if ($LASTEXITCODE -ne 0) { Fail "vcpkg install falhou ($LASTEXITCODE)" }
if (-not (Test-Path (Join-Path $installed "lib"))) { Fail "vcpkg nao gerou $installed\lib" }

# ---------------------------------------------------------------------------
Step "GStreamer $GstVersion ARM64 (MSVC oficial)"
$gstBase = "https://gstreamer.freedesktop.org/data/pkg/windows/$GstVersion/msvc"
$gstExeName = "gstreamer-1.0-msvc-arm64-$GstVersion.exe"
$gstDl = Join-Path $root $gstExeName
if (-not (Test-Path $gstDl)) {
    curl.exe -L --retry 3 --fail -o $gstDl "$gstBase/$gstExeName"
    if ($LASTEXITCODE -ne 0) { Fail "download do GStreamer falhou" }
}
$shaResponse = Invoke-WebRequest -Uri "$gstBase/$gstExeName.sha256sum" -UseBasicParsing
# PS 5.1 pode devolver Content como byte[]; decodifica antes de parsear.
$shaText = if ($shaResponse.Content -is [byte[]]) {
    [System.Text.Encoding]::ASCII.GetString($shaResponse.Content)
} else {
    [string]$shaResponse.Content
}
$expected = ([regex]::Match($shaText, '[0-9a-fA-F]{64}')).Value.ToLower()
if (-not $expected) { Fail "sha256sum do GStreamer ilegivel: $shaText" }
$actual = (Get-FileHash $gstDl -Algorithm SHA256).Hash.ToLower()
if ($expected -ne $actual) { Fail "SHA256 do GStreamer nao confere (esperado $expected, obtido $actual)" }
Write-Host "SHA256 OK: $actual"

$gstRoot = "C:\gstreamer"
if (-not (Test-Path (Join-Path $gstRoot "bin\gst-inspect-1.0.exe"))) {
    # Instalador oficial do GStreamer = Inno Setup (verificado: PE32 x86,
    # "Inno Setup Setup Data 6.7.0"). /S nao e valido no Inno; usar
    # /VERYSILENT e /DIR (com aspas para o path).
    $innoArgs = @(
        "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-",
        "/DIR=`"$gstRoot`""
    )
    $p = Start-Process -FilePath $gstDl -ArgumentList $innoArgs -Wait -PassThru
    if ($p.ExitCode -ne 0) { Fail "instalador do GStreamer retornou $($p.ExitCode)" }
}
if (-not (Test-Path (Join-Path $gstRoot "bin\gst-inspect-1.0.exe"))) {
    Fail "GStreamer ARM64 nao encontrado em $gstRoot apos a instalacao"
}
$gstPluginSrc = Join-Path $gstRoot "lib\gstreamer-1.0"
# Diagnostico: onde estao as DLLs de plugin nesta instalacao? O layout do
# GStreamer MSVC pode variar (lib\gstreamer-1.0, libexec, bin).
Write-Host "DLLs gst* encontradas na instalacao:"
$candidatos = Get-ChildItem -Path $gstRoot -Recurse -Filter "gst*.dll" -File |
    Group-Object DirectoryName | Sort-Object Count -Descending
$candidatos | ForEach-Object { Write-Host "  $($_.Count) em $($_.Name)" }
& (Join-Path $gstRoot "bin\gst-inspect-1.0.exe") --version 2>&1 | Select-Object -First 2
& (Join-Path $gstRoot "bin\gst-inspect-1.0.exe") --plugins 2>&1 | Select-Object -First 5

# Prefere o diretorio canonico de plugins; senao, o diretorio com mais DLLs.
$dllDir = $candidatos | Where-Object { $_.Name -eq $gstPluginSrc } | Select-Object -First 1
if (-not $dllDir) {
    $dllDir = $candidatos | Where-Object { $_.Name -ne (Join-Path $gstRoot "bin") } | Select-Object -First 1
}
if (-not $dllDir) { Fail "nenhum diretorio de DLLs do GStreamer encontrado em $gstRoot" }
$gstPluginSrc = $dllDir.Name
Write-Host "Diretorio de plugins escolhido: $gstPluginSrc ($($dllDir.Count) DLLs)"

# O hook do Kivy faz glob de libgst* e passa TUDO como binario ao PyInstaller;
# no Windows oficial os plugins sao "gst*.dll" (sem prefixo lib) e pode haver
# .pdb/.lib no diretorio, o que quebraria o pefile. Curamos um diretorio
# somente com as DLLs de plugin.
$gstPluginDir = Join-Path $root "gst-plugins"
New-Item -ItemType Directory -Force -Path $gstPluginDir | Out-Null
Get-ChildItem -Path $gstPluginSrc -Filter "*.dll" | Copy-Item -Destination $gstPluginDir -Force
$pluginCount = @(Get-ChildItem -Path $gstPluginDir -Filter "*.dll").Count
if ($pluginCount -eq 0) { Fail "nenhum plugin DLL copiado de $gstPluginSrc" }
Write-Host "Plugins GStreamer curados: $pluginCount DLLs em $gstPluginDir"

# ---------------------------------------------------------------------------
Step "pkg-config (pkgconf)"
$pkgconf = Get-ChildItem -Path $installed -Recurse -Filter "pkgconf.exe" -ErrorAction SilentlyContinue |
    Select-Object -First 1
$binDir = Join-Path $root "bin"
New-Item -ItemType Directory -Force -Path $binDir | Out-Null
if ($pkgconf) {
    Copy-Item $pkgconf.FullName (Join-Path $binDir "pkg-config.exe") -Force
} else {
    Write-Warning "pkgconf.exe nao encontrado no vcpkg; pkg-config pode faltar"
}

$gstPcDir = Join-Path $gstRoot "lib\pkgconfig"
$hasGstPc = Test-Path (Join-Path $gstPcDir "gstreamer-1.0.pc")
Write-Host "GStreamer .pc disponivel: $hasGstPc"

# ---------------------------------------------------------------------------
Step "Variaveis de ambiente da compilacao"
$pythonPrefix = python -c "import sys; print(sys.prefix)"
$pyInclude = Join-Path $pythonPrefix "Include"
$pyLibs = Join-Path $pythonPrefix "libs"

# DLLs nativas do vcpkg tambem no prefixo do Python: o carregador do Windows
# procura dependencias ao lado do python.exe (PATH sozinho nao cobre todos).
$prefixBin = $pythonPrefix
Get-ChildItem -Path (Join-Path $installed "bin") -Filter "*.dll" -ErrorAction SilentlyContinue |
    Copy-Item -Destination $prefixBin -Force

# GLEW: o Kivy procura GL/glew.h e glew32.lib no prefixo do Python
# (mesmo layout dos kivy_deps.*_dev oficiais).
$glewInclude = Join-Path $installed "include\GL"
if (Test-Path $glewInclude) {
    New-Item -ItemType Directory -Force -Path (Join-Path $pyInclude "GL") | Out-Null
    Copy-Item "$glewInclude\*" (Join-Path $pyInclude "GL") -Recurse -Force
} else {
    Write-Warning "include\GL do GLEW nao encontrado"
}
$glewLib = Get-ChildItem -Path (Join-Path $installed "lib") -Filter "glew32.lib" -ErrorAction SilentlyContinue |
    Select-Object -First 1
if ($glewLib) {
    Copy-Item $glewLib.FullName (Join-Path $pyLibs "glew32.lib") -Force
} else {
    Write-Warning "glew32.lib nao encontrado"
}

# Fallback quando o instalador do GStreamer nao trouxe os .pc:
if (-not $hasGstPc) {
    Write-Warning "Sem .pc do GStreamer; copiando headers/libs para o prefixo do Python"
    Copy-Item (Join-Path $gstRoot "include\gstreamer-1.0\*") $pyInclude -Recurse -Force
    Copy-Item (Join-Path $gstRoot "include\glib-2.0\*") $pyInclude -Recurse -Force
    if (Test-Path (Join-Path $gstRoot "lib\glib-2.0\include")) {
        Copy-Item (Join-Path $gstRoot "lib\glib-2.0\include\*") $pyInclude -Recurse -Force
    }
    Get-ChildItem -Path (Join-Path $gstRoot "lib") -Filter "*.lib" |
        Copy-Item -Destination $pyLibs -Force
}

$envLines = @(
    "KORVETLIA_ARM64_ROOT=$root",
    "KIVY_SDL2_PATH=$(Join-Path $installed 'include\SDL2');$(Join-Path $installed 'lib')",
    "GSTREAMER_ROOT=$gstRoot",
    "GST_PLUGIN_PATH=$gstPluginDir",
    "PATH=$binDir;$gstRoot\bin;$(Join-Path $installed 'bin');$env:PATH"
)
if ($hasGstPc) {
    $envLines += "PKG_CONFIG_PATH=$gstPcDir"
}
$envLines += "INCLUDE=$(Join-Path $installed 'include');$env:INCLUDE"
$envLines += "LIB=$(Join-Path $installed 'lib');$env:LIB"
$envLines | Out-File -FilePath $env:GITHUB_ENV -Append -Encoding utf8

# Aplica na sessao atual tambem (uso manual do script).
$env:KIVY_SDL2_PATH = "$(Join-Path $installed 'include\SDL2');$(Join-Path $installed 'lib')"
$env:GSTREAMER_ROOT = $gstRoot
$env:GST_PLUGIN_PATH = $gstPluginDir
if ($hasGstPc) { $env:PKG_CONFIG_PATH = $gstPcDir }
$env:PATH = "$binDir;$gstRoot\bin;$(Join-Path $installed 'bin');$env:PATH"

# ---------------------------------------------------------------------------
Step "Ferramentas de build do Kivy"
python -m pip install "setuptools==69.2.0" "wheel==0.44.0" "packaging>=24,<26" "cython==3.0.11"
if ($LASTEXITCODE -ne 0) { Fail "pip install das ferramentas de build falhou" }

# Dependencias Python de runtime do Kivy (o wheel custom nao resolve deps).
python -m pip install "Kivy-Garden>=0.1.4" docutils pygments requests filetype
if ($LASTEXITCODE -ne 0) { Fail "pip install das dependencias de runtime do Kivy falhou" }

# ---------------------------------------------------------------------------
Step "Baixando o sdist oficial do Kivy $KivyVersion"
$pypi = Invoke-RestMethod -Uri "https://pypi.org/pypi/Kivy/$KivyVersion/json"
$sdist = $pypi.urls | Where-Object { $_.packagetype -eq "sdist" } | Select-Object -First 1
if (-not $sdist) { Fail "sdist do Kivy $KivyVersion nao encontrado no PyPI" }
$sdistPath = Join-Path $root $sdist.filename
if (-not (Test-Path $sdistPath)) {
    curl.exe -L --retry 3 --fail -o $sdistPath $sdist.url
    if ($LASTEXITCODE -ne 0) { Fail "download do sdist do Kivy falhou" }
}
$srcDir = Join-Path $root "Kivy-$KivyVersion"
if (-not (Test-Path (Join-Path $srcDir "setup.py"))) {
    if (Test-Path $srcDir) { Remove-Item -Recurse -Force $srcDir }
    tar -xzf $sdistPath -C $root
    if ($LASTEXITCODE -ne 0) { Fail "extracao do sdist falhou" }
}
if (-not (Test-Path (Join-Path $srcDir "setup.py"))) { Fail "sdist extraido sem setup.py" }

# O pyproject do Kivy exige kivy_deps.* (somente win_amd64) na build isolation.
# Como ja fornecemos SDL2/GStreamer/GLEW ARM64 nativos, removemos essas linhas.
$pyproject = Join-Path $srcDir "pyproject.toml"
(Get-Content $pyproject) | Where-Object { $_ -notmatch "kivy_deps" } |
    Set-Content -Path $pyproject -Encoding utf8

# ---------------------------------------------------------------------------
Step "Compilando o wheel do Kivy para win_arm64"
$wheelhouse = Join-Path $root "wheelhouse"
New-Item -ItemType Directory -Force -Path $wheelhouse | Out-Null
Push-Location $srcDir
try {
    python -m pip wheel --no-build-isolation --no-deps -w $wheelhouse .
    if ($LASTEXITCODE -ne 0) { Fail "build do wheel do Kivy falhou" }
} finally {
    Pop-Location
}

$kivyWheel = Get-ChildItem -Path $wheelhouse -Filter "Kivy-*.whl" | Select-Object -First 1
if (-not $kivyWheel) { Fail "wheel do Kivy nao gerado" }
Write-Host "Wheel gerado: $($kivyWheel.Name)"

Step "Instalando o Kivy ARM64"
python -m pip install --no-deps $kivyWheel.FullName
if ($LASTEXITCODE -ne 0) { Fail "instalacao do Kivy ARM64 falhou" }

Step "Verificando o Kivy ARM64"
python -c "import platform, kivy; print('kivy', kivy.__version__, 'python', platform.machine())"
if ($LASTEXITCODE -ne 0) { Fail "import do Kivy ARM64 falhou" }

Write-Host ""
Write-Host "Dependencias ARM64 prontas em $root"
