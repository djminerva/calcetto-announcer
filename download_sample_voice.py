"""Script per creare una voce di esempio per test"""
import os
import shutil
import numpy as np
from scipy.io import wavfile
from pathlib import Path


def create_sample_voice():
    """Crea un file audio di esempio per test voice cloning"""
    
    # Crea directory voices se non esiste
    os.makedirs("voices", exist_ok=True)
    
    print("Creazione voce di esempio...")
    
    # Parametri audio
    sample_rate = 22050
    duration = 2.0  # secondi
    frequency = 440  # Hz (La4)
    
    # Genera un tono di test
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Genera una voce simulata con multiple frequenze (formanti)
    # Simula formanti vocali maschili italiani
    voice = np.zeros_like(t)
    
    # Formanti per voce maschile
    formants = [
        (150, 0.3),   # F0 - frequenza fondamentale
        (700, 0.2),   # F1
        (1220, 0.15), # F2
        (2600, 0.1),  # F3
    ]
    
    for freq, amp in formants:
        voice += amp * np.sin(2 * np.pi * freq * t)
    
    # Aggiungi modulazione per renderlo più naturale
    modulation = 1 + 0.1 * np.sin(2 * np.pi * 5 * t)  # vibrato a 5Hz
    voice = voice * modulation
    
    # Envelope ADSR semplice
    attack = int(0.1 * sample_rate)
    decay = int(0.1 * sample_rate)
    sustain_level = 0.7
    release = int(0.3 * sample_rate)
    
    envelope = np.ones_like(voice)
    envelope[:attack] = np.linspace(0, 1, attack)
    envelope[attack:attack+decay] = np.linspace(1, sustain_level, decay)
    envelope[-release:] = np.linspace(sustain_level, 0, release)
    
    voice = voice * envelope
    
    # Normalizza
    voice = voice / np.max(np.abs(voice))
    voice = (voice * 0.8 * 32767).astype(np.int16)
    
    # Salva
    output_path = "voices/sample_voice.wav"
    wavfile.write(output_path, sample_rate, voice)
    
    print(f"✓ Voce di esempio creata: {output_path}")
    print("  Questa è solo una voce sintetica di test.")
    print("  Per risultati migliori, registra una vera voce da telecronista!")
    
    return output_path


def download_real_sample():
    """Istruzioni per ottenere una vera voce da telecronista"""
    
    print("\n" + "="*60)
    print("PER OTTENERE UNA VERA VOCE DA TELECRONISTA:")
    print("="*60)
    print()
    print("1. REGISTRA TU STESSO (consigliato):")
    print("   - Usa Audacity o altro software")
    print("   - Registra 1-2 minuti con voce enfatica")
    print("   - Includi frasi come:")
    print('     * "GOOOOOL! Che rete spettacolare!"')
    print('     * "Signore e signori, benvenuti allo stadio!"')
    print('     * "Triplice fischio! La partita è terminata!"')
    print("   - Salva come: voices/telecronista.wav")
    print()
    print("2. USA SAMPLE ONLINE:")
    print("   - Cerca 'italian sports commentator voice sample'")
    print("   - Scarica un campione di 1-2 minuti")
    print("   - Converti in WAV mono 22050Hz")
    print("   - Salva come: voices/telecronista.wav")
    print()
    print("3. FORMATO RICHIESTO:")
    print("   - Formato: WAV")
    print("   - Canali: Mono")
    print("   - Sample rate: 22050 Hz")
    print("   - Durata: 30 secondi - 2 minuti")
    print()
    print("="*60)


def main():
    """Menu principale"""
    print("CALCETTO ANNOUNCER - SETUP VOCE")
    print("================================\n")
    
    print("Opzioni:")
    print("1. Crea voce di esempio (per test immediato)")
    print("2. Istruzioni per voce reale")
    print()
    
    choice = input("Scelta (1-2): ").strip()
    
    if choice == "1":
        create_sample_voice()
        print("\nPuoi ora testare l'app con questa voce di esempio.")
        print("Rinomina il file in 'telecronista.wav' per usarlo.")
    else:
        download_real_sample()


if __name__ == "__main__":
    main()