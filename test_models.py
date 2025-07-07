"""Test per i modelli dati"""
import pytest
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from calcetto_announcer.models import Player, Team, Goal, Match


class TestPlayer:
    """Test classe Player"""
    
    def test_creation(self):
        player = Player(10, "Roberto Baggio")
        assert player.number == 10
        assert player.name == "Roberto Baggio"
    
    def test_string_representation(self):
        player = Player(7, "Del Piero")
        assert str(player) == "7 Del Piero"


class TestTeam:
    """Test classe Team"""
    
    def test_creation(self):
        team = Team("Juventus")
        assert team.name == "Juventus"
        assert len(team.players) == 0
    
    def test_roster_string_empty(self):
        team = Team("Milan")
        assert team.get_roster_string() == ""
    
    def test_roster_string_with_players(self):
        team = Team("Inter")
        team.players = [
            Player(9, "Icardi"),
            Player(10, "Lautaro"),
            Player(0, "")  # Giocatore vuoto, non deve apparire
        ]
        assert team.get_roster_string() == "9 Icardi, 10 Lautaro"


class TestMatch:
    """Test classe Match"""
    
    def test_creation(self):
        match = Match()
        assert match.venue == "Campo Sportivo"
        assert match.event_type == "Partita Amichevole"
        assert match.score_a == 0
        assert match.score_b == 0
    
    def test_add_goal_team_a(self):
        match = Match()
        match.team_a.name = "Roma"
        match.add_goal("A", 9, "Batistuta")
        
        assert match.score_a == 1
        assert match.score_b == 0
        assert len(match.goals) == 1
        assert match.goals[0].scorer_name == "Batistuta"
        assert match.goals[0].team_name == "Roma"
    
    def test_add_goal_team_b(self):
        match = Match()
        match.team_b.name = "Lazio"
        match.add_goal("B", 11, "Immobile")
        
        assert match.score_a == 0
        assert match.score_b == 1
        assert len(match.goals) == 1
        assert match.goals[0].scorer_name == "Immobile"
        assert match.goals[0].team_name == "Lazio"
    
    def test_get_scorers_by_team(self):
        match = Match()
        match.team_a.name = "Napoli"
        match.team_b.name = "Atalanta"
        
        match.add_goal("A", 10, "Maradona")
        match.add_goal("A", 9, "Careca")
        match.add_goal("B", 7, "Ilicic")
        
        assert match.get_scorers_by_team("Napoli") == "10 Maradona, 9 Careca"
        assert match.get_scorers_by_team("Atalanta") == "7 Ilicic"
        assert match.get_scorers_by_team("Juventus") == "nessuno"