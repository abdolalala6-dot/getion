"""
Dialogue pour ajouter/modifier une ligne de facture
"""
import logging
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
                             QComboBox, QSpinBox, QDoubleSpinBox, QPushButton, 
                             QMessageBox, QGroupBox, QLineEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from db.database import DatabaseService
from ui.widgets.design_system import DesignSystem
from config import TVA_RATES

logger = logging.getLogger(__name__)

class FactureLigneDialog(QDialog):
    """Dialogue pour ajouter/modifier ligne de facture/devis"""
    
    def __init__(self, parent=None, ligne=None):
        super().__init__(parent)
        self.ligne = ligne
        self.is_edit = ligne is not None
        self.articles = []
        self.setup_ui()
        self.load_articles()
        
        if self.is_edit:
            self.load_ligne_data()
        else:
            # Premier article par défaut
            if self.cmb_article.count() > 0:
                self.on_article_changed(0)
    
    def setup_ui(self):
        """Configurer l'interface"""
        self.setWindowTitle("✏️ Modifier la ligne" if self.is_edit else "➕ Ajouter un article")
        self.setModal(True)
        self.setMinimumWidth(550)
        self.setStyleSheet(DesignSystem.get_main_stylesheet())
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Titre
        title = DesignSystem.create_heading2(
            "✏️ Modification de ligne" if self.is_edit else "➕ Ajouter un article"
        )
        layout.addWidget(title)
        
        # === GROUPE SÉLECTION ARTICLE ===
        group_article = QGroupBox("📦 Sélection de l'article")
        group_article.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #107C10;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                color: #107C10;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        article_layout = QFormLayout()
        
        # Article
        self.cmb_article = QComboBox()
        self.cmb_article.setMinimumWidth(350)
        self.cmb_article.currentIndexChanged.connect(self.on_article_changed)
        article_layout.addRow("Article * :", self.cmb_article)
        
        # Référence (lecture seule)
        self.lbl_reference = QLabel("-")
        self.lbl_reference.setStyleSheet("color: #666; font-style: italic;")
        article_layout.addRow("Référence :", self.lbl_reference)
        
        # Stock actuel (lecture seule)
        self.lbl_stock = QLabel("-")
        self.lbl_stock.setStyleSheet("font-weight: bold;")
        article_layout.addRow("Stock actuel :", self.lbl_stock)
        
        group_article.setLayout(article_layout)
        layout.addWidget(group_article)
        
        # === GROUPE QUANTITÉ ET PRIX ===
        group_details = QGroupBox("💰 Quantité et Prix")
        group_details.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #0078D4;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                color: #0078D4;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        details_layout = QFormLayout()
        details_layout.setSpacing(10)
        
        # Quantité
        self.spn_quantite = QSpinBox()
        self.spn_quantite.setRange(1, 100000)
        self.spn_quantite.setValue(1)
        self.spn_quantite.setSuffix(" unité(s)")
        self.spn_quantite.valueChanged.connect(self.calculate_totaux)
        details_layout.addRow("Quantité * :", self.spn_quantite)
        
        # Prix unitaire HT
        self.spn_prix_ht = QDoubleSpinBox()
        self.spn_prix_ht.setRange(0.001, 1000000.000)
        self.spn_prix_ht.setDecimals(3)
        self.spn_prix_ht.setSuffix(" TND")
        self.spn_prix_ht.valueChanged.connect(self.calculate_totaux)
        details_layout.addRow("Prix Unit. HT * :", self.spn_prix_ht)
        
        # Taux TVA
        self.cmb_tva = QComboBox()
        self.cmb_tva.addItem("19% (Standard)", 0.19)
        self.cmb_tva.addItem("7% (Réduit)", 0.07)
        self.cmb_tva.addItem("0% (Exonéré)", 0.00)
        self.cmb_tva.currentIndexChanged.connect(self.calculate_totaux)
        details_layout.addRow("Taux TVA * :", self.cmb_tva)
        
        group_details.setLayout(details_layout)
        layout.addWidget(group_details)
        
        # === SECTION TOTAUX (PREVIEW) ===
        totaux_widget = QGroupBox("💵 Totaux calculés")
        totaux_widget.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #FFB900;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #FFF9E6;
            }
            QGroupBox::title {
                color: #FFB900;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        totaux_layout = QVBoxLayout()
        
        self.lbl_montant_ht = QLabel("Montant HT: 0.000 TND")
        self.lbl_montant_ht.setStyleSheet("font-size: 11pt; color: #333;")
        totaux_layout.addWidget(self.lbl_montant_ht)
        
        self.lbl_montant_tva = QLabel("Montant TVA: 0.000 TND")
        self.lbl_montant_tva.setStyleSheet("font-size: 11pt; color: #333;")
        totaux_layout.addWidget(self.lbl_montant_tva)
        
        self.lbl_montant_ttc = QLabel("Montant TTC: 0.000 TND")
        self.lbl_montant_ttc.setStyleSheet("font-size: 13pt; color: #0078D4; font-weight: bold;")
        totaux_layout.addWidget(self.lbl_montant_ttc)
        
        totaux_widget.setLayout(totaux_layout)
        layout.addWidget(totaux_widget)
        
        # Note
        note_label = QLabel("* Champs obligatoires")
        note_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(note_label)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = DesignSystem.create_secondary_button("✖️ Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_success_button(
            "💾 Modifier" if self.is_edit else "✅ Ajouter"
        )
        btn_save.clicked.connect(self.validate_and_accept)
        buttons_layout.addWidget(btn_save)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def load_articles(self):
        """Charger la liste des articles actifs"""
        try:
            self.articles = DatabaseService.execute_query(
                """SELECT id, reference, designation, prix_ht, taux_tva, stock_actuel
                   FROM articles 
                   WHERE actif = 1 
                   ORDER BY designation"""
            )
            
            self.cmb_article.clear()
            for article in self.articles:
                stock = article.get('stock_actuel', 0) or 0
                self.cmb_article.addItem(
                    f"{article['designation']} (Stock: {stock:.0f})",
                    article['id']
                )
        except Exception as e:
            logger.error(f"Erreur chargement articles: {e}")
            QMessageBox.critical(self, "Erreur", f"Impossible de charger les articles:\n{str(e)}")
    
    def on_article_changed(self, index):
        """Gérer changement d'article"""
        if index < 0 or index >= len(self.articles):
            return
        
        article = self.articles[index]
        
        # Afficher référence
        self.lbl_reference.setText(article.get('reference', '-'))
        
        # Afficher stock avec couleur
        stock = article.get('stock_actuel', 0) or 0
        self.lbl_stock.setText(f"{stock:.0f} unité(s)")
        
        if stock <= 0:
            self.lbl_stock.setStyleSheet("color: #E81123; font-weight: bold;")
        elif stock < 10:
            self.lbl_stock.setStyleSheet("color: #FFB900; font-weight: bold;")
        else:
            self.lbl_stock.setStyleSheet("color: #107C10; font-weight: bold;")
        
        # Pré-remplir prix et TVA si disponibles
        if not self.is_edit:
            prix_ht = article.get('prix_ht', 0) or 0
            self.spn_prix_ht.setValue(prix_ht)
            
            taux_tva = article.get('taux_tva', 0.19) or 0.19
            
            # Sélectionner le taux TVA correspondant
            for i in range(self.cmb_tva.count()):
                if self.cmb_tva.itemData(i) == taux_tva:
                    self.cmb_tva.setCurrentIndex(i)
                    break
        
        self.calculate_totaux()
    
    def calculate_totaux(self):
        """Calculer les montants HT, TVA et TTC"""
        quantite = self.spn_quantite.value()
        prix_ht = self.spn_prix_ht.value()
        taux_tva = self.cmb_tva.currentData() or 0.19
        
        montant_ht = quantite * prix_ht
        montant_tva = montant_ht * taux_tva
        montant_ttc = montant_ht + montant_tva
        
        self.lbl_montant_ht.setText(f"Montant HT: {montant_ht:.3f} TND")
        self.lbl_montant_tva.setText(f"Montant TVA: {montant_tva:.3f} TND")
        self.lbl_montant_ttc.setText(f"Montant TTC: {montant_ttc:.3f} TND")
    
    def load_ligne_data(self):
        """Charger les données de la ligne en mode édition"""
        if not self.ligne:
            return
        
        # Sélectionner l'article
        for i in range(self.cmb_article.count()):
            if self.cmb_article.itemData(i) == self.ligne['article_id']:
                self.cmb_article.setCurrentIndex(i)
                break
        
        # Quantité
        self.spn_quantite.setValue(int(self.ligne['quantite']))
        
        # Prix HT
        self.spn_prix_ht.setValue(float(self.ligne['prix_unitaire_ht']))
        
        # TVA
        taux_tva = float(self.ligne['taux_tva'])
        for i in range(self.cmb_tva.count()):
            if abs(self.cmb_tva.itemData(i) - taux_tva) < 0.001:
                self.cmb_tva.setCurrentIndex(i)
                break
        
        self.calculate_totaux()
    
    def validate_and_accept(self):
        """Valider et accepter"""
        if self.cmb_article.currentIndex() < 0:
            QMessageBox.warning(self, "Validation", "Veuillez sélectionner un article.")
            return
        
        if self.spn_quantite.value() <= 0:
            QMessageBox.warning(self, "Validation", "La quantité doit être supérieure à zéro.")
            return
        
        if self.spn_prix_ht.value() <= 0:
            QMessageBox.warning(self, "Validation", "Le prix unitaire doit être supérieur à zéro.")
            return
        
        # Vérifier stock disponible (avertissement seulement)
        article_index = self.cmb_article.currentIndex()
        if article_index >= 0:
            article = self.articles[article_index]
            stock = article.get('stock_actuel', 0) or 0
            quantite_demandee = self.spn_quantite.value()
            
            if quantite_demandee > stock:
                reply = QMessageBox.warning(
                    self,
                    "Stock Insuffisant",
                    f"Stock actuel: {stock:.0f}\n"
                    f"Quantité demandée: {quantite_demandee}\n\n"
                    f"Le stock est insuffisant.\n"
                    f"Voulez-vous quand même ajouter cette ligne ?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply != QMessageBox.StandardButton.Yes:
                    return
        
        self.accept()
    
    def get_ligne_data(self):
        """Récupérer les données de la ligne"""
        article_index = self.cmb_article.currentIndex()
        article = self.articles[article_index]
        
        quantite = self.spn_quantite.value()
        prix_ht = self.spn_prix_ht.value()
        taux_tva = self.cmb_tva.currentData()
        
        montant_ht = quantite * prix_ht
        montant_tva = montant_ht * taux_tva
        montant_ttc = montant_ht + montant_tva
        
        ligne_data = {
            'article_id': article['id'],
            'designation': article['designation'],
            'quantite': quantite,
            'prix_unitaire_ht': prix_ht,
            'taux_tva': taux_tva,
            'montant_ht': montant_ht,
            'montant_tva': montant_tva,
            'montant_ttc': montant_ttc
        }
        
        # Si édition, conserver l'ID
        if self.is_edit and 'id' in self.ligne:
            ligne_data['id'] = self.ligne['id']
        
        return ligne_data
