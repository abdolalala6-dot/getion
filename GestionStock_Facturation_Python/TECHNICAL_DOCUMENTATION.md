# 📘 Documentation Technique - Gestion Stock & Facturation

## Vue d'ensemble

Application desktop Python pour la gestion de stock et facturation destinée aux PME tunisiennes. Développée avec PyQt6 et SQLite, elle offre une interface moderne et intuitive tout en respectant la réglementation tunisienne.

---

## 🏗️ Architecture

### Structure MVC (Model-View-Controller)

```
┌─────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                     │
│  ┌──────────────────────────────────────────────────┐   │
│  │ UI (PyQt6) - Forms, Dialogs, Widgets             │   │
│  │ - login_form.py, main_form.py, dashboard_form.py │   │
│  │ - articles_form.py, clients_form.py, etc.        │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│                     BUSINESS LAYER                        │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Services                                          │   │
│  │ - auth_service.py (Authentification)             │   │
│  │ - facturation_service.py (Calculs factures)      │   │
│  │ - pdf_service.py (Génération PDF)                │   │
│  │ - stock_service.py (Gestion stock)               │   │
│  │ - audit_service.py (Traçabilité)                 │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│                      DATA LAYER                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Database Service & Models                         │   │
│  │ - database.py (Accès données)                    │   │
│  │ - models.py (Entités métier)                     │   │
│  │ - SQLite Database (gestion_stock.db)             │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    UTILITIES LAYER                        │
│  - validators.py (Validation données)                     │
│  - error_handler.py (Gestion erreurs)                     │
│  - logger.py (Logs)                                       │
│  - helpers.py (Fonctions utilitaires)                     │
└─────────────────────────────────────────────────────────┘
```

---

## 🗄️ Modèle de Données

### Schéma de base de données SQLite

#### Table `utilisateurs`
```sql
CREATE TABLE utilisateurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,           -- SHA256 hashé avec salt
    role TEXT NOT NULL,               -- 'admin' ou 'vendeur'
    nom TEXT NOT NULL,
    email TEXT,
    actif INTEGER DEFAULT 1,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
    date_derniere_connexion DATETIME
);
```

#### Table `articles`
```sql
CREATE TABLE articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT UNIQUE NOT NULL,
    designation TEXT NOT NULL,
    category TEXT NOT NULL,
    prix_ht REAL NOT NULL,
    taux_tva REAL NOT NULL,          -- 0.0, 0.07, 0.19
    stock INTEGER DEFAULT 0,
    stock_mini INTEGER DEFAULT 5,
    code_barres TEXT,
    description TEXT,
    actif INTEGER DEFAULT 1,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
    date_modification DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### Table `clients`
```sql
CREATE TABLE clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    nom TEXT NOT NULL,
    email TEXT,
    telephone TEXT,
    adresse TEXT,
    code_postal TEXT,
    ville TEXT,
    nif TEXT UNIQUE,                 -- N.I.F. tunisien
    rib TEXT,                        -- R.I.B. tunisien
    remise_percent REAL DEFAULT 0,
    delai_paiement INTEGER DEFAULT 30,
    actif INTEGER DEFAULT 1,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### Table `factures`
```sql
CREATE TABLE factures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_facture TEXT UNIQUE NOT NULL,
    client_id INTEGER NOT NULL,
    date_facture DATETIME NOT NULL,
    date_echeance DATETIME NOT NULL,
    montant_ht REAL NOT NULL,
    montant_tva REAL NOT NULL,
    montant_ttc REAL NOT NULL,
    montant_paye REAL DEFAULT 0,
    statut TEXT NOT NULL,            -- Brouillon, Validée, Payée, En retard
    conditions TEXT,
    notes TEXT,
    utilisateur TEXT,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id)
);
```

#### Table `factures_lignes`
```sql
CREATE TABLE factures_lignes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    facture_id INTEGER NOT NULL,
    article_id INTEGER NOT NULL,
    designation TEXT NOT NULL,
    quantite INTEGER NOT NULL,
    prix_unitaire_ht REAL NOT NULL,
    taux_tva REAL NOT NULL,
    montant_ht REAL NOT NULL,
    montant_tva REAL NOT NULL,
    montant_ttc REAL NOT NULL,
    FOREIGN KEY (facture_id) REFERENCES factures(id) ON DELETE CASCADE,
    FOREIGN KEY (article_id) REFERENCES articles(id)
);
```

