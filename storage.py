"""Storage module for saving/loading team data"""
import json
import os
from typing import Dict, List, Optional
from pathlib import Path
from models import Team, Player


class TeamStorage:
    """Gestisce il salvataggio e caricamento delle formazioni"""
    
    def __init__(self, data_dir: str = "data/teams"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def save_team(self, team: Team, filename: str) -> bool:
        """Salva una squadra su file JSON"""
        try:
            if not filename.endswith('.json'):
                filename += '.json'
            
            filepath = self.data_dir / filename
            
            team_data = {
                "name": team.name,
                "players": [
                    {"number": p.number, "name": p.name}
                    for p in team.players if p.name
                ]
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(team_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"Errore salvataggio squadra: {e}")
            return False
    
    def load_team(self, filename: str) -> Optional[Team]:
        """Carica una squadra da file JSON"""
        try:
            if not filename.endswith('.json'):
                filename += '.json'
            
            filepath = self.data_dir / filename
            
            if not filepath.exists():
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                team_data = json.load(f)
            
            team = Team(name=team_data.get("name", "Squadra"))
            
            for player_data in team_data.get("players", []):
                player = Player(
                    number=player_data.get("number", 0),
                    name=player_data.get("name", "")
                )
                team.players.append(player)
            
            # Riempi fino a 10 giocatori
            while len(team.players) < 10:
                team.players.append(Player(0, ""))
            
            return team
        except Exception as e:
            print(f"Errore caricamento squadra: {e}")
            return None
    
    def list_saved_teams(self) -> List[str]:
        """Elenca le squadre salvate"""
        try:
            files = [f.stem for f in self.data_dir.glob("*.json")]
            return sorted(files)
        except Exception:
            return []
    
    def delete_team(self, filename: str) -> bool:
        """Elimina una squadra salvata"""
        try:
            if not filename.endswith('.json'):
                filename += '.json'
            
            filepath = self.data_dir / filename
            if filepath.exists():
                filepath.unlink()
                return True
            return False
        except Exception:
            return False


class MatchStorage:
    """Gestisce il salvataggio dei dati della partita"""
    
    def __init__(self, data_dir: str = "data/matches"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def save_match_log(self, match_data: Dict, filename: str) -> bool:
        """Salva il log della partita"""
        try:
            if not filename.endswith('.json'):
                filename += '.json'
            
            filepath = self.data_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(match_data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"Errore salvataggio partita: {e}")
            return False