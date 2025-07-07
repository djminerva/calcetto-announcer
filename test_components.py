"""Script per testare TTS e LLM separatamente"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from tts import TTSPlayer
from llm import LLMGenerator
import time


def test_tts():
    """Testa il componente TTS"""
    print("=== TEST TTS ===")
    print("Inizializzazione TTS...")
    
    tts = TTSPlayer()
    
    if not tts.tts:
        print("ERRORE: TTS non inizializzato correttamente")
        return False
    
    print("TTS inizializzato con successo!")
    
    # Test vari testi
    test_texts = [
        "Benvenuti al campo sportivo per questa emozionante partita!",
        "GOOOOOL! Che rete spettacolare!",
        "Triplice fischio! La partita è terminata!"
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\nTest {i}: {text}")
        tts.speak(text)
        
        # Attendi che finisca
        while tts.is_playing():
            time.sleep(0.5)
        
        time.sleep(1)
    
    print("\nTest TTS completato!")
    return True


def test_llm():
    """Testa il componente LLM"""
    print("\n=== TEST LLM ===")
    print("Inizializzazione LLM...")
    
    llm = LLMGenerator()
    
    if not llm.test_connection():
        print("ATTENZIONE: Ollama non disponibile, userò testi di fallback")
    else:
        print("LLM connesso con successo!")
    
    # Test generazione presentazione
    print("\nTest presentazione:")
    params_pres = {
        "venue": "Stadio Olimpico",
        "event_type": "Finale di Coppa",
        "team_a_name": "Roma",
        "team_b_name": "Lazio",
        "roster_a": "1 Portiere, 10 Totti, 9 Batistuta",
        "roster_b": "1 Portiere, 11 Immobile, 7 Luis Alberto",
        "referee": "Collina"
    }
    
    presentation = llm.generate_presentation(params_pres)
    print(f"Presentazione generata:\n{presentation}\n")
    
    # Test generazione gol
    print("\nTest testo gol:")
    params_goal = {
        "scorer_number": 10,
        "scorer_name": "Totti",
        "team_name": "Roma",
        "team_a_name": "Roma",
        "team_b_name": "Lazio",
        "score_a": 1,
        "score_b": 0
    }
    
    goal_text = llm.generate_goal_text(params_goal)
    print(f"Testo gol generato:\n{goal_text}\n")
    
    # Test riepilogo
    print("\nTest riepilogo:")
    params_recap = {
        "venue": "Stadio Olimpico",
        "team_a_name": "Roma",
        "team_b_name": "Lazio",
        "score_a": 2,
        "score_b": 1,
        "scorers_a": "10 Totti, 9 Batistuta",
        "scorers_b": "11 Immobile",
        "referee": "Collina"
    }
    
    recap = llm.generate_recap(params_recap)
    print(f"Riepilogo generato:\n{recap}\n")
    
    print("Test LLM completato!")
    return True


def main():
    """Esegue tutti i test"""
    print("CALCETTO ANNOUNCER - TEST COMPONENTI")
    print("====================================\n")
    
    # Test TTS
    tts_ok = test_tts()
    
    # Test LLM
    llm_ok = test_llm()
    
    print("\n====================================")
    print("RISULTATI TEST:")
    print(f"TTS: {'✓ OK' if tts_ok else '✗ ERRORE'}")
    print(f"LLM: {'✓ OK' if llm_ok else '✗ ERRORE (ma funzionerà con testi di default)'}")
    print("====================================")


if __name__ == "__main__":
    main()