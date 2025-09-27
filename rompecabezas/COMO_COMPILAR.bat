@echo off
echo ========================================
echo    COMPILACION ROMPECABEZAS KINECT
echo ========================================
echo.

echo Compilando PuzzleModern...
echo.

C:\Windows\Microsoft.NET\Framework64\v4.0.30319\MSBuild.exe PuzzleModern.csproj /p:Configuration=Debug /verbosity:minimal

echo.
if %ERRORLEVEL% == 0 (
    echo ========================================
    echo    ¡COMPILACION EXITOSA!
    echo ========================================
    echo.
    echo Ejecutable: bin\Debug\PuzzleModern.exe
    echo.
    echo Para ejecutar: start bin\Debug\PuzzleModern.exe
    echo.
) else (
    echo ========================================
    echo    ERROR EN LA COMPILACION
    echo ========================================
    echo.
    echo Revisa los errores arriba
    echo.
)

pause