#### Tables similaires pour devis, règlements, mouvements stock

---

## 🔐 Sécurité

### Authentification

#### Hashage des mots de passe
```python
# Algorithme: SHA256 avec salt aléatoire de 32 bytes
salt = secrets.token_hex(32)
hash = hashlib.sha256((salt + password).encode()).hexdigest()
stored_password = f"{salt}${hash}"
```

#### Protection contre brute force
- Maximum 5 tentatives de connexion
- Verrouillage du compte pendant 15 minutes après échec
- Compteur de tentatives par utilisateur
- Logs des tentatives de connexion

#### Session management
- Timeout de session: 30 minutes configurable
- Vérification périodique de la validité de session
- Déconnexion automatique en cas d'inactivité

### Protection SQL Injection

Toutes les requêtes utilisent des **paramètres bindés** :

```python
# ✅ BON - Protection contre SQL injection
cursor.execute("SELECT * FROM users WHERE username = ?", (username,))

# ❌ MAUVAIS - Vulnérable à SQL injection
cursor.execute(f"SELECT * FROM users WHERE username = '{username}'")
```

### Validation des données

Module `validators.py` avec validation stricte :
- **N.I.F. tunisien** : Format 1234567/A/M/000
- **R.I.B. tunisien** : Format TN59 0001 2345 6789 0123 4567 89
- **Email** : RFC 5322 compliant
- **Téléphone** : Format tunisien (+216, 71234567)
- **Prix, quantités, TVA** : Validation numérique stricte
- **Mots de passe** : Min 8 caractères, majuscule, minuscule, chiffre

---

## 📊 Services Métier

### AuthService - Authentification

```python
class AuthService:
    """Gestion authentification et sessions"""
    
    # Variables de classe
    current_user: Optional[Dict]
    session_start: Optional[datetime]
    failed_login_attempts: Dict[str, int]
    locked_accounts: Dict[str, datetime]
    
    @staticmethod
    def authenticate_user(username, password) -> Optional[Dict]:
        """Authentifier avec protection brute force"""
        
    @staticmethod
    def is_session_valid() -> bool:
        """Vérifier validité session"""
        
    @staticmethod
    def has_permission(required_role: str) -> bool:
        """Vérifier permissions utilisateur"""
```

### DatabaseService - Accès données

```python
class DatabaseService:
    """Service centralisé d'accès à la base de données"""
    
    @staticmethod
    def execute_query(sql, params=None) -> List[Dict]:
        """Exécuter SELECT avec protection SQL injection"""
        
    @staticmethod
    def execute_non_query(sql, params=None) -> int:
        """Exécuter INSERT/UPDATE/DELETE"""
        
    @staticmethod
    def execute_many(sql, params_list) -> int:
        """Insertion batch"""
        
    @staticmethod
    def transaction(operations) -> bool:
        """Exécuter transaction atomique"""
```

### PDFService - Génération documents

```python
class PDFService:
    """Génération de PDF conformes législation tunisienne"""
    
    @staticmethod
    def generate_facture_pdf(facture_data, client_data, lignes, filename) -> bool:
        """Générer facture PDF avec design professionnel"""
        # - En-tête avec logo et informations société
        # - Informations client avec N.I.F. et R.I.B.
        # - Tableau des articles avec TVA détaillée
        # - Totaux HT, TVA, TTC
        # - Conditions de paiement
        # - Mentions légales tunisiennes
```

---

## 🎨 Interface Utilisateur

### Design System

Basé sur **Microsoft Fluent Design** :

```python
COLORS = {
    'primary': '#0078D4',    # Bleu Microsoft
    'success': '#107C10',    # Vert
    'error': '#E81123',      # Rouge
    'warning': '#FFB900',    # Jaune
    'background': '#F5F5F5',
    'surface': '#FFFFFF',
    'border': '#E0E0E0'
}

FONTS = {
    'heading1': QFont("Segoe UI", 18, Bold),
    'heading2': QFont("Segoe UI", 14, Bold),
    'body': QFont("Segoe UI", 10),
    'label': QFont("Segoe UI", 9)
}
```

### Composants UI réutilisables

Le module `design_system.py` fournit :
- Styles de boutons (primary, success, error, warning)
- Styles de champs de saisie
- Styles de tableaux
- Styles de panneaux
- Stylesheet global cohérent

---

## 🧪 Tests

