"""
Dialogue pour ajouter/modifier un article
"""
import logging
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
                             QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from db.database import DatabaseService
from config import CATEGORIES, TVA_RATES
from ui.widgets.design_system import DesignSystem

logger = logging.getLogger(__name__)

class ArticleDialog(QDialog):
    """Dialogue article"""
    
    def __init__(self, parent=None, article=None):
        super().__init__(parent)
        self.article = article
        self.is_edit = article is not None
        self.init_ui()
        
        if self.is_edit:
            self.load_article_data()
    
    def init_ui(self):
        """Initialiser l'interface"""
        title = "Modifier Article" if self.is_edit else "Nouvel Article"
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(500)
        
        main_layout = QVBoxLayout()
        
        # Titre
        lbl_title = QLabel(title)
        lbl_title.setFont(DesignSystem.FONT_HEADING2)
        main_layout.addWidget(lbl_title)
        
        # Formulaire
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Référence
        self.txt_reference = QLineEdit()
        self.txt_reference.setPlaceholderText("Ex: ART-001")
        form_layout.addRow("Référence * :", self.txt_reference)
        
        # Désignation
        self.txt_designation = QLineEdit()
        self.txt_designation.setPlaceholderText("Ex: Ordinateur portable HP")
        form_layout.addRow("Désignation * :", self.txt_designation)
        
        # Catégorie
        self.cmb_category = QComboBox()
        self.cmb_category.addItems(CATEGORIES)
        form_layout.addRow("Catégorie * :", self.cmb_category)
        
        # Prix HT
        self.spn_prix_ht = QDoubleSpinBox()
        self.spn_prix_ht.setRange(0, 999999.999)
        self.spn_prix_ht.setDecimals(3)
        self.spn_prix_ht.setSuffix(" TND")
        self.spn_prix_ht.valueChanged.connect(self.calculate_prix_ttc)
        form_layout.addRow("Prix HT * :", self.spn_prix_ht)
        
        # Taux TVA
        self.cmb_tva = QComboBox()
        self.cmb_tva.addItem("19% (Standard)", TVA_RATES['standard'])
        self.cmb_tva.addItem("7% (Réduit)", TVA_RATES['reduced'])
        self.cmb_tva.addItem("0% (Exonéré)", TVA_RATES['exempt'])
        self.cmb_tva.currentIndexChanged.connect(self.calculate_prix_ttc)
        form_layout.addRow("Taux TVA * :", self.cmb_tva)
        
        # Prix TTC (calculé)
        self.lbl_prix_ttc = QLabel("0.000 TND")
        self.lbl_prix_ttc.setStyleSheet("font-weight: bold; color: #0078D4;")
        form_layout.addRow("Prix TTC :", self.lbl_prix_ttc)
        
        # Stock
        self.spn_stock = QSpinBox()
        self.spn_stock.setRange(0, 999999)
        form_layout.addRow("Stock * :", self.spn_stock)
        
        # Stock minimum
        self.spn_stock_mini = QSpinBox()
        self.spn_stock_mini.setRange(0, 999)
        self.spn_stock_mini.setValue(5)
        form_layout.addRow("Stock minimum * :", self.spn_stock_mini)
        
        # Code-barres
        self.txt_code_barres = QLineEdit()
        self.txt_code_barres.setPlaceholderText("Ex: 3665711023456")
        form_layout.addRow("Code-barres :", self.txt_code_barres)
        
        # Description
        self.txt_description = QTextEdit()
        self.txt_description.setMaximumHeight(80)
        self.txt_description.setPlaceholderText("Description détaillée...")
        form_layout.addRow("Description :", self.txt_description)
        
        main_layout.addLayout(form_layout)
        
        # Boutons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = QPushButton("❌ Annuler")
        DesignSystem.style_error_button(btn_cancel)
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = QPushButton("💾 Enregistrer")
        DesignSystem.style_success_button(btn_save)
        btn_save.clicked.connect(self.save_article)
        buttons_layout.addWidget(btn_save)
        
        main_layout.addLayout(buttons_layout)
        self.setLayout(main_layout)
    
    def load_article_data(self):
        """Charger données article pour modification"""
        self.txt_reference.setText(self.article['reference'])
        self.txt_reference.setEnabled(False)  # Référence non modifiable
        self.txt_designation.setText(self.article['designation'])
        
        category_index = self.cmb_category.findText(self.article['category'])
        if category_index >= 0:
            self.cmb_category.setCurrentIndex(category_index)
        
        self.spn_prix_ht.setValue(self.article['prix_ht'])
        
        # Sélectionner taux TVA
        taux_tva = self.article['taux_tva']
        if taux_tva == TVA_RATES['standard']:
            self.cmb_tva.setCurrentIndex(0)
        elif taux_tva == TVA_RATES['reduced']:
            self.cmb_tva.setCurrentIndex(1)
        else:
            self.cmb_tva.setCurrentIndex(2)
        
        self.spn_stock.setValue(self.article['stock'])
        self.spn_stock_mini.setValue(self.article['stock_mini'])
        self.txt_code_barres.setText(self.article.get('code_barres', ''))
        self.txt_description.setText(self.article.get('description', ''))
        
        self.calculate_prix_ttc()
    
    def calculate_prix_ttc(self):
        """Calculer et afficher prix TTC"""
        prix_ht = self.spn_prix_ht.value()
        taux_tva = self.cmb_tva.currentData()
        prix_ttc = prix_ht * (1 + taux_tva)
        self.lbl_prix_ttc.setText(f"{prix_ttc:.3f} TND")
    
    def validate_form(self) -> bool:
        """Valider formulaire"""
        if not self.txt_reference.text().strip():
            QMessageBox.warning(self, "Validation", "La référence est obligatoire")
            self.txt_reference.setFocus()
            return False
        
        if not self.txt_designation.text().strip():
            QMessageBox.warning(self, "Validation", "La désignation est obligatoire")
            self.txt_designation.setFocus()
            return False
        
        if self.spn_prix_ht.value() <= 0:
            QMessageBox.warning(self, "Validation", "Le prix HT doit être supérieur à 0")
            self.spn_prix_ht.setFocus()
            return False
        
        return True
    
    def save_article(self):
        """Enregistrer article"""
        if not self.validate_form():
            return
        
        try:
            reference = self.txt_reference.text().strip()
            designation = self.txt_designation.text().strip()
            category = self.cmb_category.currentText()
            prix_ht = self.spn_prix_ht.value()
            taux_tva = self.cmb_tva.currentData()
            stock = self.spn_stock.value()
            stock_mini = self.spn_stock_mini.value()
            code_barres = self.txt_code_barres.text().strip()
            description = self.txt_description.toPlainText().strip()
            
            if self.is_edit:
                # Modifier
                DatabaseService.execute_non_query(
                    """UPDATE articles SET designation = ?, category = ?, prix_ht = ?, taux_tva = ?,
                       stock = ?, stock_mini = ?, code_barres = ?, description = ?, 
                       date_modification = CURRENT_TIMESTAMP
                       WHERE id = ?""",
                    (designation, category, prix_ht, taux_tva, stock, stock_mini, 
                     code_barres, description, self.article['id'])
                )
                logger.info(f"Article modifié : {reference}")
            else:
                # Vérifier référence unique
                existing = DatabaseService.execute_scalar(
                    "SELECT COUNT(*) FROM articles WHERE reference = ?",
                    (reference,)
                )
                
                if existing > 0:
                    QMessageBox.warning(self, "Validation", "Cette référence existe déjà")
                    self.txt_reference.setFocus()
                    return
                
                # Ajouter
                DatabaseService.execute_non_query(
                    """INSERT INTO articles (reference, designation, category, prix_ht, taux_tva,
                       stock, stock_mini, code_barres, description, actif)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                    (reference, designation, category, prix_ht, taux_tva, stock, stock_mini,
                     code_barres, description)
                )
                logger.info(f"Nouvel article ajouté : {reference}")
            
            QMessageBox.information(self, "Succès", "Article enregistré avec succès")
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement article : {e}")
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement :\n{e}")
