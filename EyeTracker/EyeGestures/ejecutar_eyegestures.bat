@echo off
echo ========================================
echo EYEGESTURES - EYE TRACKING SOFTWARE
echo ========================================
echo.
echo Compilando y ejecutando proyecto EyeGestures...
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no está instalado o no está en el PATH
    pause
    exit /b 1
)

REM Instalar dependencias si es necesario
echo Instalando dependencias...
pip install -r requirements.txt --quiet

REM Ejecutar el proyecto completo
echo.
echo Ejecutando proyecto EyeGestures...
echo.
python compilar_eyegestures.py

echo.
echo ========================================
echo PROYECTO COMPLETADO
echo ========================================
echo.
echo Archivos generados:
echo - demo_personalizada.py (demostración personalizada)
echo - eyegestures_screenshot_*.jpg (capturas de pantalla)
echo.
echo Presiona cualquier tecla para salir...
pause >nul

