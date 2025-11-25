"""
Formulaire de gestion des clients
"""
import logging
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from services.audit_service import AuditService
from config import COLORS
from ui.widgets.design_system import DesignSystem
from ui.dialogs.client_dialog import ClientDialog

logger = logging.getLogger(__name__)

class ClientsForm(QWidget):
    """Formulaire gestion clients"""
    
    def __init__(self):
        super().__init__()
        self.clients = []
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Titre
        title = QLabel("Gestion des Clients")
        title.setFont(DesignSystem.FONT_HEADING1)
        title.setStyleSheet(f"color: {COLORS['success']};")
        main_layout.addWidget(title)
        
        # Recherche
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Rechercher :"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Code, nom, email, téléphone...")
        self.txt_search.textChanged.connect(self.filter_data)
        search_layout.addWidget(self.txt_search)
        search_layout.addStretch()
        main_layout.addLayout(search_layout)
        
        # Tableau clients
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Code", "Nom", "Email", "Téléphone", "Ville", "N.I.F.", "Remise%", "Délai paiement", "Date création"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.btn_edit_clicked)
        
        main_layout.addWidget(self.table)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        
        btn_add = QPushButton("➕ Ajouter")
        DesignSystem.style_success_button(btn_add)
        btn_add.clicked.connect(self.btn_add_clicked)
        buttons_layout.addWidget(btn_add)
        
        btn_edit = QPushButton("✏️ Modifier")
        DesignSystem.style_primary_button(btn_edit)
        btn_edit.clicked.connect(self.btn_edit_clicked)
        buttons_layout.addWidget(btn_edit)
        
        btn_delete = QPushButton("🗑️ Supprimer")
        DesignSystem.style_error_button(btn_delete)
        btn_delete.clicked.connect(self.btn_delete_clicked)
        buttons_layout.addWidget(btn_delete)
        
        buttons_layout.addStretch()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        DesignSystem.style_primary_button(btn_refresh)
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        main_layout.addLayout(buttons_layout)
        self.setLayout(main_layout)
    
    def load_data(self):
        """Charger clients depuis BD"""
        try:
            self.clients = DatabaseService.execute_query(
                "SELECT * FROM clients WHERE actif = 1 ORDER BY code"
            )
            self.display_data(self.clients)
            logger.info(f"{len(self.clients)} clients chargés")
            
        except Exception as e:
            logger.error(f"Erreur chargement clients : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement :\n{e}")
    
    def filter_data(self):
        """Filtrer clients"""
        search_text = self.txt_search.text().lower()
        
        filtered = [
            c for c in self.clients
            if (search_text in c['code'].lower() or 
                search_text in c['nom'].lower() or
                search_text in c.get('email', '').lower() or
                search_text in c.get('telephone', '').lower())
        ]
        
        self.display_data(filtered)
    
    def display_data(self, clients):
        """Afficher clients dans tableau"""
        self.table.setRowCount(len(clients))
        
        for row, client in enumerate(clients):
            self.table.setItem(row, 0, QTableWidgetItem(client['code']))
            self.table.setItem(row, 1, QTableWidgetItem(client['nom']))
            self.table.setItem(row, 2, QTableWidgetItem(client.get('email', '')))
            self.table.setItem(row, 3, QTableWidgetItem(client.get('telephone', '')))
            self.table.setItem(row, 4, QTableWidgetItem(client.get('ville', '')))
            self.table.setItem(row, 5, QTableWidgetItem(client.get('nif', '')))
            
            remise_item = QTableWidgetItem(f"{client.get('remise_percent', 0):.1f}%")
            remise_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 6, remise_item)
            
            delai_item = QTableWidgetItem(f"{client.get('delai_paiement', 30)} jours")
            delai_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 7, delai_item)
            
            self.table.setItem(row, 8, QTableWidgetItem(client.get('date_creation', '')[:10]))
    
    def btn_add_clicked(self):
        """Ajouter client"""
        dialog = ClientDialog(self)
        if dialog.exec():
            self.load_data()
            AuditService.log_create("clients", 0, "Nouveau client ajouté")
    
    def btn_edit_clicked(self):
        """Modifier client"""
        selected = self.table.selectedIndexes()
        if not selected:
            QMessageBox.warning(self, "Aucune sélection", "Veuillez sélectionner un client à modifier")
            return
        
        row = selected[0].row()
        client = self.clients[row]
        
        dialog = ClientDialog(self, client)
        if dialog.exec():
            self.load_data()
            AuditService.log_update("clients", client['id'], f"Client {client['code']} modifié")
    
    def btn_delete_clicked(self):
        """Supprimer client"""
        selected = self.table.selectedIndexes()
        if not selected:
            QMessageBox.warning(self, "Aucune sélection", "Veuillez sélectionner un client à supprimer")
            return
        
        row = selected[0].row()
        client = self.clients[row]
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer le client ?\n\n{client['code']} - {client['nom']}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                DatabaseService.execute_non_query(
                    "UPDATE clients SET actif = 0 WHERE id = ?",
                    (client['id'],)
                )
                self.load_data()
                AuditService.log_delete("clients", client['id'], f"Client {client['code']} supprimé")
                QMessageBox.information(self, "Succès", "Client supprimé avec succès")
                
            except Exception as e:
                logger.error(f"Erreur suppression client : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression :\n{e}")
    
    def showEvent(self, event):
        """Recharger données quand formulaire affiché"""
        super().showEvent(event)
        self.load_data()
