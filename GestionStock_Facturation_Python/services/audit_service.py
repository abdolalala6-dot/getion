"""
Service d'audit et logging des actions
"""
import logging
from datetime import datetime
from typing import Optional
from db.database import DatabaseService
from services.auth_service import AuthService

logger = logging.getLogger(__name__)

class AuditService:
    """Service pour gérer l'audit des actions"""
    
    @staticmethod
    def log_action(action: str, table_name: str = "", record_id: int = 0, details: str = ""):
        """Enregistrer une action dans l'audit log"""
        try:
            utilisateur = AuthService.get_current_username()
            
            DatabaseService.execute_non_query(
                """INSERT INTO audit_log (action, table_name, record_id, utilisateur, date_action, details) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (action, table_name, record_id, utilisateur, datetime.now(), details)
            )
            
            logger.info(f"Audit: {action} - {utilisateur}")
            
        except Exception as e:
            logger.error(f"Erreur enregistrement audit : {e}")
    
    @staticmethod
    def log_connexion(username: str, success: bool):
        """Logger une tentative de connexion"""
        action = "Connexion réussie" if success else "Échec connexion"
        AuditService.log_action(action, "utilisateurs", 0, f"Utilisateur: {username}")
    
    @staticmethod
    def log_create(table_name: str, record_id: int, details: str = ""):
        """Logger une création"""
        AuditService.log_action(f"Création {table_name}", table_name, record_id, details)
    
    @staticmethod
    def log_update(table_name: str, record_id: int, details: str = ""):
        """Logger une modification"""
        AuditService.log_action(f"Modification {table_name}", table_name, record_id, details)
    
    @staticmethod
    def log_delete(table_name: str, record_id: int, details: str = ""):
        """Logger une suppression"""
        AuditService.log_action(f"Suppression {table_name}", table_name, record_id, details)
    
    @staticmethod
    def log_facture(action: str, numero_facture: str, montant: float):
        """Logger une action sur facture"""
        details = f"Facture {numero_facture}, Montant: {montant:.3f} TND"
        AuditService.log_action(action, "factures", 0, details)
    
    @staticmethod
    def log_stock(article_ref: str, type_mouvement: str, quantite: int):
        """Logger un mouvement de stock"""
        details = f"Article {article_ref}, {type_mouvement}: {quantite}"
        AuditService.log_action("Mouvement stock", "mouvements", 0, details)
    
    @staticmethod
    def get_recent_logs(limit: int = 100):
        """Récupérer les derniers logs"""
        try:
            return DatabaseService.execute_query(
                "SELECT * FROM audit_log ORDER BY date_action DESC LIMIT ?",
                (limit,)
            )
        except Exception as e:
            logger.error(f"Erreur récupération logs : {e}")
            return []
