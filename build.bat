@echo off
echo ========================================
echo Calcetto Announcer - Build EXE
echo ========================================
echo.

REM Attiva ambiente
call conda activate calcetto-announcer

REM Pulisci build precedenti
echo Pulizia build precedenti...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul

REM Crea directory necessarie
mkdir data\teams 2>nul
mkdir data\matches 2>nul
mkdir voices 2>nul

REM Build con PyInstaller
echo.
echo Build in corso...
pyinstaller calcetto_announcer.spec

REM Verifica successo
if exist dist\CalcettoAnnouncer.exe (
    echo.
    echo ========================================
    echo Build completato con successo!
    echo Eseguibile: dist\CalcettoAnnouncer.exe
    echo ========================================
) else (
    echo.
    echo ERRORE: Build fallito!
)

pause