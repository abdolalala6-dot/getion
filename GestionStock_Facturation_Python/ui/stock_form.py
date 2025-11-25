"""
Gestion du stock avancée
"""
import logging
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QAbstractItemView, QMessageBox, QHBoxLayout)
from datetime import datetime
from db.database import DatabaseService
from ui.widgets.design_system import DesignSystem
from ui.dialogs.stock_entree_dialog import StockEntreeDialog
from ui.dialogs.stock_sortie_dialog import StockSortieDialog
from utils.helpers import format_currency, format_date

logger = logging.getLogger(__name__)

class StockForm(QWidget):
    """Formulaire de gestion du stock"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Titre
        title = DesignSystem.create_heading2("📊 Mouvements de Stock")
        layout.addWidget(title)
        
        # Boutons actions
        buttons_layout = QHBoxLayout()
        
        btn_entree = DesignSystem.create_success_button("➕ Entrée Stock")
        btn_entree.clicked.connect(self.entree_stock)
        buttons_layout.addWidget(btn_entree)
        
        btn_sortie = DesignSystem.create_error_button("➖ Sortie Stock")
        btn_sortie.clicked.connect(self.sortie_stock)
        buttons_layout.addWidget(btn_sortie)
        
        buttons_layout.addStretch()
        
        btn_refresh = DesignSystem.create_primary_button("🔄 Actualiser")
        btn_refresh.clicked.connect(self.load_data)
        buttons_layout.addWidget(btn_refresh)
        
        layout.addLayout(buttons_layout)
        
        # Table des mouvements
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Date", "Article", "Type", "Quantité", "Référence", "Utilisateur"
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
        
        self.setLayout(layout)
    
    def load_data(self):
        """Charger les mouvements de stock"""
        try:
            sql = """
                SELECT m.*, a.designation, a.reference
                FROM mouvements m
                JOIN articles a ON m.article_id = a.id
                ORDER BY m.date_mouvement DESC
                LIMIT 100
            """
            mouvements = DatabaseService.execute_query(sql)
            
            self.table.setRowCount(len(mouvements))
            
            for row, mvt in enumerate(mouvements):
                self.table.setItem(row, 0, QTableWidgetItem(
                    format_date(datetime.fromisoformat(str(mvt['date_mouvement'])))
                ))
                self.table.setItem(row, 1, QTableWidgetItem(f"{mvt['reference']} - {mvt['designation']}"))
                self.table.setItem(row, 2, QTableWidgetItem(mvt['type']))
                self.table.setItem(row, 3, QTableWidgetItem(str(mvt['quantite'])))
                self.table.setItem(row, 4, QTableWidgetItem(mvt['reference_document'] or '-'))
                self.table.setItem(row, 5, QTableWidgetItem(mvt['utilisateur'] or '-'))
                
        except Exception as e:
            logger.error(f"Erreur chargement mouvements : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement:\n{e}")
    
    def entree_stock(self):
        """Ajouter une entrée de stock"""
        dialog = StockEntreeDialog(self)
        if dialog.exec():
            # Rafraîchir la table
            self.load_data()
            logger.info("Entrée de stock ajoutée avec succès")
    
    def sortie_stock(self):
        """Ajouter une sortie de stock"""
        dialog = StockSortieDialog(self)
        if dialog.exec():
            # Rafraîchir la table
            self.load_data()
            logger.info("Sortie de stock ajoutée avec succès")
