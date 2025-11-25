"""
Module de validation des données
Validations pour NIF tunisien, RIB, Email, Téléphone, etc.
"""
import re
import logging
from typing import Tuple, Optional

logger = logging.getLogger(__name__)


class Validators:
    """Classe utilitaire pour valider les données"""
    
    # Patterns regex
    NIF_PATTERN = r'^\d{7,8}\/[A-Z]\/[A-Z]\/\d{3}$'
    RIB_PATTERN = r'^TN\d{2}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{2}$'
    EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    PHONE_TN_PATTERN = r'^(\+216|00216)?[2-9]\d{7}$'
    CODE_POSTAL_TN_PATTERN = r'^\d{4}$'
    
    @staticmethod
    def validate_nif(nif: str) -> Tuple[bool, str]:
        """
        Valider un numéro N.I.F. tunisien
        Format: 1234567/A/M/000 ou 12345678/A/M/000
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not nif or not isinstance(nif, str):
            return False, "N.I.F. requis"
        
        nif = nif.strip().upper()
        
        if not re.match(Validators.NIF_PATTERN, nif):
            return False, "Format N.I.F. invalide (ex: 1234567/A/M/000)"
        
        return True, ""
    
    @staticmethod
    def validate_rib(rib: str) -> Tuple[bool, str]:
        """
        Valider un R.I.B. tunisien
        Format: TN59 0001 2345 6789 0123 4567 89
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not rib or not isinstance(rib, str):
            return False, "R.I.B. requis"
        
        rib = rib.strip().upper()
        
        if not re.match(Validators.RIB_PATTERN, rib):
            return False, "Format R.I.B. invalide (ex: TN59 0001 2345 6789 0123 4567 89)"
        
        # Vérifier que commence par TN
        if not rib.startswith('TN'):
            return False, "R.I.B. tunisien doit commencer par 'TN'"
        
        return True, ""
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """
        Valider une adresse email
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not email or not isinstance(email, str):
            return False, "Email requis"
        
        email = email.strip().lower()
        
        if not re.match(Validators.EMAIL_PATTERN, email):
            return False, "Format email invalide"
        
        if len(email) > 255:
            return False, "Email trop long (max 255 caractères)"
        
        return True, ""
    
    @staticmethod
    def validate_phone_tn(phone: str) -> Tuple[bool, str]:
        """
        Valider un numéro de téléphone tunisien
        Formats acceptés: 71234567, +21671234567, 0021671234567
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not phone or not isinstance(phone, str):
            return False, "Téléphone requis"
        
        # Nettoyer (enlever espaces et tirets)
        phone = re.sub(r'[\s\-]', '', phone.strip())
        
        if not re.match(Validators.PHONE_TN_PATTERN, phone):
            return False, "Format téléphone invalide (ex: 71234567)"
        
        return True, ""
    
    @staticmethod
    def validate_code_postal_tn(code_postal: str) -> Tuple[bool, str]:
        """
        Valider un code postal tunisien (4 chiffres)
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not code_postal or not isinstance(code_postal, str):
            return False, "Code postal requis"
        
        code_postal = code_postal.strip()
        
        if not re.match(Validators.CODE_POSTAL_TN_PATTERN, code_postal):
            return False, "Code postal invalide (4 chiffres requis)"
        
        return True, ""
    
    @staticmethod
    def validate_reference(reference: str, prefix: str = "") -> Tuple[bool, str]:
        """
        Valider une référence (article, client, etc.)
        
        Args:
            reference: Référence à valider
            prefix: Préfixe optionnel requis
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not reference or not isinstance(reference, str):
            return False, "Référence requise"
        
        reference = reference.strip().upper()
        
        if len(reference) < 3:
            return False, "Référence trop courte (min 3 caractères)"
        
        if len(reference) > 50:
            return False, "Référence trop longue (max 50 caractères)"
        
        if prefix and not reference.startswith(prefix):
            return False, f"Référence doit commencer par '{prefix}'"
        
        # Vérifier caractères autorisés (alphanumériques, tirets, underscores)
        if not re.match(r'^[A-Z0-9\-_]+$', reference):
            return False, "Caractères invalides (alphanumérique, -, _ uniquement)"
        
        return True, ""
    
    @staticmethod
    def validate_prix(prix: float, min_value: float = 0.0) -> Tuple[bool, str]:
        """
        Valider un prix
        
        Args:
            prix: Prix à valider
            min_value: Valeur minimale autorisée
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if prix is None:
            return False, "Prix requis"
        
        try:
            prix = float(prix)
        except (ValueError, TypeError):
            return False, "Prix invalide (nombre requis)"
        
        if prix < min_value:
            return False, f"Prix doit être >= {min_value}"
        
        if prix > 999999999.999:
            return False, "Prix trop élevé"
        
        return True, ""
    
    @staticmethod
    def validate_quantite(quantite: int, min_value: int = 1) -> Tuple[bool, str]:
        """
        Valider une quantité
        
        Args:
            quantite: Quantité à valider
            min_value: Valeur minimale autorisée
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if quantite is None:
            return False, "Quantité requise"
        
        try:
            quantite = int(quantite)
        except (ValueError, TypeError):
            return False, "Quantité invalide (nombre entier requis)"
        
        if quantite < min_value:
            return False, f"Quantité doit être >= {min_value}"
        
        if quantite > 999999:
            return False, "Quantité trop élevée"
        
        return True, ""
    
    @staticmethod
    def validate_taux_tva(taux: float) -> Tuple[bool, str]:
        """
        Valider un taux de TVA tunisien (0%, 7%, 19%)
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if taux is None:
            return False, "Taux TVA requis"
        
        try:
            taux = float(taux)
        except (ValueError, TypeError):
            return False, "Taux TVA invalide"
        
        taux_autorises = [0.0, 0.07, 0.19]
        
        if taux not in taux_autorises:
            return False, "Taux TVA invalide (0%, 7%, ou 19% uniquement)"
        
        return True, ""
    
    @staticmethod
    def validate_password(password: str, min_length: int = 8) -> Tuple[bool, str]:
        """
        Valider un mot de passe
        Exigences: min 8 caractères, 1 majuscule, 1 minuscule, 1 chiffre
        
        Args:
            password: Mot de passe à valider
            min_length: Longueur minimale
            
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not password or not isinstance(password, str):
            return False, "Mot de passe requis"
        
        if len(password) < min_length:
            return False, f"Mot de passe trop court (min {min_length} caractères)"
        
        if len(password) > 128:
            return False, "Mot de passe trop long (max 128 caractères)"
        
        # Vérifier présence d'au moins une majuscule
        if not re.search(r'[A-Z]', password):
            return False, "Mot de passe doit contenir au moins une majuscule"
        
        # Vérifier présence d'au moins une minuscule
        if not re.search(r'[a-z]', password):
            return False, "Mot de passe doit contenir au moins une minuscule"
        
        # Vérifier présence d'au moins un chiffre
        if not re.search(r'\d', password):
            return False, "Mot de passe doit contenir au moins un chiffre"
        
        return True, ""
    
    @staticmethod
    def sanitize_string(text: str, max_length: Optional[int] = None) -> str:
        """
        Nettoyer et sécuriser une chaîne de caractères
        
        Args:
            text: Texte à nettoyer
            max_length: Longueur maximale optionnelle
            
        Returns:
            str: Texte nettoyé
        """
        if not text:
            return ""
        
        # Convertir en string
        text = str(text).strip()
        
        # Enlever caractères de contrôle
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        
        # Limiter longueur si spécifié
        if max_length and len(text) > max_length:
            text = text[:max_length]
        
        return text
    
    @staticmethod
    def validate_text_length(text: str, field_name: str, 
                            min_length: int = 1, max_length: int = 255) -> Tuple[bool, str]:
        """
        Valider la longueur d'un texte
        
        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        if not text or not isinstance(text, str):
            if min_length > 0:
                return False, f"{field_name} requis"
            return True, ""
        
        text = text.strip()
        
        if len(text) < min_length:
            return False, f"{field_name} trop court (min {min_length} caractères)"
        
        if len(text) > max_length:
            return False, f"{field_name} trop long (max {max_length} caractères)"
        
        return True, ""


# Fonction helper pour valider plusieurs champs
def validate_fields(validators_dict: dict) -> Tuple[bool, list]:
    """
    Valider plusieurs champs à la fois
    
    Args:
        validators_dict: Dict {field_name: (validator_func, value, *args)}
        
    Returns:
        Tuple[bool, list]: (all_valid, list_of_errors)
        
    Example:
        is_valid, errors = validate_fields({
            'email': (Validators.validate_email, email_value),
            'phone': (Validators.validate_phone_tn, phone_value),
            'prix': (Validators.validate_prix, prix_value, 0.0)
        })
    """
    errors = []
    
    for field_name, validator_data in validators_dict.items():
        validator_func = validator_data[0]
        value = validator_data[1]
        args = validator_data[2:] if len(validator_data) > 2 else ()
        
        try:
            is_valid, error_msg = validator_func(value, *args)
            if not is_valid:
                errors.append(f"{field_name}: {error_msg}")
        except Exception as e:
            logger.error(f"Erreur validation {field_name}: {e}")
            errors.append(f"{field_name}: Erreur de validation")
    
    return len(errors) == 0, errors
