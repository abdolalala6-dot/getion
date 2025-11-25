"""
Formulaire Dashboard avec statistiques
"""
import logging
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QGridLayout)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from db.database import DatabaseService
from services.stock_service import StockService
from config import COLORS
from ui.widgets.design_system import DesignSystem
from utils.helpers import format_currency

logger = logging.getLogger(__name__)

class DashboardForm(QWidget):
    """Dashboard avec statistiques"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Titre
        title = QLabel("Tableau de bord")
        title.setFont(DesignSystem.FONT_HEADING1)
        title.setStyleSheet(f"color: {COLORS['primary']};")
        main_layout.addWidget(title)
        
        # Statistiques principales
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)
        
        # Cartes statistiques
        self.card_articles = self.create_stat_card("📦", "Articles", "0", COLORS['primary'])
        self.card_clients = self.create_stat_card("👥", "Clients", "0", COLORS['success'])
        self.card_factures = self.create_stat_card("📄", "Factures", "0", COLORS['warning'])
        self.card_stock_value = self.create_stat_card("💰", "Valeur Stock", "0 TND", COLORS['error'])
        
        stats_layout.addWidget(self.card_articles, 0, 0)
        stats_layout.addWidget(self.card_clients, 0, 1)
        stats_layout.addWidget(self.card_factures, 0, 2)
        stats_layout.addWidget(self.card_stock_value, 0, 3)
        
        main_layout.addLayout(stats_layout)
        
        # Alertes stock
        self.group_alerts = QGroupBox("🔔 Alertes Stock Bas")
        self.group_alerts.setFont(DesignSystem.FONT_HEADING2)
        alerts_layout = QVBoxLayout()
        
        self.lbl_alerts = QLabel("Chargement...")
        self.lbl_alerts.setFont(DesignSystem.FONT_BODY)
        self.lbl_alerts.setWordWrap(True)
        alerts_layout.addWidget(self.lbl_alerts)
        
        self.group_alerts.setLayout(alerts_layout)
        main_layout.addWidget(self.group_alerts)
        
        # Statistiques avancées
        self.group_stats = QGroupBox("📊 Statistiques Détaillées")
        self.group_stats.setFont(DesignSystem.FONT_HEADING2)
        stats_detail_layout = QVBoxLayout()
        
        self.lbl_stats = QLabel("Chargement...")
        self.lbl_stats.setFont(DesignSystem.FONT_BODY)
        self.lbl_stats.setWordWrap(True)
        stats_detail_layout.addWidget(self.lbl_stats)
        
        self.group_stats.setLayout(stats_detail_layout)
        main_layout.addWidget(self.group_stats)
        
        main_layout.addStretch()
        self.setLayout(main_layout)
    
    def create_stat_card(self, icon: str, title: str, value: str, color: str) -> QWidget:
        """Créer une carte statistique"""
        card = QWidget()
        card.setStyleSheet(f"""
            QWidget {{
                background-color: white;
                border: 2px solid {color};
                border-radius: 8px;
                padding: 15px;
            }}
        """)
        card.setMinimumHeight(120)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # Icône et titre
        header_layout = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 24))
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {color};")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Valeur
        value_label = QLabel(value)
        value_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setObjectName("value_label")
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        return card
    
    def load_data(self):
        """Charger les données du dashboard"""
        try:
            # Nombre d'articles
            nb_articles = DatabaseService.execute_scalar("SELECT COUNT(*) FROM articles WHERE actif = 1")
            self.update_card_value(self.card_articles, str(nb_articles or 0))
            
            # Nombre de clients
            nb_clients = DatabaseService.execute_scalar("SELECT COUNT(*) FROM clients WHERE actif = 1")
            self.update_card_value(self.card_clients, str(nb_clients or 0))
            
            # Nombre de factures
            nb_factures = DatabaseService.execute_scalar("SELECT COUNT(*) FROM factures")
            self.update_card_value(self.card_factures, str(nb_factures or 0))
            
            # Valeur du stock
            valeur_stock = StockService.get_valeur_stock()
            self.update_card_value(self.card_stock_value, format_currency(valeur_stock))
            
            # Alertes stock
            alerts = StockService.get_stock_alerts()
            if alerts:
                alert_text = f"<b>{len(alerts)} article(s) en alerte :</b><br/><br/>"
                for alert in alerts[:5]:  # Limiter à 5
                    alert_text += f"• {alert['designation']} : <span style='color: red;'>{alert['stock']}</span> / {alert['stock_mini']}<br/>"
                if len(alerts) > 5:
                    alert_text += f"<br/>... et {len(alerts) - 5} autre(s)"
                self.lbl_alerts.setText(alert_text)
            else:
                self.lbl_alerts.setText("<span style='color: green;'>✅ Aucune alerte stock</span>")
            
            # Statistiques détaillées
            stats_text = self.get_detailed_stats()
            self.lbl_stats.setText(stats_text)
            
            logger.info("Données dashboard chargées")
            
        except Exception as e:
            logger.error(f"Erreur chargement dashboard : {e}")
            self.lbl_alerts.setText(f"<span style='color: red;'>Erreur: {e}</span>")
    
    def update_card_value(self, card: QWidget, new_value: str):
        """Mettre à jour la valeur d'une carte"""
        value_label = card.findChild(QLabel, "value_label")
        if value_label:
            value_label.setText(new_value)
    
    def get_detailed_stats(self) -> str:
        """Obtenir statistiques détaillées"""
        try:
            # Articles par catégorie
            categories = DatabaseService.execute_query(
                "SELECT category, COUNT(*) as count FROM articles WHERE actif = 1 GROUP BY category"
            )
            
            stats_text = "<b>Articles par catégorie :</b><br/>"
            for cat in categories:
                stats_text += f"• {cat['category']} : {cat['count']}<br/>"
            
            # Factures par statut
            statuts = DatabaseService.execute_query(
                "SELECT statut, COUNT(*) as count, SUM(montant_ttc) as total FROM factures GROUP BY statut"
            )
            
            stats_text += "<br/><b>Factures par statut :</b><br/>"
            for stat in statuts:
                stats_text += f"• {stat['statut']} : {stat['count']} ({format_currency(stat['total'] or 0)})<br/>"
            
            return stats_text
            
        except Exception as e:
            logger.error(f"Erreur statistiques détaillées : {e}")
            return f"<span style='color: red;'>Erreur: {e}</span>"
    
    def showEvent(self, event):
        """Recharger données quand formulaire affiché"""
        super().showEvent(event)
        self.load_data()
