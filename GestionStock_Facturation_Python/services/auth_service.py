"""
Service d'authentification et gestion des utilisateurs
Version améliorée avec sécurité renforcée
"""
import hashlib
import secrets
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from config import HASH_ALGORITHM, SALT_LENGTH, SESSION_TIMEOUT
from db.database import DatabaseService

logger = logging.getLogger(__name__)

class AuthService:
    """Service pour gérer l'authentification avec sécurité renforcée"""
    
    current_user: Optional[Dict[str, Any]] = None
    session_start: Optional[datetime] = None
    failed_login_attempts: Dict[str, int] = {}  # username -> count
    locked_accounts: Dict[str, datetime] = {}  # username -> lock_until
    
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 15
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hasher un mot de passe avec salt"""
        salt = secrets.token_hex(SALT_LENGTH)
        hash_obj = hashlib.sha256((salt + password).encode('utf-8'))
        hashed = hash_obj.hexdigest()
        return f"{salt}${hashed}"
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Vérifier un mot de passe"""
        try:
            parts = hashed.split('$')
            if len(parts) != 2:
                return False
            
            salt, stored_hash = parts
            hash_obj = hashlib.sha256((salt + password).encode('utf-8'))
            return hash_obj.hexdigest() == stored_hash
            
        except Exception as e:
            logger.error(f"Erreur vérification mot de passe : {e}")
            return False
    
    @staticmethod
    def is_account_locked(username: str) -> bool:
        """Vérifier si un compte est verrouillé"""
        if username in AuthService.locked_accounts:
            lock_until = AuthService.locked_accounts[username]
            if datetime.now() < lock_until:
                return True
            else:
                # Déverrouiller le compte
                del AuthService.locked_accounts[username]
                AuthService.failed_login_attempts[username] = 0
        return False
    
    @staticmethod
    def record_failed_login(username: str):
        """Enregistrer une tentative de connexion échouée"""
        if username not in AuthService.failed_login_attempts:
            AuthService.failed_login_attempts[username] = 0
        
        AuthService.failed_login_attempts[username] += 1
        
        # Verrouiller le compte après MAX_LOGIN_ATTEMPTS échecs
        if AuthService.failed_login_attempts[username] >= AuthService.MAX_LOGIN_ATTEMPTS:
            lock_until = datetime.now() + timedelta(minutes=AuthService.LOCKOUT_DURATION_MINUTES)
            AuthService.locked_accounts[username] = lock_until
            logger.warning(f"Compte verrouillé pour {username} jusqu'à {lock_until}")
    
    @staticmethod
    def reset_failed_login(username: str):
        """Réinitialiser le compteur d'échecs de connexion"""
        if username in AuthService.failed_login_attempts:
            AuthService.failed_login_attempts[username] = 0
        if username in AuthService.locked_accounts:
            del AuthService.locked_accounts[username]
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authentifier un utilisateur avec protection contre brute force"""
        try:
            # Vérifier si le compte est verrouillé
            if AuthService.is_account_locked(username):
                lock_until = AuthService.locked_accounts.get(username)
                logger.warning(f"Tentative de connexion sur compte verrouillé : {username}")
                remaining_time = (lock_until - datetime.now()).seconds // 60
                return {
                    'error': f"Compte temporairement verrouillé. Réessayez dans {remaining_time} minutes."
                }
            
            # Sanitize username (protection contre injection)
            username = username.strip()[:50]
            
            result = DatabaseService.execute_query(
                "SELECT * FROM utilisateurs WHERE username = ? AND actif = 1",
                (username,)
            )
            
            if not result:
                logger.warning(f"Tentative de connexion avec utilisateur inexistant : {username}")
                AuthService.record_failed_login(username)
                return None
            
            user = result[0]
            
            # Vérifier mot de passe (si pas encore hashé, c'est un mot de passe test)
            password_valid = False
            if '$' in user['password']:
                password_valid = AuthService.verify_password(password, user['password'])
            else:
                # Mot de passe en clair (données de test) - hasher immédiatement
                if user['password'] == password:
                    password_valid = True
                    hashed = AuthService.hash_password(password)
                    DatabaseService.execute_non_query(
                        "UPDATE utilisateurs SET password = ? WHERE id = ?",
                        (hashed, user['id'])
                    )
                    logger.info(f"Mot de passe hashé pour utilisateur : {username}")
            
            if not password_valid:
                logger.warning(f"Mot de passe incorrect pour : {username}")
                AuthService.record_failed_login(username)
                
                remaining_attempts = AuthService.MAX_LOGIN_ATTEMPTS - AuthService.failed_login_attempts.get(username, 0)
                if remaining_attempts > 0:
                    return {
                        'error': f"Mot de passe incorrect. {remaining_attempts} tentatives restantes."
                    }
                return None
            
            # Authentification réussie
            AuthService.reset_failed_login(username)
            
            DatabaseService.execute_non_query(
                "UPDATE utilisateurs SET date_derniere_connexion = ? WHERE id = ?",
                (datetime.now(), user['id'])
            )
            
            AuthService.current_user = user
            AuthService.session_start = datetime.now()
            
            logger.info(f"Utilisateur connecté avec succès : {username}")
            return user
            
        except Exception as e:
            logger.error(f"Erreur authentification : {e}", exc_info=True)
            return None
    
    @staticmethod
    def logout():
        """Déconnecter l'utilisateur"""
        if AuthService.current_user:
            logger.info(f"Utilisateur déconnecté : {AuthService.current_user['username']}")
        
        AuthService.current_user = None
        AuthService.session_start = None
    
    @staticmethod
    def is_session_valid() -> bool:
        """Vérifier si la session est encore valide"""
        if not AuthService.current_user or not AuthService.session_start:
            return False
        
        elapsed_time = (datetime.now() - AuthService.session_start).total_seconds()
        return elapsed_time < SESSION_TIMEOUT
    
    @staticmethod
    def refresh_session():
        """Rafraîchir le timestamp de la session"""
        if AuthService.current_user:
            AuthService.session_start = datetime.now()
    
    @staticmethod
    def get_current_username() -> str:
        """Obtenir le nom d'utilisateur courant"""
        if AuthService.current_user:
            return AuthService.current_user.get('username', 'Inconnu')
        return 'Système'
    
    @staticmethod
    def has_permission(required_role: str) -> bool:
        """
        Vérifier si l'utilisateur courant a les permissions requises
        
        Args:
            required_role: 'admin' ou 'vendeur'
            
        Returns:
            bool: True si l'utilisateur a les permissions
        """
        if not AuthService.current_user:
            return False
        
        user_role = AuthService.current_user.get('role', '').lower()
        
        # Admin a tous les droits
        if user_role == 'admin':
            return True
        
        # Sinon vérifier le rôle exact
        return user_role == required_role.lower()
    
    @staticmethod
    def check_session_timeout() -> bool:
        """
        Vérifier le timeout de session et déconnecter si expiré
        
        Returns:
            bool: True si session toujours valide, False si expirée
        """
        if not AuthService.is_session_valid():
            if AuthService.current_user:
                logger.warning(f"Session expirée pour {AuthService.current_user.get('username')}")
                AuthService.logout()
            return False
        return True
