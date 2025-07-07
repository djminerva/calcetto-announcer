"""Test per il modulo LLM"""
import pytest
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from llm import LLMGenerator


class TestLLMGenerator:
    """Test classe LLMGenerator"""
    
    @pytest.fixture
    def llm(self):
        """Crea istanza LLMGenerator con mock"""
        with patch.object(LLMGenerator, '_check_ollama', return_value=True):
            return LLMGenerator()
    
    def test_fallback_presentation(self, llm):
        """Test generazione presentazione con fallback"""
        with patch.object(llm, '_generate', return_value=None):
            params = {
                'venue': 'Stadio Test',
                'event_type': 'Finale',
                'team_a_name': 'Squadra A',
                'team_b_name': 'Squadra B',
                'roster_a': '1 Portiere, 10 Attaccante',
                'roster_b': '1 Portiere, 9 Centravanti',
                'referee': 'Sig. Rossi'
            }
            
            result = llm.generate_presentation(params)
            assert "Stadio Test" in result
            assert "Squadra A" in result
            assert "Squadra B" in result
    
    def test_fallback_goal(self, llm):
        """Test generazione testo gol con fallback"""
        with patch.object(llm, '_generate', return_value=None):
            params = {
                'scorer_number': 10,
                'scorer_name': 'Del Piero',
                'team_name': 'Juventus',
                'team_a_name': 'Juventus',
                'team_b_name': 'Milan',
                'score_a': 1,
                'score_b': 0
            }
            
            result = llm.generate_goal_text(params)
            assert "GOOOOOL" in result
            assert "Del Piero" in result
            assert "1 - 0" in result
    
    def test_truncate_long_text(self, llm):
        """Test troncamento testi troppo lunghi"""
        long_text = "A" * 1500
        with patch.object(llm, '_generate', return_value=long_text):
            params = {
                'venue': 'Test',
                'event_type': 'Test',
                'team_a_name': 'A',
                'team_b_name': 'B',
                'roster_a': '',
                'roster_b': '',
                'referee': 'Test'
            }
            
            result = llm.generate_presentation(params)
            assert len(result) == 1200
            assert result.endswith("...")
    
    @patch('subprocess.run')
    def test_generate_with_ollama(self, mock_run, llm):
        """Test generazione con Ollama mock"""
        mock_run.return_value = MagicMock(
            stdout="Testo generato da Ollama",
            returncode=0
        )
        
        result = llm._generate("Test prompt")
        assert result == "Testo generato da Ollama"
        mock_run.assert_called_once()