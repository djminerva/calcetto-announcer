@echo off
echo ========================================
echo Calcetto Announcer - Installazione
echo ========================================
echo.

REM Verifica se conda è installato
where conda >nul 2>nul
if %errorlevel% neq 0 (
    echo ERRORE: Conda non trovato!
    echo Installa Anaconda o Miniconda da https://docs.conda.io/
    pause
    exit /b 1
)

REM Crea ambiente
echo Creazione ambiente conda...
call conda env create -f environment.yml

REM Attiva ambiente
echo.
echo Attivazione ambiente...
call conda activate calcetto-announcer

REM Verifica Ollama
echo.
echo Verifica Ollama...
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo ATTENZIONE: Ollama non trovato!
    echo Scaricalo da https://ollama.ai e installa il modello llama3.2:1b
    echo Comando: ollama pull llama3.2:1b
) else (
    echo Ollama trovato. Scaricamento modello llama3.2:1b...
    ollama pull llama3.2:1b
)

REM Crea directory
echo.
echo Creazione directory...
mkdir data\teams 2>nul
mkdir data\matches 2>nul
mkdir voices 2>nul
mkdir build 2>nul

REM Crea icone
echo.
echo Creazione icone...
python create_icon.py

REM Crea voce di esempio
echo.
echo Creazione voce di esempio...
python download_sample_voice.py

echo.
echo ========================================
echo Installazione completata!
echo.
echo Per avviare l'applicazione:
echo 1. conda activate calcetto-announcer
echo 2. python main.py
echo ========================================
pause