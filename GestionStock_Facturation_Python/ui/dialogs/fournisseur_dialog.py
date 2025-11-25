"""
Dialogue pour ajouter/modifier un fournisseur
"""
import logging
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QSpinBox, QTextEdit,
                             QPushButton, QMessageBox, QFormLayout, QTabWidget, QWidget)
from db.database import DatabaseService
from services.audit_service import AuditService
from ui.widgets.design_system import DesignSystem
from utils.helpers import validate_email
from datetime import datetime

logger = logging.getLogger(__name__)

class FournisseurDialog(QDialog):
    """Dialogue pour ajouter/modifier un fournisseur"""
    
    def __init__(self, parent=None, fournisseur=None):
        super().__init__(parent)
        self.fournisseur = fournisseur
        self.is_edit = fournisseur is not None
        self.setup_ui()
        
        if self.is_edit:
            self.load_fournisseur_data()
    
    def setup_ui(self):
        """Configurer l'interface"""
        self.setWindowTitle("Modifier le fournisseur" if self.is_edit else "Nouveau fournisseur")
        self.setModal(True)
        self.setMinimumWidth(600)
        self.setStyleSheet(DesignSystem.get_main_stylesheet())
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Titre
        title = DesignSystem.create_heading2(
            "Modification de fournisseur" if self.is_edit else "Ajout d'un fournisseur"
        )
        layout.addWidget(title)
        
        # Tabs pour organiser les informations
        tabs = QTabWidget()
        
        # Tab 1: Informations principales
        tab_main = QWidget()
        main_layout = QFormLayout()
        main_layout.setSpacing(10)
        
        self.txt_code = QLineEdit()
        main_layout.addRow("Code * :", self.txt_code)
        
        self.txt_nom = QLineEdit()
        main_layout.addRow("Nom * :", self.txt_nom)
        
        self.txt_email = QLineEdit()
        main_layout.addRow("Email :", self.txt_email)
        
        self.txt_telephone = QLineEdit()
        main_layout.addRow("Téléphone :", self.txt_telephone)
        
        self.txt_adresse = QLineEdit()
        main_layout.addRow("Adresse :", self.txt_adresse)
        
        self.txt_code_postal = QLineEdit()
        main_layout.addRow("Code postal :", self.txt_code_postal)
        
        self.txt_ville = QLineEdit()
        main_layout.addRow("Ville :", self.txt_ville)
        
        self.txt_pays = QLineEdit()
        self.txt_pays.setText("Tunisie")
        main_layout.addRow("Pays :", self.txt_pays)
        
        tab_main.setLayout(main_layout)
        tabs.addTab(tab_main, "📋 Informations principales")
        
        # Tab 2: Informations légales et contact
        tab_legal = QWidget()
        legal_layout = QFormLayout()
        legal_layout.setSpacing(10)
        
        self.txt_nif = QLineEdit()
        legal_layout.addRow("N.I.F. :", self.txt_nif)
        
        self.txt_rib = QLineEdit()
        legal_layout.addRow("R.I.B. :", self.txt_rib)
        
        self.txt_contact_nom = QLineEdit()
        legal_layout.addRow("Nom contact :", self.txt_contact_nom)
        
        self.txt_contact_telephone = QLineEdit()
        legal_layout.addRow("Tél. contact :", self.txt_contact_telephone)
        
        self.spin_delai = QSpinBox()
        self.spin_delai.setRange(1, 365)
        self.spin_delai.setValue(7)
        self.spin_delai.setSuffix(" jours")
        legal_layout.addRow("Délai livraison :", self.spin_delai)
        
        self.txt_conditions = QTextEdit()
        self.txt_conditions.setMaximumHeight(80)
        self.txt_conditions.setPlaceholderText("Ex: Paiement à 30 jours, franco de port...")
        legal_layout.addRow("Conditions paiement :", self.txt_conditions)
        
        tab_legal.setLayout(legal_layout)
        tabs.addTab(tab_legal, "🔐 Légal & Contact")
        
        layout.addWidget(tabs)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_success_button(
            "Modifier" if self.is_edit else "Ajouter"
        )
        btn_save.clicked.connect(self.save_fournisseur)
        buttons_layout.addWidget(btn_save)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def load_fournisseur_data(self):
        """Charger les données du fournisseur"""
        self.txt_code.setText(self.fournisseur['code'])
        self.txt_nom.setText(self.fournisseur['nom'])
        self.txt_email.setText(self.fournisseur['email'] or '')
        self.txt_telephone.setText(self.fournisseur['telephone'] or '')
        self.txt_adresse.setText(self.fournisseur['adresse'] or '')
        self.txt_code_postal.setText(self.fournisseur['code_postal'] or '')
        self.txt_ville.setText(self.fournisseur['ville'] or '')
        self.txt_pays.setText(self.fournisseur['pays'] or 'Tunisie')
        self.txt_nif.setText(self.fournisseur['nif'] or '')
        self.txt_rib.setText(self.fournisseur['rib'] or '')
        self.txt_contact_nom.setText(self.fournisseur['contact_nom'] or '')
        self.txt_contact_telephone.setText(self.fournisseur['contact_telephone'] or '')
        self.spin_delai.setValue(self.fournisseur['delai_livraison'] or 7)
        self.txt_conditions.setPlainText(self.fournisseur['conditions_paiement'] or '')
    
    def validate_inputs(self):
        """Valider les entrées"""
        if not self.txt_code.text().strip():
            QMessageBox.warning(self, "Validation", "Le code est obligatoire")
            return False
        
        if not self.txt_nom.text().strip():
            QMessageBox.warning(self, "Validation", "Le nom est obligatoire")
            return False
        
        email = self.txt_email.text().strip()
        if email and not validate_email(email):
            QMessageBox.warning(self, "Validation", "L'email n'est pas valide")
            return False
        
        return True
    
    def save_fournisseur(self):
        """Enregistrer le fournisseur"""
        if not self.validate_inputs():
            return
        
        try:
            code = self.txt_code.text().strip()
            nom = self.txt_nom.text().strip()
            email = self.txt_email.text().strip()
            telephone = self.txt_telephone.text().strip()
            adresse = self.txt_adresse.text().strip()
            code_postal = self.txt_code_postal.text().strip()
            ville = self.txt_ville.text().strip()
            pays = self.txt_pays.text().strip()
            nif = self.txt_nif.text().strip()
            rib = self.txt_rib.text().strip()
            contact_nom = self.txt_contact_nom.text().strip()
            contact_telephone = self.txt_contact_telephone.text().strip()
            delai = self.spin_delai.value()
            conditions = self.txt_conditions.toPlainText().strip()
            
            if self.is_edit:
                DatabaseService.execute_non_query(
                    """UPDATE fournisseurs SET 
                       nom = ?, email = ?, telephone = ?, adresse = ?, code_postal = ?,
                       ville = ?, pays = ?, nif = ?, rib = ?, contact_nom = ?,
                       contact_telephone = ?, delai_livraison = ?, conditions_paiement = ?
                       WHERE id = ?""",
                    (nom, email, telephone, adresse, code_postal, ville, pays, nif, rib,
                     contact_nom, contact_telephone, delai, conditions, self.fournisseur['id'])
                )
                AuditService.log_modification("fournisseurs", self.fournisseur['id'], f"Fournisseur {code}")
            else:
                fournisseur_id = DatabaseService.execute_non_query(
                    """INSERT INTO fournisseurs (code, nom, email, telephone, adresse, code_postal,
                       ville, pays, nif, rib, contact_nom, contact_telephone, delai_livraison, 
                       conditions_paiement, actif)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                    (code, nom, email, telephone, adresse, code_postal, ville, pays, nif, rib,
                     contact_nom, contact_telephone, delai, conditions)
                )
                AuditService.log_creation("fournisseurs", fournisseur_id, f"Fournisseur {code}")
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement fournisseur : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement:\n{e}")
