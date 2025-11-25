"""
Dialogue pour créer/modifier une facture avec gestion complète des lignes
"""
import logging
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox,
                             QComboBox, QDateEdit, QTextEdit, QTableWidget,
                             QPushButton, QMessageBox, QFormLayout, QTableWidgetItem,
                             QSpinBox, QDoubleSpinBox, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from db.database import DatabaseService
from services.audit_service import AuditService
from services.facturation_service import FacturationService
from services.stock_service import StockService
from ui.widgets.design_system import DesignSystem
from utils.helpers import format_currency
from config import STATUTS_FACTURE, TVA_RATES

logger = logging.getLogger(__name__)

class FactureDialog(QDialog):
    """Dialogue pour créer/modifier une facture avec gestion lignes complète"""
    
    # Constante timbre fiscal tunisien
    TIMBRE_FISCAL = 1.000  # 1 TND obligatoire par facture
    
    def __init__(self, parent=None, facture=None):
        super().__init__(parent)
        self.facture = facture
        self.is_edit = facture is not None
        self.lignes = []  # Liste des lignes de la facture
        self.articles_cache = []  # Cache des articles
        self.setup_ui()
        
        if self.is_edit:
            self.load_facture_data()
        else:
            self.update_totaux()
    
    def setup_ui(self):
        """Configurer l'interface avec design amélioré"""
        self.setWindowTitle("📝 Modifier la facture" if self.is_edit else "📝 Nouvelle facture")
        self.setModal(True)
        self.setMinimumSize(1000, 700)
        self.setStyleSheet(DesignSystem.get_main_stylesheet())
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Titre avec style
        title = DesignSystem.create_heading2(
            "✏️ Modification de facture" if self.is_edit else "➕ Création de facture"
        )
        layout.addWidget(title)
        
        # === GROUPE EN-TÊTE FACTURE ===
        group_entete = QGroupBox("📋 Informations de la facture")
        group_entete.setStyleSheet("""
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
        
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Numéro (auto ou existant)
        self.txt_numero = QLabel()
        if self.is_edit:
            self.txt_numero.setText(self.facture['numero_facture'])
        else:
            self.txt_numero.setText(FacturationService.generate_numero_facture())
        self.txt_numero.setStyleSheet("font-weight: bold; color: #0078D4; font-size: 12pt;")
        form_layout.addRow("N° Facture :", self.txt_numero)
        
        # Client
        self.cmb_client = QComboBox()
        self.cmb_client.setMinimumWidth(300)
        self.cmb_client.currentIndexChanged.connect(self.on_client_changed)
        self.load_clients()
        form_layout.addRow("Client * :", self.cmb_client)
        
        # Date
        self.date_facture = QDateEdit()
        self.date_facture.setDate(QDate.currentDate())
        self.date_facture.setCalendarPopup(True)
        self.date_facture.setDisplayFormat("dd/MM/yyyy")
        self.date_facture.dateChanged.connect(self.update_date_echeance)
        form_layout.addRow("Date facture :", self.date_facture)
        
        # Date échéance
        self.date_echeance = QDateEdit()
        self.date_echeance.setDate(QDate.currentDate().addDays(30))
        self.date_echeance.setCalendarPopup(True)
        self.date_echeance.setDisplayFormat("dd/MM/yyyy")
        form_layout.addRow("Date échéance :", self.date_echeance)
        
        # Statut
        self.cmb_statut = QComboBox()
        self.cmb_statut.addItems(STATUTS_FACTURE)
        form_layout.addRow("Statut :", self.cmb_statut)
        
        group_entete.setLayout(form_layout)
        layout.addWidget(group_entete)
        
        # === GROUPE LIGNES DE FACTURE ===
        group_lignes = QGroupBox("📦 Articles / Lignes de facture")
        group_lignes.setStyleSheet("""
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
        
        lignes_layout = QVBoxLayout()
        
        # Boutons gestion lignes
        lignes_buttons = QHBoxLayout()
        
        btn_add_ligne = DesignSystem.create_success_button("➕ Ajouter Article")
        btn_add_ligne.clicked.connect(self.add_ligne)
        lignes_buttons.addWidget(btn_add_ligne)
        
        btn_edit_ligne = DesignSystem.create_primary_button("✏️ Modifier Ligne")
        btn_edit_ligne.clicked.connect(self.edit_ligne)
        lignes_buttons.addWidget(btn_edit_ligne)
        
        btn_delete_ligne = DesignSystem.create_error_button("🗑️ Supprimer Ligne")
        btn_delete_ligne.clicked.connect(self.delete_ligne)
        lignes_buttons.addWidget(btn_delete_ligne)
        
        lignes_buttons.addStretch()
        lignes_layout.addLayout(lignes_buttons)
        
        # Table des lignes
        self.table_lignes = QTableWidget()
        self.table_lignes.setColumnCount(8)
        self.table_lignes.setHorizontalHeaderLabels([
            "Article", "Qté", "Prix Unit. HT", "TVA %", 
            "Montant HT", "Montant TVA", "Montant TTC", "ID"
        ])
        
        # Configuration table
        header = self.table_lignes.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in range(1, 7):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        self.table_lignes.setColumnHidden(7, True)  # Cacher colonne ID
        
        self.table_lignes.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_lignes.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table_lignes.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_lignes.setAlternatingRowColors(True)
        self.table_lignes.doubleClicked.connect(self.edit_ligne)
        
        lignes_layout.addWidget(self.table_lignes)
        
        group_lignes.setLayout(lignes_layout)
        layout.addWidget(group_lignes)
        
        # === SECTION TOTAUX AVEC DESIGN ===
        totaux_widget = QGroupBox("💰 Totaux")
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
        
        # Labels totaux avec style
        self.lbl_total_ht = QLabel("Total HT: 0.000 TND")
        self.lbl_total_ht.setStyleSheet("font-size: 11pt; color: #333;")
        totaux_layout.addWidget(self.lbl_total_ht)
        
        self.lbl_total_tva = QLabel("Total TVA: 0.000 TND")
        self.lbl_total_tva.setStyleSheet("font-size: 11pt; color: #333;")
        totaux_layout.addWidget(self.lbl_total_tva)
        
        # TIMBRE FISCAL - Ajout obligatoire
        self.lbl_timbre = QLabel(f"⚖️ Timbre Fiscal: {self.TIMBRE_FISCAL:.3f} TND")
        self.lbl_timbre.setStyleSheet("font-size: 11pt; color: #E81123; font-weight: bold;")
        totaux_layout.addWidget(self.lbl_timbre)
        
        self.lbl_total_ttc = QLabel("TOTAL TTC: 0.000 TND")
        self.lbl_total_ttc.setStyleSheet("font-size: 14pt; color: #0078D4; font-weight: bold;")
        totaux_layout.addWidget(self.lbl_total_ttc)
        
        totaux_widget.setLayout(totaux_layout)
        layout.addWidget(totaux_widget)
        
        # Notes
        notes_label = QLabel("📝 Notes / Conditions de paiement :")
        notes_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(notes_label)
        
        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(80)
        self.txt_notes.setPlaceholderText("Conditions de paiement, remarques, etc...")
        layout.addWidget(self.txt_notes)
        
        # Boutons action
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        btn_cancel = DesignSystem.create_secondary_button("✖️ Annuler")
        btn_cancel.clicked.connect(self.reject)
        buttons_layout.addWidget(btn_cancel)
        
        btn_save = DesignSystem.create_success_button(
            "💾 Enregistrer" if self.is_edit else "✅ Créer Facture"
        )
        btn_save.clicked.connect(self.save_facture)
        buttons_layout.addWidget(btn_save)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def load_clients(self):
        """Charger la liste des clients"""
        try:
            clients = DatabaseService.execute_query(
                "SELECT id, code, nom, delai_paiement FROM clients WHERE actif = 1 ORDER BY nom"
            )
            self.cmb_client.clear()
            for client in clients:
                self.cmb_client.addItem(f"{client['code']} - {client['nom']}", client)
        except Exception as e:
            logger.error(f"Erreur chargement clients : {e}")
    
    def on_client_changed(self):
        """Gérer changement de client"""
        self.update_date_echeance()
    
    def update_date_echeance(self):
        """Mettre à jour la date d'échéance selon le délai client"""
        client_data = self.cmb_client.currentData()
        if client_data:
            try:
                delai = client_data.get('delai_paiement', 30) or 30
                self.date_echeance.setDate(self.date_facture.date().addDays(delai))
            except:
                self.date_echeance.setDate(self.date_facture.date().addDays(30))
    
    def add_ligne(self):
        """Ajouter une ligne à la facture"""
        from ui.dialogs.facture_ligne_dialog import FactureLigneDialog
        
        dialog = FactureLigneDialog(self)
        if dialog.exec():
            ligne = dialog.get_ligne_data()
            self.lignes.append(ligne)
            self.refresh_table_lignes()
            self.update_totaux()
    
    def edit_ligne(self):
        """Modifier la ligne sélectionnée"""
        current_row = self.table_lignes.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner une ligne à modifier.")
            return
        
        from ui.dialogs.facture_ligne_dialog import FactureLigneDialog
        
        ligne = self.lignes[current_row]
        dialog = FactureLigneDialog(self, ligne)
        if dialog.exec():
            self.lignes[current_row] = dialog.get_ligne_data()
            self.refresh_table_lignes()
            self.update_totaux()
    
    def delete_ligne(self):
        """Supprimer la ligne sélectionnée"""
        current_row = self.table_lignes.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner une ligne à supprimer.")
            return
        
        reply = QMessageBox.question(
            self, 
            "Confirmation",
            "Êtes-vous sûr de vouloir supprimer cette ligne ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            del self.lignes[current_row]
            self.refresh_table_lignes()
            self.update_totaux()
    
    def refresh_table_lignes(self):
        """Rafraîchir l'affichage de la table des lignes"""
        self.table_lignes.setRowCount(len(self.lignes))
        
        for row, ligne in enumerate(self.lignes):
            # Article
            self.table_lignes.setItem(row, 0, QTableWidgetItem(ligne['designation']))
            
            # Quantité
            self.table_lignes.setItem(row, 1, QTableWidgetItem(f"{ligne['quantite']:.0f}"))
            
            # Prix unitaire HT
            self.table_lignes.setItem(row, 2, QTableWidgetItem(f"{ligne['prix_unitaire_ht']:.3f}"))
            
            # TVA %
            self.table_lignes.setItem(row, 3, QTableWidgetItem(f"{ligne['taux_tva']*100:.0f}%"))
            
            # Montant HT
            montant_ht = ligne['montant_ht']
            item_ht = QTableWidgetItem(f"{montant_ht:.3f}")
            item_ht.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            self.table_lignes.setItem(row, 4, item_ht)
            
            # Montant TVA
            montant_tva = ligne['montant_tva']
            self.table_lignes.setItem(row, 5, QTableWidgetItem(f"{montant_tva:.3f}"))
            
            # Montant TTC
            montant_ttc = ligne['montant_ttc']
            item_ttc = QTableWidgetItem(f"{montant_ttc:.3f}")
            item_ttc.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            item_ttc.setForeground(QColor("#0078D4"))
            self.table_lignes.setItem(row, 6, item_ttc)
            
            # ID article (caché)
            self.table_lignes.setItem(row, 7, QTableWidgetItem(str(ligne['article_id'])))
    
    def update_totaux(self):
        """Calculer et afficher les totaux avec timbre fiscal"""
        total_ht = sum(ligne['montant_ht'] for ligne in self.lignes)
        total_tva = sum(ligne['montant_tva'] for ligne in self.lignes)
        
        # IMPORTANT: Ajouter le timbre fiscal de 1 TND
        total_ttc = total_ht + total_tva + self.TIMBRE_FISCAL
        
        self.lbl_total_ht.setText(f"Total HT: {total_ht:.3f} TND")
        self.lbl_total_tva.setText(f"Total TVA: {total_tva:.3f} TND")
        self.lbl_timbre.setText(f"⚖️ Timbre Fiscal: {self.TIMBRE_FISCAL:.3f} TND")
        self.lbl_total_ttc.setText(f"TOTAL TTC: {total_ttc:.3f} TND")
    
    def load_facture_data(self):
        """Charger les données de la facture en mode édition"""
        # Sélectionner le client
        for i in range(self.cmb_client.count()):
            client_data = self.cmb_client.itemData(i)
            if client_data and client_data['id'] == self.facture['client_id']:
                self.cmb_client.setCurrentIndex(i)
                break
        
        # Dates
        date_f = datetime.fromisoformat(str(self.facture['date_facture']))
        self.date_facture.setDate(QDate(date_f.year, date_f.month, date_f.day))
        
        date_e = datetime.fromisoformat(str(self.facture['date_echeance']))
        self.date_echeance.setDate(QDate(date_e.year, date_e.month, date_e.day))
        
        # Statut
        statut_index = self.cmb_statut.findText(self.facture['statut'])
        if statut_index >= 0:
            self.cmb_statut.setCurrentIndex(statut_index)
        
        # Notes
        self.txt_notes.setPlainText(self.facture.get('notes', '') or '')
        
        # Charger lignes
        try:
            lignes_db = DatabaseService.execute_query(
                """SELECT fl.*, a.designation, a.reference
                   FROM factures_lignes fl
                   JOIN articles a ON fl.article_id = a.id
                   WHERE fl.facture_id = ?
                   ORDER BY fl.id""",
                (self.facture['id'],)
            )
            
            for ligne_db in lignes_db:
                self.lignes.append({
                    'id': ligne_db['id'],
                    'article_id': ligne_db['article_id'],
                    'designation': ligne_db['designation'],
                    'quantite': ligne_db['quantite'],
                    'prix_unitaire_ht': ligne_db['prix_unitaire_ht'],
                    'taux_tva': ligne_db['taux_tva'],
                    'montant_ht': ligne_db['montant_ht'],
                    'montant_tva': ligne_db['montant_tva'],
                    'montant_ttc': ligne_db['montant_ttc']
                })
            
            self.refresh_table_lignes()
            self.update_totaux()
            
        except Exception as e:
            logger.error(f"Erreur chargement lignes facture: {e}")
    
    def save_facture(self):
        """Enregistrer la facture avec lignes et mouvement de stock"""
        # Validation
        client_data = self.cmb_client.currentData()
        if not client_data:
            QMessageBox.warning(self, "Validation", "Veuillez sélectionner un client.")
            return
        
        if len(self.lignes) == 0:
            QMessageBox.warning(self, "Validation", 
                              "Veuillez ajouter au moins une ligne à la facture.")
            return
        
        try:
            numero = self.txt_numero.text()
            client_id = client_data['id']
            date_facture = self.date_facture.date().toPyDate()
            date_echeance = self.date_echeance.date().toPyDate()
            statut = self.cmb_statut.currentText()
            notes = self.txt_notes.toPlainText().strip()
            
            # Calculer totaux avec timbre fiscal
            total_ht = sum(ligne['montant_ht'] for ligne in self.lignes)
            total_tva = sum(ligne['montant_tva'] for ligne in self.lignes)
            total_ttc = total_ht + total_tva + self.TIMBRE_FISCAL
            
            if self.is_edit:
                # Mise à jour facture existante
                DatabaseService.execute_non_query(
                    """UPDATE factures SET 
                       client_id = ?, date_facture = ?, date_echeance = ?,
                       montant_ht = ?, montant_tva = ?, montant_ttc = ?,
                       statut = ?, notes = ?
                       WHERE id = ?""",
                    (client_id, date_facture, date_echeance, 
                     total_ht, total_tva, total_ttc, statut, notes, self.facture['id'])
                )
                
                # Supprimer anciennes lignes
                DatabaseService.execute_non_query(
                    "DELETE FROM factures_lignes WHERE facture_id = ?",
                    (self.facture['id'],)
                )
                
                facture_id = self.facture['id']
                AuditService.log_modification("factures", facture_id, f"Facture {numero} modifiée")
                
            else:
                # Nouvelle facture
                facture_id = DatabaseService.execute_non_query(
                    """INSERT INTO factures (numero_facture, client_id, date_facture, date_echeance,
                       montant_ht, montant_tva, montant_ttc, montant_paye, statut, notes)
                       VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?)""",
                    (numero, client_id, date_facture, date_echeance, 
                     total_ht, total_tva, total_ttc, statut, notes)
                )
                AuditService.log_creation("factures", facture_id, f"Facture {numero} créée")
            
            # Insérer lignes et créer mouvements de stock
            for ligne in self.lignes:
                # Insérer ligne
                DatabaseService.execute_non_query(
                    """INSERT INTO factures_lignes 
                       (facture_id, article_id, quantite, prix_unitaire_ht, taux_tva,
                        montant_ht, montant_tva, montant_ttc)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (facture_id, ligne['article_id'], ligne['quantite'], 
                     ligne['prix_unitaire_ht'], ligne['taux_tva'],
                     ligne['montant_ht'], ligne['montant_tva'], ligne['montant_ttc'])
                )
                
                # IMPORTANT: Créer mouvement de stock automatique (sortie)
                if statut in ['Validée', 'Payée']:  # Seulement si facture validée ou payée
                    StockService.sortie_stock(
                        article_id=ligne['article_id'],
                        quantite=ligne['quantite'],
                        reference=f"Facture {numero}",
                        notes=f"Vente - {ligne['designation']}",
                        date_mouvement=str(date_facture)
                    )
            
            QMessageBox.information(
                self, 
                "Succès", 
                f"Facture {numero} enregistrée avec succès !\n\n"
                f"Total HT: {total_ht:.3f} TND\n"
                f"Total TVA: {total_tva:.3f} TND\n"
                f"Timbre Fiscal: {self.TIMBRE_FISCAL:.3f} TND\n"
                f"TOTAL TTC: {total_ttc:.3f} TND\n\n"
                f"{len(self.lignes)} ligne(s) enregistrée(s)"
            )
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Erreur enregistrement facture : {e}", exc_info=True)
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'enregistrement:\n{str(e)}")
