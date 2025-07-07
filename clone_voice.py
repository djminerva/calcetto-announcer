"""Script per preparare e testare clonazione voce telecronista"""
import os
import wave
import numpy as np
from scipy.io import wavfile
from TTS.api import TTS


def prepare_voice_sample(input_file: str, output_file: str = "voices/telecronista.wav"):
    """Prepara sample audio per clonazione voce"""
    
    # Leggi file audio
    sample_rate, data = wavfile.read(input_file)
    
    # Converti a mono se stereo
    if len(data.shape) > 1:
        data = np.mean(data, axis=1).astype(data.dtype)
    
    # Ricampiona a 22050 Hz se necessario
    if sample_rate != 22050:
        from scipy import signal
        num_samples = int(len(data) * 22050 / sample_rate)
        data = signal.resample(data, num_samples)
        sample_rate = 22050
    
    # Normalizza audio
    data = data.astype(np.float32)
    data = data / np.max(np.abs(data))
    data = (data * 32767).astype(np.int16)
    
    # Salva
    os.makedirs("voices", exist_ok=True)
    wavfile.write(output_file, sample_rate, data)
    
    print(f"Sample vocale salvato in: {output_file}")
    print(f"Durata: {len(data) / sample_rate:.1f} secondi")
    print(f"Sample rate: {sample_rate} Hz")


def test_cloned_voice(text: str = "Gol! Che rete spettacolare!"):
    """Testa la voce clonata"""
    
    if not os.path.exists("voices/telecronista.wav"):
        print("ERRORE: File voices/telecronista.wav non trovato!")
        print("Prima prepara un sample vocale con prepare_voice_sample()")
        return
    
    print("Caricamento modello TTS...")
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
    
    print("Generazione audio con voce clonata...")
    tts.tts_to_file(
        text=text,
        speaker_wav="voices/telecronista.wav",
        language="it",
        file_path="test_output.wav"
    )
    
    print("Audio generato: test_output.wav")
    
    # Riproduci se possibile
    try:
        import sounddevice as sd
        import soundfile as sf
        
        data, fs = sf.read("test_output.wav")
        print("Riproduzione...")
        sd.play(data, fs)
        sd.wait()
    except:
        print("Impossibile riprodurre automaticamente. Apri test_output.wav manualmente.")


def main():
    """Esempio di utilizzo"""
    print("=== Clonazione Voce Telecronista ===")
    print()
    print("1. Registra 1-2 minuti di voce telecronista italiana")
    print("   - Usa toni entusiasti ed enfatici")
    print("   - Varia l'intonazione")
    print("   - Includi esclamazioni tipo 'Gol!', 'Che giocata!', etc.")
    print()
    print("2. Salva come file WAV o MP3")
    print()
    print("3. Usa questo script per preparare il sample:")
    print("   prepare_voice_sample('tuo_file.wav')")
    print()
    print("4. Testa la voce clonata:")
    print("   test_cloned_voice('Testo di prova')")
    print()
    
    # Esempio con file di test se presente
    if os.path.exists("telecronista_raw.wav"):
        print("Trovato telecronista_raw.wav, preparazione in corso...")
        prepare_voice_sample("telecronista_raw.wav")
        test_cloned_voice()


if __name__ == "__main__":
    main()