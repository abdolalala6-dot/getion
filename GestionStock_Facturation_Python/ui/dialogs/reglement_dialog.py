"""
Dialogue pour ajouter un règlement
"""
import logging
from datetime import datetime
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QComboBox, QDateEdit, QDoubleSpinBox, QLineEdit,
                             QPushButton, QMessageBox, QFormLayout, QTextEdit)
from PyQt6.QtCore import Qt, QDate
from db.database import DatabaseService
from services.audit_service import AuditService
from ui.widgets.design_system import DesignSystem
from config import MODES_PAIEMENT

logger = logging.getLogger(__name__)

class ReglementDialog(QDialog):
    """Dialogue pour ajouter un règlement"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface"""
        self.setWindowTitle("Nouveau règlement")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setStyleSheet(DesignSystem.get_main_stylesheet())
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Titre
        title = DesignSystem.create_heading2("Enregistrer un règlement")
        layout.addWidget(title)
        
        # Formulaire
        form_layout = QFormLayout()
        
        # Facture
        self.cmb_facture = QComboBox()
        self.load_factures()
        self.cmb_facture.currentIndexChanged.connect(self.on_facture_changed)
        form_layout.addRow("Facture * :", self.cmb_facture)
        
        # Info facture
        self.lbl_info_facture = QLabel()
        self.lbl_info_facture.setStyleSheet("color: #666666; font-style: italic;")
        form_layout.addRow("", self.lbl_info_facture)
        
        # Date règlement
        self.date_reglement = QDateEdit()
        self.date_reglement.setDate(QDate.currentDate())
        self.date_reglement.setCalendarPopup(True)
        form_layout.addRow("Date règlement * :", self.date_reglement)
        
        # Montant
        self.spin_montant = QDoubleSpinBox()
        self.spin_montant.setRange(0.001, 999999.999)
        self.spin_montant.setDecimals(3)
        self.spin_montant.setSuffix(" TND")
        form_layout.addRow("Montant * :", self.spin_montant)
        
        # Mode de paiement
        self.cmb_mode = QComboBox()
        self.cmb_mode.addItems(MODES_PAIEMENT)
        form_layout.addRow("Mode paiement * :", self.cmb_mode)
        
        # Numéro référence
        self.txt_reference = QLineEdit()
        self.txt_reference.setPlaceholderText("N° chèque, transaction...")
        form_layout.addRow("N° référence :", self.txt_reference)
        
        layout.addLayout(form_layout)
        
        # Notes
        layout.addWidget(QLabel("Notes :"))
        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(60)
        layout.addWidget(self.txt_notes)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_success_button("Enregistrer")
        btn_save.clicked.connect(self.save_reglement)
        buttons_layout.addWidget(btn_save)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def load_factures(self):
        """Charger les factures non payées"""
        try:
            sql = """
                SELECT f.*, c.nom as client_nom,
                       (f.montant_ttc - f.montant_paye) as reste_a_payer
                FROM factures f
                JOIN clients c ON f.client_id = c.id
                WHERE f.montant_paye < f.montant_ttc
                ORDER BY f.date_facture DESC
            """
            factures = DatabaseService.execute_query(sql)
            
            for facture in factures:
                display = f"{facture['numero_facture']} - {facture['client_nom']} (Reste: {facture['reste_a_payer']:.3f} TND)"
                self.cmb_facture.addItem(display, facture)
            
            if factures:
                self.on_facture_changed(0)
                
        except Exception as e:
            logger.error(f"Erreur chargement factures : {e}")
    
    def on_facture_changed(self, index):
        """Gérer le changement de facture"""
        facture = self.cmb_facture.itemData(index)
        if facture:
            reste = facture['reste_a_payer']
            self.spin_montant.setValue(reste)
            self.lbl_info_facture.setText(f"Total: {facture['montant_ttc']:.3f} TND | Payé: {facture['montant_paye']:.3f} TND | Reste: {reste:.3f} TND")
    
    def save_reglement(self):
        """Enregistrer le règlement"""
        if self.cmb_facture.count() == 0:
            QMessageBox.warning(self, "Aucune facture", "Aucune facture impayée disponible")
            return
        
        facture = self.cmb_facture.currentData()
        if not facture:
            QMessageBox.warning(self, "Validation", "Veuillez sélectionner une facture")
            return
        
        montant = self.spin_montant.value()
        if montant <= 0:
            QMessageBox.warning(self, "Validation", "Le montant doit être supérieur à 0")
            return
        
        if montant > facture['reste_a_payer']:
            reply = QMessageBox.question(
                self,
                "Confirmation",
                f"Le montant ({montant:.3f} TND) dépasse le reste à payer ({facture['reste_a_payer']:.3f} TND). Continuer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        try:
            date_reglement = self.date_reglement.date().toPyDate()
            mode = self.cmb_mode.currentText()
            reference = self.txt_reference.text().strip()
            notes = self.txt_notes.toPlainText().strip()
            
            # Enregistrer le règlement
            from services.auth_service import AuthService
            utilisateur = AuthService.get_current_username()
            
            reglement_id = DatabaseService.execute_non_query(
                """INSERT INTO reglements (facture_id, date_reglement, montant, mode, 
                   numero_reference, notes, utilisateur)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (facture['id'], date_reglement, montant, mode, reference, notes, utilisateur)
            )
            
            # Mettre à jour le montant payé de la facture
            nouveau_montant_paye = facture['montant_paye'] + montant
            DatabaseService.execute_non_query(
                "UPDATE factures SET montant_paye = ? WHERE id = ?",
                (nouveau_montant_paye, facture['id'])
            )
            
            # Mettre à jour le statut si payé complètement
            if nouveau_montant_paye >= facture['montant_ttc']:
                DatabaseService.execute_non_query(
                    "UPDATE factures SET statut = 'Payée' WHERE id = ?",
                    (facture['id'],)
                )
            
            AuditService.log_creation("reglements", reglement_id, 
                                     f"Règlement {montant:.3f} TND pour {facture['numero_facture']}")
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement règlement : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement:\n{e}")
