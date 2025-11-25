"""
Configuration globale de l'application Gestion Stock & Facturation
Pour PME Tunisiennes
"""
import os
from pathlib import Path

# Répertoires
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / 'db'
RESOURCES_DIR = BASE_DIR / 'resources'
LOGS_DIR = BASE_DIR / 'logs'

# Base de données
DATABASE_PATH = DB_DIR / 'gestion_stock.db'
DATABASE_URL = f'sqlite:///{DATABASE_PATH}'

# Informations entreprise par défaut
COMPANY_INFO = {
    'nom': 'TechPro Solutions',
    'adresse': 'Avenue Habib Bourguiba, 1000 Tunis',
    'telephone': '71 234 567',
    'email': 'contact@techpro.tn',
    'site_web': 'www.techpro.tn',
    'nif': '12345678/A/M/000',
    'rib': 'TN59 0001 2345 6789 0123 4567 89',
    'code_postal': '1000',
    'ville': 'Tunis'
}

# Couleurs Design System
COLORS = {
    'primary': '#0078D4',
    'success': '#107C10',
    'error': '#E81123',
    'warning': '#FFB900',
    'background': '#F5F5F5',
    'text': '#333333',
    'surface': '#FFFFFF',
    'border': '#E0E0E0'
}

# TVA Tunisienne
TVA_RATES = {
    'standard': 0.19,      # 19%
    'reduced': 0.07,       # 7%
    'exempt': 0.00         # 0%
}

# Catégories articles
CATEGORIES = [
    'Informatique',
    'Périphériques',
    'Accessoires',
    'Mobilier Bureau',
    'Papeterie',
    'Consommables',
    'Électronique',
    'Sécurité',
    'Téléphonie',
    'Autres'
]

# Modes de paiement
MODES_PAIEMENT = [
    'Espèces',
    'Chèque',
    'Virement',
    'Carte Bancaire',
    'Traite',
    'Effet de Commerce'
]

# Statuts
STATUTS_FACTURE = ['Brouillon', 'Validée', 'Payée', 'Annulée', 'En retard']
STATUTS_DEVIS = ['Brouillon', 'Envoyé', 'Accepté', 'Refusé', 'Expiré']

# Devise
CURRENCY = 'TND'
CURRENCY_SYMBOL = 'TND'

# Locale
DEFAULT_LOCALE = 'fr_FR'
LOCALES = ['fr_FR', 'ar_SA']

# Sécurité
SESSION_TIMEOUT = 30 * 60  # 30 minutes
PASSWORD_MIN_LENGTH = 6
HASH_ALGORITHM = 'sha256'
SALT_LENGTH = 32

# Backup
BACKUP_INTERVAL_HOURS = 24
BACKUP_DIR = BASE_DIR / 'backups'

# Logs
LOG_FILE = LOGS_DIR / 'app.log'
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# PDF
PDF_FONT = 'Helvetica'
PDF_MARGIN = 2  # cm

# Créer répertoires s'ils n'existent pas
for directory in [LOGS_DIR, DB_DIR, BACKUP_DIR]:
    directory.mkdir(exist_ok=True)
