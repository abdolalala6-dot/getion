"""
Service de génération de PDF pour factures tunisiennes
Template professionnel avec design moderne
"""
import logging
import os
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle, Paragraph, 
                                Spacer, Frame, PageTemplate, Image)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from config import COMPANY_INFO

logger = logging.getLogger(__name__)

class NumberedCanvas(canvas.Canvas):
    """Canvas personnalisé avec en-tête et pied de page"""
    
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self.pages = []
        
    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()
        
    def save(self):
        num_pages = len(self.pages)
        for page_num, page in enumerate(self.pages):
            self.__dict__.update(page)
            self.draw_page_decorations(page_num + 1, num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)
        
    def draw_page_decorations(self, page_num, num_pages):
        """Dessiner décorations (bordure, pied de page)"""
        # Bordure élégante
        self.setStrokeColor(colors.HexColor('#0078D4'))
        self.setLineWidth(2)
        self.rect(15*mm, 15*mm, A4[0]-30*mm, A4[1]-30*mm)
        
        # Ligne décorative en haut
        self.setFillColor(colors.HexColor('#0078D4'))
        self.rect(20*mm, A4[1]-25*mm, A4[0]-40*mm, 3*mm, fill=1, stroke=0)
        
        # Pied de page avec numéro de page
        self.setFont('Helvetica', 8)
        self.setFillColor(colors.grey)
        footer_text = f"Page {page_num} sur {num_pages}"
        self.drawCentredString(A4[0]/2, 12*mm, footer_text)
        
        # Info société en pied de page
        self.setFont('Helvetica-Bold', 7)
        footer_company = f"{COMPANY_INFO['nom']} - N.I.F. {COMPANY_INFO['nif']}"
        self.drawCentredString(A4[0]/2, 9*mm, footer_company)
        self.setFont('Helvetica', 7)
        footer_contact = f"{COMPANY_INFO['telephone']} - {COMPANY_INFO['email']} - {COMPANY_INFO['site_web']}"
        self.drawCentredString(A4[0]/2, 6*mm, footer_contact)


