"""
Modèles de données
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List

@dataclass
class Article:
    """Modèle Article"""
    reference: str
    designation: str
    category: str
    prix_ht: float
    taux_tva: float
    stock: int
    stock_mini: int
    code_barres: str = ""
    description: str = ""
    actif: int = 1
    id: Optional[int] = None
    date_creation: Optional[datetime] = None
    date_modification: Optional[datetime] = None
    
    @property
    def prix_ttc(self) -> float:
        """Calculer prix TTC"""
        return round(self.prix_ht * (1 + self.taux_tva), 3)
    
    @property
    def montant_tva(self) -> float:
        """Calculer montant TVA"""
        return round(self.prix_ht * self.taux_tva, 3)
    
    @property
    def stock_alert(self) -> bool:
        """Vérifier si stock en alerte"""
        return self.stock < self.stock_mini

@dataclass
class Client:
    """Modèle Client"""
    code: str
    nom: str
    email: str = ""
    telephone: str = ""
    adresse: str = ""
    code_postal: str = ""
    ville: str = ""
    nif: str = ""
    rib: str = ""
    remise_percent: float = 0.0
    delai_paiement: int = 30
    actif: int = 1
    id: Optional[int] = None
    date_creation: Optional[datetime] = None

@dataclass
class Facture:
    """Modèle Facture"""
    numero_facture: str
    client_id: int
    date_facture: datetime
    date_echeance: datetime
    montant_ht: float
    montant_tva: float
    montant_ttc: float
    montant_paye: float = 0.0
    statut: str = "Brouillon"
    conditions: str = ""
    notes: str = ""
    utilisateur: str = ""
    id: Optional[int] = None
    date_creation: Optional[datetime] = None
    lignes: List['FactureLigne'] = field(default_factory=list)
    
    @property
    def montant_restant(self) -> float:
        """Calculer montant restant"""
        return round(self.montant_ttc - self.montant_paye, 3)
    
    @property
    def est_payee(self) -> bool:
        """Vérifier si facture payée"""
        return self.montant_restant <= 0.001

@dataclass
class FactureLigne:
    """Modèle Ligne de facture"""
    facture_id: int
    article_id: int
    designation: str
    quantite: int
    prix_unitaire_ht: float
    taux_tva: float
    montant_ht: float
    montant_tva: float
    montant_ttc: float
    id: Optional[int] = None

@dataclass
class Devis:
    """Modèle Devis"""
    numero_devis: str
    client_id: int
    date_devis: datetime
    date_validite: datetime
    montant_ht: float
    montant_tva: float
    montant_ttc: float
    statut: str = "Brouillon"
    conditions: str = ""
    notes: str = ""
    utilisateur: str = ""
    id: Optional[int] = None
    date_creation: Optional[datetime] = None
    lignes: List['DevisLigne'] = field(default_factory=list)

@dataclass
class DevisLigne:
    """Modèle Ligne de devis"""
    devis_id: int
    article_id: int
    designation: str
    quantite: int
    prix_unitaire_ht: float
    taux_tva: float
    montant_ht: float
    montant_tva: float
    montant_ttc: float
    id: Optional[int] = None

@dataclass
class Reglement:
    """Modèle Règlement"""
    facture_id: int
    date_reglement: datetime
    montant: float
    mode: str
    numero_reference: str = ""
    notes: str = ""
    utilisateur: str = ""
    id: Optional[int] = None
    date_creation: Optional[datetime] = None

@dataclass
class Utilisateur:
    """Modèle Utilisateur"""
    username: str
    password: str
    role: str
    nom: str
    email: str = ""
    actif: int = 1
    id: Optional[int] = None
    date_creation: Optional[datetime] = None
    date_derniere_connexion: Optional[datetime] = None

@dataclass
class Mouvement:
    """Modèle Mouvement de stock"""
    article_id: int
    type: str  # 'Entrée' ou 'Sortie'
    quantite: int
    reference_document: str = ""
    notes: str = ""
    utilisateur: str = ""
    id: Optional[int] = None
    date_mouvement: Optional[datetime] = None
