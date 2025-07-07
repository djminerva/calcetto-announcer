# Troubleshooting - Calcetto Announcer

## Problemi comuni e soluzioni

### Errore PyTorch "weights_only"

**Problema**: Errore al caricamento del modello TTS con PyTorch 2.6+

**Soluzione**: Il codice è già aggiornato per gestire questo problema. Se persiste:
1. Verifica di avere l'ultima versione del codice
2. Reinstalla l'ambiente conda: `conda env remove -n calcetto-announcer` poi ricrea

### Errore "UnicodeDecodeError" con Ollama

**Problema**: Errore di codifica caratteri quando si usa Ollama su Windows

**Soluzione**: Il codice è già aggiornato per gestire questo. Se persiste:
1. Assicurati di avere l'ultima versione del codice
2. Prova a impostare la variabile d'ambiente: `set PYTHONIOENCODING=utf-8`

### Errore "KeyError" con TTS speaker

**Problema**: Errore quando TTS cerca di usare uno speaker non esistente

**Soluzione**: 
1. Il codice aggiornato non usa più speaker predefiniti
2. Per usare voice cloning, registra una voce in `voices/telecronista.wav`
3. Altrimenti il TTS userà la voce base del modello

### TTS non si inizializza

**Possibili cause**:
1. **Spazio su disco insufficiente** (servono ~2GB)
   - Soluzione: Libera spazio su disco
   
2. **Download modello fallito**
   - Soluzione: Elimina la cartella `~/.local/share/tts` e riavvia l'app
   
3. **Librerie audio mancanti**
   - Soluzione: `conda install -c conda-forge portaudio`

### Ollama non funziona

**Verifica installazione**:
```bash
ollama --version
ollama list
```

**Se non installato**:
1. Scarica da https://ollama.ai
2. Installa seguendo le istruzioni per Windows
3. Riavvia il terminale
4. Esegui: `ollama pull llama3.2:1b`

### Audio non si sente

**Windows Audio**:
1. Verifica volume sistema non sia mutato
2. Controlla dispositivo audio predefinito
3. Prova: `python -m sounddevice`

### Errore "Module not found"

**Reinstalla dipendenze**:
```bash
conda activate calcetto-announcer
pip install --upgrade -r requirements.txt
```

### App si blocca durante TTS

**Possibili soluzioni**:
1. Riduci lunghezza testi
2. Modifica `config.json`:
   ```json
   "tts": {
     "temperature": 0.5,
     "length_scale": 1.2
   }
   ```

### Build EXE fallisce

**PyInstaller issues**:
1. Pulisci cache: `pyinstaller --clean`
2. Reinstalla: `pip install --upgrade pyinstaller`
3. Usa modalità debug: `pyinstaller --debug all calcetto_announcer.spec`

## Test diagnostico

Esegui in ordine:

```bash
# 1. Verifica ambiente
conda activate calcetto-announcer
python --version  # Deve essere 3.11+

# 2. Test setup
python setup.py

# 3. Test componenti
python test_components.py

# 4. Avvia app in modalità debug
python main.py
```

## Log e debug

Per abilitare log dettagliati, modifica `main.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Supporto

Se il problema persiste:
1. Cattura l'output completo dell'errore
2. Verifica versioni: `pip list | grep -E "TTS|PySide6|torch"`
3. Sistema operativo: `systeminfo | findstr /B /C:"OS Name" /C:"OS Version"`