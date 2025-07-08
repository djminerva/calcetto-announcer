"""LLM module using Ollama"""
import subprocess
import json
from typing import Dict, Optional, List
import sys
import random
import re


class LLMGenerator:
    """Gestisce la generazione testi con Ollama"""
    
    # Template ancora più restrittivi per evitare creatività eccessiva
    PRESENTATION_TEMPLATE = (
        "Genera ESATTAMENTE questo testo sostituendo solo le parti tra parentesi: "
        "'Benvenuti al (campo) per (evento)! Si affrontano (squadra1) e (squadra2)!' "
        "Sostituisci con: campo={venue}, evento={event_type}, squadra1={team_a_name}, squadra2={team_b_name}. "
        "NON aggiungere NULLA, NON inventare soprannomi o aggettivi."
    )
    
    GOAL_TEMPLATE = (
        "Commenta SOLO questo gol senza inventare nulla. "
        "Ha segnato {scorer_name} del {team_name}. Punteggio: {score_a}-{score_b}. "
        "{context}. "
        "Genera MAX 80 caratteri. Inizia con GOL o RETE. "
        "NON inventare soprannomi, luoghi, o dettagli non forniti. "
        "Esempi validi: 'GOL! {scorer_name} porta in vantaggio il {team_name}!' "
        "o 'RETE del pareggio di {scorer_name}!'"
    )
    
    RECAP_TEMPLATE = (
        "Concludi la partita con SOLO questi dati: "
        "{event_type} al {venue} termina {score_a}-{score_b}. "
        "{result_desc}. "
        "MAX 100 caratteri. NON aggiungere dettagli inventati."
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
            
            return self.model in result.stdout
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _get_goal_context(self, params: Dict[str, str]) -> str:
        """Determina il contesto del gol per guidare il commento"""
        score_a = params['score_a']
        score_b = params['score_b']
        team_name = params['team_name']
        team_a_name = params['team_a_name']
        
        if team_name == team_a_name:
            team_score = score_a
            opponent_score = score_b
        else:
            team_score = score_b
            opponent_score = score_a
        
        if team_score > opponent_score:
            if team_score - opponent_score == 1:
                return f"Il {team_name} passa in vantaggio"
            else:
                return f"Il {team_name} allunga"
        elif team_score == opponent_score:
            return "È il pareggio"
        else:
            return f"Il {team_name} accorcia"
    
    def _clean_llm_output(self, text: str) -> str:
        """Pulisce l'output dall'LLM rimuovendo aggiunte indesiderate"""
        # Rimuovi parti tra virgolette se presenti
        text = re.sub(r'^["\']+|["\']+$', '', text.strip())
        
        # Sostituzioni specifiche
        replacements = {
            ' vs ': ' contro ',
            ' VS ': ' contro ',
            '.': '!'
        }
        
        for wrong, correct in replacements.items():
            text = text.replace(wrong, correct)
        
        # Rimuovi frasi strane o troppo creative
        weird_phrases = [
            'invade la casa',
            'pugile',
            'magia',
            'canarini',
            'prezioso nella partita'
        ]
        
        for phrase in weird_phrases:
            if phrase.lower() in text.lower():
                # Ricostruisci una frase semplice
                parts = text.split('!')
                if len(parts) > 1:
                    text = parts[0] + '!'
        
        # Rimuovi doppi spazi
        text = ' '.join(text.split())
        
        return text.strip()
    
    def _generate(self, prompt: str, max_retries: int = 2) -> Optional[str]:
        """Genera testo usando Ollama con retry e validazione"""
        if hasattr(self, 'force_fallback') and self.force_fallback:
            return None
            
        if not self.ollama_available:
            return None
        
        # Aggiungi istruzioni extra per limitare la creatività
        restricted_prompt = (
            "IMPORTANTE: Rispondi SOLO con il testo richiesto, senza aggiungere dettagli inventati. "
            "NON usare soprannomi di squadre, NON aggiungere aggettivi non richiesti. "
            + prompt
        )
        
        for attempt in range(max_retries):
            try:
                cmd = [
                    "ollama", "run", self.model,
                    restricted_prompt
                ]
                
                print(f"Generazione testo con {self.model}...")
                
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    check=False,
                    timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                )
                
                if result.returncode != 0:
                    continue
                
                output = result.stdout.strip()
                
                # Pulisci output
                lines = output.split('\n')
                cleaned_lines = []
                for line in lines:
                    if not any(skip in line.lower() for skip in [
                        'loading', 'ollama', '[', 'mi dispiace', 'non posso', 
                        'cannot', 'sorry', 'illegali', 'dannose', 'inappropriato'
                    ]):
                        cleaned_lines.append(line)
                
                cleaned_output = ' '.join(cleaned_lines).strip()
                
                # Pulisci ulteriormente
                cleaned_output = self._clean_llm_output(cleaned_output)
                
                if cleaned_output and len(cleaned_output) > 10:
                    if any(word in cleaned_output.lower() for word in ['dispiace', 'non posso', 'sorry']):
                        continue
                    return cleaned_output
                
            except subprocess.TimeoutExpired:
                continue
            except Exception as e:
                continue
        
        return None
    
    def generate_presentation(self, params: Dict[str, str]) -> Dict[str, List[str]]:
        """Genera testo presentazione diviso in parti"""
        # Prima parte: benvenuto
        prompt = self.PRESENTATION_TEMPLATE.format(**params)
        welcome = self._generate(prompt)
        
        if not welcome:
            welcome = (
                f"Benvenuti al {params['venue']} per {params['event_type']}! "
                f"Si affrontano {params['team_a_name']} e {params['team_b_name']}!"
            )
        
        # Pulisci ulteriormente
        welcome = self._clean_llm_output(welcome)
        
        parts = {
            'welcome': [welcome],
            'team_a_intro': [f"Ecco la formazione del {params['team_a_name']}!"],
            'team_a_players': [],
            'team_b_intro': [f"E ora la formazione del {params['team_b_name']}!"],
            'team_b_players': [],
            'start': [f"Arbitra il signor {params['referee']}. Signori, si comincia!"]
        }
        
        # Giocatori squadra A
        if params.get('roster_a'):
            players = params['roster_a'].split(', ')
            for player in players:
                if player.strip():
                    match = re.match(r'(\d+)\s+(.+)', player.strip())
                    if match:
                        num, name = match.groups()
                        parts['team_a_players'].append(f"Col numero {num}, {name}!")
        
        # Giocatori squadra B
        if params.get('roster_b'):
            players = params['roster_b'].split(', ')
            for player in players:
                if player.strip():
                    match = re.match(r'(\d+)\s+(.+)', player.strip())
                    if match:
                        num, name = match.groups()
                        parts['team_b_players'].append(f"Col numero {num}, {name}!")
        
        return parts
    
    def generate_goal_text(self, params: Dict[str, str]) -> str:
        """Genera testo per un gol"""
        # Aggiungi contesto
        params['context'] = self._get_goal_context(params)
        
        prompt = self.GOAL_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        if not result:
            # Fallback semplici e diretti
            scorer_name = params['scorer_name']
            team_name = params['team_name']
            score_a = params['score_a']
            score_b = params['score_b']
            context = params['context']
            
            if 'pareggio' in context:
                phrases = [
                    f"GOL! {scorer_name} pareggia! {score_a} a {score_b}!",
                    f"RETE del pareggio di {scorer_name}! {score_a} pari!",
                    f"GOL! {scorer_name}, è {score_a} a {score_b}!"
                ]
            elif 'vantaggio' in context:
                phrases = [
                    f"GOL! {scorer_name}, {team_name} avanti {score_a} a {score_b}!",
                    f"RETE di {scorer_name}! {score_a} a {score_b}!",
                    f"GOL! {scorer_name} porta il {team_name} sul {score_a} a {score_b}!"
                ]
            else:
                phrases = [
                    f"GOL! {scorer_name} accorcia! {score_a} a {score_b}!",
                    f"RETE di {scorer_name}! Ora è {score_a} a {score_b}!",
                    f"GOL! {scorer_name}, il {team_name} non molla!"
                ]
            
            return random.choice(phrases)
        
        # Pulisci e limita lunghezza
        result = self._clean_llm_output(result)
        
        # Assicurati che inizi con GOL o RETE
        if not any(start in result.upper() for start in ['GOL', 'RETE']):
            result = "GOL! " + result
        
        # Tronca se necessario mantenendo senso compiuto
        if len(result) > 100:
            # Trova l'ultimo punto esclamativo o punto entro i primi 100 caratteri
            last_punct = max(
                result.rfind('!', 0, 100),
                result.rfind('.', 0, 100)
            )
            if last_punct > 0:
                result = result[:last_punct + 1]
            else:
                result = result[:97] + "..."
        
        return result
    
    def generate_recap(self, params: Dict[str, str]) -> List[str]:
        """Genera testo riepilogo finale diviso in parti"""
        # Determina risultato
        if params['score_a'] > params['score_b']:
            params['result_desc'] = f"Vince il {params['team_a_name']}"
        elif params['score_b'] > params['score_a']:
            params['result_desc'] = f"Vince il {params['team_b_name']}"
        else:
            params['result_desc'] = "Finisce in parità"
        
        prompt = self.RECAP_TEMPLATE.format(**params)
        result = self._generate(prompt)
        
        parts = []
        
        if not result:
            # Fallback strutturato
            parts = [
                f"Fischio finale al {params['venue']}!",
                f"{params['event_type']} termina {params['team_a_name']} {params['score_a']}, {params['team_b_name']} {params['score_b']}.",
                f"{params['result_desc']}!",
                f"Arbitra {params['referee']}.",
                "Grazie a tutti e arrivederci!"
            ]
        else:
            # Pulisci
            result = self._clean_llm_output(result)
            # Dividi in frasi
            sentences = re.split(r'(?<=[.!?])\s*', result)
            parts = [s.strip() for s in sentences if s.strip()]
            
            # Aggiungi saluti finali se mancano
            if len(parts) < 3 or not any(word in parts[-1].lower() for word in ['grazie', 'arrivederci']):
                parts.append("Grazie a tutti e arrivederci!")
        
        return parts
    
    def test_connection(self) -> bool:
        """Testa la connessione con Ollama"""
        return self.ollama_available