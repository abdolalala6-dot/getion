"""
Gestion des factures
"""
import logging
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
                             QPushButton, QMessageBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from db.database import DatabaseService
from services.audit_service import AuditService
from services.pdf_service import PDFService
from ui.widgets.design_system import DesignSystem
from ui.dialogs.facture_dialog import FactureDialog
from config import STATUTS_FACTURE
from utils.helpers import format_currency, format_date
import os

logger = logging.getLogger(__name__)

class FacturesForm(QWidget):
    """Formulaire de gestion des factures"""
    
    def __init__(self):
        super().__init__()
        self.factures = []
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Barre de recherche et filtres
        search_layout = QHBoxLayout()
        
        search_layout.addWidget(QLabel("🔍 Rechercher :"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Numéro, client...")
        self.txt_search.textChanged.connect(self.filter_data)
        search_layout.addWidget(self.txt_search)
        
        search_layout.addWidget(QLabel("Statut :"))
        self.cmb_statut = QComboBox()
        self.cmb_statut.addItem("Tous")
        self.cmb_statut.addItems(STATUTS_FACTURE)
        self.cmb_statut.currentTextChanged.connect(self.filter_data)
        search_layout.addWidget(self.cmb_statut)
        
        search_layout.addStretch()
        layout.addLayout(search_layout)
        
        # Table des factures
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "N° Facture", "Date", "Client", "Montant HT", "Montant TTC",
            "Payé", "Statut", "Actions"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 3, 4, 5, 6, 7]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Boutons d'action
        buttons_layout = QHBoxLayout()
        
        btn_add = DesignSystem.create_success_button("➕ Nouvelle Facture")
        btn_add.clicked.connect(self.add_facture)
        buttons_layout.addWidget(btn_add)
        
        btn_edit = DesignSystem.create_primary_button("✏️ Modifier")
        btn_edit.clicked.connect(self.edit_facture)
        buttons_layout.addWidget(btn_edit)
        
        btn_pdf = DesignSystem.create_warning_button("📄 Imprimer PDF")
        btn_pdf.clicked.connect(self.print_facture)
        buttons_layout.addWidget(btn_pdf)
        
        btn_delete = DesignSystem.create_error_button("🗑️ Supprimer")
        btn_delete.clicked.connect(self.delete_facture)
        buttons_layout.addWidget(btn_delete)
        
        buttons_layout.addStretch()
        
        btn_refresh = DesignSystem.create_primary_button("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Charger les factures"""
        try:
            sql = """
                SELECT f.*, c.nom as client_nom
                FROM factures f
                JOIN clients c ON f.client_id = c.id
                ORDER BY f.date_facture DESC
            """
            self.factures = DatabaseService.execute_query(sql)
            self.display_data(self.factures)
            
        except Exception as e:
            logger.error(f"Erreur chargement factures : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des factures:\n{e}")
    
    def filter_data(self):
        """Filtrer les factures"""
        search_text = self.txt_search.text().lower()
        statut = self.cmb_statut.currentText()
        
        filtered = [
            f for f in self.factures
            if (search_text in f['numero_facture'].lower() or 
                search_text in f['client_nom'].lower())
            and (statut == "Tous" or f['statut'] == statut)
        ]
        
        self.display_data(filtered)
    
    def display_data(self, factures):
        """Afficher les factures dans la table"""
        self.table.setRowCount(len(factures))
        
        for row, facture in enumerate(factures):
            self.table.setItem(row, 0, QTableWidgetItem(facture['numero_facture']))
            self.table.setItem(row, 1, QTableWidgetItem(
                format_date(datetime.fromisoformat(str(facture['date_facture'])))
            ))
            self.table.setItem(row, 2, QTableWidgetItem(facture['client_nom']))
            self.table.setItem(row, 3, QTableWidgetItem(format_currency(facture['montant_ht'])))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency(facture['montant_ttc'])))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency(facture['montant_paye'])))
            
            # Statut avec couleur
            statut_item = QTableWidgetItem(facture['statut'])
            if facture['statut'] == 'Payée':
                statut_item.setForeground(QColor("#107C10"))
            elif facture['statut'] == 'En retard':
                statut_item.setForeground(QColor("#E81123"))
            elif facture['statut'] == 'Validée':
                statut_item.setForeground(QColor("#0078D4"))
            self.table.setItem(row, 6, statut_item)
            
            self.table.setItem(row, 7, QTableWidgetItem("..."))
    
    def add_facture(self):
        """Ajouter une facture"""
        dialog = FactureDialog(self)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Facture créée avec succès")
    
    def edit_facture(self):
        """Modifier une facture"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner une facture")
            return
        
        facture = self.factures[current_row]
        dialog = FactureDialog(self, facture)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Facture modifiée avec succès")
    
    def print_facture(self):
        """Imprimer une facture en PDF"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner une facture")
            return
        
        try:
            facture = self.factures[current_row]
            
            # Récupérer client
            client = DatabaseService.execute_query(
                "SELECT * FROM clients WHERE id = ?",
                (facture['client_id'],)
            )[0]
            
            # Récupérer lignes
            lignes = DatabaseService.execute_query(
                "SELECT * FROM factures_lignes WHERE facture_id = ?",
                (facture['id'],)
            )
            
            # Générer PDF
            filename = f"factures/{facture['numero_facture']}.pdf"
            os.makedirs("factures", exist_ok=True)
            
            if PDFService.generate_facture_pdf(facture, client, lignes, filename):
                AuditService.log_impression("FACTURE", facture['numero_facture'])
                QMessageBox.information(self, "Succès", f"PDF généré : {filename}")
            else:
                QMessageBox.critical(self, "Erreur", "Erreur lors de la génération du PDF")
                
        except Exception as e:
            logger.error(f"Erreur impression facture : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'impression:\n{e}")
    
    def delete_facture(self):
        """Supprimer une facture"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner une facture")
            return
        
        facture = self.factures[current_row]
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer la facture '{facture['numero_facture']}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                DatabaseService.execute_non_query(
                    "DELETE FROM factures WHERE id = ?",
                    (facture['id'],)
                )
                AuditService.log_suppression("factures", facture['id'], f"Facture {facture['numero_facture']}")
                self.load_data()
                QMessageBox.information(self, "Succès", "Facture supprimée avec succès")
                
            except Exception as e:
                logger.error(f"Erreur suppression facture : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression:\n{e}")
