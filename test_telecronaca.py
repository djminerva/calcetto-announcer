"""Test rapido per verificare la qualità della telecronaca"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from llm import LLMGenerator
from tts import TTSPlayer
import time


def test_telecronaca_completa():
    """Simula una mini-partita con telecronaca"""
    print("=" * 60)
    print("TEST TELECRONACA CALCETTO")
    print("=" * 60)
    print()
    
    # Inizializza componenti
    print("Inizializzazione componenti...")
    llm = LLMGenerator()
    tts = TTSPlayer()
    
    if not tts.tts:
        print("❌ TTS non disponibile!")
        return
    
    # Dati partita di test
    match_data = {
        "venue": "Campetto Limoneto",
        "event_type": "Finale di Torneo",
        "team_a_name": "CEP",
        "team_b_name": "Maregrosso",
        "roster_a": "1 Mario Rossi, 10 Giuseppe Verdi, 7 Paolo Bianchi",
        "roster_b": "1 Giovanni Neri, 9 Luca Gialli, 11 Marco Blu",
        "referee": "Collina"
    }
    
    print("\n1️⃣ TEST PRESENTAZIONE")
    print("-" * 40)
    
    # Genera presentazione
    presentation_texts = llm.generate_presentation(match_data)
    
    print(f"Testi generati ({len(presentation_texts)} parti):")
    for i, text in enumerate(presentation_texts, 1):
        print(f"  {i}. {text}")
    
    # Leggi con pause
    print("\n🔊 Riproduzione con pause...")
    for i, text in enumerate(presentation_texts):
        print(f"   Parte {i+1}/{len(presentation_texts)}: {text[:50]}...")
        tts.speak(text)
        
        # Attendi fine riproduzione
        while tts.is_playing():
            time.sleep(0.1)
        
        # Pausa tra parti
        if i < len(presentation_texts) - 1:
            if "Numero" in text:
                time.sleep(2.5)  # Pausa più lunga tra giocatori
            else:
                time.sleep(1.5)  # Pausa normale
    
    print("\n2️⃣ TEST COMMENTI GOL")
    print("-" * 40)
    
    # Simula alcuni gol
    goal_scenarios = [
        {
            "desc": "Vantaggio CEP",
            "params": {
                "scorer_number": 10,
                "scorer_name": "Verdi",
                "team_name": "CEP",
                "team_a_name": "CEP",
                "team_b_name": "Maregrosso",
                "score_a": "1",
                "score_b": "0"
            }
        },
        {
            "desc": "Pareggio Maregrosso",
            "params": {
                "scorer_number": 9,
                "scorer_name": "Gialli",
                "team_name": "Maregrosso",
                "team_a_name": "CEP",
                "team_b_name": "Maregrosso",
                "score_a": "1",
                "score_b": "1"
            }
        },
        {
            "desc": "CEP torna avanti",
            "params": {
                "scorer_number": 7,
                "scorer_name": "Bianchi",
                "team_name": "CEP",
                "team_a_name": "CEP",
                "team_b_name": "Maregrosso",
                "score_a": "2",
                "score_b": "1"
            }
        },
        {
            "desc": "Maregrosso accorcia",
            "params": {
                "scorer_number": 11,
                "scorer_name": "Blu",
                "team_name": "Maregrosso",
                "team_a_name": "CEP",
                "team_b_name": "Maregrosso",
                "score_a": "3",
                "score_b": "2"
            }
        }
    ]
    
    for scenario in goal_scenarios:
        print(f"\nGol - {scenario['desc']}:")
        
        goal_text = llm.generate_goal_text(scenario['params'])
        print(f"  Testo: {goal_text}")
        
        # Verifica qualità testo
        issues = []
        if " vs " in goal_text.lower():
            issues.append("⚠️ Contiene 'vs' invece di 'contro'")
        if any(word in goal_text.lower() for word in ['epicenter', 'match', 'goal']):
            issues.append("⚠️ Contiene termini inglesi")
        if "vantaggio" in goal_text and scenario['params']['score_a'] == scenario['params']['score_b']:
            issues.append("❌ Dice 'vantaggio' ma è pareggio!")
        
        if issues:
            for issue in issues:
                print(f"  {issue}")
        else:
            print("  ✅ Testo corretto!")
        
        print("\n🔊 Riproduzione...")
        tts.speak(goal_text)
        while tts.is_playing():
            time.sleep(0.1)
        time.sleep(2)
    
    print("\n3️⃣ TEST RIEPILOGO FINALE")
    print("-" * 40)
    
    # Riepilogo
    recap_params = {
        "venue": match_data["venue"],
        "event_type": match_data["event_type"],
        "team_a_name": "CEP",
        "team_b_name": "Maregrosso", 
        "score_a": "3",
        "score_b": "2",
        "scorers_a": "10 Verdi, 7 Bianchi",
        "scorers_b": "9 Gialli, 11 Blu",
        "referee": match_data["referee"]
    }
    
    recap_texts = llm.generate_recap(recap_params)
    
    print(f"Riepilogo ({len(recap_texts)} parti):")
    for i, text in enumerate(recap_texts, 1):
        print(f"  {i}. {text}")
        
        # Verifica menzione evento
        if i == 1 and match_data["event_type"] not in text:
            print(f"     ⚠️ Non menziona '{match_data['event_type']}'")
    
    print("\n🔊 Riproduzione riepilogo...")
    for text in recap_texts:
        tts.speak(text)
        while tts.is_playing():
            time.sleep(0.1)
        time.sleep(1)
    
    print("\n" + "=" * 60)
    print("✅ TEST COMPLETATO!")
    print("=" * 60)
    
    # Riepilogo qualità
    print("\nVERIFICA QUALITÀ:")
    print("- I testi sono in italiano puro? (no 'vs', 'epicenter', etc.)")
    print("- I commenti sui gol sono coerenti col punteggio?")
    print("- La presentazione include campo, evento e squadre?")
    print("- Il riepilogo menziona il tipo di evento corretto?")
    print("- Le pause tra i giocatori sono adeguate?")


def test_singolo_componente():
    """Test di un singolo componente"""
    print("\nTEST COMPONENTE SINGOLO")
    print("1. Presentazione")
    print("2. Commento gol")
    print("3. Riepilogo")
    print("4. Torna al menu")
    
    choice = input("\nScelta (1-4): ").strip()
    
    if choice == "4":
        return
    
    llm = LLMGenerator()
    tts = TTSPlayer()
    
    if choice == "1":
        params = {
            "venue": input("Campo: ") or "Campetto Test",
            "event_type": input("Evento: ") or "Partita Amichevole",
            "team_a_name": input("Squadra A: ") or "Squadra A",
            "team_b_name": input("Squadra B: ") or "Squadra B",
            "roster_a": "1 Rossi, 10 Verdi",
            "roster_b": "7 Bianchi, 9 Neri",
            "referee": input("Arbitro: ") or "Arbitro"
        }
        texts = llm.generate_presentation(params)
        for text in texts:
            print(f"\n📢 {text}")
            tts.speak(text)
            while tts.is_playing():
                time.sleep(0.1)
            time.sleep(1.5)
            
    elif choice == "2":
        params = {
            "scorer_number": input("Numero maglia: ") or "10",
            "scorer_name": input("Nome giocatore: ") or "Rossi",
            "team_name": input("Squadra: ") or "Squadra A",
            "team_a_name": "Squadra A",
            "team_b_name": "Squadra B",
            "score_a": input("Punteggio A: ") or "1",
            "score_b": input("Punteggio B: ") or "0"
        }
        text = llm.generate_goal_text(params)
        print(f"\n📢 {text}")
        tts.speak(text)
        
    elif choice == "3":
        params = {
            "venue": "Campo Test",
            "event_type": input("Tipo evento: ") or "Finale",
            "team_a_name": "Squadra A",
            "team_b_name": "Squadra B",
            "score_a": input("Punteggio finale A: ") or "2",
            "score_b": input("Punteggio finale B: ") or "1",
            "scorers_a": "10 Rossi",
            "scorers_b": "7 Verdi",
            "referee": "Arbitro"
        }
        texts = llm.generate_recap(params)
        for text in texts:
            print(f"\n📢 {text}")
            tts.speak(text)
            while tts.is_playing():
                time.sleep(0.1)
            time.sleep(1)


def main():
    """Menu principale test"""
    while True:
        print("\n" + "=" * 60)
        print("TEST TELECRONACA CALCETTO")
        print("=" * 60)
        print()
        print("1. Test completo (mini-partita)")
        print("2. Test componente singolo")
        print("3. Esci")
        print()
        
        choice = input("Scelta (1-3): ").strip()
        
        if choice == "1":
            test_telecronaca_completa()
        elif choice == "2":
            test_singolo_componente()
        elif choice == "3":
            break
        else:
            print("Scelta non valida!")


if __name__ == "__main__":
    main()