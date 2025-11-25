"""
Dialogue pour ajouter/modifier un client
"""
import logging
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
                             QSpinBox, QDoubleSpinBox, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from config import COLORS
from ui.widgets.design_system import DesignSystem
from utils.helpers import validate_email, validate_phone, validate_nif

logger = logging.getLogger(__name__)

class ClientDialog(QDialog):
    """Dialogue client"""
    
    def __init__(self, parent=None, client=None):
        super().__init__(parent)
        self.client = client
        self.is_edit = client is not None
        self.init_ui()
        
        if self.is_edit:
            self.load_client_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        title = "Modifier Client" if self.is_edit else "Nouveau Client"
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(550)
        
        main_layout = QVBoxLayout()
        
        # Titre
        lbl_title = QLabel(title)
        lbl_title.setFont(DesignSystem.FONT_HEADING2)
        main_layout.addWidget(lbl_title)
        
        # Formulaire
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Code
        self.txt_code = QLineEdit()
        self.txt_code.setPlaceholderText("Ex: CLI2025-001")
        form_layout.addRow("Code * :", self.txt_code)
        
        # Nom
        self.txt_nom = QLineEdit()
        self.txt_nom.setPlaceholderText("Ex: Société TechPro")
        form_layout.addRow("Nom * :", self.txt_nom)
        
        # Email
        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("Ex: contact@exemple.tn")
        form_layout.addRow("Email :", self.txt_email)
        
        # Téléphone
        self.txt_telephone = QLineEdit()
        self.txt_telephone.setPlaceholderText("Ex: 71 234 567")
        form_layout.addRow("Téléphone :", self.txt_telephone)
        
        # Adresse
        self.txt_adresse = QLineEdit()
        self.txt_adresse.setPlaceholderText("Ex: Avenue Habib Bourguiba")
        form_layout.addRow("Adresse :", self.txt_adresse)
        
        # Code postal
        self.txt_code_postal = QLineEdit()
        self.txt_code_postal.setPlaceholderText("Ex: 1000")
        self.txt_code_postal.setMaxLength(10)
        form_layout.addRow("Code postal :", self.txt_code_postal)
        
        # Ville
        self.txt_ville = QLineEdit()
        self.txt_ville.setPlaceholderText("Ex: Tunis")
        form_layout.addRow("Ville :", self.txt_ville)
        
        # N.I.F.
        self.txt_nif = QLineEdit()
        self.txt_nif.setPlaceholderText("Ex: 12345678/A/M/000")
        form_layout.addRow("N.I.F. :", self.txt_nif)
        
        # RIB
        self.txt_rib = QLineEdit()
        self.txt_rib.setPlaceholderText("Ex: TN59 0001 2345 6789 0123 4567 89")
        form_layout.addRow("RIB :", self.txt_rib)
        
        # Remise
        self.spn_remise = QDoubleSpinBox()
        self.spn_remise.setRange(0, 100)
        self.spn_remise.setDecimals(1)
        self.spn_remise.setSuffix(" %")
        form_layout.addRow("Remise :", self.spn_remise)
        
        # Délai paiement
        self.spn_delai = QSpinBox()
        self.spn_delai.setRange(0, 365)
        self.spn_delai.setValue(30)
        self.spn_delai.setSuffix(" jours")
        form_layout.addRow("Délai paiement :", self.spn_delai)
        
        main_layout.addLayout(form_layout)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("❌ Annuler")
        DesignSystem.style_error_button(btn_cancel)
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = QPushButton("💾 Enregistrer")
        DesignSystem.style_success_button(btn_save)
        btn_save.clicked.connect(self.save_client)
        buttons_layout.addWidget(btn_save)
        
        main_layout.addLayout(buttons_layout)
        self.setLayout(main_layout)
    
    def load_client_data(self):
        """Charger données client pour modification"""
        self.txt_code.setText(self.client['code'])
        self.txt_code.setEnabled(False)  # Code non modifiable
        self.txt_nom.setText(self.client['nom'])
        self.txt_email.setText(self.client.get('email', ''))
        self.txt_telephone.setText(self.client.get('telephone', ''))
        self.txt_adresse.setText(self.client.get('adresse', ''))
        self.txt_code_postal.setText(self.client.get('code_postal', ''))
        self.txt_ville.setText(self.client.get('ville', ''))
        self.txt_nif.setText(self.client.get('nif', ''))
        self.txt_rib.setText(self.client.get('rib', ''))
        self.spn_remise.setValue(self.client.get('remise_percent', 0))
        self.spn_delai.setValue(self.client.get('delai_paiement', 30))
    
    def validate_form(self) -> bool:
        """Valider formulaire"""
        if not self.txt_code.text().strip():
            QMessageBox.warning(self, "Validation", "Le code est obligatoire")
            self.txt_code.setFocus()
            return False
        
        if not self.txt_nom.text().strip():
            QMessageBox.warning(self, "Validation", "Le nom est obligatoire")
            self.txt_nom.setFocus()
            return False
        
        # Valider email si fourni
        email = self.txt_email.text().strip()
        if email and not validate_email(email):
            QMessageBox.warning(self, "Validation", "Format d'email invalide")
            self.txt_email.setFocus()
            return False
        
        # Valider téléphone si fourni
        telephone = self.txt_telephone.text().strip()
        if telephone and not validate_phone(telephone):
            QMessageBox.warning(self, "Validation", "Format de téléphone invalide\nEx: 71 234 567 ou +216 71 234 567")
            self.txt_telephone.setFocus()
            return False
        
        # Valider N.I.F. si fourni
        nif = self.txt_nif.text().strip()
        if nif and not validate_nif(nif):
            QMessageBox.warning(self, "Validation", "Format de N.I.F. invalide\nEx: 12345678/A/M/000")
            self.txt_nif.setFocus()
            return False
        
        return True
    
    def save_client(self):
        """Enregistrer client"""
        if not self.validate_form():
            return
        
        try:
            code = self.txt_code.text().strip()
            nom = self.txt_nom.text().strip()
            email = self.txt_email.text().strip()
            telephone = self.txt_telephone.text().strip()
            adresse = self.txt_adresse.text().strip()
            code_postal = self.txt_code_postal.text().strip()
            ville = self.txt_ville.text().strip()
            nif = self.txt_nif.text().strip()
            rib = self.txt_rib.text().strip()
            remise = self.spn_remise.value()
            delai = self.spn_delai.value()
            
            if self.is_edit:
                # Modifier
                DatabaseService.execute_non_query(
                    """UPDATE clients SET nom = ?, email = ?, telephone = ?, adresse = ?,
                       code_postal = ?, ville = ?, nif = ?, rib = ?, remise_percent = ?, 
                       delai_paiement = ?
                       WHERE id = ?""",
                    (nom, email, telephone, adresse, code_postal, ville, nif, rib, 
                     remise, delai, self.client['id'])
                )
                logger.info(f"Client modifié : {code}")
            else:
                # Vérifier code unique
                existing = DatabaseService.execute_scalar(
                    "SELECT COUNT(*) FROM clients WHERE code = ?",
                    (code,)
                )
                
                if existing > 0:
                    QMessageBox.warning(self, "Validation", "Ce code client existe déjà")
                    self.txt_code.setFocus()
                    return
                
                # Vérifier N.I.F. unique si fourni
                if nif:
                    existing_nif = DatabaseService.execute_scalar(
                        "SELECT COUNT(*) FROM clients WHERE nif = ?",
                        (nif,)
                    )
                    
                    if existing_nif > 0:
                        QMessageBox.warning(self, "Validation", "Ce N.I.F. existe déjà")
                        self.txt_nif.setFocus()
                        return
                
                # Ajouter
                DatabaseService.execute_non_query(
                    """INSERT INTO clients (code, nom, email, telephone, adresse, code_postal,
                       ville, nif, rib, remise_percent, delai_paiement, actif)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                    (code, nom, email, telephone, adresse, code_postal, ville, nif, rib,
                     remise, delai)
                )
                logger.info(f"Nouveau client ajouté : {code}")
            
            QMessageBox.information(self, "Succès", "Client enregistré avec succès")
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement client : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement :\n{e}")
