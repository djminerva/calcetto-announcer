"""GUI module using PySide6"""
import sys
from datetime import datetime
from typing import List, Optional
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QGridLayout, QFileDialog,
    QMessageBox, QInputDialog, QGroupBox, QSizePolicy
)
from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtGui import QIcon, QPixmap

from models import Match, Team, Player
from tts import TTSPlayer
from llm import LLMGenerator
from storage import TeamStorage, MatchStorage


class TTSThread(QThread):
    """Thread per eseguire TTS senza bloccare GUI"""
    finished = Signal()
    
    def __init__(self, tts_player: TTSPlayer, text: str):
        super().__init__()
        self.tts_player = tts_player
        self.text = text
    
    def run(self):
        self.tts_player.speak(self.text)
        self.finished.emit()


class CalcettoAnnouncerGUI(QMainWindow):
    """Finestra principale dell'applicazione"""
    
    def __init__(self):
        super().__init__()
        self.match = Match()
        self.tts_player = TTSPlayer()
        self.llm_generator = LLMGenerator()
        self.team_storage = TeamStorage()
        self.match_storage = MatchStorage()
        self.current_tts_thread: Optional[TTSThread] = None
        
        # Verifica componenti
        self._check_components()
        
        self.init_ui()
    
    def _check_components(self):
        """Verifica che i componenti siano inizializzati correttamente"""
        if not self.tts_player.tts:
            QMessageBox.warning(
                None, 
                "Avviso TTS",
                "TTS non inizializzato correttamente.\n"
                "Verifica di avere spazio su disco (2GB) per i modelli.\n"
                "L'app continuerà senza sintesi vocale."
            )
        
        if not self.llm_generator.test_connection():
            QMessageBox.information(
                None,
                "Info LLM", 
                "Ollama non disponibile o modello llama3.2:1b non installato.\n"
                "Installa con: ollama pull llama3.2:1b\n"
                "L'app userà testi predefiniti."
            )
    
    def init_ui(self):
        """Inizializza l'interfaccia"""
        self.setWindowTitle("Calcetto Announcer")
        self.setMinimumSize(1200, 800)
        
        # Widget centrale
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        venue_label = QLabel("Campo:")
        self.venue_input = QLineEdit("Campetto Limoneto")
        event_label = QLabel("Evento:")
        self.event_input = QLineEdit("Partita Amichevole")
        
        top_layout.addWidget(venue_label)
        top_layout.addWidget(self.venue_input)
        top_layout.addWidget(event_label)
        top_layout.addWidget(self.event_input)
        top_layout.addStretch()
        
        main_layout.addLayout(top_layout)
        
        # Area centrale con squadre
        teams_layout = QHBoxLayout()
        
        # Squadra A
        self.team_a_group = self._create_team_group("A")
        teams_layout.addWidget(self.team_a_group)
        
        # Centro (arbitro e punteggio)
        center_layout = QVBoxLayout()
        center_layout.addStretch()
        
        referee_label = QLabel("Arbitro:")
        self.referee_input = QLineEdit("Arbitro")
        center_layout.addWidget(referee_label)
        center_layout.addWidget(self.referee_input)
        
        # Punteggio
        self.score_label = QLabel("0 - 0")
        self.score_label.setAlignment(Qt.AlignCenter)
        self.score_label.setStyleSheet("""
            QLabel {
                font-size: 48px;
                font-weight: bold;
                padding: 20px;
                background-color: #f0f0f0;
                border-radius: 10px;
            }
        """)
        self.score_label.mousePressEvent = self._edit_score
        center_layout.addWidget(self.score_label)
        
        center_layout.addStretch()
        teams_layout.addLayout(center_layout)
        
        # Squadra B
        self.team_b_group = self._create_team_group("B")
        teams_layout.addWidget(self.team_b_group)
        
        main_layout.addLayout(teams_layout)
        
        # Bottoni controllo
        controls_layout = QHBoxLayout()
        
        self.btn_gen_intro = QPushButton("Genera Presentazione")
        self.btn_gen_intro.clicked.connect(self.generate_presentation)
        
        self.btn_play = QPushButton("▶ Play")
        self.btn_play.clicked.connect(self.play_audio)
        
        self.btn_pause = QPushButton("⏸ Pausa")
        self.btn_pause.clicked.connect(self.pause_audio)
        
        self.btn_stop = QPushButton("⏹ Stop")
        self.btn_stop.clicked.connect(self.stop_audio)
        
        self.btn_end_match = QPushButton("Fine Partita - Riepilogo")
        self.btn_end_match.clicked.connect(self.end_match)
        
        controls_layout.addWidget(self.btn_gen_intro)
        controls_layout.addWidget(self.btn_play)
        controls_layout.addWidget(self.btn_pause)
        controls_layout.addWidget(self.btn_stop)
        controls_layout.addWidget(self.btn_end_match)
        controls_layout.addStretch()
        
        main_layout.addLayout(controls_layout)
        
        # Aggiorna modello dati iniziale
        self._update_match_data()
    
    def _create_team_group(self, team_id: str) -> QGroupBox:
        """Crea il gruppo per una squadra"""
        group = QGroupBox()
        layout = QVBoxLayout(group)
        
        # Nome squadra
        team_name_layout = QHBoxLayout()
        team_name_label = QLabel(f"Squadra {team_id}:")
        team_name_input = QLineEdit(f"Squadra {team_id}")
        team_name_input.textChanged.connect(self._update_match_data)
        
        btn_save = QPushButton("💾 Salva")
        btn_save.clicked.connect(lambda: self.save_team(team_id))
        
        btn_load = QPushButton("📁 Carica")
        btn_load.clicked.connect(lambda: self.load_team(team_id))
        
        team_name_layout.addWidget(team_name_label)
        team_name_layout.addWidget(team_name_input)
        team_name_layout.addWidget(btn_save)
        team_name_layout.addWidget(btn_load)
        
        layout.addLayout(team_name_layout)
        
        # Giocatori
        players_layout = QGridLayout()
        
        # Headers
        players_layout.addWidget(QLabel("N°"), 0, 0)
        players_layout.addWidget(QLabel("Giocatore"), 0, 1)
        players_layout.addWidget(QLabel(""), 0, 2)
        
        # 10 righe giocatori
        for i in range(10):
            number_input = QLineEdit()
            number_input.setMaximumWidth(60)
            number_input.setPlaceholderText("00")
            number_input.textChanged.connect(self._update_match_data)
            
            name_input = QLineEdit()
            name_input.setPlaceholderText(f"Giocatore {i+1}")
            name_input.textChanged.connect(self._update_match_data)
            
            btn_goal = QPushButton("⚽")
            btn_goal.setMaximumWidth(40)
            btn_goal.clicked.connect(lambda checked, idx=i, t=team_id: self.score_goal(t, idx))
            
            players_layout.addWidget(number_input, i+1, 0)
            players_layout.addWidget(name_input, i+1, 1)
            players_layout.addWidget(btn_goal, i+1, 2)
        
        layout.addLayout(players_layout)
        
        # Salva riferimenti
        setattr(self, f"team_{team_id.lower()}_name", team_name_input)
        setattr(self, f"team_{team_id.lower()}_players", 
                [(players_layout.itemAtPosition(i+1, 0).widget(),
                  players_layout.itemAtPosition(i+1, 1).widget())
                 for i in range(10)])
        
        return group
    
    def _update_match_data(self):
        """Aggiorna i dati del match dal form"""
        self.match.venue = self.venue_input.text()
        self.match.event_type = self.event_input.text()
        self.match.referee = self.referee_input.text()
        
        # Squadra A
        self.match.team_a.name = self.team_a_name.text()
        self.match.team_a.players = []
        for num_input, name_input in self.team_a_players:
            if name_input.text():
                try:
                    number = int(num_input.text()) if num_input.text() else 0
                except ValueError:
                    number = 0
                self.match.team_a.players.append(Player(number, name_input.text()))
        
        # Squadra B
        self.match.team_b.name = self.team_b_name.text()
        self.match.team_b.players = []
        for num_input, name_input in self.team_b_players:
            if name_input.text():
                try:
                    number = int(num_input.text()) if num_input.text() else 0
                except ValueError:
                    number = 0
                self.match.team_b.players.append(Player(number, name_input.text()))
    
    def _edit_score(self, event):
        """Permette di modificare il punteggio manualmente"""
        score_a, ok1 = QInputDialog.getInt(self, "Punteggio", f"{self.match.team_a.name}:", 
                                           self.match.score_a, 0, 99)
        if ok1:
            score_b, ok2 = QInputDialog.getInt(self, "Punteggio", f"{self.match.team_b.name}:", 
                                              self.match.score_b, 0, 99)
            if ok2:
                self.match.score_a = score_a
                self.match.score_b = score_b
                self._update_score_display()
    
    def _update_score_display(self):
        """Aggiorna visualizzazione punteggio"""
        self.score_label.setText(f"{self.match.score_a} - {self.match.score_b}")
    
    def score_goal(self, team: str, player_idx: int):
        """Gestisce segnatura di un gol"""
        if team == "A":
            players = self.team_a_players
            player_list = self.match.team_a.players
        else:
            players = self.team_b_players
            player_list = self.match.team_b.players
        
        if player_idx < len(player_list) and player_list[player_idx].name:
            player = player_list[player_idx]
            self.match.add_goal(team, player.number, player.name)
            self._update_score_display()
            
            # Genera e leggi testo gol
            params = {
                "scorer_number": player.number,
                "scorer_name": player.name,
                "team_name": self.match.team_a.name if team == "A" else self.match.team_b.name,
                "team_a_name": self.match.team_a.name,
                "team_b_name": self.match.team_b.name,
                "score_a": self.match.score_a,
                "score_b": self.match.score_b
            }
            
            text = self.llm_generator.generate_goal_text(params)
            self._speak_text(text)
    
    def generate_presentation(self):
        """Genera e leggi presentazione"""
        params = {
            "venue": self.match.venue,
            "event_type": self.match.event_type,
            "team_a_name": self.match.team_a.name,
            "team_b_name": self.match.team_b.name,
            "roster_a": self.match.team_a.get_roster_string(),
            "roster_b": self.match.team_b.get_roster_string(),
            "referee": self.match.referee
        }
        
        text = self.llm_generator.generate_presentation(params)
        self._speak_text(text)
    
    def end_match(self):
        """Genera riepilogo finale"""
        params = {
            "venue": self.match.venue,
            "team_a_name": self.match.team_a.name,
            "team_b_name": self.match.team_b.name,
            "score_a": self.match.score_a,
            "score_b": self.match.score_b,
            "scorers_a": self.match.get_scorers_by_team(self.match.team_a.name),
            "scorers_b": self.match.get_scorers_by_team(self.match.team_b.name),
            "referee": self.match.referee
        }
        
        text = self.llm_generator.generate_recap(params)
        self._speak_text(text)
        
        # Salva log partita
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        match_data = {
            "timestamp": timestamp,
            "venue": self.match.venue,
            "event_type": self.match.event_type,
            "team_a": {
                "name": self.match.team_a.name,
                "score": self.match.score_a,
                "players": [{"number": p.number, "name": p.name} for p in self.match.team_a.players]
            },
            "team_b": {
                "name": self.match.team_b.name,
                "score": self.match.score_b,
                "players": [{"number": p.number, "name": p.name} for p in self.match.team_b.players]
            },
            "referee": self.match.referee,
            "goals": [
                {
                    "scorer_number": g.scorer_number,
                    "scorer_name": g.scorer_name,
                    "team_name": g.team_name,
                    "minute": g.minute
                } for g in self.match.goals
            ]
        }
        self.match_storage.save_match_log(match_data, f"match_{timestamp}")
    
    def _speak_text(self, text: str):
        """Avvia TTS in thread separato"""
        if self.current_tts_thread and self.current_tts_thread.isRunning():
            self.tts_player.stop()
            self.current_tts_thread.wait()
        
        self.current_tts_thread = TTSThread(self.tts_player, text)
        self.current_tts_thread.start()
    
    def play_audio(self):
        """Riprendi audio"""
        self.tts_player.resume()
    
    def pause_audio(self):
        """Pausa audio"""
        self.tts_player.pause()
    
    def stop_audio(self):
        """Ferma audio"""
        self.tts_player.stop()
    
    def save_team(self, team_id: str):
        """Salva formazione"""
        team = self.match.team_a if team_id == "A" else self.match.team_b
        
        filename, _ = QFileDialog.getSaveFileName(
            self, f"Salva Squadra {team_id}", 
            f"data/teams/{team.name}.json",
            "JSON Files (*.json)"
        )
        
        if filename:
            if self.team_storage.save_team(team, filename):
                QMessageBox.information(self, "Successo", "Squadra salvata!")
    
    def load_team(self, team_id: str):
        """Carica formazione"""
        filename, _ = QFileDialog.getOpenFileName(
            self, f"Carica Squadra {team_id}",
            "data/teams",
            "JSON Files (*.json)"
        )
        
        if filename:
            team = self.team_storage.load_team(filename)
            if team:
                # Aggiorna GUI
                if team_id == "A":
                    self.team_a_name.setText(team.name)
                    players = self.team_a_players
                else:
                    self.team_b_name.setText(team.name)
                    players = self.team_b_players
                
                for i, (num_input, name_input) in enumerate(players):
                    if i < len(team.players):
                        num_input.setText(str(team.players[i].number) if team.players[i].number else "")
                        name_input.setText(team.players[i].name)
                    else:
                        num_input.clear()
                        name_input.clear()
                
                self._update_match_data()
                QMessageBox.information(self, "Successo", "Squadra caricata!")