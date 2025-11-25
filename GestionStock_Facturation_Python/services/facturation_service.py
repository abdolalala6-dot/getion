"""
Service de facturation et calculs TVA
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from db.database import DatabaseService
from config import TVA_RATES

logger = logging.getLogger(__name__)

class FacturationService:
    """Service pour gérer la facturation"""
    
    @staticmethod
    def generate_facture_numero() -> str:
        """Générer numéro de facture FA2025-00001"""
        try:
            result = DatabaseService.execute_scalar(
                "SELECT MAX(CAST(SUBSTR(numero_facture, -5) AS INTEGER)) FROM factures"
            )
            max_num = result if result else 0
            new_num = max_num + 1
            return f"FA2025-{str(new_num).zfill(5)}"
        except Exception as e:
            logger.error(f"Erreur génération numéro facture : {e}")
            return f"FA2025-00001"
    
    @staticmethod
    def generate_devis_numero() -> str:
        """Générer numéro de devis DV2025-00001"""
        try:
            result = DatabaseService.execute_scalar(
                "SELECT MAX(CAST(SUBSTR(numero_devis, -5) AS INTEGER)) FROM devis"
            )
            max_num = result if result else 0
            new_num = max_num + 1
            return f"DV2025-{str(new_num).zfill(5)}"
        except Exception as e:
            logger.error(f"Erreur génération numéro devis : {e}")
            return f"DV2025-00001"
    
    @staticmethod
    def calculate_montant_ttc(montant_ht: float, taux_tva: float) -> float:
        """Calculer montant TTC"""
        return round(montant_ht * (1 + taux_tva), 3)
    
    @staticmethod
    def calculate_montant_tva(montant_ht: float, taux_tva: float) -> float:
        """Calculer montant TVA"""
        return round(montant_ht * taux_tva, 3)
    
    @staticmethod
    def calculate_ligne_totaux(quantite: int, prix_unitaire_ht: float, taux_tva: float) -> Dict[str, float]:
        """Calculer totaux d'une ligne"""
        montant_ht = round(quantite * prix_unitaire_ht, 3)
        montant_tva = round(montant_ht * taux_tva, 3)
        montant_ttc = round(montant_ht + montant_tva, 3)
        
        return {
            'montant_ht': montant_ht,
            'montant_tva': montant_tva,
            'montant_ttc': montant_ttc
        }
    
    @staticmethod
    def calculate_document_totaux(lignes: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculer totaux d'un document (facture ou devis)"""
        montant_ht_total = 0.0
        montant_tva_total = 0.0
        montant_ttc_total = 0.0
        
        for ligne in lignes:
            montant_ht_total += ligne.get('montant_ht', 0)
            montant_tva_total += ligne.get('montant_tva', 0)
            montant_ttc_total += ligne.get('montant_ttc', 0)
        
        return {
            'montant_ht': round(montant_ht_total, 3),
            'montant_tva': round(montant_tva_total, 3),
            'montant_ttc': round(montant_ttc_total, 3)
        }
    
    @staticmethod
    def calculate_tva_by_rate(lignes: List[Dict[str, Any]]) -> Dict[float, float]:
        """Calculer TVA par taux (pour rapport TVA)"""
        tva_by_rate = {}
        
        for ligne in lignes:
            taux = ligne.get('taux_tva', 0)
            montant_tva = ligne.get('montant_tva', 0)
            
            if taux not in tva_by_rate:
                tva_by_rate[taux] = 0.0
            
            tva_by_rate[taux] += montant_tva
        
        return {k: round(v, 3) for k, v in tva_by_rate.items()}
    
    @staticmethod
    def calculate_date_echeance(date_facture: datetime, delai_jours: int) -> datetime:
        """Calculer date d'échéance"""
        return date_facture + timedelta(days=delai_jours)
    
    @staticmethod
    def get_statut_facture(montant_ttc: float, montant_paye: float, date_echeance: datetime) -> str:
        """Déterminer statut d'une facture"""
        montant_restant = montant_ttc - montant_paye
        
        if montant_restant <= 0.001:
            return "Payée"
        elif montant_paye > 0:
            return "Partiellement payée"
        elif datetime.now() > date_echeance:
            return "En retard"
        else:
            return "Validée"
