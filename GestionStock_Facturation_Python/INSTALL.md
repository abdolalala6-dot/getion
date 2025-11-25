# 🚀 Guide d'installation - Gestion Stock & Facturation

## 📋 Configuration requise

### Système d'exploitation
- Windows 10/11 (64-bit)
- Linux (Ubuntu 20.04+, Debian 11+, etc.)
- macOS 11+ (Big Sur ou supérieur)

### Logiciels requis
- **Python 3.9 ou supérieur** (recommandé: Python 3.11)
- **pip** (installé automatiquement avec Python)
- **4 Go RAM minimum** (8 Go recommandé)
- **500 Mo d'espace disque**

## 🔧 Installation étape par étape

### Étape 1: Vérifier Python

```bash
# Vérifier version Python
python --version
# OU
python3 --version

# Doit afficher: Python 3.9.x ou supérieur
```

Si Python n'est pas installé:
- **Windows**: Télécharger depuis [python.org](https://www.python.org/downloads/)
- **Linux**: `sudo apt install python3 python3-pip`
- **macOS**: `brew install python3`

### Étape 2: Extraire l'archive

```bash
# Décompresser le fichier ZIP
unzip GestionStock_Facturation_Python.zip

# Aller dans le répertoire
cd GestionStock_Facturation_Python
```

### Étape 3: Créer environnement virtuel (recommandé)

```bash
# Créer environnement virtuel
python -m venv venv

# Activer environnement
# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate
```

### Étape 4: Installer dépendances

```bash
# Installer toutes les dépendances
pip install -r requirements.txt

# Attendre la fin de l'installation (2-5 minutes)
```

### Étape 5: Lancer l'application

```bash
# Démarrer l'application
python main.py
```

## ✅ Vérification installation

### Test connexion

1. **Écran de connexion** s'affiche
2. Utiliser ces identifiants test:
   - **Identifiant**: `admin`
   - **Mot de passe**: `admin123`
3. Cliquer sur **Connexion**
4. Si connexion réussie → **Installation OK** ✅

### Vérification base de données

```bash
# Vérifier que la BD a été créée
ls -l db/gestion_stock.db

# Doit afficher: gestion_stock.db (environ 100-200 KB)
```

## 🐛 Résolution problèmes

### Problème 1: "python: command not found"

**Solution**:
```bash
# Essayer python3 au lieu de python
python3 --version
python3 main.py
```

### Problème 2: "No module named 'PyQt6'"

**Solution**:
```bash
# Réinstaller PyQt6
pip install PyQt6==6.6.1 --force-reinstall
```

### Problème 3: Erreur "pip: command not found"

**Solution**:
```bash
# Installer pip
# Windows:
python -m ensurepip --upgrade

# Linux:
sudo apt install python3-pip
```

### Problème 4: Erreur permission (Linux/macOS)

**Solution**:
```bash
# Donner permissions exécution
chmod +x main.py

# Relancer
python3 main.py
```

### Problème 5: Module 'reportlab' introuvable

**Solution**:
```bash
# Installer individuellement
pip install reportlab==4.0.7
pip install openpyxl==3.11.0
pip install pandas==2.1.3
```

## 🖥️ Création exécutable Windows (.exe)

Pour créer version portable sans Python:

```bash
# Installer PyInstaller
pip install pyinstaller

# Créer exécutable
pyinstaller --onefile --windowed --name="GestionStock" --icon=resources/icon.ico main.py

# Exécutable généré dans: dist/GestionStock.exe
# Taille: ~150 MB
```

## 🔐 Première connexion

### Comptes par défaut

| Identifiant | Mot de passe | Rôle    | Permissions                    |
|------------|--------------|---------|--------------------------------|
| admin      | admin123     | Admin   | Accès complet                  |
| vendeur    | vendeur123   | Vendeur | Articles, Clients, Factures    |
| ventes     | ventes123    | Vendeur | Articles, Clients, Factures    |

⚠️ **IMPORTANT**: Changez ces mots de passe immédiatement!

### Changer mot de passe

1. Connectez-vous avec compte admin
2. Allez dans **Administration** → **Utilisateurs**
3. Sélectionnez utilisateur
4. Cliquez **Modifier**
5. Entrez nouveau mot de passe
6. Enregistrez

## 📂 Structure fichiers après installation

```
GestionStock_Facturation_Python/
├── main.py                    # ✅ Lance l'application
├── config.py                  # ✅ Configuration
├── requirements.txt           # ✅ Dépendances
├── README.md                  # 📖 Documentation
├── INSTALL.md                 # 📖 Ce fichier
├── setup.py                   # ⚙️ Installation package
├── db/
│   └── gestion_stock.db      # 💾 Base de données (créée auto)
├── logs/
│   └── app.log               # 📝 Logs application (créés auto)
├── backups/                   # 💾 Sauvegardes (créées auto)
├── services/                  # ⚙️ Services métier
├── ui/                        # 🎨 Interface graphique
└── utils/                     # 🔧 Utilitaires
```

## 🔄 Mises à jour

### Mettre à jour dépendances

```bash
# Mettre à jour tous les packages
pip install -r requirements.txt --upgrade
```

### Sauvegarder données avant mise à jour

```bash
# Copier base de données
cp db/gestion_stock.db db/gestion_stock.db.backup

# OU utiliser fonction backup intégrée (Admin → Sauvegarde)
```

## 📞 Support technique

Si problème persiste:

1. **Consulter logs**: `logs/app.log`
2. **Forum support**: https://forum.techpro.tn
3. **Email**: support@techpro.tn
4. **Téléphone**: +216 71 234 567 (9h-17h)

## 📚 Prochaines étapes

Après installation réussie:

1. ✅ Lire **README.md** pour fonctionnalités complètes
2. ✅ Changer mots de passe par défaut
3. ✅ Ajouter vos articles
4. ✅ Ajouter vos clients
5. ✅ Créer première facture
6. ✅ Explorer dashboard et statistiques

## 🎓 Formation

Formation disponible:
- **Vidéos tutoriels**: https://youtube.com/techpro
- **Guide utilisateur PDF**: disponible dans le menu Aide
- **Formation sur site**: Contactez support@techpro.tn

---

**Bonne utilisation! 🚀**

*Développé avec ❤️ en Tunisie 🇹🇳*