### Structure des tests

```
tests/
├── __init__.py
├── test_validators.py      # Tests validation données
├── test_auth_service.py    # Tests authentification
├── test_database.py        # Tests accès BD
├── test_pdf_service.py     # Tests génération PDF
└── run_tests.py            # Script exécution tests
```

### Exécution des tests

```bash
# Tous les tests
python tests/run_tests.py

# Un fichier spécifique
python -m unittest tests/test_validators.py

# Une classe spécifique
python -m unittest tests.test_validators.TestValidators

# Un test spécifique
python -m unittest tests.test_validators.TestValidators.test_validate_nif_valid
```

### Couverture de code

```bash
pip install coverage
coverage run -m unittest discover tests
coverage report
coverage html  # Génère rapport HTML
```

---

## 🚀 Déploiement

### Création d'un exécutable Windows

```bash
# Installer PyInstaller
pip install pyinstaller

# Générer l'exécutable
pyinstaller --onefile --windowed --icon=logo.ico main.py

# Options avancées
pyinstaller --onefile \
            --windowed \
            --icon=logo.ico \
            --name="GestionStock" \
            --add-data="config.py:." \
            --hidden-import=PyQt6 \
            main.py
```

### Configuration requise

**Minimum :**
- Windows 7 / Linux Ubuntu 18.04 / macOS 10.13
- Python 3.8+
- 2 GB RAM
- 200 MB espace disque

**Recommandé :**
- Windows 10/11 / Linux Ubuntu 20.04+ / macOS 11+
- Python 3.10+
- 4 GB RAM
- 500 MB espace disque

---

## 📝 Maintenance

### Logs

Tous les logs sont dans `logs/app.log` :
- Rotation automatique à 10 MB
- Conservation de 5 fichiers historiques
- Format : `YYYY-MM-DD HH:MM:SS - module - LEVEL - message`

### Backup automatique

Configuration dans `services/backup_service.py` :
- Sauvegarde quotidienne automatique
- Conservation des 30 derniers backups
- Format : `backup_YYYY-MM-DD_HH-MM-SS.db`

### Migration de base de données

Le système de migrations (`db/migrations.py`) permet :
- Ajout de colonnes
- Modification de structures
- Migration de données
- Versioning du schéma

---

## 🐛 Résolution de problèmes

### Base de données verrouillée

**Symptôme :** `database is locked`

**Solution :**
```python
# Augmenter le timeout
conn = sqlite3.connect(DATABASE_PATH, timeout=30)
```

### Erreur génération PDF

**Symptôme :** `Permission denied` lors de la génération PDF

**Solution :**
- Vérifier permissions dossier `factures/`
- Fermer les PDF ouverts
- Exécuter en tant qu'administrateur

### Session expirée

**Symptôme :** Déconnexion inattendue

**Solution :**
- Ajuster `SESSION_TIMEOUT` dans `config.py`
- Vérifier le timer dans `main_form.py`

---

## 📚 Ressources

### Documentation externe

- **PyQt6** : https://www.riverbankcomputing.com/static/Docs/PyQt6/
- **SQLite** : https://www.sqlite.org/docs.html
- **ReportLab** : https://www.reportlab.com/docs/reportlab-userguide.pdf
- **Python** : https://docs.python.org/3/

### Standards tunisiens

- **N.I.F.** : Numéro d'Identification Fiscale (8 chiffres)
- **R.I.B.** : Relevé d'Identité Bancaire (IBAN tunisien)
- **TVA** : Taux 0%, 7%, 19%

---

## 👥 Contribution

### Guidelines

1. **Code Style** : Suivre PEP 8
2. **Documentation** : Docstrings obligatoires
3. **Tests** : Coverage minimum 80%
4. **Git** : Commits atomiques avec messages clairs
5. **Review** : Pull request obligatoire

### Workflow Git

```bash
# Créer une branche
git checkout -b feature/nom-fonctionnalite

# Développer et tester
# ...

# Commit
git add .
git commit -m "feat: Description de la fonctionnalité"

# Push et créer PR
git push origin feature/nom-fonctionnalite
```

---

## 📄 Licence

Application propriétaire développée pour les PME tunisiennes.
Tous droits réservés © 2025

---

**Version** : 2.0.0 (Améliorée)
**Date** : Janvier 2025  
**Auteur** : TechPro Solutions  
**Contact** : contact@techpro.tn
