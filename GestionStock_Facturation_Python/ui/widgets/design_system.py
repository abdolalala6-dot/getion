"""
Design System pour l'interface PyQt6
"""
from PyQt6.QtGui import QColor, QFont, QPalette
from PyQt6.QtWidgets import QPushButton, QWidget
from config import COLORS

class DesignSystem:
    """Système de design centralisé"""
    
    # Couleurs
    PRIMARY = QColor(COLORS['primary'])
    SUCCESS = QColor(COLORS['success'])
    ERROR = QColor(COLORS['error'])
    WARNING = QColor(COLORS['warning'])
    BACKGROUND = QColor(COLORS['background'])
    TEXT = QColor(COLORS['text'])
    SURFACE = QColor(COLORS['surface'])
    BORDER = QColor(COLORS['border'])
    
    # Fonts
    FONT_HEADING1 = QFont("Segoe UI", 18, QFont.Weight.Bold)
    FONT_HEADING2 = QFont("Segoe UI", 14, QFont.Weight.Bold)
    FONT_BODY = QFont("Segoe UI", 10)
    FONT_LABEL = QFont("Segoe UI", 9)
    FONT_BUTTON = QFont("Segoe UI", 10, QFont.Weight.Bold)
    
    # Spacing
    PADDING_STANDARD = 16
    MARGIN_STANDARD = 20
    CONTROL_GAP = 8
    
    # Stylesheets
    @staticmethod
    def get_button_stylesheet(color: QColor, hover_color: QColor = None) -> str:
        """Générer stylesheet pour bouton"""
        if hover_color is None:
            hover_color = color.darker(110)
        
        return f"""
            QPushButton {{
                background-color: {color.name()};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background-color: {hover_color.name()};
            }}
            QPushButton:pressed {{
                background-color: {color.darker(120).name()};
            }}
            QPushButton:disabled {{
                background-color: #CCCCCC;
                color: #666666;
            }}
        """
    
    @staticmethod
    def get_input_stylesheet() -> str:
        """Stylesheet pour champs de saisie"""
        return """
            QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                padding: 6px 10px;
                background-color: white;
                font-size: 10pt;
            }}
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                border: 2px solid #0078D4;
            }}
            QLineEdit:disabled, QTextEdit:disabled, QComboBox:disabled {{
                background-color: #F5F5F5;
                color: #999999;
            }}
        """
    
    @staticmethod
    def get_table_stylesheet() -> str:
        """Stylesheet pour tableaux"""
        return """
            QTableWidget {{
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                background-color: white;
                gridline-color: #E0E0E0;
                font-size: 10pt;
            }}
            QTableWidget::item {{
                padding: 8px;
            }}
            QTableWidget::item:selected {{
                background-color: #0078D4;
                color: white;
            }}
            QHeaderView::section {{
                background-color: #0078D4;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 10pt;
            }}
        """
    
    @staticmethod
    def get_panel_stylesheet() -> str:
        """Stylesheet pour panneaux"""
        return """
            QGroupBox {{
                border: 1px solid #E0E0E0;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 16px;
                background-color: white;
                font-weight: bold;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
                color: #0078D4;
            }}
        """
    
    @staticmethod
    def style_primary_button(button: QPushButton):
        """Styliser bouton primaire"""
        button.setStyleSheet(DesignSystem.get_button_stylesheet(DesignSystem.PRIMARY))
        button.setFont(DesignSystem.FONT_BUTTON)
        button.setMinimumHeight(36)
    
    @staticmethod
    def style_success_button(button: QPushButton):
        """Styliser bouton succès"""
        button.setStyleSheet(DesignSystem.get_button_stylesheet(DesignSystem.SUCCESS))
        button.setFont(DesignSystem.FONT_BUTTON)
        button.setMinimumHeight(36)
    
    @staticmethod
    def style_error_button(button: QPushButton):
        """Styliser bouton erreur"""
        button.setStyleSheet(DesignSystem.get_button_stylesheet(DesignSystem.ERROR))
        button.setFont(DesignSystem.FONT_BUTTON)
        button.setMinimumHeight(36)
    
    @staticmethod
    def style_warning_button(button: QPushButton):
        """Styliser bouton avertissement"""
        button.setStyleSheet(DesignSystem.get_button_stylesheet(DesignSystem.WARNING))
        button.setFont(DesignSystem.FONT_BUTTON)
        button.setMinimumHeight(36)
    
    @staticmethod
    def apply_global_stylesheet(app):
        """Appliquer stylesheet global à l'application"""
        stylesheet = f"""
            * {{
                font-family: "Segoe UI", Arial, sans-serif;
            }}
            
            QMainWindow, QDialog, QWidget {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            
            QLabel {{
                color: {COLORS['text']};
                font-size: 10pt;
            }}
            
            {DesignSystem.get_input_stylesheet()}
            {DesignSystem.get_table_stylesheet()}
            {DesignSystem.get_panel_stylesheet()}
        """
        app.setStyleSheet(stylesheet)
