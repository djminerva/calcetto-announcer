"""Fix rapido per problemi di dipendenze"""
import subprocess
import sys


def fix_transformers():
    """Downgrade transformers alla versione compatibile"""
    print("Fix dipendenze per Calcetto Announcer")
    print("="*40)
    
    print("\nDowngrade transformers alla versione compatibile...")
    
    try:
        # Disinstalla versione attuale
        subprocess.run([
            sys.executable, "-m", "pip", "uninstall", "-y", "transformers"
        ], check=True)
        
        # Installa versione compatibile
        subprocess.run([
            sys.executable, "-m", "pip", "install", "transformers>=4.35.0,<4.41.0"
        ], check=True)
        
        print("\n✓ Transformers aggiornato con successo!")
        
        # Verifica installazione
        import transformers
        print(f"  Versione installata: {transformers.__version__}")
        
        print("\n✓ Fix completato! Ora puoi avviare l'app con: python main.py")
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Errore durante il fix: {e}")
        print("  Prova manualmente con:")
        print("  pip uninstall -y transformers")
        print("  pip install transformers>=4.35.0,<4.41.0")
    except Exception as e:
        print(f"\n✗ Errore imprevisto: {e}")


if __name__ == "__main__":
    fix_transformers()