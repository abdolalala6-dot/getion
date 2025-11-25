"""
Gestion des devis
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
from ui.widgets.design_system import DesignSystem
from ui.dialogs.devis_dialog import DevisDialog
from config import STATUTS_DEVIS
from utils.helpers import format_currency, format_date

logger = logging.getLogger(__name__)

class DevisForm(QWidget):
    """Formulaire de gestion des devis"""
    
    def __init__(self):
        super().__init__()
        self.devis = []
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
        self.cmb_statut.addItems(STATUTS_DEVIS)
        self.cmb_statut.currentTextChanged.connect(self.filter_data)
        search_layout.addWidget(self.cmb_statut)
        
        search_layout.addStretch()
        layout.addLayout(search_layout)
        
        # Table des devis
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "N° Devis", "Date", "Client", "Validité", "Montant HT", "Montant TTC",
            "Statut", "Actions"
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
        
        btn_add = DesignSystem.create_success_button("➕ Nouveau Devis")
        btn_add.clicked.connect(self.add_devis)
        buttons_layout.addWidget(btn_add)
        
        btn_edit = DesignSystem.create_primary_button("✏️ Modifier")
        btn_edit.clicked.connect(self.edit_devis)
        buttons_layout.addWidget(btn_edit)
        
        btn_convert = DesignSystem.create_warning_button("🔄 Convertir en Facture")
        btn_convert.clicked.connect(self.convert_to_facture)
        buttons_layout.addWidget(btn_convert)
        
        btn_delete = DesignSystem.create_error_button("🗑️ Supprimer")
        btn_delete.clicked.connect(self.delete_devis)
        buttons_layout.addWidget(btn_delete)
        
        buttons_layout.addStretch()
        
        btn_refresh = DesignSystem.create_primary_button("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def load_data(self):
        """Charger les devis"""
        try:
            sql = """
                SELECT d.*, c.nom as client_nom
                FROM devis d
                JOIN clients c ON d.client_id = c.id
                ORDER BY d.date_devis DESC
            """
            self.devis = DatabaseService.execute_query(sql)
            self.display_data(self.devis)
            
        except Exception as e:
            logger.error(f"Erreur chargement devis : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des devis:\n{e}")
    
    def filter_data(self):
        """Filtrer les devis"""
        search_text = self.txt_search.text().lower()
        statut = self.cmb_statut.currentText()
        
        filtered = [
            d for d in self.devis
            if (search_text in d['numero_devis'].lower() or 
                search_text in d['client_nom'].lower())
            and (statut == "Tous" or d['statut'] == statut)
        ]
        
        self.display_data(filtered)
    
    def display_data(self, devis):
        """Afficher les devis dans la table"""
        self.table.setRowCount(len(devis))
        
        for row, devi in enumerate(devis):
            self.table.setItem(row, 0, QTableWidgetItem(devi['numero_devis']))
            self.table.setItem(row, 1, QTableWidgetItem(
                format_date(datetime.fromisoformat(str(devi['date_devis'])))
            ))
            self.table.setItem(row, 2, QTableWidgetItem(devi['client_nom']))
            self.table.setItem(row, 3, QTableWidgetItem(
                format_date(datetime.fromisoformat(str(devi['date_validite'])))
            ))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency(devi['montant_ht'])))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency(devi['montant_ttc'])))
            
            # Statut avec couleur
            statut_item = QTableWidgetItem(devi['statut'])
            if devi['statut'] == 'Accepté':
                statut_item.setForeground(QColor("#107C10"))
            elif devi['statut'] == 'Refusé':
                statut_item.setForeground(QColor("#E81123"))
            elif devi['statut'] == 'Envoyé':
                statut_item.setForeground(QColor("#0078D4"))
            elif devi['statut'] == 'Expiré':
                statut_item.setForeground(QColor("#666666"))
            self.table.setItem(row, 6, statut_item)
            
            self.table.setItem(row, 7, QTableWidgetItem("..."))
    
    def add_devis(self):
        """Ajouter un devis"""
        dialog = DevisDialog(self)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Devis créé avec succès")
    
    def edit_devis(self):
        """Modifier un devis"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un devis")
            return
        
        devi = self.devis[current_row]
        dialog = DevisDialog(self, devi)
        if dialog.exec():
            self.load_data()
            QMessageBox.information(self, "Succès", "Devis modifié avec succès")
    
    def convert_to_facture(self):
        """Convertir un devis en facture"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un devis")
            return
        
        devi = self.devis[current_row]
        
        if devi['statut'] != 'Accepté':
            reply = QMessageBox.question(
                self,
                "Confirmation",
                "Le devis n'est pas encore accepté. Voulez-vous le convertir quand même ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        try:
            from services.facturation_service import FacturationService
            
            # Générer numéro de facture
            numero_facture = FacturationService.generate_numero_facture()
            
            # Récupérer lignes du devis
            lignes = DatabaseService.execute_query(
                "SELECT * FROM devis_lignes WHERE devis_id = ?",
                (devi['id'],)
            )
            
            # Créer la facture
            facture_id = DatabaseService.execute_non_query(
                """INSERT INTO factures (numero_facture, client_id, date_facture, date_echeance,
                   montant_ht, montant_tva, montant_ttc, montant_paye, statut, conditions, notes, utilisateur)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 0, 'Validée', ?, ?, ?)""",
                (numero_facture, devi['client_id'], datetime.now(), 
                 datetime.now().replace(day=datetime.now().day + 30),
                 devi['montant_ht'], devi['montant_tva'], devi['montant_ttc'],
                 devi['conditions'], f"Converti du devis {devi['numero_devis']}", devi['utilisateur'])
            )
            
            # Copier les lignes
            for ligne in lignes:
                DatabaseService.execute_non_query(
                    """INSERT INTO factures_lignes (facture_id, article_id, designation, quantite,
                       prix_unitaire_ht, taux_tva, montant_ht, montant_tva, montant_ttc)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (facture_id, ligne['article_id'], ligne['designation'], ligne['quantite'],
                     ligne['prix_unitaire_ht'], ligne['taux_tva'], ligne['montant_ht'],
                     ligne['montant_tva'], ligne['montant_ttc'])
                )
            
            # Marquer le devis comme accepté
            DatabaseService.execute_non_query(
                "UPDATE devis SET statut = 'Accepté' WHERE id = ?",
                (devi['id'],)
            )
            
            AuditService.log_action("CONVERSION_DEVIS", "factures", facture_id, 
                                   f"Devis {devi['numero_devis']} → Facture {numero_facture}")
            
            QMessageBox.information(
                self, 
                "Succès", 
                f"Devis converti en facture {numero_facture} avec succès"
            )
            self.load_data()
            
        except Exception as e:
            logger.error(f"Erreur conversion devis : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la conversion:\n{e}")
    
    def delete_devis(self):
        """Supprimer un devis"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection requise", "Veuillez sélectionner un devis")
            return
        
        devi = self.devis[current_row]
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer le devis '{devi['numero_devis']}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                DatabaseService.execute_non_query(
                    "DELETE FROM devis WHERE id = ?",
                    (devi['id'],)
                )
                AuditService.log_suppression("devis", devi['id'], f"Devis {devi['numero_devis']}")
                self.load_data()
                QMessageBox.information(self, "Succès", "Devis supprimé avec succès")
                
            except Exception as e:
                logger.error(f"Erreur suppression devis : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression:\n{e}")
