"""
Dialogue pour créer/modifier un devis
"""
import logging
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QComboBox, QDateEdit, QTextEdit, QPushButton, 
                             QMessageBox, QFormLayout)
from PyQt6.QtCore import Qt, QDate
from db.database import DatabaseService
from services.audit_service import AuditService
from services.facturation_service import FacturationService
from ui.widgets.design_system import DesignSystem
from config import STATUTS_DEVIS

logger = logging.getLogger(__name__)

class DevisDialog(QDialog):
    """Dialogue pour créer/modifier un devis"""
    
    def __init__(self, parent=None, devis=None):
        super().__init__(parent)
        self.devis = devis
        self.is_edit = devis is not None
        self.setup_ui()
        
        if self.is_edit:
            self.load_devis_data()
    
    def setup_ui(self):
        """Configurer l'interface"""
        self.setWindowTitle("Modifier le devis" if self.is_edit else "Nouveau devis")
        self.setModal(True)
        self.setMinimumSize(600, 400)
        self.setStyleSheet(DesignSystem.get_main_stylesheet())
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Titre
        title = DesignSystem.create_heading2(
            "Modification de devis" if self.is_edit else "Création de devis"
        )
        layout.addWidget(title)
        
        # Formulaire
        form_layout = QFormLayout()
        
        # Numéro
        self.txt_numero = QLabel()
        if self.is_edit:
            self.txt_numero.setText(self.devis['numero_devis'])
        else:
            self.txt_numero.setText(FacturationService.generate_numero_devis())
        self.txt_numero.setStyleSheet("font-weight: bold;")
        form_layout.addRow("N° Devis :", self.txt_numero)
        
        # Client
        self.cmb_client = QComboBox()
        self.load_clients()
        form_layout.addRow("Client * :", self.cmb_client)
        
        # Date devis
        self.date_devis = QDateEdit()
        self.date_devis.setDate(QDate.currentDate())
        self.date_devis.setCalendarPopup(True)
        form_layout.addRow("Date devis :", self.date_devis)
        
        # Date validité (30 jours par défaut)
        self.date_validite = QDateEdit()
        self.date_validite.setDate(QDate.currentDate().addDays(30))
        self.date_validite.setCalendarPopup(True)
        form_layout.addRow("Date validité :", self.date_validite)
        
        # Statut
        self.cmb_statut = QComboBox()
        self.cmb_statut.addItems(STATUTS_DEVIS)
        form_layout.addRow("Statut :", self.cmb_statut)
        
        layout.addLayout(form_layout)
        
        # Notes
        layout.addWidget(QLabel("Notes :"))
        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(80)
        layout.addWidget(self.txt_notes)
        
        # Info
        info_label = QLabel("ℹ️ Note: Ajoutez les lignes du devis après création")
        info_label.setStyleSheet("color: #666666; font-style: italic;")
        layout.addWidget(info_label)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_success_button(
            "Modifier" if self.is_edit else "Créer"
        )
        btn_save.clicked.connect(self.save_devis)
        buttons_layout.addWidget(btn_save)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def load_clients(self):
        """Charger la liste des clients"""
        try:
            clients = DatabaseService.execute_query(
                "SELECT id, code, nom FROM clients WHERE actif = 1 ORDER BY nom"
            )
            for client in clients:
                self.cmb_client.addItem(f"{client['code']} - {client['nom']}", client['id'])
        except Exception as e:
            logger.error(f"Erreur chargement clients : {e}")
    
    def load_devis_data(self):
        """Charger les données du devis"""
        # Sélectionner le client
        for i in range(self.cmb_client.count()):
            if self.cmb_client.itemData(i) == self.devis['client_id']:
                self.cmb_client.setCurrentIndex(i)
                break
        
        # Dates
        date_d = datetime.fromisoformat(str(self.devis['date_devis']))
        self.date_devis.setDate(QDate(date_d.year, date_d.month, date_d.day))
        
        date_v = datetime.fromisoformat(str(self.devis['date_validite']))
        self.date_validite.setDate(QDate(date_v.year, date_v.month, date_v.day))
        
        # Statut
        statut_index = self.cmb_statut.findText(self.devis['statut'])
        if statut_index >= 0:
            self.cmb_statut.setCurrentIndex(statut_index)
        
        # Notes
        self.txt_notes.setPlainText(self.devis.get('notes', '') or '')
    
    def save_devis(self):
        """Enregistrer le devis"""
        if not self.cmb_client.currentData():
            QMessageBox.warning(self, "Validation", "Veuillez sélectionner un client")
            return
        
        try:
            numero = self.txt_numero.text()
            client_id = self.cmb_client.currentData()
            date_devis = self.date_devis.date().toPyDate()
            date_validite = self.date_validite.date().toPyDate()
            statut = self.cmb_statut.currentText()
            notes = self.txt_notes.toPlainText().strip()
            
            # Montants initialement à 0 (à calculer avec les lignes)
            montant_ht = 0
            montant_tva = 0
            montant_ttc = 0
            
            if self.is_edit:
                DatabaseService.execute_non_query(
                    """UPDATE devis SET 
                       client_id = ?, date_devis = ?, date_validite = ?,
                       statut = ?, notes = ?
                       WHERE id = ?""",
                    (client_id, date_devis, date_validite, statut, notes, self.devis['id'])
                )
                AuditService.log_modification("devis", self.devis['id'], f"Devis {numero}")
            else:
                devis_id = DatabaseService.execute_non_query(
                    """INSERT INTO devis (numero_devis, client_id, date_devis, date_validite,
                       montant_ht, montant_tva, montant_ttc, statut, notes)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (numero, client_id, date_devis, date_validite, montant_ht, montant_tva,
                     montant_ttc, statut, notes)
                )
                AuditService.log_creation("devis", devis_id, f"Devis {numero}")
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement devis : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement:\n{e}")
