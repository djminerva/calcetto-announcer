"""Crea file .gitkeep per mantenere directory vuote in git"""
from pathlib import Path

dirs = [
    "data/teams",
    "data/matches",
    "voices",
    "build",
    "src/calcetto_announcer/resources"
]

for dir_path in dirs:
    path = Path(dir_path)
    path.mkdir(parents=True, exist_ok=True)
    gitkeep = path / ".gitkeep"
    gitkeep.touch()
    print(f"Created: {gitkeep}")

print("\n✓ Tutti i file .gitkeep creati!")