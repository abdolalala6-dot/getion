"""
Gestion des règlements
"""
import logging
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTableWidget, QTableWidgetItem,
                             QPushButton, QMessageBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from services.audit_service import AuditService
from ui.widgets.design_system import DesignSystem
from ui.dialogs.reglement_dialog import ReglementDialog
from utils.helpers import format_currency, format_date

logger = logging.getLogger(__name__)

class ReglementsForm(QWidget):
    """Formulaire de gestion des règlements"""
    
    def __init__(self):
        super().__init__()
        self.reglements = []
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Barre de recherche
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("🔍 Rechercher :"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("N° facture, client...")
        self.txt_search.textChanged.connect(self.filter_data)
        search_layout.addWidget(self.txt_search)
        search_layout.addStretch()
        layout.addLayout(search_layout)
        
        # Table des règlements
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Date", "N° Facture", "Client", "Montant", "Mode", "Référence", "Actions"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 3, 4, 5, 6]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Boutons d'action
        buttons_layout = QHBoxLayout()
        
        btn_add = DesignSystem.create_success_button("➕ Nouveau Règlement")
        btn_add.clicked.connect(self.add_reglement)
        buttons_layout.addWidget(btn_add)
        
        btn_delete = DesignSystem.create_error_button("🗑️ Supprimer")
        btn_delete.clicked.connect(self.delete_reglement)
        buttons_layout.addWidget(btn_delete)
        
        buttons_layout.addStretch()
        
        btn_refresh = DesignSystem.create_primary_button("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Charger les règlements"""
        try:
            sql = """
                SELECT r.*, f.numero_facture, c.nom as client_nom
                FROM reglements r
                JOIN factures f ON r.facture_id = f.id
                JOIN clients c ON f.client_id = c.id
                ORDER BY r.date_reglement DESC
            """
            self.reglements = DatabaseService.execute_query(sql)
            self.display_data(self.reglements)
            
        except Exception as e:
            logger.error(f"Erreur chargement règlements : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des règlements:\n{e}")
    
    def filter_data(self):
        """Filtrer les règlements"""
        search_text = self.txt_search.text().lower()
        
        filtered = [
            r for r in self.reglements
            if (search_text in r['numero_facture'].lower() or 
                search_text in r['client_nom'].lower())
        ]
        
        self.display_data(filtered)
    
    def display_data(self, reglements):
        """Afficher les règlements dans la table"""
        self.table.setRowCount(len(reglements))
        
        for row, reglement in enumerate(reglements):
            self.table.setItem(row, 0, QTableWidgetItem(
                format_date(datetime.fromisoformat(str(reglement['date_reglement'])))
            ))
            self.table.setItem(row, 1, QTableWidgetItem(reglement['numero_facture']))
            self.table.setItem(row, 2, QTableWidgetItem(reglement['client_nom']))
            self.table.setItem(row, 3, QTableWidgetItem(format_currency(reglement['montant'])))
            self.table.setItem(row, 4, QTableWidgetItem(reglement['mode']))
            self.table.setItem(row, 5, QTableWidgetItem(reglement['numero_reference'] or '-'))
            self.table.setItem(row, 6, QTableWidgetItem("..."))
    
    def add_reglement(self):
        """Ajouter un règlement"""
        dialog = ReglementDialog(self)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Règlement enregistré avec succès")
    
    def delete_reglement(self):
        """Supprimer un règlement"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un règlement")
            return
        
        reglement = self.reglements[current_row]
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer ce règlement de {format_currency(reglement['montant'])} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Supprimer le règlement
                DatabaseService.execute_non_query(
                    "DELETE FROM reglements WHERE id = ?",
                    (reglement['id'],)
                )
                
                # Mettre à jour le montant payé de la facture
                DatabaseService.execute_non_query(
                    "UPDATE factures SET montant_paye = montant_paye - ? WHERE id = ?",
                    (reglement['montant'], reglement['facture_id'])
                )
                
                AuditService.log_suppression("reglements", reglement['id'], 
                                            f"Règlement {reglement['numero_facture']}")
                self.load_data()
                QMessageBox.information(self, "Succès", "Règlement supprimé avec succès")
                
            except Exception as e:
                logger.error(f"Erreur suppression règlement : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression:\n{e}")
