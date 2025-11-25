"""
Fonctions utilitaires
"""
from datetime import datetime, timedelta
import re

def format_currency(amount: float, currency: str = 'TND') -> str:
    """Formater montant en devise"""
    return f"{amount:,.3f} {currency}".replace(',', ' ')

def format_date(date: datetime, format: str = '%d/%m/%Y') -> str:
    """Formater date"""
    if isinstance(date, str):
        date = datetime.fromisoformat(date)
    return date.strftime(format)

def validate_nif(nif: str) -> bool:
    """Valider numéro NIF tunisien (8 chiffres + lettres)"""
    pattern = r'^\d{8}(/[A-Z](/[A-Z](/\d{3})?)?)?$'
    return bool(re.match(pattern, nif))

def validate_email(email: str) -> bool:
    """Valider adresse email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_phone(phone: str) -> bool:
    """Valider numéro téléphone tunisien"""
    # Format: 71 234 567 ou 20 123 456 ou +216 71 234 567
    pattern = r'^(\+216\s?)?[2-9]\d(\s?\d{3}){2}$'
    return bool(re.match(pattern, phone))

def calculate_date_echeance(date_facture: datetime, delai_jours: int) -> datetime:
    """Calculer date échéance"""
    return date_facture + timedelta(days=delai_jours)

def truncate_text(text: str, max_length: int = 50) -> str:
    """Tronquer texte"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + '...'
