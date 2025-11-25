# 📦 Gestion Stock & Facturation pour PME Tunisiennes

Application desktop Python complète pour la gestion de stock et facturation conforme à la législation tunisienne.

## ✨ Fonctionnalités

### 🔐 Authentification et Sécurité
- Système d'authentification sécurisé (SHA256 + salt)
- Gestion des rôles (Admin, Vendeur)
- Session timeout (30 minutes)
- Audit log complet de toutes les actions

### 📦 Gestion des Articles
- CRUD complet (Créer, Lire, Mettre à jour, Supprimer)
- Catégories personnalisables
- Gestion TVA tunisienne (19%, 7%, 0%)
- Prix HT/TTC automatiques
- Alertes stock minimum
- Codes-barres
- 15 articles pré-chargés

### 👥 Gestion des Clients
- CRUD complet
- N.I.F. tunisien (validation)
- R.I.B. bancaire
- Remises personnalisées
- Délais de paiement
- 10 clients tunisiens pré-chargés

### 📄 Gestion des Factures
- Numérotation automatique (FA2025-00001)
- Génération PDF conforme loi tunisienne
- Calculs TVA par taux
- Statuts : Brouillon, Validée, Payée, En retard
- Date d'échéance automatique
- Conditions de paiement

### 💰 Autres Modules
- Devis (à développer)
- Règlements (à développer)
- Mouvements de stock
- Tableau de bord avec statistiques
- Gestion des utilisateurs (admin uniquement)

## 🚀 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation des dépendances

```bash
cd GestionStock_Facturation_Python
pip install -r requirements.txt
```

### Lancement de l'application

```bash
python main.py
```

## 👤 Comptes de test

| Utilisateur | Mot de passe | Rôle |
|------------|--------------|------|
| admin | admin123 | Administrateur |
| vendeur | vendeur123 | Vendeur |
| ventes | ventes123 | Vendeur |

## 📋 Structure du projet

```
GestionStock_Facturation_Python/
├── main.py                          # Point d'entrée
├── config.py                        # Configuration globale
├── requirements.txt                 # Dépendances Python
├── db/
│   ├── database.py                  # Service base de données SQLite
│   ├── models.py                    # Modèles de données
│   └── gestion_stock.db            # Base de données (auto-créée)
├── ui/
│   ├── login_form.py                # Formulaire de connexion
│   ├── main_form.py                 # Formulaire principal
│   ├── dashboard_form.py            # Tableau de bord
│   ├── articles_form.py             # Gestion articles
│   ├── clients_form.py              # Gestion clients
│   ├── factures_form.py             # Gestion factures
│   ├── dialogs/
│   │   ├── article_dialog.py        # Dialogue ajout/modif article
│   │   ├── client_dialog.py         # Dialogue ajout/modif client
│   │   └── facture_dialog.py        # Dialogue ajout/modif facture
│   └── widgets/
│       └── design_system.py         # Système de design cohérent
├── services/
│   ├── auth_service.py              # Authentification
│   ├── facturation_service.py       # Calculs factures
│   ├── pdf_service.py               # Génération PDF
│   ├── stock_service.py             # Gestion stock
│   └── audit_service.py             # Audit et traçabilité
├── utils/
│   ├── logger.py                    # Configuration logging
│   └── helpers.py                   # Fonctions utilitaires
├── logs/                            # Logs de l'application
├── backups/                         # Sauvegardes automatiques
└── factures/                        # PDF des factures générées
```

## 🇹🇳 Conformité Tunisienne

### TVA
- **19%** : Taux standard
- **7%** : Taux réduit
- **0%** : Exempté

### Documents légaux
- Numéro N.I.F. (8 chiffres + lettres)
- R.I.B. bancaire tunisien
- Factures conformes aux exigences légales

### Données pré-chargées
- 10 clients tunisiens (Tunis, Sfax, Sousse, etc.)
- 15 articles avec prix en TND
- Adresses et téléphones tunisiens

