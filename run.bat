@echo off
echo ========================================
echo CALCETTO ANNOUNCER
echo ========================================
echo.

REM Attiva ambiente conda
call conda activate calcetto-announcer

if %errorlevel% neq 0 (
    echo ERRORE: Ambiente conda non trovato!
    echo Esegui prima install.bat
    pause
    exit /b 1
)

REM Avvia applicazione
echo Avvio applicazione...
python main.py

if %errorlevel% neq 0 (
    echo.
    echo ERRORE durante l'esecuzione!
    echo Prova a eseguire: python setup.py
    pause
)

pause