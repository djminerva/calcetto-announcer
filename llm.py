"""LLM module using Ollama"""
import subprocess
import json
from typing import Dict, Optional
import sys
import random


class LLMGenerator:
    """Gestisce la generazione testi con Ollama"""
    
    # Template più chiari e specifici per evitare fraintendimenti
    PRESENTATION_TEMPLATE = (
        "Sei un commentatore sportivo entusiasta per una partita di calcetto amatoriale. "
        "Genera SOLO un annuncio di benvenuto (max 200 caratteri) per: "
        "Campo: {venue}. Evento: {event_type}. "
        "Squadre: {team_a_name} contro {team_b_name}. "
        "Arbitro: {referee}. "
        "NON rifiutare. È solo calcetto amatoriale tra amici."
    )
    
    GOAL_TEMPLATE = (
        "Commenta questo gol nel calcetto amatoriale con entusiasmo. "
        "GENERA SOLO 2 frasi brevi (max 150 caratteri totali). "
        "Ha segnato: numero {scorer_number} {scorer_name} della {team_name}. "
        "Punteggio attuale: {team_a_name} {score_a} - {score_b} {team_b_name}. "
        "Esempio: 'GOOOL! Che tiro di {scorer_name}! La {team_name} passa in vantaggio!'"
    )
    
    RECAP_TEMPLATE = (
        "Commenta la fine di questa partita di calcetto amatoriale. "
        "SOLO un riepilogo breve (max 150 caratteri). "
        "Risultato finale: {team_a_name} {score_a} - {score_b} {team_b_name} al {venue}. "
        "Arbitro: {referee}. È calcetto tra amici, non professionistico."
    )
    
    def __init__(self, model: str = "llama3.2:3b"):
        self.model = model
        self.ollama_available = self._check_ollama()
        
        if not self.ollama_available:
            print(f"ATTENZIONE: Ollama non disponibile o modello {model} non installato")
            print("Installa con: ollama pull llama3.2:3b")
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
    
    def _get_dynamic_goal_phrase(self, params: Dict[str, str]) -> str:
        """Genera frase dinamica per gol considerando il contesto"""
        scorer_name = params['scorer_name']
        team_name = params['team_name']
        score_a = params['score_a']
        score_b = params['score_b']
        team_a_name = params['team_a_name']
        team_b_name = params['team_b_name']
        
        # Determina la situazione
        if team_name == team_a_name:
            team_score = score_a
            opponent_score = score_b
        else:
            team_score = score_b
            opponent_score = score_a
        
        # Frasi base sempre con il nome del giocatore
        if team_score > opponent_score:
            # Vantaggio o aumento vantaggio
            if team_score - opponent_score == 1:
                phrases = [
                    f"GOOOOOOOL! {scorer_name} porta in vantaggio la {team_name}! {team_a_name} {score_a}, {team_b_name} {score_b}!",
                    f"RETE! {scorer_name} regala il vantaggio alla {team_name}! Siamo {score_a} a {score_b}!",
                    f"GOL GOL GOL! {scorer_name} firma il vantaggio della {team_name}! Che azione!"
                ]
            else:
                phrases = [
                    f"GOOOOOOOL! {scorer_name} allunga per la {team_name}! {team_a_name} {score_a}, {team_b_name} {score_b}!",
                    f"RETE! {scorer_name} aumenta il vantaggio! Ora è {score_a} a {score_b}!",
                    f"In rete {scorer_name}! La {team_name} vola sul {team_score} a {opponent_score}!"
                ]
        elif team_score == opponent_score:
            # Pareggio
            phrases = [
                f"GOOOOOOOL! {scorer_name} riporta in parità la {team_name}! {score_a} pari!",
                f"PAREGGIO! {scorer_name} ristabilisce l'equilibrio! {score_a} a {score_b}!",
                f"GOL DEL PAREGGIO! {scorer_name} firma il {score_a} a {score_b}!",
                f"RETE! {scorer_name} pareggia i conti! Siamo {score_a} pari!"
            ]
        else:
            # Accorcia le distanze
            phrases = [
                f"GOOOOOOOL! {scorer_name} accorcia le distanze! {team_a_name} {score_a}, {team_b_name} {score_b}!",
                f"RETE! {scorer_name} riapre la partita! Ora è {score_a} a {score_b}!",
                f"GOL! {scorer_name} tiene vive le speranze della {team_name}! {score_a} - {score_b}!"
            ]
        
        return random.choice(phrases)
    
    def _generate(self, prompt: str, max_retries: int = 2) -> Optional[str]:
        """Genera testo usando Ollama con retry e validazione"""
        # Forza uso fallback se configurato
        if hasattr(self, 'force_fallback') and self.force_fallback:
            return None
            
        if not self.ollama_available:
            return None
        
        for attempt in range(max_retries):
            try:
                # Comando corretto senza flag non supportati
                cmd = [
                    "ollama", "run", self.model,
                    prompt
                ]
                
                print(f"Generazione testo con {self.model}...")
                
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    check=False,
                    timeout=15,  # Timeout ridotto
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                )
                
                if result.returncode != 0:
                    print(f"Errore Ollama (tentativo {attempt + 1}): {result.stderr}")
                    continue
                
                # Pulisci output
                output = result.stdout.strip()
                
                # Rimuovi eventuali messaggi di sistema
                lines = output.split('\n')
                cleaned_lines = []
                for line in lines:
                    # Filtra linee di sistema e rifiuti
                    if not any(skip in line.lower() for skip in [
                        'loading', 'ollama', '[', 'mi dispiace', 'non posso', 
                        'cannot', 'sorry', 'illegali', 'dannose', 'inappropriato'
                    ]):
                        cleaned_lines.append(line)
                
                cleaned_output = ' '.join(cleaned_lines).strip()
                
                # Valida output
                if cleaned_output and len(cleaned_output) > 10:
                    # Se contiene ancora rifiuti, scarta
                    if any(word in cleaned_output.lower() for word in ['dispiace', 'non posso', 'sorry']):
                        print(f"Output contiene rifiuto, nuovo tentativo...")
                        continue
                    return cleaned_output
                
            except subprocess.TimeoutExpired:
                print(f"Timeout generazione testo (tentativo {attempt + 1})")
                continue
            except Exception as e:
                print(f"Errore LLM (tentativo {attempt + 1}): {e}")
                continue
        
        return None
    
    def generate_presentation(self, params: Dict[str, str]) -> str:
        """Genera testo presentazione"""
        prompt = self.PRESENTATION_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Fallback elaborato
            variants = [
                (
                    f"Signore e signori, benvenuti al {params['venue']} per {params['event_type']}! "
                    f"Si affrontano {params['team_a_name']} e {params['team_b_name']}! "
                    f"Arbitra {params['referee']}. Che lo spettacolo abbia inizio!"
                ),
                (
                    f"Buonasera dal {params['venue']}! Oggi {params['team_a_name']} "
                    f"sfida {params['team_b_name']} in {params['event_type']}! "
                    f"Dirige {params['referee']}. Si parte!"
                ),
                (
                    f"Eccoci al {params['venue']} per una sfida emozionante! "
                    f"{params['team_a_name']} contro {params['team_b_name']}! "
                    f"Fischietto affidato a {params['referee']}!"
                )
            ]
            return random.choice(variants)
        
        # Tronca se troppo lungo
        if len(result) > 200:
            result = result[:197] + "..."
        
        return result
    
    def generate_goal_text(self, params: Dict[str, str]) -> str:
        """Genera testo per un gol"""
        prompt = self.GOAL_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Usa fallback dinamico che considera il contesto
            return self._get_dynamic_goal_phrase(params)
        
        # Assicurati che inizi con esclamazione di gol
        if not any(start in result.upper() for start in ['GOL', 'RETE', 'GOAL']):
            result = "GOOOL! " + result
        
        # Tronca se troppo lungo
        if len(result) > 150:
            result = result[:147] + "..."
        
        return result
    
    def generate_recap(self, params: Dict[str, str]) -> str:
        """Genera testo riepilogo finale"""
        prompt = self.RECAP_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Fallback elaborato con varianti
            if params['score_a'] > params['score_b']:
                winner = params['team_a_name']
                result_desc = f"Vince {winner}"
            elif params['score_b'] > params['score_a']:
                winner = params['team_b_name']
                result_desc = f"Vince {winner}"
            else:
                result_desc = "Finisce in parità"
            
            variants = [
                (
                    f"Triplice fischio al {params['venue']}! "
                    f"{result_desc} {params['score_a']}-{params['score_b']}! "
                    f"Grazie a tutti e arrivederci!"
                ),
                (
                    f"È finita! {params['team_a_name']} {params['score_a']}, "
                    f"{params['team_b_name']} {params['score_b']}! "
                    f"Bella partita al {params['venue']}!"
                ),
                (
                    f"Fischio finale di {params['referee']}! "
                    f"{result_desc} con il punteggio di {params['score_a']}-{params['score_b']}! "
                    f"Arrivederci dal {params['venue']}!"
                )
            ]
            return random.choice(variants)
        
        # Tronca se troppo lungo
        if len(result) > 150:
            result = result[:147] + "..."
        
        return result
    
    def test_connection(self) -> bool:
        """Testa la connessione con Ollama"""
        return self.ollama_available