@echo off
echo ========================================
echo Build do bite com cx_Freeze
echo ========================================
echo.

REM Verificar se cx_Freeze está instalado
python -c "import cx_Freeze" 2>nul
if errorlevel 1 (
    echo [ERRO] cx_Freeze nao esta instalado!
    echo Instalando cx_Freeze...
    pip install cx_Freeze
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar cx_Freeze
        pause
        exit /b 1
    )
)

echo.
echo Limpando builds anteriores...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo.
echo Iniciando build...
python setup.py build

if errorlevel 1 (
    echo.
    echo [ERRO] Build falhou!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build concluido com sucesso!
echo ========================================
echo.
echo O executavel esta em: dist\bite.exe
echo.
pause
