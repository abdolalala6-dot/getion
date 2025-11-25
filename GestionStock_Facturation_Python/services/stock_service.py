"""
Service de gestion du stock
"""
import logging
from datetime import datetime
from typing import List, Dict, Any
from db.database import DatabaseService
from services.audit_service import AuditService

logger = logging.getLogger(__name__)

class StockService:
    """Service pour gérer le stock"""
    
    @staticmethod
    def ajouter_mouvement(article_id: int, type_mouvement: str, quantite: int, 
                         reference: str = "", notes: str = "", utilisateur: str = ""):
        """Ajouter un mouvement de stock"""
        try:
            # Enregistrer mouvement
            DatabaseService.execute_non_query(
                """INSERT INTO mouvements (article_id, type, quantite, reference_document, notes, utilisateur, date_mouvement)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (article_id, type_mouvement, quantite, reference, notes, utilisateur, datetime.now())
            )
            
            # Mettre à jour stock article
            if type_mouvement == "Entrée":
                DatabaseService.execute_non_query(
                    "UPDATE articles SET stock = stock + ? WHERE id = ?",
                    (quantite, article_id)
                )
            elif type_mouvement == "Sortie":
                DatabaseService.execute_non_query(
                    "UPDATE articles SET stock = stock - ? WHERE id = ?",
                    (quantite, article_id)
                )
            
            # Log audit
            article = DatabaseService.execute_query("SELECT reference FROM articles WHERE id = ?", (article_id,))
            if article:
                AuditService.log_stock(article[0]['reference'], type_mouvement, quantite)
            
            logger.info(f"Mouvement stock ajouté: {type_mouvement} x{quantite}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur ajout mouvement : {e}")
            return False
    
    @staticmethod
    def get_stock_alerts() -> List[Dict[str, Any]]:
        """Récupérer articles avec stock faible"""
        try:
            return DatabaseService.execute_query(
                "SELECT * FROM articles WHERE stock < stock_mini AND actif = 1 ORDER BY stock ASC"
            )
        except Exception as e:
            logger.error(f"Erreur récupération alertes stock : {e}")
            return []
    
    @staticmethod
    def get_mouvements_article(article_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupérer historique mouvements d'un article"""
        try:
            return DatabaseService.execute_query(
                """SELECT m.*, a.reference, a.designation 
                   FROM mouvements m
                   JOIN articles a ON m.article_id = a.id
                   WHERE m.article_id = ?
                   ORDER BY m.date_mouvement DESC
                   LIMIT ?""",
                (article_id, limit)
            )
        except Exception as e:
            logger.error(f"Erreur récupération mouvements : {e}")
            return []
    
    @staticmethod
    def valider_stock_disponible(article_id: int, quantite_demandee: int) -> bool:
        """Vérifier si quantité disponible en stock"""
        try:
            result = DatabaseService.execute_scalar(
                "SELECT stock FROM articles WHERE id = ?",
                (article_id,)
            )
            return result >= quantite_demandee if result else False
        except Exception as e:
            logger.error(f"Erreur validation stock : {e}")
            return False
    
    @staticmethod
    def get_valeur_stock() -> float:
        """Calculer valeur totale du stock"""
        try:
            result = DatabaseService.execute_scalar(
                "SELECT SUM(stock * prix_ht * (1 + taux_tva)) FROM articles WHERE actif = 1"
            )
            return round(result, 3) if result else 0.0
        except Exception as e:
            logger.error(f"Erreur calcul valeur stock : {e}")
            return 0.0
