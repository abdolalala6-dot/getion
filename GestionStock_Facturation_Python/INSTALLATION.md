# 📥 Guide d'Installation - Gestion Stock & Facturation

## Installation Rapide (Windows)

### Méthode 1 : Exécutable Windows (.exe)

1. **Télécharger** l'exécutable `GestionStock.exe` depuis la section Releases
2. **Double-cliquer** sur `GestionStock.exe`
3. **C'est tout !** L'application démarre directement

⚠️ **Note** : Windows Defender peut bloquer l'exécutable. Cliquez sur "Plus d'infos" puis "Exécuter quand même".

---

## Installation depuis le code source

### Prérequis

- **Python 3.8 ou supérieur** : [Télécharger Python](https://www.python.org/downloads/)
- **pip** : Inclus avec Python

### Étapes d'installation

#### 1. Télécharger le projet

```bash
# Option A : Cloner depuis Git
git clone https://github.com/techpro/gestion-stock-facturation.git
cd gestion-stock-facturation

# Option B : Extraire l'archive ZIP
# Extraire GestionStock_Facturation_Python.zip
# Ouvrir un terminal dans le dossier extrait
```

#### 2. Créer un environnement virtuel (recommandé)

**Windows :**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac :**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

Cette commande installe :
- PyQt6 (Interface graphique)
- ReportLab (Génération PDF)
- openpyxl (Export Excel)
- pandas (Traitement données)
- APScheduler (Backup automatique)
- Et autres...

#### 4. Lancer l'application

```bash
python main.py
```

L'application se lance et affiche le formulaire de connexion.

---

## Première utilisation

### Comptes de test pré-configurés

L'application inclut 3 comptes de test :

| Utilisateur | Mot de passe | Rôle |
|------------|--------------|------|
| **admin** | admin123 | Administrateur (accès complet) |
| **vendeur** | vendeur123 | Vendeur (ventes uniquement) |
| **ventes** | ventes123 | Vendeur (ventes uniquement) |

### Données pré-chargées

Au premier démarrage, l'application crée automatiquement :
- ✅ Base de données SQLite (`db/gestion_stock.db`)
- ✅ 3 utilisateurs de test
- ✅ 10 clients tunisiens
- ✅ 15 articles avec prix TND
- ✅ Dossiers logs et backups

---

## Compiler en .exe (Développeurs)

Pour créer un exécutable Windows autonome :

### Option 1 : Script automatique

```bash
python build.py
```

### Option 2 : Manuel avec PyInstaller

```bash
# Installer PyInstaller
pip install pyinstaller

# Créer l'exécutable
pyinstaller --onefile --windowed --name=GestionStock main.py

# L'exe sera dans dist/GestionStock.exe
```

---

## Structure des fichiers après installation

```
GestionStock_Facturation_Python/
├── main.py                    # 🚀 Lancer l'application
├── config.py                  # ⚙️ Configuration
├── requirements.txt           # 📦 Dépendances
├── README.md                  # 📖 Documentation
├── INSTALLATION.md            # 📥 Ce fichier
├── db/                        # 💾 Base de données
│   └── gestion_stock.db      # (créé au 1er lancement)
├── logs/                      # 📝 Logs applicatifs
│   └── app.log               # (créé automatiquement)
├── factures/                  # 📄 PDF générés
│   └── FA2025-XXXXX.pdf      # (à la génération)
└── backups/                   # 💾 Sauvegardes auto
    └── backup_YYYYMMDD.db    # (quotidien)
```

---

## Dépannage

### Erreur : "No module named 'PyQt6'"

**Solution :**
```bash
pip install PyQt6
```

### Erreur : "Permission denied" lors de la création de la BD

**Solution :**
1. Exécuter en tant qu'administrateur
2. Ou déplacer l'application dans un dossier avec permissions d'écriture

### L'application ne se lance pas

**Solutions :**
1. Vérifier Python installé : `python --version`
2. Réinstaller dépendances : `pip install -r requirements.txt`
3. Consulter les logs : `logs/app.log`
4. Lancer depuis le terminal pour voir les erreurs

### PDF non générés

**Solution :**
```bash
pip install reportlab
mkdir factures
```

### Windows Defender bloque l'exe

**Solution :**
1. Cliquer sur "Plus d'infos"
2. Cliquer sur "Exécuter quand même"
3. Ou ajouter une exception dans Windows Defender

---

## Configuration avancée

### Modifier les paramètres

Éditer `config.py` pour personnaliser :
- Informations entreprise (nom, NIF, RIB)
- Couleurs de l'interface
- Durée session timeout
- Intervalles de backup
- Taux TVA

### Exemple :

```python
# config.py
COMPANY_INFO = {
    'nom': 'Votre Entreprise',
    'nif': '12345678/A/M/000',
    'rib': 'TN59 xxxx xxxx xxxx',
    # ...
}

SESSION_TIMEOUT = 60 * 60  # 1 heure au lieu de 30 min
```

---

## Mise à jour

Pour mettre à jour vers une nouvelle version :

```bash
# Sauvegarder la base de données
cp db/gestion_stock.db db/gestion_stock.db.backup

# Télécharger nouvelle version
git pull origin main

# Mettre à jour dépendances
pip install -r requirements.txt --upgrade

# Relancer
python main.py
```

---

## Support

### En cas de problème :

1. **Consulter les logs** : `logs/app.log`
2. **Vérifier la FAQ** : README.md
3. **Contacter le support** : contact@techpro.tn

### Logs utiles :

```bash
# Afficher les dernières lignes du log
tail -f logs/app.log

# Ou sous Windows
type logs\app.log
```

---

## Désinstallation

### Supprimer l'application :

1. Fermer l'application
2. Supprimer le dossier `GestionStock_Facturation_Python/`
3. (Optionnel) Désactiver l'environnement virtuel :
   ```bash
   deactivate
   ```

⚠️ **Attention** : Sauvegarder `db/gestion_stock.db` avant suppression !

---

## Licence

Application propriétaire - Tous droits réservés © 2025 TechPro Solutions

---

**Version** : 1.0.0  
**Dernière mise à jour** : Janvier 2025
