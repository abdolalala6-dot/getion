"""
Gestion des utilisateurs (Admin uniquement)
"""
import logging
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTableWidget, QTableWidgetItem,
                             QPushButton, QMessageBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from services.audit_service import AuditService
from services.auth_service import AuthService
from ui.widgets.design_system import DesignSystem
from ui.dialogs.utilisateur_dialog import UtilisateurDialog
from utils.helpers import format_date
from datetime import datetime

logger = logging.getLogger(__name__)

class UtilisateursForm(QWidget):
    """Formulaire de gestion des utilisateurs"""
    
    def __init__(self):
        super().__init__()
        self.utilisateurs = []
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Vérifier permissions
        if not AuthService.has_permission('admin'):
            error_label = QLabel("⚠️ Accès refusé\n\nSeuls les administrateurs peuvent gérer les utilisateurs.")
            error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_label.setStyleSheet("color: #E81123; font-size: 14pt; padding: 50px;")
            layout.addWidget(error_label)
            self.setLayout(layout)
            return
        
        # Barre de recherche
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("🔍 Rechercher :"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Nom, username...")
        self.txt_search.textChanged.connect(self.filter_data)
        search_layout.addWidget(self.txt_search)
        search_layout.addStretch()
        layout.addLayout(search_layout)
        
        # Table des utilisateurs
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Username", "Nom", "Email", "Rôle", "Dernière connexion", "Actions"
        ])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for i in [0, 2, 3, 4, 5]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        # Boutons d'action
        buttons_layout = QHBoxLayout()
        
        btn_add = DesignSystem.create_success_button("➕ Ajouter")
        btn_add.clicked.connect(self.add_user)
        buttons_layout.addWidget(btn_add)
        
        btn_edit = DesignSystem.create_primary_button("✏️ Modifier")
        btn_edit.clicked.connect(self.edit_user)
        buttons_layout.addWidget(btn_edit)
        
        btn_delete = DesignSystem.create_error_button("🗑️ Désactiver")
        btn_delete.clicked.connect(self.delete_user)
        buttons_layout.addWidget(btn_delete)
        
        buttons_layout.addStretch()
        
        btn_refresh = DesignSystem.create_primary_button("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Charger les utilisateurs"""
        try:
            self.utilisateurs = DatabaseService.execute_query(
                "SELECT * FROM utilisateurs WHERE actif = 1 ORDER BY nom"
            )
            self.display_data(self.utilisateurs)
            
        except Exception as e:
            logger.error(f"Erreur chargement utilisateurs : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement:\n{e}")
    
    def filter_data(self):
        """Filtrer les utilisateurs"""
        search_text = self.txt_search.text().lower()
        
        filtered = [
            u for u in self.utilisateurs
            if (search_text in u['nom'].lower() or 
                search_text in u['username'].lower())
        ]
        
        self.display_data(filtered)
    
    def display_data(self, utilisateurs):
        """Afficher les utilisateurs"""
        self.table.setRowCount(len(utilisateurs))
        
        for row, user in enumerate(utilisateurs):
            self.table.setItem(row, 0, QTableWidgetItem(user['username']))
            self.table.setItem(row, 1, QTableWidgetItem(user['nom']))
            self.table.setItem(row, 2, QTableWidgetItem(user['email'] or ''))
            
            role_item = QTableWidgetItem(user['role'].capitalize())
            if user['role'] == 'admin':
                role_item.setForeground(DesignSystem.ERROR)
            self.table.setItem(row, 3, role_item)
            
            last_conn = user['date_derniere_connexion']
            if last_conn:
                last_conn_str = format_date(datetime.fromisoformat(str(last_conn)))
            else:
                last_conn_str = "Jamais"
            self.table.setItem(row, 4, QTableWidgetItem(last_conn_str))
            
            self.table.setItem(row, 5, QTableWidgetItem("..."))
    
    def add_user(self):
        """Ajouter un utilisateur"""
        dialog = UtilisateurDialog(self)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Utilisateur ajouté avec succès")
    
    def edit_user(self):
        """Modifier un utilisateur"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un utilisateur")
            return
        
        user = self.utilisateurs[current_row]
        dialog = UtilisateurDialog(self, user)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Utilisateur modifié avec succès")
    
    def delete_user(self):
        """Désactiver un utilisateur"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un utilisateur")
            return
        
        user = self.utilisateurs[current_row]
        
        if user['username'] == AuthService.current_user['username']:
            QMessageBox.warning(self, "Erreur", "Vous ne pouvez pas désactiver votre propre compte")
            return
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir désactiver l'utilisateur '{user['nom']}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                DatabaseService.execute_non_query(
                    "UPDATE utilisateurs SET actif = 0 WHERE id = ?",
                    (user['id'],)
                )
                AuditService.log_suppression("utilisateurs", user['id'], f"Utilisateur {user['username']}")
                self.load_data()
                QMessageBox.information(self, "Succès", "Utilisateur désactivé avec succès")
                
            except Exception as e:
                logger.error(f"Erreur désactivation utilisateur : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la désactivation:\n{e}")
