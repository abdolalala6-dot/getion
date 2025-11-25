"""
Formulaire de gestion des articles
"""
import logging
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
                             QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from db.database import DatabaseService
from services.audit_service import AuditService
from config import COLORS, CATEGORIES
from ui.widgets.design_system import DesignSystem
from ui.dialogs.article_dialog import ArticleDialog
from utils.helpers import format_currency

logger = logging.getLogger(__name__)

class ArticlesForm(QWidget):
    """Formulaire gestion articles"""
    
    def __init__(self):
        super().__init__()
        self.articles = []
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Titre
        title = QLabel("Gestion des Articles")
        title.setFont(DesignSystem.FONT_HEADING1)
        title.setStyleSheet(f"color: {COLORS['primary']};")
        main_layout.addWidget(title)
        
        # Panel recherche/filtres
        search_layout = QHBoxLayout()
        
        search_layout.addWidget(QLabel("Rechercher :"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Référence ou désignation...")
        self.txt_search.textChanged.connect(self.filter_data)
        search_layout.addWidget(self.txt_search, 2)
        
        search_layout.addWidget(QLabel("Catégorie :"))
        self.cmb_category = QComboBox()
        self.cmb_category.addItem("Toutes")
        self.cmb_category.addItems(CATEGORIES)
        self.cmb_category.currentTextChanged.connect(self.filter_data)
        search_layout.addWidget(self.cmb_category, 1)
        
        search_layout.addStretch()
        
        main_layout.addLayout(search_layout)
        
        # Tableau articles
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Référence", "Désignation", "Catégorie", "Prix HT", "TVA%", "Prix TTC", "Stock", "Stock Mini", "Code-barres"
        ])
        
        # Configuration tableau
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Désignation
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.btn_edit_clicked)
        
        main_layout.addWidget(self.table)
        
        # Panel boutons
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
        """Charger articles depuis BD"""
        try:
            self.articles = DatabaseService.execute_query(
                "SELECT * FROM articles WHERE actif = 1 ORDER BY reference"
            )
            self.display_data(self.articles)
            logger.info(f"{len(self.articles)} articles chargés")
            
        except Exception as e:
            logger.error(f"Erreur chargement articles : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement :\n{e}")
    
    def filter_data(self):
        """Filtrer articles"""
        search_text = self.txt_search.text().lower()
        category = self.cmb_category.currentText()
        
        filtered = [
            a for a in self.articles
            if (search_text in a['designation'].lower() or search_text in a['reference'].lower())
            and (category == "Toutes" or a['category'] == category)
        ]
        
        self.display_data(filtered)
    
    def display_data(self, articles):
        """Afficher articles dans tableau"""
        self.table.setRowCount(len(articles))
        
        for row, article in enumerate(articles):
            # Référence
            self.table.setItem(row, 0, QTableWidgetItem(article['reference']))
            
            # Désignation
            self.table.setItem(row, 1, QTableWidgetItem(article['designation']))
            
            # Catégorie
            self.table.setItem(row, 2, QTableWidgetItem(article['category']))
            
            # Prix HT
            prix_ht_item = QTableWidgetItem(f"{article['prix_ht']:.3f} TND")
            prix_ht_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 3, prix_ht_item)
            
            # TVA%
            tva_item = QTableWidgetItem(f"{article['taux_tva']*100:.0f}%")
            tva_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, tva_item)
            
            # Prix TTC
            prix_ttc = article['prix_ht'] * (1 + article['taux_tva'])
            prix_ttc_item = QTableWidgetItem(f"{prix_ttc:.3f} TND")
            prix_ttc_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 5, prix_ttc_item)
            
            # Stock (rouge si < stock_mini)
            stock_item = QTableWidgetItem(str(article['stock']))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if article['stock'] < article['stock_mini']:
                stock_item.setBackground(QColor(COLORS['error']))
                stock_item.setForeground(QColor('white'))
            self.table.setItem(row, 6, stock_item)
            
            # Stock Mini
            stock_mini_item = QTableWidgetItem(str(article['stock_mini']))
            stock_mini_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 7, stock_mini_item)
            
            # Code-barres
            self.table.setItem(row, 8, QTableWidgetItem(article.get('code_barres', '')))
    
    def btn_add_clicked(self):
        """Ajouter article"""
        dialog = ArticleDialog(self)
        if dialog.exec():
            self.load_data()
            AuditService.log_create("articles", 0, f"Nouvel article ajouté")
    
    def btn_edit_clicked(self):
        """Modifier article"""
        selected = self.table.selectedIndexes()
        if not selected:
            QMessageBox.warning(self, "Aucune sélection", "Veuillez sélectionner un article à modifier")
            return
        
        row = selected[0].row()
        article = self.articles[row]
        
        dialog = ArticleDialog(self, article)
        if dialog.exec():
            self.load_data()
            AuditService.log_update("articles", article['id'], f"Article {article['reference']} modifié")
    
    def btn_delete_clicked(self):
        """Supprimer article"""
        selected = self.table.selectedIndexes()
        if not selected:
            QMessageBox.warning(self, "Aucune sélection", "Veuillez sélectionner un article à supprimer")
            return
        
        row = selected[0].row()
        article = self.articles[row]
        
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer l'article ?\n\n{article['reference']} - {article['designation']}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Soft delete
                DatabaseService.execute_non_query(
                    "UPDATE articles SET actif = 0 WHERE id = ?",
                    (article['id'],)
                )
                self.load_data()
                AuditService.log_delete("articles", article['id'], f"Article {article['reference']} supprimé")
                QMessageBox.information(self, "Succès", "Article supprimé avec succès")
                
            except Exception as e:
                logger.error(f"Erreur suppression article : {e}")
                QMessageBox.critical(self, "Erreur", f"Erreur lors de la suppression :\n{e}")
    
    def showEvent(self, event):
        """Recharger données quand formulaire affiché"""
        super().showEvent(event)
        self.load_data()
