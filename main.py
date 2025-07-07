"""Entry point for Calcetto Announcer"""
import sys
import os
import json
from pathlib import Path

# Aggiungi src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt
from gui import CalcettoAnnouncerGUI


def load_config():
    """Carica configurazione"""
    config_path = Path("config.json")
    if config_path.exists():
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except:
            pass
    return None


def main():
    """Avvia l'applicazione"""
    # Abilita DPI scaling per schermi ad alta risoluzione
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("Calcetto Announcer")
    app.setOrganizationName("CalcettoSoft")
    
    # Carica configurazione
    config = load_config()
    
    # Imposta stile
    if config and "gui" in config:
        app.setStyle(config["gui"].get("theme", "Fusion"))
    else:
        app.setStyle("Fusion")
    
    try:
        # Crea e mostra finestra principale
        window = CalcettoAnnouncerGUI()
        
        # Applica dimensioni da config
        if config and "gui" in config:
            window.resize(
                config["gui"].get("window_width", 1200),
                config["gui"].get("window_height", 800)
            )
        
        window.show()
        
        sys.exit(app.exec())
        
    except Exception as e:
        QMessageBox.critical(
            None,
            "Errore Critico",
            f"Impossibile avviare l'applicazione:\n{str(e)}\n\n"
            "Prova a eseguire 'python setup.py' per verificare l'installazione."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()