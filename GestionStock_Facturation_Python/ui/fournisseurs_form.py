"""
Gestion des fournisseurs
"""
import logging
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTableWidget, QTableWidgetItem,
                             QPushButton, QMessageBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from services.audit_service import AuditService
from ui.widgets.design_system import DesignSystem
from ui.dialogs.fournisseur_dialog import FournisseurDialog

logger = logging.getLogger(__name__)

class FournisseursForm(QWidget):
    """Formulaire de gestion des fournisseurs"""
    
    def __init__(self):
        super().__init__()
        self.fournisseurs = []
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Barre de recherche
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("🔍 Rechercher :"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Code, nom, ville...")
        self.txt_search.textChanged.connect(self.filter_data)
        search_layout.addWidget(self.txt_search)
        search_layout.addStretch()
        layout.addLayout(search_layout)
        
        # Table des fournisseurs
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Code", "Nom", "Téléphone", "Email", "Ville", "Contact", "Délai", "Actions"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for i in [0, 2, 3, 4, 5, 6, 7]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Boutons d'action
        buttons_layout = QHBoxLayout()
        
        btn_add = DesignSystem.create_success_button("➕ Ajouter")
        btn_add.clicked.connect(self.add_fournisseur)
        buttons_layout.addWidget(btn_add)
        
        btn_edit = DesignSystem.create_primary_button("✏️ Modifier")
        btn_edit.clicked.connect(self.edit_fournisseur)
        buttons_layout.addWidget(btn_edit)
        
        btn_delete = DesignSystem.create_error_button("🗑️ Supprimer")
        btn_delete.clicked.connect(self.delete_fournisseur)
        buttons_layout.addWidget(btn_delete)
        
        buttons_layout.addStretch()
        
        btn_refresh = DesignSystem.create_primary_button("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Charger les fournisseurs"""
        try:
            self.fournisseurs = DatabaseService.execute_query(
                "SELECT * FROM fournisseurs WHERE actif = 1 ORDER BY code"
            )
            self.display_data(self.fournisseurs)
            
        except Exception as e:
            logger.error(f"Erreur chargement fournisseurs : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des fournisseurs:\n{e}")
    
    def filter_data(self):
        """Filtrer les fournisseurs"""
        search_text = self.txt_search.text().lower()
        
        filtered = [
            f for f in self.fournisseurs
            if (search_text in f['nom'].lower() or 
                search_text in f['code'].lower() or
                search_text in (f['ville'] or '').lower())
        ]
        
        self.display_data(filtered)
    
    def display_data(self, fournisseurs):
        """Afficher les fournisseurs dans la table"""
        self.table.setRowCount(len(fournisseurs))
        
        for row, fournisseur in enumerate(fournisseurs):
            self.table.setItem(row, 0, QTableWidgetItem(fournisseur['code']))
            self.table.setItem(row, 1, QTableWidgetItem(fournisseur['nom']))
            self.table.setItem(row, 2, QTableWidgetItem(fournisseur['telephone'] or ''))
            self.table.setItem(row, 3, QTableWidgetItem(fournisseur['email'] or ''))
            self.table.setItem(row, 4, QTableWidgetItem(fournisseur['ville'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(fournisseur['contact_nom'] or ''))
            self.table.setItem(row, 6, QTableWidgetItem(f"{fournisseur['delai_livraison']} j"))
            self.table.setItem(row, 7, QTableWidgetItem("..."))
    
    def add_fournisseur(self):
        """Ajouter un fournisseur"""
        dialog = FournisseurDialog(self)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Fournisseur ajouté avec succès")
    
    def edit_fournisseur(self):
        """Modifier un fournisseur"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un fournisseur")
            return
        
        fournisseur = self.fournisseurs[current_row]
        dialog = FournisseurDialog(self, fournisseur)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Fournisseur modifié avec succès")
    
    def delete_fournisseur(self):
        """Supprimer un fournisseur"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un fournisseur")
            return
        
        fournisseur = self.fournisseurs[current_row]
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer le fournisseur '{fournisseur['nom']}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                DatabaseService.execute_non_query(
                    "UPDATE fournisseurs SET actif = 0 WHERE id = ?",
                    (fournisseur['id'],)
                )
                AuditService.log_suppression("fournisseurs", fournisseur['id'], f"Fournisseur {fournisseur['code']}")
                self.load_data()
                QMessageBox.information(self, "Succès", "Fournisseur supprimé avec succès")
                
            except Exception as e:
                logger.error(f"Erreur suppression fournisseur : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression:\n{e}")
