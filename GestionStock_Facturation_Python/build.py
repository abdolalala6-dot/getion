"""
Script de build pour créer l'exécutable Windows
Usage: python build.py
"""
import subprocess
import sys
import os

def build_executable():
    """Créer l'exécutable avec PyInstaller"""
    
    print("="*60)
    print("Construction de l'exécutable Windows")
    print("="*60)
    
    # Paramètres PyInstaller
    args = [
        'pyinstaller',
        '--onefile',                    # Un seul fichier
        '--windowed',                   # Pas de console
        '--name=GestionStock',          # Nom de l'exe
        '--icon=resources/icon.ico',    # Icône (si disponible)
        '--add-data=resources;resources',  # Inclure les ressources
        '--hidden-import=PyQt6',
        '--hidden-import=reportlab',
        '--hidden-import=openpyxl',
        '--hidden-import=pandas',
        '--clean',                      # Nettoyer avant build
        'main.py'
    ]
    
    try:
        print("\n🔨 Lancement de PyInstaller...")
        result = subprocess.run(args, check=True, capture_output=True, text=True)
        
        print("✅ Build réussi!")
        print(f"\n📦 L'exécutable est disponible dans : dist/GestionStock.exe")
        print(f"Taille approximative : ~150 MB")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print("❌ Erreur lors du build:")
        print(e.stderr)
        return False
    except Exception as e:
        print(f"❌ Erreur : {e}")
        return False

def install_pyinstaller():
    """Installer PyInstaller si nécessaire"""
    try:
        import PyInstaller
        print("✅ PyInstaller déjà installé")
        return True
    except ImportError:
        print("📦 Installation de PyInstaller...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], check=True)
            print("✅ PyInstaller installé avec succès")
            return True
        except:
            print("❌ Erreur lors de l'installation de PyInstaller")
            return False

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Build GestionStock & Facturation")
    print("  Pour PME Tunisiennes")
    print("="*60 + "\n")
    
    # Vérifier/installer PyInstaller
    if not install_pyinstaller():
        sys.exit(1)
    
    # Builder l'exécutable
    if build_executable():
        print("\n" + "="*60)
        print("✨ Build terminé avec succès!")
        print("="*60)
        sys.exit(0)
    else:
        print("\n" + "="*60)
        print("❌ Build échoué")
        print("="*60)
        sys.exit(1)
