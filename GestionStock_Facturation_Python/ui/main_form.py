"""
Formulaire principal de l'application
"""
import logging
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QTabWidget, QMessageBox, QStatusBar)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from services.auth_service import AuthService
from services.audit_service import AuditService
from config import COLORS
from ui.widgets.design_system import DesignSystem
from ui.articles_form import ArticlesForm
from ui.clients_form import ClientsForm
from ui.factures_form import FacturesForm
from ui.devis_form import DevisForm
from ui.fournisseurs_form import FournisseursForm
from ui.reglements_form import ReglementsForm
from ui.stock_form import StockForm
from ui.utilisateurs_form import UtilisateursForm
from ui.dashboard_form import DashboardForm

logger = logging.getLogger(__name__)

class MainForm(QMainWindow):
    """Formulaire principal avec navigation"""
    
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.current_forms = {}
        self.init_ui()
        
        # Timer pour vérifier session
        self.session_timer = QTimer()
        self.session_timer.timeout.connect(self.check_session)
        self.session_timer.start(60000)  # Vérifier chaque minute
        
        logger.info(f"Formulaire principal ouvert pour {user['nom']}")
    
    def init_ui(self):
        """Initialiser l'interface"""
        self.setWindowTitle(f"Gestion Stock & Facturation - {self.user['nom']}")
        self.setGeometry(50, 50, 1200, 700)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Tabs de navigation
        self.tabs = QTabWidget()
        self.tabs.setFont(DesignSystem.FONT_BODY)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        
        # Dashboard
        self.dashboard = DashboardForm()
        self.tabs.addTab(self.dashboard, "📊 Tableau de bord")
        
        # Articles
        self.articles_form = ArticlesForm()
        self.tabs.addTab(self.articles_form, "📦 Articles")
        
        # Clients
        self.clients_form = ClientsForm()
        self.tabs.addTab(self.clients_form, "👥 Clients")
        
        # Factures
        self.factures_form = FacturesForm()
        self.tabs.addTab(self.factures_form, "📄 Factures")
        
        # Devis
        self.devis_form = DevisForm()
        self.tabs.addTab(self.devis_form, "📋 Devis")
        
        # Fournisseurs
        self.fournisseurs_form = FournisseursForm()
        self.tabs.addTab(self.fournisseurs_form, "🏭 Fournisseurs")
        
        # Règlements
        self.reglements_form = ReglementsForm()
        self.tabs.addTab(self.reglements_form, "💳 Règlements")
        
        # Stock
        self.stock_form = StockForm()
        self.tabs.addTab(self.stock_form, "📈 Mouvements Stock")
        
        # Admin uniquement
        if self.user['role'] == 'admin':
            self.utilisateurs_form = UtilisateursForm()
            self.tabs.addTab(self.utilisateurs_form, "⚙️ Utilisateurs")
        
        main_layout.addWidget(self.tabs)
        
        # Barre de statut
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status_bar()
        
        central_widget.setLayout(main_layout)
    
    def create_header(self) -> QWidget:
        """Créer header avec infos utilisateur"""
        header_widget = QWidget()
        header_widget.setStyleSheet(f"background-color: {COLORS['primary']}; padding: 10px;")
        header_widget.setMaximumHeight(70)
        
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        # Titre
        title = QLabel("Gestion Stock & Facturation")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Info utilisateur
        user_info = QLabel(f"👤 {self.user['nom']} ({self.user['role']})")
        user_info.setFont(QFont("Segoe UI", 10))
        user_info.setStyleSheet("color: white;")
        header_layout.addWidget(user_info)
        
        # Bouton déconnexion
        btn_logout = QPushButton("🚪 Déconnexion")
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #0078D4;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F0F0F0;
            }
        """)
        btn_logout.clicked.connect(self.logout)
        header_layout.addWidget(btn_logout)
        
        header_widget.setLayout(header_layout)
        return header_widget
    
    def update_status_bar(self):
        """Mettre à jour barre de statut"""
        from datetime import datetime
        status_text = f"Connecté en tant que {self.user['nom']} | {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        self.status_bar.showMessage(status_text)
    
    def check_session(self):
        """Vérifier validité de la session"""
        # Cette fonction peut être étendue pour implémenter timeout session
        self.update_status_bar()
    
    def logout(self):
        """Déconnexion"""
        reply = QMessageBox.question(
            self,
            "Déconnexion",
            "Êtes-vous sûr de vouloir vous déconnecter ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            logger.info(f"Déconnexion de {self.user['nom']}")
            AuditService.log_action("Déconnexion", "utilisateurs", self.user['id'])
            AuthService.logout()
            
            # Retour au login
            from ui.login_form import LoginForm
            self.login_form = LoginForm()
            self.login_form.show()
            self.close()
    
    def on_tab_changed(self, index):
        """Rafraîchir les données lors du changement d'onglet"""
        current_widget = self.tabs.widget(index)
        
        # Rafraîchir les données du formulaire actif
        if hasattr(current_widget, 'load_data'):
            current_widget.load_data()
        
        # Rafraîchir tableau de bord si retour dessus
        if current_widget == self.dashboard:
            self.dashboard.load_statistics()
    
    def closeEvent(self, event):
        """Gérer fermeture fenêtre"""
        reply = QMessageBox.question(
            self,
            "Quitter",
            "Êtes-vous sûr de vouloir quitter l'application ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            logger.info("Fermeture de l'application")
            event.accept()
        else:
            event.ignore()
