"""
Gestionnaire d'erreurs centralisé avec messages utilisateur conviviaux
"""
import logging
import traceback
from typing import Optional, Tuple
from enum import Enum
from PyQt6.QtWidgets import QMessageBox, QWidget

logger = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    """Niveaux de sévérité des erreurs"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ErrorHandler:
    """Gestionnaire centralisé d'erreurs avec logging et UI"""
    
    @staticmethod
    def handle_exception(exception: Exception, 
                        context: str = "",
                        severity: ErrorSeverity = ErrorSeverity.ERROR,
                        parent_widget: Optional[QWidget] = None,
                        show_dialog: bool = True) -> None:
        """
        Gérer une exception de manière centralisée
        
        Args:
            exception: L'exception à gérer
            context: Contexte de l'erreur (ex: "Création facture")
            severity: Niveau de sévérité
            parent_widget: Widget parent pour la boîte de dialogue
            show_dialog: Afficher ou non une boîte de dialogue
        """
        # Construire le message d'erreur
        error_msg = str(exception)
        log_msg = f"{context}: {error_msg}" if context else error_msg
        
        # Logger selon la sévérité
        if severity == ErrorSeverity.CRITICAL:
            logger.critical(log_msg, exc_info=True)
        elif severity == ErrorSeverity.ERROR:
            logger.error(log_msg, exc_info=True)
        elif severity == ErrorSeverity.WARNING:
            logger.warning(log_msg)
        else:
            logger.info(log_msg)
        
        # Afficher dialogue si demandé
        if show_dialog:
            ErrorHandler._show_error_dialog(
                error_msg, 
                context, 
                severity, 
                parent_widget
            )
    
    @staticmethod
    def _show_error_dialog(error_msg: str, 
                          context: str,
                          severity: ErrorSeverity,
                          parent: Optional[QWidget] = None) -> None:
        """Afficher une boîte de dialogue d'erreur"""
        # Titre selon la sévérité
        titles = {
            ErrorSeverity.INFO: "Information",
            ErrorSeverity.WARNING: "Avertissement",
            ErrorSeverity.ERROR: "Erreur",
            ErrorSeverity.CRITICAL: "Erreur Critique"
        }
        
        title = titles.get(severity, "Erreur")
        
        # Préfixe du contexte
        if context:
            full_message = f"{context}\n\n{error_msg}"
        else:
            full_message = error_msg
        
        # Icône selon la sévérité
        if severity == ErrorSeverity.CRITICAL:
            QMessageBox.critical(parent, title, full_message)
        elif severity == ErrorSeverity.ERROR:
            QMessageBox.critical(parent, title, full_message)
        elif severity == ErrorSeverity.WARNING:
            QMessageBox.warning(parent, title, full_message)
        else:
            QMessageBox.information(parent, title, full_message)
    
    @staticmethod
    def show_success(message: str, 
                    title: str = "Succès",
                    parent: Optional[QWidget] = None) -> None:
        """
        Afficher un message de succès
        
        Args:
            message: Message à afficher
            title: Titre de la boîte de dialogue
            parent: Widget parent
        """
        logger.info(f"Succès: {message}")
        QMessageBox.information(parent, title, message)
    
    @staticmethod
    def show_warning(message: str,
                    title: str = "Avertissement",
                    parent: Optional[QWidget] = None) -> None:
        """
        Afficher un avertissement
        
        Args:
            message: Message à afficher
            title: Titre de la boîte de dialogue
            parent: Widget parent
        """
        logger.warning(f"Avertissement: {message}")
        QMessageBox.warning(parent, title, message)
    
    @staticmethod
    def show_validation_errors(errors: list,
                              title: str = "Erreurs de validation",
                              parent: Optional[QWidget] = None) -> None:
        """
        Afficher une liste d'erreurs de validation
        
        Args:
            errors: Liste des messages d'erreur
            title: Titre de la boîte de dialogue
            parent: Widget parent
        """
        if not errors:
            return
        
        error_message = "Les erreurs suivantes ont été détectées:\n\n"
        error_message += "\n".join(f"• {error}" for error in errors)
        
        logger.warning(f"Erreurs de validation: {errors}")
        QMessageBox.warning(parent, title, error_message)
    
    @staticmethod
    def confirm_action(message: str,
                      title: str = "Confirmation",
                      parent: Optional[QWidget] = None) -> bool:
        """
        Demander une confirmation à l'utilisateur
        
        Args:
            message: Message de confirmation
            title: Titre de la boîte de dialogue
            parent: Widget parent
            
        Returns:
            bool: True si l'utilisateur confirme, False sinon
        """
        reply = QMessageBox.question(
            parent,
            title,
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        confirmed = reply == QMessageBox.StandardButton.Yes
        logger.info(f"Confirmation '{title}': {'Acceptée' if confirmed else 'Refusée'}")
        
        return confirmed
    
    @staticmethod
    def get_user_friendly_message(exception: Exception) -> str:
        """
        Convertir une exception technique en message convivial
        
        Args:
            exception: L'exception à convertir
            
        Returns:
            str: Message convivial pour l'utilisateur
        """
        exception_type = type(exception).__name__
        exception_msg = str(exception)
        
        # Messages spécifiques selon le type d'exception
        if "UNIQUE constraint failed" in exception_msg:
            if "nif" in exception_msg.lower():
                return "Ce N.I.F. existe déjà dans la base de données."
            elif "code" in exception_msg.lower():
                return "Cette référence existe déjà dans la base de données."
            elif "email" in exception_msg.lower():
                return "Cette adresse email est déjà utilisée."
            else:
                return "Cette valeur existe déjà dans la base de données."
        
        elif "FOREIGN KEY constraint failed" in exception_msg:
            return "Impossible de supprimer cet élément car il est utilisé ailleurs."
        
        elif "NOT NULL constraint failed" in exception_msg:
            return "Un champ obligatoire est manquant."
        
        elif "no such table" in exception_msg:
            return "Erreur de base de données. Veuillez réinitialiser l'application."
        
        elif "database is locked" in exception_msg:
            return "La base de données est occupée. Veuillez réessayer."
        
        elif exception_type == "ValueError":
            return f"Valeur invalide: {exception_msg}"
        
        elif exception_type == "TypeError":
            return "Type de données incorrect."
        
        elif exception_type == "FileNotFoundError":
            return f"Fichier introuvable: {exception_msg}"
        
        elif exception_type == "PermissionError":
            return "Permissions insuffisantes pour cette opération."
        
        elif exception_type == "ConnectionError":
            return "Erreur de connexion. Vérifiez votre réseau."
        
        else:
            # Message générique
            return f"Une erreur s'est produite: {exception_msg}"
    
    @staticmethod
    def log_user_action(action: str, details: str = "") -> None:
        """
        Logger une action utilisateur
        
        Args:
            action: Description de l'action
            details: Détails supplémentaires
        """
        log_msg = f"Action: {action}"
        if details:
            log_msg += f" - {details}"
        logger.info(log_msg)
    
    @staticmethod
    def safe_execute(func, *args, context: str = "", 
                    default_return=None, parent: Optional[QWidget] = None, **kwargs):
        """
        Exécuter une fonction de manière sécurisée avec gestion d'erreurs
        
        Args:
            func: Fonction à exécuter
            *args: Arguments positionnels
            context: Contexte pour les messages d'erreur
            default_return: Valeur à retourner en cas d'erreur
            parent: Widget parent pour les dialogues
            **kwargs: Arguments nommés
            
        Returns:
            Résultat de la fonction ou default_return en cas d'erreur
        """
        try:
            return func(*args, **kwargs)
        except Exception as e:
            friendly_msg = ErrorHandler.get_user_friendly_message(e)
            ErrorHandler.handle_exception(
                e,
                context=context,
                severity=ErrorSeverity.ERROR,
                parent_widget=parent,
                show_dialog=True
            )
            return default_return


class DatabaseError(Exception):
    """Exception personnalisée pour les erreurs de base de données"""
    pass


class ValidationError(Exception):
    """Exception personnalisée pour les erreurs de validation"""
    pass


class AuthenticationError(Exception):
    """Exception personnalisée pour les erreurs d'authentification"""
    pass


class PermissionError(Exception):
    """Exception personnalisée pour les erreurs de permissions"""
    pass
