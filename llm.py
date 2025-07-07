"""LLM module using Ollama"""
import subprocess
import json
from typing import Dict, Optional
import sys


class LLMGenerator:
    """Gestisce la generazione testi con Ollama"""
    
    PRESENTATION_TEMPLATE = (
        "Sei uno speaker da stadio italiano. Sei al {venue} per il {event_type}. "
        "Si affrontano {team_a_name} e {team_b_name}. "
        "Formazione {team_a_name}: {roster_a}. "
        "Formazione {team_b_name}: {roster_b}. "
        "Arbitro: {referee}. "
        "Invita il pubblico con toni epici (<=1200 car.)."
    )
    
    GOAL_TEMPLATE = (
        "GOL! Numero {scorer_number} {scorer_name} per la {team_name}! "
        "Risultato: {team_a_name} {score_a} – {score_b} {team_b_name}. "
        "Descrivi il gol in 2 frasi epiche."
    )
    
    RECAP_TEMPLATE = (
        "Triplice fischio al {venue}! "
        "Finale {team_a_name} {score_a} – {score_b} {team_b_name}. "
        "Marcatori {team_a_name}: {scorers_a}. "
        "Marcatori {team_b_name}: {scorers_b}. "
        "Arbitrava {referee}. "
        "Ringrazia il pubblico. (<=600 car.)"
    )
    
    def __init__(self, model: str = "llama3.2:1b"):
        self.model = model
        self.ollama_available = self._check_ollama()
        
        if not self.ollama_available:
            print(f"ATTENZIONE: Ollama non disponibile o modello {model} non installato")
            print("Installa con: ollama pull llama3.2:1b")
            print("Userò testi di default senza LLM")
    
    def _check_ollama(self) -> bool:
        """Verifica se Ollama è installato e il modello è disponibile"""
        try:
            # Verifica se ollama è installato
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                check=False,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            
            if result.returncode != 0:
                return False
            
            # Verifica se il modello è presente
            return self.model in result.stdout
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _generate(self, prompt: str) -> Optional[str]:
        """Genera testo usando Ollama"""
        if not self.ollama_available:
            return None
            
        try:
            # Prepara comando con output JSON per parsing più affidabile
            cmd = ["ollama", "run", self.model, "--verbose", prompt]
            
            print(f"Generazione testo con {self.model}...")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',  # Forza encoding UTF-8
                errors='replace',  # Sostituisci caratteri non validi
                check=False,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            
            if result.returncode != 0:
                print(f"Errore Ollama: {result.stderr}")
                return None
            
            # Pulisci output
            output = result.stdout.strip()
            
            # Rimuovi eventuali messaggi di sistema
            lines = output.split('\n')
            cleaned_lines = [line for line in lines if not line.startswith(('[', 'Ollama', 'Loading'))]
            cleaned_output = '\n'.join(cleaned_lines).strip()
            
            return cleaned_output if cleaned_output else None
            
        except subprocess.TimeoutExpired:
            print("Timeout generazione testo (30s)")
            return None
        except Exception as e:
            print(f"Errore LLM: {e}")
            return None
    
    def generate_presentation(self, params: Dict[str, str]) -> str:
        """Genera testo presentazione"""
        prompt = self.PRESENTATION_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Fallback senza LLM - testo più elaborato
            return (
                f"Signore e signori, benvenuti al {params['venue']} per {params['event_type']}! "
                f"Questa sera si affrontano {params['team_a_name']} e {params['team_b_name']} "
                f"in quella che si preannuncia una sfida entusiasmante! "
                f"Dirige l'incontro il signor {params['referee']}. "
                f"Le formazioni sono al completo e i giocatori scalpitano per scendere in campo. "
                f"Che vinca il migliore e che sia una grande partita!"
            )
        
        # Tronca se troppo lungo
        if len(result) > 1200:
            result = result[:1197] + "..."
        
        return result
    
    def generate_goal_text(self, params: Dict[str, str]) -> str:
        """Genera testo per un gol"""
        prompt = self.GOAL_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Fallback senza LLM - varianti diverse
            variants = [
                (
                    f"GOOOOOOOL! Rete spettacolare del numero {params['scorer_number']}, "
                    f"{params['scorer_name']} per la {params['team_name']}! "
                    f"Il risultato ora è {params['team_a_name']} {params['score_a']} - "
                    f"{params['score_b']} {params['team_b_name']}! Che emozione!"
                ),
                (
                    f"RETE! Segna il numero {params['scorer_number']}, {params['scorer_name']}! "
                    f"La {params['team_name']} passa in vantaggio! "
                    f"Siamo sul {params['score_a']} a {params['score_b']}!"
                ),
                (
                    f"GOL GOL GOL! {params['scorer_name']} con la maglia numero {params['scorer_number']} "
                    f"ha appena insaccato per la {params['team_name']}! "
                    f"Il tabellone segna {params['team_a_name']} {params['score_a']}, "
                    f"{params['team_b_name']} {params['score_b']}!"
                )
            ]
            
            # Seleziona variante basata sul numero del marcatore
            variant_idx = params['scorer_number'] % len(variants)
            return variants[variant_idx]
        
        return result
    
    def generate_recap(self, params: Dict[str, str]) -> str:
        """Genera testo riepilogo finale"""
        prompt = self.RECAP_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Fallback senza LLM - testo elaborato
            if params['score_a'] > params['score_b']:
                winner = params['team_a_name']
                result_desc = "una vittoria meritata"
            elif params['score_b'] > params['score_a']:
                winner = params['team_b_name'] 
                result_desc = "una vittoria convincente"
            else:
                winner = None
                result_desc = "un pareggio combattuto"
            
            base_text = (
                f"Triplice fischio del signor {params['referee']} qui al {params['venue']}! "
                f"Termina {params['team_a_name']} {params['score_a']} - "
                f"{params['score_b']} {params['team_b_name']}, {result_desc}! "
            )
            
            if params['scorers_a'] != "nessuno" or params['scorers_b'] != "nessuno":
                base_text += "Hanno segnato: "
                if params['scorers_a'] != "nessuno":
                    base_text += f"per {params['team_a_name']}: {params['scorers_a']}. "
                if params['scorers_b'] != "nessuno":
                    base_text += f"Per {params['team_b_name']}: {params['scorers_b']}. "
            
            base_text += "Grazie a tutti per aver seguito questa emozionante partita!"
            
            return base_text
        
        # Tronca se troppo lungo
        if len(result) > 600:
            result = result[:597] + "..."
        
        return result
    
    def test_connection(self) -> bool:
        """Testa la connessione con Ollama"""
        return self.ollama_available