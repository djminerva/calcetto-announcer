"""Data models for Calcetto Announcer"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Player:
    """Rappresenta un giocatore"""
    number: int
    name: str
    
    def __str__(self) -> str:
        return f"{self.number} {self.name}"


@dataclass
class Team:
    """Rappresenta una squadra"""
    name: str
    players: List[Player] = field(default_factory=list)
    
    def get_roster_string(self) -> str:
        """Ritorna la formazione come stringa"""
        return ", ".join(str(p) for p in self.players if p.name)


@dataclass
class Goal:
    """Rappresenta un gol segnato"""
    scorer_number: int
    scorer_name: str
    team_name: str
    minute: int
    timestamp: datetime


@dataclass
class Match:
    """Rappresenta una partita"""
    venue: str = "Campo Sportivo"
    event_type: str = "Partita Amichevole"
    team_a: Team = field(default_factory=lambda: Team("Squadra A"))
    team_b: Team = field(default_factory=lambda: Team("Squadra B"))
    referee: str = "Arbitro"
    score_a: int = 0
    score_b: int = 0
    goals: List[Goal] = field(default_factory=list)
    
    def add_goal(self, team: str, scorer_number: int, scorer_name: str) -> None:
        """Aggiunge un gol al match"""
        if team == "A":
            self.score_a += 1
            team_name = self.team_a.name
        else:
            self.score_b += 1
            team_name = self.team_b.name
            
        minute = int((datetime.now() - datetime.now().replace(hour=0, minute=0, second=0)).total_seconds() / 60)
        goal = Goal(scorer_number, scorer_name, team_name, minute, datetime.now())
        self.goals.append(goal)
    
    def get_scorers_by_team(self, team_name: str) -> str:
        """Ritorna i marcatori di una squadra"""
        scorers = [f"{g.scorer_number} {g.scorer_name}" for g in self.goals if g.team_name == team_name]
        return ", ".join(scorers) if scorers else "nessuno"