class PDFService:
    """Service pour générer des PDF avec design professionnel"""
    
    @staticmethod
    def generate_facture_pdf(facture_data: Dict[str, Any], client_data: Dict[str, Any], 
                            lignes: List[Dict[str, Any]], filename: str) -> bool:
        """Générer facture PDF conforme loi tunisienne avec design professionnel"""
        try:
            # Créer document PDF avec canvas personnalisé
            doc = SimpleDocTemplate(
                filename, 
                pagesize=A4,
                topMargin=30*mm, 
                bottomMargin=25*mm,
                leftMargin=25*mm, 
                rightMargin=25*mm
            )
            
            elements = []
            styles = getSampleStyleSheet()
            
            # Styles personnalisés
            title_style = ParagraphStyle(
                'InvoiceTitle',
                parent=styles['Heading1'],
                fontSize=28,
                textColor=colors.HexColor('#0078D4'),
                spaceAfter=5*mm,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold',
                leading=34
            )
            
            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#666666'),
                alignment=TA_CENTER,
                spaceAfter=8*mm
            )
            
            heading_style = ParagraphStyle(
                'SectionHeading',
                parent=styles['Heading2'],
                fontSize=12,
                textColor=colors.white,
                fontName='Helvetica-Bold',
                alignment=TA_LEFT,
                spaceAfter=3*mm,
                spaceBefore=3*mm
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=9,
                spaceAfter=2*mm,
                leading=12
            )
            
            info_style = ParagraphStyle(
                'InfoStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#333333'),
                spaceAfter=1*mm,
                leading=14
            )
            
            # === EN-TÊTE AVEC LOGO ET TITRE ===
            elements.append(Paragraph("FACTURE", title_style))
            elements.append(Paragraph(
                f"N° {facture_data['numero_facture']}", 
                subtitle_style
            ))
            elements.append(Spacer(1, 5*mm))
            
            # === INFORMATIONS FACTURE DANS UN CADRE ===
            date_facture = datetime.fromisoformat(str(facture_data['date_facture'])).strftime('%d/%m/%Y')
            date_echeance = datetime.fromisoformat(str(facture_data['date_echeance'])).strftime('%d/%m/%Y')
            
            # Déterminer couleur statut
            statut = facture_data['statut']
            if statut == 'Payée':
                statut_color = '#107C10'
            elif statut == 'En retard':
                statut_color = '#E81123'
            elif statut == 'Validée':
                statut_color = '#FFB900'
            else:
                statut_color = '#666666'
            
            info_data = [
                [
                    Paragraph(f"<b>Date d'émission :</b>", info_style),
                    Paragraph(date_facture, info_style),
                    Paragraph(f"<b>Date d'échéance :</b>", info_style),
                    Paragraph(date_echeance, info_style)
                ],
                [
                    Paragraph(f"<b>Statut :</b>", info_style),
                    Paragraph(f"<font color='{statut_color}'><b>{statut}</b></font>", info_style),
                    "", ""
                ]
            ]
            
            info_table = Table(info_data, colWidths=[3.5*cm, 4*cm, 3.5*cm, 4*cm])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F5F5')),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
                ('ALIGN', (3, 0), (3, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('PADDING', (0, 0), (-1, -1), 8),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#DDDDDD')),
            ]))
            elements.append(info_table)
            elements.append(Spacer(1, 8*mm))
            
            # === ÉMETTEUR ET CLIENT AVEC DESIGN AMÉLIORÉ ===
            emetteur_text = f"""<font size=12><b>{COMPANY_INFO['nom']}</b></font><br/>
            <font size=9>{COMPANY_INFO['adresse']}<br/>
            {COMPANY_INFO['code_postal']} {COMPANY_INFO['ville']}, Tunisie<br/>
            <br/>
            <b>N.I.F. :</b> {COMPANY_INFO['nif']}<br/>
            <b>R.I.B. :</b> {COMPANY_INFO['rib']}<br/>
            <b>Tél :</b> {COMPANY_INFO['telephone']}<br/>
            <b>Email :</b> {COMPANY_INFO['email']}<br/>
            <b>Web :</b> {COMPANY_INFO['site_web']}</font>"""
            
            client_text = f"""<font size=12><b>{client_data['nom']}</b></font><br/>
            <font size=9>{client_data.get('adresse', 'N/A')}<br/>
            {client_data.get('code_postal', '')} {client_data.get('ville', '')}<br/>
            <br/>
            <b>N.I.F. :</b> {client_data.get('nif', 'N/A')}<br/>
            <b>R.I.B. :</b> {client_data.get('rib', 'N/A')}<br/>
            <b>Tél :</b> {client_data.get('telephone', 'N/A')}<br/>
            <b>Email :</b> {client_data.get('email', 'N/A')}</font>"""
            
            parties_data = [
                [Paragraph("ÉMETTEUR", heading_style), 
                 Paragraph("FACTURÉ À", heading_style)],
                [Paragraph(emetteur_text, normal_style), 
                 Paragraph(client_text, normal_style)]
            ]
            
            parties_table = Table(parties_data, colWidths=[8*cm, 8*cm])
            parties_table.setStyle(TableStyle([
                # En-têtes
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0078D4')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                # Contenu
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 1), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
                ('LEFTPADDING', (0, 1), (-1, -1), 10),
                ('RIGHTPADDING', (0, 1), (-1, -1), 10),
                # Bordures
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#0078D4')),
                ('LINEBELOW', (0, 0), (-1, 0), 1.5, colors.HexColor('#0078D4')),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DDDDDD'))
            ]))
            elements.append(parties_table)
            elements.append(Spacer(1, 8*mm))
            
            # === TABLEAU DES ARTICLES AVEC DESIGN PROFESSIONNEL ===
            # En-tête titre de section
            elements.append(Paragraph("DÉTAIL DES PRESTATIONS", heading_style))
            elements.append(Spacer(1, 2*mm))
            
            article_data = [[
                Paragraph("<b>Désignation</b>", normal_style),
                Paragraph("<b>Qté</b>", normal_style),
                Paragraph("<b>Prix Unit. HT</b>", normal_style),
                Paragraph("<b>TVA</b>", normal_style),
                Paragraph("<b>Montant HT</b>", normal_style),
                Paragraph("<b>Montant TVA</b>", normal_style),
                Paragraph("<b>Montant TTC</b>", normal_style)
            ]]
            
            for i, ligne in enumerate(lignes, 1):
                article_data.append([
                    Paragraph(f"<b>{i}.</b> {ligne['designation'][:50]}", normal_style),
                    Paragraph(f"{ligne['quantite']:.0f}", normal_style),
                    Paragraph(f"{ligne['prix_unitaire_ht']:.3f}", normal_style),
                    Paragraph(f"{ligne['taux_tva']*100:.0f}%", normal_style),
                    Paragraph(f"<b>{ligne['montant_ht']:.3f}</b>", normal_style),
                    Paragraph(f"{ligne['montant_tva']:.3f}", normal_style),
                    Paragraph(f"<b>{ligne['montant_ttc']:.3f}</b>", normal_style)
                ])
            
            articles_table = Table(article_data, colWidths=[6*cm, 1.2*cm, 2.2*cm, 1.2*cm, 2.2*cm, 2.2*cm, 2.5*cm])
            articles_table.setStyle(TableStyle([
                # En-tête
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#107C10')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                ('ALIGN', (1, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                # Contenu
                ('ALIGN', (0, 1), (0, -1), 'LEFT'),
                ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('LEFTPADDING', (0, 1), (-1, -1), 5),
                ('RIGHTPADDING', (0, 1), (-1, -1), 5),
                # Bordures et alternance couleurs
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#107C10')),
                ('LINEBELOW', (0, 0), (-1, 0), 1.5, colors.HexColor('#107C10')),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DDDDDD')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9F9F9')])
            ]))
            elements.append(articles_table)
            elements.append(Spacer(1, 8*mm))
            
            # === SECTION TOTAUX AVEC DESIGN ENCADRÉ ===
            totaux_data = []
            
            # Ligne Total HT
            totaux_data.append([
                Paragraph("<b>Total Hors Taxes (HT)</b>", info_style),
                Paragraph(f"<b>{facture_data['montant_ht']:.3f} TND</b>", info_style)
            ])
            
            # Ligne TVA
            totaux_data.append([
                Paragraph("<b>Total TVA</b>", info_style),
                Paragraph(f"<b>{facture_data['montant_tva']:.3f} TND</b>", info_style)
            ])
            
            # Ligne Total TTC (en grand)
            totaux_data.append([
                Paragraph("<font size=14><b>TOTAL TTC</b></font>", info_style),
                Paragraph(f"<font size=14 color='#0078D4'><b>{facture_data['montant_ttc']:.3f} TND</b></font>", info_style)
            ])
            
            # Si paiements
            if facture_data.get('montant_paye', 0) > 0:
                totaux_data.append([
                    Paragraph("<b>Montant payé</b>", info_style),
                    Paragraph(f"<font color='#107C10'><b>{facture_data['montant_paye']:.3f} TND</b></font>", info_style)
                ])
                reste = facture_data['montant_ttc'] - facture_data['montant_paye']
                color = '#E81123' if reste > 0 else '#107C10'
                totaux_data.append([
                    Paragraph("<b>Reste à payer</b>", info_style),
                    Paragraph(f"<font color='{color}'><b>{reste:.3f} TND</b></font>", info_style)
                ])
            
            totaux_table = Table(totaux_data, colWidths=[12*cm, 4*cm])
            totaux_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -2), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -2), 6),
                ('TOPPADDING', (0, -1), (-1, -1), 10),
                ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#F0F8FF')),
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#0078D4')),
                ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#0078D4')),
                ('INNERGRID', (0, 0), (-1, -2), 0.5, colors.HexColor('#DDDDDD'))
            ]))
            elements.append(totaux_table)
            elements.append(Spacer(1, 8*mm))
            
            # === CONDITIONS DE PAIEMENT ET NOTES ===
            note_style = ParagraphStyle(
                'NoteStyle',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#555555'),
                spaceAfter=3*mm,
                leading=12
            )
            
            if facture_data.get('conditions'):
                elements.append(Paragraph("<b>CONDITIONS DE PAIEMENT</b>", heading_style))
                elements.append(Spacer(1, 2*mm))
                conditions_table = Table([[Paragraph(facture_data['conditions'], note_style)]], colWidths=[16*cm])
                conditions_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FFF9E6')),
                    ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#FFB900')),
                    ('PADDING', (0, 0), (-1, -1), 10)
                ]))
                elements.append(conditions_table)
                elements.append(Spacer(1, 5*mm))
            
            if facture_data.get('notes'):
                elements.append(Paragraph("<b>NOTES ET REMARQUES</b>", heading_style))
                elements.append(Spacer(1, 2*mm))
                notes_table = Table([[Paragraph(facture_data['notes'], note_style)]], colWidths=[16*cm])
                notes_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0F0F0')),
                    ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#999999')),
                    ('PADDING', (0, 0), (-1, -1), 10)
                ]))
                elements.append(notes_table)
                elements.append(Spacer(1, 5*mm))
            
            # Mentions légales
            legal_style = ParagraphStyle(
                'LegalStyle',
                parent=styles['Normal'],
                fontSize=7,
                textColor=colors.HexColor('#666666'),
                alignment=TA_CENTER,
                spaceAfter=2*mm
            )
            
            elements.append(Spacer(1, 5*mm))
            elements.append(Paragraph(
                "<b>Conformément à la législation tunisienne en vigueur</b>", 
                legal_style
            ))
            elements.append(Paragraph(
                f"Facture émise le {datetime.now().strftime('%d/%m/%Y à %H:%M')} | "
                f"En cas de retard de paiement, des pénalités pourront être appliquées", 
                legal_style
            ))
            
            # Générer PDF avec canvas personnalisé
            doc.build(elements, canvasmaker=NumberedCanvas)
            logger.info(f"Facture PDF générée avec succès : {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur génération PDF : {e}")
            return False
    
    @staticmethod
    def generate_devis_pdf(devis_data: Dict[str, Any], client_data: Dict[str, Any], 
                          lignes: List[Dict[str, Any]], filename: str) -> bool:
        """Générer devis PDF (similaire à facture)"""
        # Utiliser même logique que facture mais avec titre "DEVIS"
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=1.5*cm, bottomMargin=1.5*cm, leftMargin=2*cm, rightMargin=2*cm)
            elements = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, 
                                        textColor=colors.HexColor('#FFB900'), alignment=1, fontName='Helvetica-Bold')
            
            elements.append(Paragraph("DEVIS", title_style))
            elements.append(Spacer(1, 0.5*cm))
            
            # Informations similaires à facture...
            
            doc.build(elements)
            logger.info(f"Devis PDF généré : {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur génération devis PDF : {e}")
            return False
