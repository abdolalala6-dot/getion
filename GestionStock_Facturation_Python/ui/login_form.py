"""
Formulaire de connexion
"""
import logging
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon
from services.auth_service import AuthService
from services.audit_service import AuditService
from config import COLORS
from ui.widgets.design_system import DesignSystem

logger = logging.getLogger(__name__)

class LoginForm(QMainWindow):
    """Formulaire de connexion"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """Initialiser l'interface"""
        self.setWindowTitle("Gestion Stock & Facturation - Connexion")
        self.setGeometry(100, 100, 450, 350)
        self.setFixedSize(450, 350)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(40, 30, 40, 30)
        
        # Spacer haut
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        # Titre
        title = QLabel("Gestion Stock & Facturation")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLORS['primary']};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # Sous-titre
        subtitle = QLabel("PME Tunisiennes")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #666666;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)
        
        main_layout.addSpacing(20)
        
        # Identifiant
        lbl_username = QLabel("Identifiant :")
        lbl_username.setFont(DesignSystem.FONT_LABEL)
        main_layout.addWidget(lbl_username)
        
        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("Entrez votre identifiant")
        self.txt_username.setMinimumHeight(36)
        self.txt_username.setFont(DesignSystem.FONT_BODY)
        main_layout.addWidget(self.txt_username)
        
        # Mot de passe
        lbl_password = QLabel("Mot de passe :")
        lbl_password.setFont(DesignSystem.FONT_LABEL)
        main_layout.addWidget(lbl_password)
        
        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Entrez votre mot de passe")
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_password.setMinimumHeight(36)
        self.txt_password.setFont(DesignSystem.FONT_BODY)
        self.txt_password.returnPressed.connect(self.btn_login_clicked)
        main_layout.addWidget(self.txt_password)
        
        main_layout.addSpacing(10)
        
        # Bouton connexion
        self.btn_login = QPushButton("🔐 Connexion")
        DesignSystem.style_primary_button(self.btn_login)
        self.btn_login.setMinimumHeight(42)
        self.btn_login.clicked.connect(self.btn_login_clicked)
        main_layout.addWidget(self.btn_login)
        
        # Info utilisateurs test
        main_layout.addSpacing(20)
        info = QLabel("Utilisateurs test:\nadmin / admin123\nvendeur / vendeur123")
        info.setFont(QFont("Segoe UI", 8))
        info.setStyleSheet("color: #999999; background-color: #F9F9F9; padding: 10px; border-radius: 4px;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(info)
        
        # Spacer bas
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        central_widget.setLayout(main_layout)
        
        # Focus sur identifiant
        self.txt_username.setFocus()
        
        logger.info("Formulaire de connexion initialisé")
    
    def btn_login_clicked(self):
        """Gérer clic bouton connexion avec meilleure UX"""
        username = self.txt_username.text().strip()
        password = self.txt_password.text()
        
        # Validation
        if not username:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer votre identifiant")
            self.txt_username.setFocus()
            return
        
        if not password:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer votre mot de passe")
            self.txt_password.setFocus()
            return
        
        # Désactiver bouton pendant authentification
        self.btn_login.setEnabled(False)
        self.btn_login.setText("⏳ Connexion en cours...")
        
        try:
            # Authentifier
            user = AuthService.authenticate_user(username, password)
            
            # Vérifier si c'est un dict avec erreur (compte verrouillé)
            if isinstance(user, dict) and 'error' in user:
                logger.warning(f"Échec connexion (compte verrouillé) : {username}")
                AuditService.log_connexion(username, False)
                
                QMessageBox.critical(
                    self, 
                    "Compte verrouillé",
                    user['error']
                )
                self.txt_password.clear()
                self.txt_password.setFocus()
            
            elif user:
                logger.info(f"Connexion réussie : {username}")
                AuditService.log_connexion(username, True)
                
                # Ouvrir formulaire principal
                from ui.main_form import MainForm
                self.main_form = MainForm(user)
                self.main_form.show()
                self.close()
            else:
                logger.warning(f"Échec connexion : {username}")
                AuditService.log_connexion(username, False)
                
                # Afficher message avec nombre de tentatives restantes
                attempts = AuthService.failed_login_attempts.get(username, 0)
                remaining = AuthService.MAX_LOGIN_ATTEMPTS - attempts
                
                if remaining > 0:
                    QMessageBox.critical(
                        self, 
                        "Erreur de connexion",
                        f"Identifiant ou mot de passe incorrect.\n\n"
                        f"⚠️ {remaining} tentatives restantes avant verrouillage du compte."
                    )
                else:
                    QMessageBox.critical(
                        self, 
                        "Compte verrouillé",
                        f"Trop de tentatives échouées.\n\n"
                        f"Votre compte est verrouillé pour {AuthService.LOCKOUT_DURATION_MINUTES} minutes."
                    )
                
                self.txt_password.clear()
                self.txt_password.setFocus()
        
        except Exception as e:
            logger.error(f"Erreur lors de la connexion : {e}", exc_info=True)
            QMessageBox.critical(
                self,
                "Erreur",
                f"Une erreur s'est produite lors de la connexion:\n\n{str(e)}"
            )
        
        finally:
            # Réactiver bouton
            self.btn_login.setEnabled(True)
            self.btn_login.setText("🔐 Connexion")
