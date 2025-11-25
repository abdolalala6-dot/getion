"""
Tests unitaires pour le module validators
"""
import unittest
import sys
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.validators import Validators, validate_fields


class TestValidators(unittest.TestCase):
    """Tests pour la classe Validators"""
    
    def test_validate_nif_valid(self):
        """Test validation NIF valide"""
        valid_nifs = [
            '1234567/A/M/000',
            '12345678/B/N/123',
            '9876543/Z/P/999'
        ]
        
        for nif in valid_nifs:
            is_valid, error = Validators.validate_nif(nif)
            self.assertTrue(is_valid, f"NIF {nif} devrait être valide")
            self.assertEqual(error, "")
    
    def test_validate_nif_invalid(self):
        """Test validation NIF invalide"""
        invalid_nifs = [
            '',
            '123456',  # Trop court
            '1234567/A/M',  # Format incomplet
            'ABC1234/A/M/000',  # Commence par lettres
            # Note: Minuscules sont converties en majuscules automatiquement
        ]
        
        for nif in invalid_nifs:
            is_valid, error = Validators.validate_nif(nif)
            self.assertFalse(is_valid, f"NIF {nif} ne devrait pas être valide")
            self.assertNotEqual(error, "")
    
    def test_validate_rib_valid(self):
        """Test validation RIB valide"""
        valid_ribs = [
            'TN59 0001 2345 6789 0123 4567 89',
            'TN590001234567890123456789',  # Sans espaces (24 chiffres)
            'tn59 0001 2345 6789 0123 4567 89'  # Minuscules
        ]
        
        for rib in valid_ribs:
            is_valid, error = Validators.validate_rib(rib)
            self.assertTrue(is_valid, f"RIB {rib} devrait être valide")
    
    def test_validate_rib_invalid(self):
        """Test validation RIB invalide"""
        invalid_ribs = [
            '',
            'FR59 0001 2345 6789 0123 4567 89',  # Pas TN
            'TN59 0001 2345',  # Trop court
            '59 0001 2345 6789 0123 4567 89',  # Manque TN
        ]
        
        for rib in invalid_ribs:
            is_valid, error = Validators.validate_rib(rib)
            self.assertFalse(is_valid, f"RIB {rib} ne devrait pas être valide")
    
    def test_validate_email_valid(self):
        """Test validation email valide"""
        valid_emails = [
            'test@example.com',
            'user.name@company.tn',
            'contact+label@domain.co.uk',
            'info@techpro.tn'
        ]
        
        for email in valid_emails:
            is_valid, error = Validators.validate_email(email)
            self.assertTrue(is_valid, f"Email {email} devrait être valide")
    
    def test_validate_email_invalid(self):
        """Test validation email invalide"""
        invalid_emails = [
            '',
            'invalidemail',
            '@example.com',
            'user@',
            'user name@example.com',  # Espace
            'user@domain',  # Pas de TLD
        ]
        
        for email in invalid_emails:
            is_valid, error = Validators.validate_email(email)
            self.assertFalse(is_valid, f"Email {email} ne devrait pas être valide")
    
    def test_validate_phone_tn_valid(self):
        """Test validation téléphone tunisien valide"""
        valid_phones = [
            '71234567',
            '+21671234567',
            '0021671234567',
            '98 765 432',  # Avec espaces
            '22-123-456'  # Avec tirets
        ]
        
        for phone in valid_phones:
            is_valid, error = Validators.validate_phone_tn(phone)
            self.assertTrue(is_valid, f"Téléphone {phone} devrait être valide")
    
    def test_validate_phone_tn_invalid(self):
        """Test validation téléphone tunisien invalide"""
        invalid_phones = [
            '',
            '1234567',  # Trop court
            '012345678',  # Commence par 0 ou 1
            '+33123456789',  # Pas Tunisie
        ]
        
        for phone in invalid_phones:
            is_valid, error = Validators.validate_phone_tn(phone)
            self.assertFalse(is_valid, f"Téléphone {phone} ne devrait pas être valide")
    
    def test_validate_prix_valid(self):
        """Test validation prix valide"""
        valid_prices = [0, 0.001, 10.5, 999.999, 100000]
        
        for price in valid_prices:
            is_valid, error = Validators.validate_prix(price)
            self.assertTrue(is_valid, f"Prix {price} devrait être valide")
    
    def test_validate_prix_invalid(self):
        """Test validation prix invalide"""
        is_valid, error = Validators.validate_prix(-10)
        self.assertFalse(is_valid, "Prix négatif ne devrait pas être valide")
        
        is_valid, error = Validators.validate_prix(None)
        self.assertFalse(is_valid, "Prix None ne devrait pas être valide")
        
        is_valid, error = Validators.validate_prix("not a number")
        self.assertFalse(is_valid, "Prix non numérique ne devrait pas être valide")
    
    def test_validate_taux_tva_valid(self):
        """Test validation taux TVA valide"""
        valid_taux = [0.0, 0.07, 0.19]
        
        for taux in valid_taux:
            is_valid, error = Validators.validate_taux_tva(taux)
            self.assertTrue(is_valid, f"Taux TVA {taux} devrait être valide")
    
    def test_validate_taux_tva_invalid(self):
        """Test validation taux TVA invalide"""
        invalid_taux = [0.05, 0.10, 0.20, 1.0, -0.19]
        
        for taux in invalid_taux:
            is_valid, error = Validators.validate_taux_tva(taux)
            self.assertFalse(is_valid, f"Taux TVA {taux} ne devrait pas être valide")
    
    def test_validate_password_valid(self):
        """Test validation mot de passe valide"""
        valid_passwords = [
            'Password1',
            'StrongP@ss123',
            'MySecure99Pass'
        ]
        
        for pwd in valid_passwords:
            is_valid, error = Validators.validate_password(pwd)
            self.assertTrue(is_valid, f"Mot de passe {pwd} devrait être valide")
    
    def test_validate_password_invalid(self):
        """Test validation mot de passe invalide"""
        invalid_passwords = [
            'short1',  # Trop court
            'alllowercase123',  # Pas de majuscule
            'ALLUPPERCASE123',  # Pas de minuscule
            'NoDigitsHere',  # Pas de chiffre
        ]
        
        for pwd in invalid_passwords:
            is_valid, error = Validators.validate_password(pwd)
            self.assertFalse(is_valid, f"Mot de passe {pwd} ne devrait pas être valide")
    
    def test_sanitize_string(self):
        """Test nettoyage de chaîne"""
        # Enlever caractères de contrôle
        text = "Hello\x00World\x1f"
        sanitized = Validators.sanitize_string(text)
        self.assertEqual(sanitized, "HelloWorld")
        
        # Limiter longueur
        text = "A" * 100
        sanitized = Validators.sanitize_string(text, max_length=10)
        self.assertEqual(len(sanitized), 10)
        
        # Enlever espaces début/fin
        text = "  Hello World  "
        sanitized = Validators.sanitize_string(text)
        self.assertEqual(sanitized, "Hello World")
    
    def test_validate_fields_all_valid(self):
        """Test validation de plusieurs champs valides"""
        validators_dict = {
            'email': (Validators.validate_email, 'test@example.com'),
            'prix': (Validators.validate_prix, 100.50, 0.0),
            'tva': (Validators.validate_taux_tva, 0.19)
        }
        
        is_valid, errors = validate_fields(validators_dict)
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)
    
    def test_validate_fields_with_errors(self):
        """Test validation de plusieurs champs avec erreurs"""
        validators_dict = {
            'email': (Validators.validate_email, 'invalid-email'),
            'prix': (Validators.validate_prix, -10, 0.0),
            'tva': (Validators.validate_taux_tva, 0.25)
        }
        
        is_valid, errors = validate_fields(validators_dict)
        self.assertFalse(is_valid)
        self.assertEqual(len(errors), 3)  # Les 3 validations échouent


if __name__ == '__main__':
    unittest.main()
