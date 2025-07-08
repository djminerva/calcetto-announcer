"""Script per registrare una voce da telecronista italiano"""
import sounddevice as sd
import soundfile as sf
import numpy as np
import time
import os
from scipy import signal


def record_telecronista_voice():
    """Guida interattiva per registrare voce telecronista"""
    
    print("=" * 60)
    print("REGISTRAZIONE VOCE TELECRONISTA ITALIANO")
    print("=" * 60)
    print()
    print("Questo script ti guiderà nella registrazione di una voce")
    print("da telecronista sportivo italiano per il Calcetto Announcer.")
    print()
    print("CONSIGLI PER UNA BUONA REGISTRAZIONE:")
    print("- Usa un microfono di buona qualità")
    print("- Registra in un ambiente silenzioso")
    print("- Parla con enfasi ed energia come un vero telecronista")
    print("- Varia il tono e l'intensità della voce")
    print("- Durata consigliata: 60-90 secondi")
    print()
    
    input("Premi INVIO quando sei pronto per iniziare...")
    
    # Parametri registrazione
    sample_rate = 44100  # Registra in alta qualità
    duration = 90  # secondi massimi
    
    print("\n" + "=" * 60)
    print("FRASI DA LEGGERE CON ENFASI:")
    print("=" * 60)
    print()
    print("Leggi queste frasi con voce da telecronista sportivo:")
    print()
    print("1. 'Signore e signori, benvenuti allo stadio!'")
    print("2. 'GOOOOOOOL! CHE RETE SPETTACOLARE!'")
    print("3. 'Incredibile azione sulla fascia destra!'")
    print("4. 'Il numero dieci si invola verso la porta!'")
    print("5. 'PAREGGIO! La partita si riapre completamente!'")
    print("6. 'Che giocata fantastica del capitano!'")
    print("7. 'RETE! RETE! RETE! Segna il numero nove!'")
    print("8. 'Triplice fischio! La partita è terminata!'")
    print("9. 'Vince la squadra di casa tre a due!'")
    print("10. 'Grazie a tutti e arrivederci dallo stadio!'")
    print()
    print("IMPORTANTE: Varia il tono, usa pause drammatiche,")
    print("           e metti MOLTA enfasi sui GOL!")
    print()
    
    countdown = 5
    print(f"La registrazione inizierà tra {countdown} secondi...")
    for i in range(countdown, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    print("\n🔴 REGISTRAZIONE IN CORSO! Inizia a parlare!\n")
    
    # Registra audio
    try:
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype='float32'
        )
        
        # Mostra timer durante registrazione
        for i in range(duration):
            if i % 10 == 0:
                print(f"Registrazione: {i}/{duration} secondi...")
            time.sleep(1)
            
            # Controlla se l'utente vuole fermare
            if i > 30:  # Dopo 30 secondi permetti di fermare
                try:
                    import msvcrt
                    if msvcrt.kbhit():
                        if msvcrt.getch() == b' ':
                            print("\nRegistrazione interrotta dall'utente.")
                            duration = i
                            break
                except:
                    pass
        
        sd.wait()  # Attendi fine registrazione
        
        print("\n✅ Registrazione completata!")
        
        # Taglia il silenzio finale
        recording = recording[:int(duration * sample_rate)]
        
        # Normalizza audio
        recording = recording / np.max(np.abs(recording))
        
        # Applica filtro passa-alto per rimuovere rumori bassi
        sos = signal.butter(4, 80, 'hp', fs=sample_rate, output='sos')
        recording = signal.sosfilt(sos, recording)
        
        # Ricampiona a 22050 Hz per il TTS
        num_samples = int(len(recording) * 22050 / sample_rate)
        recording_22k = signal.resample(recording, num_samples)
        
        # Salva file
        os.makedirs("voices", exist_ok=True)
        output_path = "voices/telecronista.wav"
        
        # Backup se esiste già
        if os.path.exists(output_path):
            backup_path = f"voices/telecronista_backup_{int(time.time())}.wav"
            os.rename(output_path, backup_path)
            print(f"Backup voce precedente: {backup_path}")
        
        sf.write(output_path, recording_22k, 22050, subtype='PCM_16')
        
        print(f"\n✅ Voce salvata in: {output_path}")
        print(f"   Durata: {len(recording_22k)/22050:.1f} secondi")
        print(f"   Sample rate: 22050 Hz (ottimizzato per TTS)")
        
        # Riproduci per verifica
        print("\n🔊 Riproduzione registrazione...")
        sd.play(recording_22k, 22050)
        sd.wait()
        
        print("\n✅ REGISTRAZIONE COMPLETATA CON SUCCESSO!")
        print("\nLa tua voce è ora pronta per essere usata nel Calcetto Announcer!")
        print("L'app userà automaticamente questa voce per tutti gli annunci.")
        
    except Exception as e:
        print(f"\n❌ Errore durante la registrazione: {e}")
        print("Verifica che il microfono sia collegato e funzionante.")


def test_existing_voice():
    """Testa la voce esistente"""
    voice_path = "voices/telecronista.wav"
    
    if not os.path.exists(voice_path):
        print(f"❌ File {voice_path} non trovato!")
        return
    
    print(f"\n🔊 Test voce da: {voice_path}")
    
    data, fs = sf.read(voice_path)
    print(f"   Durata: {len(data)/fs:.1f} secondi")
    print(f"   Sample rate: {fs} Hz")
    
    print("\nRiproduzione...")
    sd.play(data, fs)
    sd.wait()
    
    print("✅ Test completato!")


def main():
    """Menu principale"""
    while True:
        print("\n" + "=" * 60)
        print("GESTIONE VOCE TELECRONISTA")
        print("=" * 60)
        print()
        print("1. Registra nuova voce telecronista")
        print("2. Testa voce esistente")
        print("3. Consigli per una buona registrazione")
        print("4. Esci")
        print()
        
        choice = input("Scelta (1-4): ").strip()
        
        if choice == "1":
            record_telecronista_voice()
        elif choice == "2":
            test_existing_voice()
        elif choice == "3":
            print("\n" + "=" * 60)
            print("CONSIGLI PER REGISTRAZIONE PROFESSIONALE:")
            print("=" * 60)
            print()
            print("1. AMBIENTE:")
            print("   - Stanza silenziosa, lontano da rumori")
            print("   - Evita eco (usa coperte/cuscini se necessario)")
            print()
            print("2. MICROFONO:")
            print("   - Posiziona a 15-20cm dalla bocca")
            print("   - Usa filtro anti-pop se disponibile")
            print()
            print("3. VOCE:")
            print("   - Imita telecronisti famosi (Pizzul, Caressa, etc.)")
            print("   - Alterna momenti calmi e momenti di grande enfasi")
            print("   - Pronuncia chiaramente ogni parola")
            print("   - Usa pause drammatiche prima dei GOL")
            print()
            print("4. CONTENUTO:")
            print("   - Varia le esclamazioni: GOL, RETE, CHE GIOCATA!")
            print("   - Includi numeri: 'numero dieci', 'maglia numero sette'")
            print("   - Usa superlativi: fantastico, incredibile, spettacolare")
            print()
            input("Premi INVIO per continuare...")
        elif choice == "4":
            break
        else:
            print("Scelta non valida!")


if __name__ == "__main__":
    main()