"""Calcetto Announcer - TTS announcer for football matches"""
__version__ = "1.0.0"
__author__ = "CalcettoSoft"

from .gui import CalcettoAnnouncerGUI
from .models import Match, Team, Player, Goal
from .tts import TTSPlayer
from .llm import LLMGenerator
from .storage import TeamStorage, MatchStorage

__all__ = [
    "CalcettoAnnouncerGUI",
    "Match", "Team", "Player", "Goal",
    "TTSPlayer",
    "LLMGenerator", 
    "TeamStorage", "MatchStorage"
]