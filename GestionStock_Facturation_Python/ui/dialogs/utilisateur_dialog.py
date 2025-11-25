"""
Dialogue pour ajouter/modifier un utilisateur
"""
import logging
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
                             QComboBox, QPushButton, QMessageBox, QGroupBox, QCheckBox)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from services.auth_service import AuthService
from config import COLORS
from ui.widgets.design_system import DesignSystem
from utils.helpers import validate_email

logger = logging.getLogger(__name__)

class UtilisateurDialog(QDialog):
    """Dialogue utilisateur"""
    
    def __init__(self, parent=None, utilisateur=None):
        super().__init__(parent)
        self.utilisateur = utilisateur
        self.is_edit = utilisateur is not None
        self.init_ui()
        
        if self.is_edit:
            self.load_utilisateur_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        title = "Modifier Utilisateur" if self.is_edit else "Nouvel Utilisateur"
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(550)
        
        main_layout = QVBoxLayout()
        
        # Titre
        lbl_title = QLabel(title)
        lbl_title.setFont(DesignSystem.FONT_HEADING2)
        main_layout.addWidget(lbl_title)
        
        # --- Groupe Informations de connexion ---
        group_connexion = QGroupBox("Informations de connexion")
        form_connexion = QFormLayout()
        form_connexion.setSpacing(10)
        
        # Nom d'utilisateur
        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("Ex: jdupont")
        if self.is_edit:
            self.txt_username.setReadOnly(True)  # Ne pas modifier username en édition
            self.txt_username.setStyleSheet("background-color: #F0F0F0;")
        form_connexion.addRow("Nom d'utilisateur * :", self.txt_username)
        
        # Mot de passe
        self.txt_password = QLineEdit()
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        if self.is_edit:
            self.txt_password.setPlaceholderText("Laisser vide pour ne pas modifier")
        else:
            self.txt_password.setPlaceholderText("Minimum 6 caractères")
        form_connexion.addRow("Mot de passe * :", self.txt_password)
        
        # Confirmation mot de passe
        self.txt_password_confirm = QLineEdit()
        self.txt_password_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_password_confirm.setPlaceholderText("Confirmer le mot de passe")
        form_connexion.addRow("Confirmation * :", self.txt_password_confirm)
        
        # Rôle
        self.cmb_role = QComboBox()
        self.cmb_role.addItems(["vendeur", "admin"])
        form_connexion.addRow("Rôle * :", self.cmb_role)
        
        group_connexion.setLayout(form_connexion)
        main_layout.addWidget(group_connexion)
        
        # --- Groupe Informations personnelles ---
        group_personnel = QGroupBox("Informations personnelles")
        form_personnel = QFormLayout()
        form_personnel.setSpacing(10)
        
        # Nom complet
        self.txt_nom = QLineEdit()
        self.txt_nom.setPlaceholderText("Ex: Jean Dupont")
        form_personnel.addRow("Nom complet * :", self.txt_nom)
        
        # Email
        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("Ex: jdupont@exemple.tn")
        form_personnel.addRow("Email * :", self.txt_email)
        
        # Téléphone
        self.txt_telephone = QLineEdit()
        self.txt_telephone.setPlaceholderText("Ex: 71 234 567")
        form_personnel.addRow("Téléphone :", self.txt_telephone)
        
        group_personnel.setLayout(form_personnel)
        main_layout.addWidget(group_personnel)
        
        # --- Statut ---
        if self.is_edit:
            self.chk_actif = QCheckBox("Utilisateur actif")
            self.chk_actif.setChecked(True)
            main_layout.addWidget(self.chk_actif)
        
        # Note
        note_label = QLabel("* Champs obligatoires")
        note_label.setStyleSheet("color: #666; font-style: italic;")
        main_layout.addWidget(note_label)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = DesignSystem.create_secondary_button("Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_primary_button("Enregistrer")
        btn_save.clicked.connect(self.save_utilisateur)
        buttons_layout.addWidget(btn_save)
        
        main_layout.addLayout(buttons_layout)
        
        self.setLayout(main_layout)
    
    def load_utilisateur_data(self):
        """Charger données utilisateur"""
        if self.utilisateur:
            self.txt_username.setText(self.utilisateur.get('username', ''))
            self.txt_nom.setText(self.utilisateur.get('nom', ''))
            self.txt_email.setText(self.utilisateur.get('email', ''))
            self.txt_telephone.setText(self.utilisateur.get('telephone', '') or '')
            
            # Rôle
            role = self.utilisateur.get('role', 'vendeur')
            index = self.cmb_role.findText(role)
            if index >= 0:
                self.cmb_role.setCurrentIndex(index)
            
            # Statut
            if hasattr(self, 'chk_actif'):
                self.chk_actif.setChecked(self.utilisateur.get('actif', 1) == 1)
    
    def validate_form(self) -> bool:
        """Valider formulaire"""
        # Nom d'utilisateur
        if not self.txt_username.text().strip():
            QMessageBox.warning(self, "Erreur", "Le nom d'utilisateur est obligatoire.")
            self.txt_username.setFocus()
            return False
        
        # Mot de passe (obligatoire en création, optionnel en édition)
        password = self.txt_password.text()
        password_confirm = self.txt_password_confirm.text()
        
        if not self.is_edit:
            # En création, mot de passe obligatoire
            if not password:
                QMessageBox.warning(self, "Erreur", "Le mot de passe est obligatoire.")
                self.txt_password.setFocus()
                return False
            
            if len(password) < 6:
                QMessageBox.warning(self, "Erreur", "Le mot de passe doit contenir au moins 6 caractères.")
                self.txt_password.setFocus()
                return False
        else:
            # En édition, si mot de passe rempli, vérifier longueur
            if password and len(password) < 6:
                QMessageBox.warning(self, "Erreur", "Le mot de passe doit contenir au moins 6 caractères.")
                self.txt_password.setFocus()
                return False
        
        # Vérifier correspondance mots de passe
        if password != password_confirm:
            QMessageBox.warning(self, "Erreur", "Les mots de passe ne correspondent pas.")
            self.txt_password_confirm.setFocus()
            return False
        
        # Nom complet
        if not self.txt_nom.text().strip():
            QMessageBox.warning(self, "Erreur", "Le nom complet est obligatoire.")
            self.txt_nom.setFocus()
            return False
        
        # Email
        email = self.txt_email.text().strip()
        if not email:
            QMessageBox.warning(self, "Erreur", "L'email est obligatoire.")
            self.txt_email.setFocus()
            return False
        
        if not validate_email(email):
            QMessageBox.warning(self, "Erreur", "Format d'email invalide.")
            self.txt_email.setFocus()
            return False
        
        # Vérifier unicité username (en création uniquement)
        if not self.is_edit:
            existing = DatabaseService.execute_query(
                "SELECT id FROM utilisateurs WHERE username = ?",
                (self.txt_username.text().strip(),)
            )
            if existing:
                QMessageBox.warning(self, "Erreur", "Ce nom d'utilisateur existe déjà.")
                self.txt_username.setFocus()
                return False
        
        return True
    
    def save_utilisateur(self):
        """Enregistrer utilisateur"""
        if not self.validate_form():
            return
        
        try:
            username = self.txt_username.text().strip()
            nom = self.txt_nom.text().strip()
            email = self.txt_email.text().strip()
            telephone = self.txt_telephone.text().strip() or None
            role = self.cmb_role.currentText()
            password = self.txt_password.text()
            
            if self.is_edit:
                # Modification
                utilisateur_id = self.utilisateur['id']
                actif = 1 if self.chk_actif.isChecked() else 0
                
                # Mise à jour infos de base
                DatabaseService.execute_non_query(
                    """UPDATE utilisateurs 
                       SET nom = ?, email = ?, telephone = ?, role = ?, actif = ?
                       WHERE id = ?""",
                    (nom, email, telephone, role, actif, utilisateur_id)
                )
                
                # Si nouveau mot de passe fourni, le mettre à jour
                if password:
                    password_hash, salt = AuthService.hash_password(password)
                    DatabaseService.execute_non_query(
                        "UPDATE utilisateurs SET password = ?, salt = ? WHERE id = ?",
                        (password_hash, salt, utilisateur_id)
                    )
                
                logger.info(f"Utilisateur modifié: {username}")
                QMessageBox.information(self, "Succès", "Utilisateur modifié avec succès.")
            else:
                # Création
                password_hash, salt = AuthService.hash_password(password)
                
                DatabaseService.execute_non_query(
                    """INSERT INTO utilisateurs (username, password, salt, nom, email, telephone, role, actif)
                       VALUES (?, ?, ?, ?, ?, ?, ?, 1)""",
                    (username, password_hash, salt, nom, email, telephone, role)
                )
                
                logger.info(f"Nouvel utilisateur créé: {username}")
                QMessageBox.information(self, "Succès", "Utilisateur créé avec succès.")
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur lors de l'enregistrement de l'utilisateur: {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement:\n{str(e)}")