## 🎨 Design System

Application utilisant les couleurs Microsoft Fluent Design :
- **Primary** : #0078D4 (Bleu)
- **Success** : #107C10 (Vert)
- **Error** : #E81123 (Rouge)
- **Warning** : #FFB900 (Jaune)

## 📊 Technologies utilisées

- **Framework GUI** : PyQt6
- **Base de données** : SQLite3
- **PDF** : ReportLab
- **Excel** : openpyxl, pandas
- **Sécurité** : hashlib (SHA256)
- **Backup** : APScheduler
- **Logs** : logging (Python standard)

## 🔒 Sécurité

- Mots de passe hashés (SHA256 + salt 32 bytes)
- Session timeout configurable
- Audit log de toutes les actions
- Permissions basées sur les rôles

## 📝 Logs et Audit

Tous les logs sont enregistrés dans `logs/app.log` :
- Connexions (réussies/échouées)
- Créations/modifications/suppressions
- Impressions de documents
- Exports
- Erreurs système

## ✨ Nouveautés Version 2.0 (Améliorée)

### 🔒 Sécurité Renforcée
- ✅ Protection contre brute force (max 5 tentatives)
- ✅ Verrouillage de compte temporaire (15 min)
- ✅ Protection SQL injection complète
- ✅ Validation robuste des données tunisiennes
- ✅ Politique de mot de passe stricte

### 🛠️ Améliorations Techniques
- ✅ Module de validation complet (NIF, RIB, Email, Tel)
- ✅ Gestionnaire d'erreurs centralisé
- ✅ Tests unitaires avec coverage
- ✅ Transactions atomiques
- ✅ Logging amélioré

### 📚 Documentation
- ✅ Documentation technique complète
- ✅ Changelog détaillé
- ✅ Guide de contribution
- ✅ Architecture documentée

👉 **Voir [CHANGELOG.md](CHANGELOG.md) pour détails complets**

## 🎯 Fonctionnalités à venir

- [ ] Module Devis complet
- [ ] Module Règlements complet
- [ ] Module Stock avancé
- [ ] Rapports TVA DTVA (Excel)
- [ ] Backup automatique quotidien
- [ ] Support multilingue (FR/AR)
- [ ] Graphiques Dashboard (matplotlib)
- [ ] Export Excel avancé
- [ ] Import articles CSV
- [ ] Statistiques avancées

## 📦 Compilation en .exe

Pour créer un exécutable Windows autonome :

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=logo.ico main.py
```

Le fichier .exe sera généré dans le dossier `dist/`

## 🐛 Résolution de problèmes

### La base de données ne se crée pas
- Vérifiez les permissions du dossier `db/`
- Consultez les logs dans `logs/app.log`

### L'application ne se lance pas
- Vérifiez que toutes les dépendances sont installées
- Exécutez `pip install -r requirements.txt`

### Erreur de génération PDF
- Vérifiez que le dossier `factures/` existe
- Installez ReportLab : `pip install reportlab`

## 📚 Documentation

- **[README.md](README.md)** - Guide de démarrage rapide
- **[TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md)** - Documentation technique complète
- **[CHANGELOG.md](CHANGELOG.md)** - Historique des modifications
- **Logs** : `logs/app.log` - Tous les événements de l'application

## 📞 Support

Pour toute question ou problème :
- Consultez les logs : `logs/app.log`
- Vérifiez la [documentation technique](TECHNICAL_DOCUMENTATION.md)
- Consultez le [CHANGELOG](CHANGELOG.md)
- Contactez le développeur : contact@techpro.tn

## 📄 Licence

Application développée pour les PME tunisiennes.
Tous droits réservés © 2025

## 🙏 Remerciements

Application développée avec ❤️ pour faciliter la gestion commerciale des PME tunisiennes.

---

**Version** : 1.0.0  
**Date** : Janvier 2025  
**Python** : 3.8+  
**Framework** : PyQt6  
**Base de données** : SQLite3
