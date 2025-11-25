"""
Script pour exécuter tous les tests unitaires
"""
import sys
import unittest
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

def run_all_tests():
    """Exécuter tous les tests et afficher un rapport"""
    # Découvrir tous les tests dans le répertoire tests
    loader = unittest.TestLoader()
    start_dir = Path(__file__).parent
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Exécuter les tests avec verbosité
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Retourner code de sortie (0 = succès, 1 = échec)
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    sys.exit(run_all_tests())
