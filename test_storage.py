"""Test per il modulo storage"""
import pytest
import tempfile
import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from calcetto_announcer.storage import TeamStorage
from calcetto_announcer.models import Team, Player


class TestTeamStorage:
    """Test classe TeamStorage"""
    
    @pytest.fixture
    def temp_dir(self):
        """Crea directory temporanea per i test"""
        temp_path = tempfile.mkdtemp()
        yield temp_path
        shutil.rmtree(temp_path)
    
    @pytest.fixture
    def storage(self, temp_dir):
        """Crea istanza TeamStorage con directory temporanea"""
        return TeamStorage(temp_dir)
    
    def test_save_and_load_team(self, storage):
        """Test salvataggio e caricamento squadra"""
        # Crea squadra
        team = Team("Test FC")
        team.players = [
            Player(1, "Portiere"),
            Player(10, "Attaccante"),
            Player(7, "Ala")
        ]
        
        # Salva
        assert storage.save_team(team, "test_team")
        
        # Carica
        loaded_team = storage.load_team("test_team")
        assert loaded_team is not None
        assert loaded_team.name == "Test FC"
        assert len(loaded_team.players) == 10  # Sempre 10 giocatori
        assert loaded_team.players[0].name == "Portiere"
        assert loaded_team.players[1].number == 10
    
    def test_list_saved_teams(self, storage):
        """Test elenco squadre salvate"""
        # Salva alcune squadre
        team1 = Team("Squadra A")
        team2 = Team("Squadra B")
        
        storage.save_team(team1, "squadra_a")
        storage.save_team(team2, "squadra_b")
        
        teams = storage.list_saved_teams()
        assert len(teams) == 2
        assert "squadra_a" in teams
        assert "squadra_b" in teams
    
    def test_delete_team(self, storage):
        """Test eliminazione squadra"""
        team = Team("Da Eliminare")
        storage.save_team(team, "da_eliminare")
        
        assert "da_eliminare" in storage.list_saved_teams()
        assert storage.delete_team("da_eliminare")
        assert "da_eliminare" not in storage.list_saved_teams()