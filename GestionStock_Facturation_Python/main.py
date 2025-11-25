"""
Point d'entrée de l'application Gestion Stock & Facturation
Pour PME Tunisiennes
"""
import sys
import logging
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from ui.login_form import LoginForm
from ui.widgets.design_system import DesignSystem
from db.database import DatabaseService
from db.migrations import run_all_migrations
from utils.logger import setup_logger

# Configuration du logger
setup_logger()
logger = logging.getLogger(__name__)

def main():
    """Fonction principale"""
    try:
        logger.info("=" * 60)
        logger.info("Démarrage de l'application Gestion Stock & Facturation")
        logger.info("=" * 60)
        
        # Créer application PyQt6
        app = QApplication(sys.argv)
        app.setApplicationName("Gestion Stock & Facturation")
        app.setOrganizationName("TechPro Solutions")
        
        # Appliquer design system global
        DesignSystem.apply_global_stylesheet(app)
        
        # Initialiser base de données
        logger.info("Initialisation de la base de données...")
        DatabaseService.initialize_database()
        logger.info("Base de données initialisée avec succès")
        
        # Exécuter les migrations
        logger.info("Exécution des migrations...")
        run_all_migrations()
        logger.info("Migrations exécutées avec succès")
        
        # Créer et afficher formulaire de connexion
        logger.info("Ouverture du formulaire de connexion...")
        login_form = LoginForm()
        login_form.show()
        
        # Démarrer boucle événements
        exit_code = app.exec()
        
        logger.info("Application terminée")
        logger.info("=" * 60)
        
        return exit_code
        
    except Exception as e:
        logger.error(f"Erreur critique au démarrage : {e}", exc_info=True)
        
        # Afficher message d'erreur
        app = QApplication(sys.argv)
        QMessageBox.critical(
            None,
            "Erreur Critique",
            f"Impossible de démarrer l'application:\n\n{str(e)}\n\nConsultez les logs pour plus de détails."
        )
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
