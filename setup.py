"""Setup script per Calcetto Announcer"""
import os
import sys
import subprocess
import json
from pathlib import Path


def check_python_version():
    """Verifica versione Python"""
    if sys.version_info < (3, 11):
        print("ERRORE: Richiesto Python 3.11 o superiore")
        print(f"Versione attuale: {sys.version}")
        return False
    return True


def check_ollama():
    """Verifica installazione Ollama"""
    try:
        result = subprocess.run(
            ["ollama", "--version"],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )
        if result.returncode == 0:
            print("✓ Ollama installato")
            return True
    except FileNotFoundError:
        pass
    
    print("✗ Ollama non trovato")
    print("  Scarica da: https://ollama.ai")
    return False


def check_llm_model():
    """Verifica presenza modello LLM"""
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )
        if "llama3.2:1b" in result.stdout:
            print("✓ Modello llama3.2:1b presente")
            return True
        else:
            print("✗ Modello llama3.2:1b non trovato")
            print("  Installa con: ollama pull llama3.2:1b")
            return False
    except:
        return False


def create_directories():
    """Crea directory necessarie"""
    dirs = [
        "data/teams",
        "data/matches", 
        "voices",
        "build",
        "src/calcetto_announcer/resources"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print("✓ Directory create")


def check_tts_models():
    """Verifica modelli TTS"""
    try:
        from TTS.api import TTS
        print("✓ Libreria TTS installata")
        
        # Verifica se il modello è già scaricato
        model_path = Path.home() / ".local/share/tts"
        if model_path.exists():
            print("✓ Modelli TTS presenti")
        else:
            print("⚠ Modelli TTS verranno scaricati al primo avvio (~2GB)")
        
        return True
    except ImportError:
        print("✗ Libreria TTS non installata")
        print("  Installa con: pip install TTS")
        return False


def check_audio_devices():
    """Verifica dispositivi audio"""
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        if devices:
            print("✓ Dispositivi audio trovati")
            return True
        else:
            print("✗ Nessun dispositivo audio trovato")
            return False
    except ImportError:
        print("✗ sounddevice non installato")
        return False


def main():
    """Esegue tutti i controlli"""
    print("CALCETTO ANNOUNCER - SETUP CHECK")
    print("=" * 40)
    
    checks = [
        ("Python 3.11+", check_python_version()),
        ("Ollama", check_ollama()),
        ("Modello LLM", check_llm_model()),
        ("Modelli TTS", check_tts_models()),
        ("Audio", check_audio_devices())
    ]
    
    # Crea directory
    create_directories()
    
    # Crea config se non esiste
    if not Path("config.json").exists():
        with open("config.json", "w") as f:
            config = {
                "tts": {
                    "model": "tts_models/multilingual/multi-dataset/xtts_v2",
                    "temperature": 0.7,
                    "length_scale": 1.0,
                    "language": "it",
                    "custom_voice_path": "voices/telecronista.wav"
                },
                "llm": {
                    "model": "llama3.2:1b",
                    "timeout": 30,
                    "fallback_enabled": True
                },
                "audio": {
                    "volume": 0.8,
                    "sample_rate": 22050,
                    "block_size": 2048
                },
                "gui": {
                    "window_width": 1200,
                    "window_height": 800,
                    "theme": "Fusion"
                }
            }
            json.dump(config, f, indent=2)
        print("✓ File config.json creato")
    
    print("\n" + "=" * 40)
    print("RIEPILOGO:")
    
    all_ok = all(check[1] for check in checks)
    
    for name, status in checks:
        print(f"{name}: {'✓ OK' if status else '✗ MANCANTE'}")
    
    if all_ok:
        print("\n✅ Sistema pronto! Puoi avviare con: python main.py")
    else:
        print("\n⚠️  Alcuni componenti mancano. L'app funzionerà con limitazioni.")
        print("   Segui le istruzioni sopra per completare il setup.")
    
    print("=" * 40)


if __name__ == "__main__":
    main()