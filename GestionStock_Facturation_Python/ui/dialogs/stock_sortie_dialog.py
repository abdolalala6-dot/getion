"""
Dialogue pour enregistrer une sortie de stock
"""
import logging
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
                             QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit, QTextEdit,
                             QPushButton, QMessageBox)
from PyQt6.QtCore import Qt, QDate
from db.database import DatabaseService
from services.stock_service import StockService
from services.audit_service import AuditService
from ui.widgets.design_system import DesignSystem

logger = logging.getLogger(__name__)

class StockSortieDialog(QDialog):
    """Dialogue pour sortie de stock"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.articles = []
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        self.setWindowTitle("Sortie de Stock")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        main_layout = QVBoxLayout()
        
        # Titre
        lbl_title = QLabel("📤 Nouvelle Sortie de Stock")
        lbl_title.setFont(DesignSystem.FONT_HEADING2)
        main_layout.addWidget(lbl_title)
        
        # Formulaire
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Date
        self.date_mouvement = QDateEdit()
        self.date_mouvement.setDate(QDate.currentDate())
        self.date_mouvement.setCalendarPopup(True)
        self.date_mouvement.setDisplayFormat("dd/MM/yyyy")
        form_layout.addRow("Date * :", self.date_mouvement)
        
        # Article
        self.cmb_article = QComboBox()
        self.cmb_article.currentIndexChanged.connect(self.on_article_changed)
        form_layout.addRow("Article * :", self.cmb_article)
        
        # Stock actuel (lecture seule)
        self.lbl_stock_actuel = QLabel("0")
        self.lbl_stock_actuel.setStyleSheet("color: #0078D4; font-weight: bold; font-size: 12px;")
        form_layout.addRow("Stock actuel :", self.lbl_stock_actuel)
        
        # Quantité
        self.spn_quantite = QSpinBox()
        self.spn_quantite.setRange(1, 100000)
        self.spn_quantite.setValue(1)
        self.spn_quantite.setSuffix(" unité(s)")
        self.spn_quantite.valueChanged.connect(self.update_preview)
        form_layout.addRow("Quantité * :", self.spn_quantite)
        
        # Nouveau stock (preview)
        self.lbl_nouveau_stock = QLabel("0")
        self.lbl_nouveau_stock.setStyleSheet("font-weight: bold; font-size: 12px;")
        form_layout.addRow("Nouveau stock :", self.lbl_nouveau_stock)
        
        # Avertissement stock faible
        self.lbl_warning = QLabel()
        self.lbl_warning.setStyleSheet("color: #E81123; font-weight: bold;")
        self.lbl_warning.setWordWrap(True)
        self.lbl_warning.hide()
        form_layout.addRow("", self.lbl_warning)
        
        # Type de sortie
        self.cmb_type_sortie = QComboBox()
        self.cmb_type_sortie.addItems([
            "Vente",
            "Retour client",
            "Casse/Perte",
            "Transfert",
            "Échantillon",
            "Autre"
        ])
        form_layout.addRow("Type de sortie * :", self.cmb_type_sortie)
        
        # Référence document
        self.txt_reference = QLineEdit()
        self.txt_reference.setPlaceholderText("Ex: Facture n°FA2025-001...")
        form_layout.addRow("Référence :", self.txt_reference)
        
        # Notes
        self.txt_notes = QTextEdit()
        self.txt_notes.setPlaceholderText("Notes optionnelles...")
        self.txt_notes.setMaximumHeight(80)
        form_layout.addRow("Notes :", self.txt_notes)
        
        main_layout.addLayout(form_layout)
        
        # Note
        note_label = QLabel("* Champs obligatoires")
        note_label.setStyleSheet("color: #666; font-style: italic;")
        main_layout.addWidget(note_label)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = DesignSystem.create_secondary_button("Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_error_button("✓ Enregistrer Sortie")
        btn_save.clicked.connect(self.save_sortie)
        buttons_layout.addWidget(btn_save)
        
        main_layout.addLayout(buttons_layout)
        
        self.setLayout(main_layout)
    
    def load_data(self):
        """Charger articles"""
        self.articles = DatabaseService.execute_query(
            "SELECT id, reference, designation, stock_actuel, stock_minimum FROM articles WHERE actif = 1 ORDER BY designation"
        )
        
        self.cmb_article.clear()
        for article in self.articles:
            stock = article.get('stock_actuel', 0) or 0
            self.cmb_article.addItem(
                f"{article['designation']} ({article['reference']}) - Stock: {stock:.0f}",
                article['id']
            )
        
        # Mettre à jour affichage
        if self.articles:
            self.on_article_changed(0)
    
    def on_article_changed(self, index):
        """Mise à jour stock actuel"""
        if index >= 0 and index < len(self.articles):
            article = self.articles[index]
            stock = article.get('stock_actuel', 0) or 0
            stock_min = article.get('stock_minimum', 0) or 0
            
            self.lbl_stock_actuel.setText(f"{stock:.0f}")
            
            # Limiter quantité max au stock disponible
            self.spn_quantite.setMaximum(int(stock))
            
            self.update_preview()
    
    def update_preview(self):
        """Mettre à jour preview nouveau stock"""
        try:
            index = self.cmb_article.currentIndex()
            if index < 0 or index >= len(self.articles):
                return
            
            article = self.articles[index]
            stock_actuel = float(self.lbl_stock_actuel.text())
            stock_min = article.get('stock_minimum', 0) or 0
            quantite = self.spn_quantite.value()
            nouveau_stock = stock_actuel - quantite
            
            # Afficher nouveau stock
            self.lbl_nouveau_stock.setText(f"{nouveau_stock:.0f}")
            
            # Couleur selon niveau
            if nouveau_stock < 0:
                self.lbl_nouveau_stock.setStyleSheet("color: #E81123; font-weight: bold; font-size: 12px;")
                self.lbl_warning.setText("⚠️ ATTENTION: Stock insuffisant!")
                self.lbl_warning.show()
            elif nouveau_stock < stock_min:
                self.lbl_nouveau_stock.setStyleSheet("color: #FFB900; font-weight: bold; font-size: 12px;")
                self.lbl_warning.setText(f"⚠️ Avertissement: Stock sera sous le minimum ({stock_min:.0f})")
                self.lbl_warning.show()
            else:
                self.lbl_nouveau_stock.setStyleSheet("color: #107C10; font-weight: bold; font-size: 12px;")
                self.lbl_warning.hide()
        except:
            self.lbl_nouveau_stock.setText("0")
            self.lbl_warning.hide()
    
    def validate_form(self) -> bool:
        """Valider formulaire"""
        if self.cmb_article.currentIndex() < 0:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un article.")
            self.cmb_article.setFocus()
            return False
        
        if self.spn_quantite.value() <= 0:
            QMessageBox.warning(self, "Erreur", "La quantité doit être supérieure à zéro.")
            self.spn_quantite.setFocus()
            return False
        
        # Vérifier stock disponible
        stock_actuel = float(self.lbl_stock_actuel.text())
        quantite = self.spn_quantite.value()
        
        if quantite > stock_actuel:
            reply = QMessageBox.warning(
                self,
                "Stock Insuffisant",
                f"Stock actuel: {stock_actuel:.0f}\n"
                f"Quantité demandée: {quantite}\n\n"
                f"Le stock sera négatif après cette sortie.\n"
                f"Voulez-vous quand même continuer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return False
        
        return True
    
    def save_sortie(self):
        """Enregistrer sortie de stock"""
        if not self.validate_form():
            return
        
        try:
            article_id = self.cmb_article.currentData()
            quantite = self.spn_quantite.value()
            date_mouvement = self.date_mouvement.date().toString("yyyy-MM-dd")
            type_sortie = self.cmb_type_sortie.currentText()
            reference = self.txt_reference.text().strip() or None
            notes_base = self.txt_notes.toPlainText().strip() or ""
            
            # Ajouter type de sortie aux notes
            notes = f"Type: {type_sortie}"
            if notes_base:
                notes += f"\n{notes_base}"
            
            # Enregistrer via service
            mouvement_id = StockService.sortie_stock(
                article_id=article_id,
                quantite=quantite,
                reference=reference,
                notes=notes,
                date_mouvement=date_mouvement
            )
            
            if mouvement_id:
                article_nom = self.cmb_article.currentText().split(' - ')[0]
                logger.info(f"Sortie stock enregistrée: {quantite} x {article_nom}")
                AuditService.log_creation("mouvements", mouvement_id, 
                                         f"Sortie stock: {quantite} x {article_nom} ({type_sortie})")
                
                QMessageBox.information(
                    self, 
                    "Succès", 
                    f"Sortie de stock enregistrée avec succès.\n\n"
                    f"Article: {article_nom}\n"
                    f"Type: {type_sortie}\n"
                    f"Quantité: -{quantite}\n"
                    f"Nouveau stock: {self.lbl_nouveau_stock.text()}"
                )
                self.accept()
            else:
                QMessageBox.warning(self, "Erreur", "Impossible d'enregistrer la sortie de stock.")
                
        except Exception as e:
            logger.error(f"Erreur lors de l'enregistrement de la sortie: {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement:\n{str(e)}")
