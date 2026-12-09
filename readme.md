# Calcetto Announcer

Applicazione desktop Windows che fa da speaker alle partite di calcetto: presenta le squadre, annuncia i gol e chiude con il riepilogo, con una voce sintetica in italiano.

Funziona tutto sul computer, senza servizi a pagamento e senza inviare dati all'esterno:

- **Testi** generati da un modello linguistico locale (Llama 3.2 tramite Ollama), con testi di riserva se il modello non è disponibile.
- **Voce** sintetizzata con Coqui XTTS v2, anche con una voce personalizzata registrata da te.
- **Interfaccia** PySide6 per formazioni, punteggio e comandi audio; formazioni e log delle partite salvati in JSON.

## Requisiti

- Windows 10/11
- Python 3.11+ (consigliato tramite Anaconda/Miniconda)
- Ollama installato con il modello Llama 3.2
- ~2GB spazio disco per modelli TTS

## Installazione

### 1. Setup ambiente Conda

```bash
# Clona repository
git clone https://github.com/djminerva/calcetto-announcer.git
cd calcetto-announcer

# Crea ambiente conda
conda env create -f environment.yml

# Attiva ambiente
conda activate calcetto-announcer
```

### 2. Installa Ollama e Llama 3.2

```bash
# Scarica Ollama da https://ollama.ai
# Poi esegui:
ollama pull llama3.2:3b
```

### 3. Verifica installazione

```bash
# Esegui lo script di setup per verificare tutto
python setup.py
```

### 4. Download modello TTS

L'applicazione scaricherà automaticamente il modello Coqui XTTS v2 al primo avvio (~1.8GB).

### 5. (Opzionale) Test componenti

```bash
# Testa TTS e LLM separatamente
python test_components.py
```

### 6. (Opzionale) Clonazione voce telecronista

Per migliorare la qualità vocale con enfasi da telecronista:

#### Opzione A: Crea voce di esempio (test rapido)
```bash
python download_sample_voice.py
# Scegli opzione 1 per creare una voce di test
```

#### Opzione B: Registra voce reale (migliori risultati)
1. Registra 1-2 minuti di audio telecronista (voce maschile italiana energica)
2. Salva come `voices/telecronista.wav` (mono, 22050Hz)
3. L'app userà automaticamente questa voce per la sintesi

Senza voice cloning, l'app userà la voce base del modello XTTS.

## Avvio

```bash
# Dalla directory del progetto con ambiente attivato
python main.py
```

## Utilizzo

### Inserimento dati

1. **Campo e Evento**: inserisci nome del campo e tipo di evento nella barra superiore
2. **Squadre**: inserisci nomi squadre e fino a 10 giocatori per squadra (numero maglia + nome)
3. **Arbitro**: inserisci nome arbitro al centro

### Durante la partita

- **Segnare gol**: clicca sull'icona ⚽ accanto al giocatore
- **Modifica punteggio**: clicca sul punteggio per modificarlo manualmente
- **Presentazione**: clicca "Genera Presentazione" per l'annuncio iniziale
- **Fine partita**: clicca "Fine Partita - Riepilogo" per il resoconto finale

### Gestione formazioni

- **Salva squadra**: clicca 💾 per salvare una formazione
- **Carica squadra**: clicca 📁 per caricare una formazione salvata

### Controlli audio

- **Play/Pausa/Stop**: controlla la riproduzione vocale

## Build eseguibile

```bash
# Genera CalcettoAnnouncer.exe nella cartella dist/
pyinstaller calcetto_announcer.spec
```

## Struttura dati

### Formazioni salvate
```json
{
  "name": "Real Madrid",
  "players": [
    {"number": 1, "name": "Courtois"},
    {"number": 7, "name": "Vinicius"},
    {"number": 9, "name": "Benzema"}
  ]
}
```

### Log partite
I log vengono salvati automaticamente in `data/matches/` con timestamp.

## Personalizzazione

### Parametri vocali
Modifica in `tts.py`:
- `temperature`: 0.1-1.0 (variabilità voce)
- `length_scale`: 0.5-2.0 (velocità parlato)

### Template testi
Modifica i template in `llm.py` per personalizzare gli annunci.

## Troubleshooting

### "Ollama non trovato"
Assicurati che Ollama sia installato e `ollama` sia nel PATH di sistema.

### "Errore TTS"
- Verifica connessione internet per download modello
- Controlla che ci sia spazio su disco sufficiente
- Prova senza clonazione voce (rinomina `telecronista.wav`)

### Audio non funziona
- Verifica dispositivi audio Windows
- Prova a riavviare l'applicazione

## Test

```bash
pytest
```

## Licenza

MIT License