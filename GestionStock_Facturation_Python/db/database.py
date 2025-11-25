"""
Service de gestion de la base de données SQLite
"""
import sqlite3
import logging
from datetime import datetime
from pathlib import Path
from config import DATABASE_PATH
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class DatabaseService:
    """Service pour gérer toutes les opérations de base de données"""
    
    @staticmethod
    def initialize_database():
        """Créer la base de données et les tables si elles n'existent pas"""
        try:
            logger.info("Initialisation de la base de données...")
            
            if not DATABASE_PATH.parent.exists():
                DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
            
            conn = sqlite3.connect(str(DATABASE_PATH))
            cursor = conn.cursor()
            
            # Créer toutes les tables
            DatabaseService._create_tables(cursor)
            
            # Insérer données de test
            DatabaseService._insert_default_data(cursor)
            
            conn.commit()
            conn.close()
            
            logger.info("Base de données initialisée avec succès")
            return True
            
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de la base de données : {e}")
            raise
    
    @staticmethod
    def _create_tables(cursor):
        """Créer toutes les tables"""
        
        # Table utilisateurs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                nom TEXT NOT NULL,
                email TEXT,
                actif INTEGER DEFAULT 1,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                date_derniere_connexion DATETIME
            )
        """)
        
        # Table articles
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT UNIQUE NOT NULL,
                designation TEXT NOT NULL,
                category TEXT NOT NULL,
                prix_ht REAL NOT NULL,
                taux_tva REAL NOT NULL,
                stock INTEGER DEFAULT 0,
                stock_mini INTEGER DEFAULT 5,
                code_barres TEXT,
                description TEXT,
                actif INTEGER DEFAULT 1,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                date_modification DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table clients
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                email TEXT,
                telephone TEXT,
                adresse TEXT,
                code_postal TEXT,
                ville TEXT,
                nif TEXT UNIQUE,
                rib TEXT,
                remise_percent REAL DEFAULT 0,
                delai_paiement INTEGER DEFAULT 30,
                actif INTEGER DEFAULT 1,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table factures
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS factures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_facture TEXT UNIQUE NOT NULL,
                client_id INTEGER NOT NULL,
                date_facture DATETIME NOT NULL,
                date_echeance DATETIME NOT NULL,
                montant_ht REAL NOT NULL,
                montant_tva REAL NOT NULL,
                montant_ttc REAL NOT NULL,
                montant_paye REAL DEFAULT 0,
                statut TEXT NOT NULL,
                conditions TEXT,
                notes TEXT,
                utilisateur TEXT,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)
        
        # Table factures_lignes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS factures_lignes (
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
            )
        """)
        
        # Table devis
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS devis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_devis TEXT UNIQUE NOT NULL,
                client_id INTEGER NOT NULL,
                date_devis DATETIME NOT NULL,
                date_validite DATETIME NOT NULL,
                montant_ht REAL NOT NULL,
                montant_tva REAL NOT NULL,
                montant_ttc REAL NOT NULL,
                statut TEXT NOT NULL,
                conditions TEXT,
                notes TEXT,
                utilisateur TEXT,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)
        
        # Table devis_lignes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS devis_lignes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                devis_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL,
                designation TEXT NOT NULL,
                quantite INTEGER NOT NULL,
                prix_unitaire_ht REAL NOT NULL,
                taux_tva REAL NOT NULL,
                montant_ht REAL NOT NULL,
                montant_tva REAL NOT NULL,
                montant_ttc REAL NOT NULL,
                FOREIGN KEY (devis_id) REFERENCES devis(id) ON DELETE CASCADE,
                FOREIGN KEY (article_id) REFERENCES articles(id)
            )
        """)
        
        # Table reglements
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reglements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                facture_id INTEGER NOT NULL,
                date_reglement DATETIME NOT NULL,
                montant REAL NOT NULL,
                mode TEXT NOT NULL,
                numero_reference TEXT,
                notes TEXT,
                utilisateur TEXT,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (facture_id) REFERENCES factures(id)
            )
        """)
        
        # Table mouvements stock
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mouvements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                quantite INTEGER NOT NULL,
                reference_document TEXT,
                notes TEXT,
                utilisateur TEXT,
                date_mouvement DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (article_id) REFERENCES articles(id)
            )
        """)
        
        # Table audit_log
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                table_name TEXT,
                record_id INTEGER,
                utilisateur TEXT NOT NULL,
                date_action DATETIME DEFAULT CURRENT_TIMESTAMP,
                details TEXT
            )
        """)
        
        # Index pour performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_factures_numero ON factures(numero_facture)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_factures_client ON factures(client_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_factures_date ON factures(date_facture)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_clients_code ON clients(code)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_clients_nif ON clients(nif)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_articles_reference ON articles(reference)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_mouvements_article ON mouvements(article_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_audit_date ON audit_log(date_action)")
        
        logger.info("Tables créées avec succès")
    
    @staticmethod
    def _insert_default_data(cursor):
        """Insérer données de test tunisiennes"""
        
        # Vérifier si données existent déjà
        cursor.execute("SELECT COUNT(*) FROM utilisateurs")
        if cursor.fetchone()[0] > 0:
            logger.info("Données de test déjà présentes")
            return
        
        logger.info("Insertion des données de test...")
        
        # Utilisateurs par défaut (mot de passe hashé sera généré par AuthService)
        users = [
            ('admin', 'admin123', 'admin', 'Youssef Ben Ali', 'youssef@techpro.tn', 1),
            ('vendeur', 'vendeur123', 'vendeur', 'Fatima Chaouech', 'fatima@techpro.tn', 1),
            ('ventes', 'ventes123', 'vendeur', 'Mohamed Karim', 'karim@techpro.tn', 1)
        ]
        
        cursor.executemany(
            "INSERT INTO utilisateurs (username, password, role, nom, email, actif) VALUES (?, ?, ?, ?, ?, ?)",
            users
        )
        
        # Clients tunisiens réels
        clients = [
            ('CLI2025-001', 'Arkaan Al Amn', 'contact@arkaan.tn', '71 234 567', 'Avenue Habib Bourguiba', '1000', 'Tunis', '12345678/A/M/000', 'TN59 0001 2345 6789 0123 4567 89', 5.0, 30, 1),
            ('CLI2025-002', 'Société Génie Avancé', 'info@genie-av.tn', '74 456 789', 'Rue de la Liberté', '3000', 'Sfax', '23456789/B/N/001', 'TN59 0002 3456 7890 1234 5678 90', 10.0, 45, 1),
            ('CLI2025-003', 'Electroni-K Distribution', 'ventes@electronik.tn', '71 345 678', 'Zone Industrielle Charguia', '2035', 'Ariana', '34567890/C/P/002', 'TN59 0003 4567 8901 2345 6789 01', 7.5, 30, 1),
            ('CLI2025-004', 'IT Solutions Tunisie', 'contact@itsolutions.tn', '73 567 890', 'Avenue Hédi Chaker', '4000', 'Sousse', '45678901/D/Q/003', 'TN59 0004 5678 9012 3456 7890 12', 12.0, 60, 1),
            ('CLI2025-005', 'Bureau Plus', 'info@bureauplus.tn', '75 678 901', 'Route de Gabès', '3000', 'Sfax', '56789012/E/R/004', 'TN59 0005 6789 0123 4567 8901 23', 8.0, 30, 1),
            ('CLI2025-006', 'Techno Market', 'contact@technomarket.tn', '71 789 012', 'Rue Mongi Slim', '1002', 'Tunis', '67890123/F/S/005', 'TN59 0006 7890 1234 5678 9012 34', 15.0, 30, 1),
            ('CLI2025-007', 'Digital Store', 'ventes@digitalstore.tn', '72 890 123', 'Avenue de Carthage', '2000', 'Le Bardo', '78901234/G/T/006', 'TN59 0007 8901 2345 6789 0123 45', 6.0, 30, 1),
            ('CLI2025-008', 'Informatique Pro', 'contact@infopro.tn', '76 901 234', 'Rue du Lac Léman', '1053', 'Les Berges du Lac', '89012345/H/U/007', 'TN59 0008 9012 3456 7890 1234 56', 9.0, 45, 1),
            ('CLI2025-009', 'Office Equipment', 'info@officeequip.tn', '71 012 345', 'Avenue Mohamed V', '1002', 'Tunis', '90123456/I/V/008', 'TN59 0009 0123 4567 8901 2345 67', 11.0, 30, 1),
            ('CLI2025-010', 'Mega Store Tunisie', 'contact@megastore.tn', '74 123 456', 'Avenue Bourguiba', '3029', 'Sfax', '01234567/J/W/009', 'TN59 0010 1234 5678 9012 3456 78', 13.0, 60, 1)
        ]
        
        cursor.executemany(
            "INSERT INTO clients (code, nom, email, telephone, adresse, code_postal, ville, nif, rib, remise_percent, delai_paiement, actif) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            clients
        )
        
        # Articles avec prix tunisiens réalistes
        articles = [
            ('ART-001', 'Ordinateur Portable ASUS 15"', 'Informatique', 2599.500, 0.19, 15, 5, '3665711023456', 'Intel Core i5, 8GB RAM, 512GB SSD', 1),
            ('ART-002', 'Souris sans fil Logitech', 'Périphériques', 45.900, 0.19, 85, 10, '5099206058356', 'Souris optique sans fil 2.4GHz', 1),
            ('ART-003', 'Clavier USB Standard', 'Périphériques', 32.500, 0.19, 65, 15, '8851256789012', 'Clavier USB AZERTY Français', 1),
            ('ART-004', 'Écran LED 24"', 'Informatique', 599.000, 0.19, 22, 5, '8851789012345', 'Full HD 1920x1080, HDMI', 1),
            ('ART-005', 'Imprimante Laser HP', 'Périphériques', 899.000, 0.19, 12, 3, '8851234567890', 'Laser monochrome, Wi-Fi', 1),
            ('ART-006', 'Disque Dur Externe 1TB', 'Accessoires', 189.900, 0.19, 45, 10, '8851345678901', 'USB 3.0, Portable', 1),
            ('ART-007', 'Casque Audio Bluetooth', 'Accessoires', 129.000, 0.19, 38, 8, '8851456789012', 'Sans fil, réduction de bruit', 1),
            ('ART-008', 'Webcam HD 1080p', 'Périphériques', 169.000, 0.19, 28, 5, '8851567890123', 'Caméra pour visioconférence', 1),
            ('ART-009', 'Chaise de Bureau Ergonomique', 'Mobilier Bureau', 459.000, 0.07, 18, 3, '8851678901234', 'Réglable, avec accoudoirs', 1),
            ('ART-010', 'Bureau Professionnel 140x70', 'Mobilier Bureau', 699.000, 0.07, 9, 2, '8851789012345', 'En bois, avec tiroirs', 1),
            ('ART-011', 'Ramette Papier A4', 'Papeterie', 18.500, 0.19, 150, 50, '8851890123456', '500 feuilles 80g/m²', 1),
            ('ART-012', 'Agrafeuse de Bureau', 'Papeterie', 12.900, 0.19, 95, 20, '8851901234567', 'Métal, capacité 25 feuilles', 1),
            ('ART-013', 'Cartouche d\'encre HP 301', 'Consommables', 89.900, 0.19, 42, 15, '8852012345678', 'Noir, compatible HP', 1),
            ('ART-014', 'Multiprise Parafoudre', 'Électronique', 35.900, 0.19, 55, 10, '8852123456789', '5 prises avec protection', 1),
            ('ART-015', 'Câble HDMI 2m', 'Accessoires', 22.500, 0.19, 78, 20, '8852234567890', 'Haute vitesse, 4K', 1)
        ]
        
        cursor.executemany(
            "INSERT INTO articles (reference, designation, category, prix_ht, taux_tva, stock, stock_mini, code_barres, description, actif) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            articles
        )
        
        logger.info("Données de test insérées avec succès")
    
    @staticmethod
    def execute_query(sql: str, params: tuple = None) -> List[Dict[str, Any]]:
        """
        Exécuter une requête SELECT et retourner les résultats
        Protection contre SQL injection via paramètres bindés
        
        Args:
            sql: Requête SQL avec placeholders (?)
            params: Tuple de paramètres à binder
            
        Returns:
            List[Dict]: Liste des résultats
            
        Raises:
            sqlite3.Error: En cas d'erreur SQL
        """
        conn = None
        try:
            conn = sqlite3.connect(str(DATABASE_PATH))
            conn.row_factory = sqlite3.Row
            
            # Activer les foreign keys
            conn.execute("PRAGMA foreign_keys = ON")
            
            cursor = conn.cursor()
            
            if params:
                # Vérifier que params est bien un tuple ou une liste
                if not isinstance(params, (tuple, list)):
                    raise ValueError("params doit être un tuple ou une liste")
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            rows = cursor.fetchall()
            result = [dict(row) for row in rows]
            
            return result
            
        except sqlite3.Error as e:
            logger.error(f"Erreur SQL : {e}")
            logger.error(f"Requête: {sql}")
            logger.error(f"Params: {params}")
            raise
        except Exception as e:
            logger.error(f"Erreur inattendue lors de l'exécution de la requête : {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    @staticmethod
    def execute_non_query(sql: str, params: tuple = None) -> int:
        """
        Exécuter une requête INSERT/UPDATE/DELETE
        Protection contre SQL injection via paramètres bindés
        
        Args:
            sql: Requête SQL avec placeholders (?)
            params: Tuple de paramètres à binder
            
        Returns:
            int: ID du dernier enregistrement inséré ou nombre de lignes affectées
            
        Raises:
            sqlite3.Error: En cas d'erreur SQL
        """
        conn = None
        try:
            conn = sqlite3.connect(str(DATABASE_PATH))
            
            # Activer les foreign keys
            conn.execute("PRAGMA foreign_keys = ON")
            
            cursor = conn.cursor()
            
            if params:
                # Vérifier que params est bien un tuple ou une liste
                if not isinstance(params, (tuple, list)):
                    raise ValueError("params doit être un tuple ou une liste")
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            
            conn.commit()
            rowcount = cursor.rowcount
            last_id = cursor.lastrowid
            
            return last_id if last_id > 0 else rowcount
            
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Erreur SQL : {e}")
            logger.error(f"Requête: {sql}")
            logger.error(f"Params: {params}")
            raise
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Erreur inattendue lors de l'exécution de la requête : {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    @staticmethod
    def execute_scalar(sql: str, params: tuple = None) -> Any:
        """
        Exécuter une requête retournant une seule valeur
        
        Args:
            sql: Requête SQL avec placeholders (?)
            params: Tuple de paramètres à binder
            
        Returns:
            Any: Valeur du premier champ du premier résultat, ou None
        """
        try:
            result = DatabaseService.execute_query(sql, params)
            if result and len(result) > 0:
                first_row = result[0]
                if first_row:
                    return list(first_row.values())[0]
            return None
            
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête scalaire : {e}")
            raise
    
    @staticmethod
    def execute_many(sql: str, params_list: List[tuple]) -> int:
        """
        Exécuter une requête plusieurs fois avec différents paramètres (batch)
        Utile pour les insertions multiples
        
        Args:
            sql: Requête SQL avec placeholders (?)
            params_list: Liste de tuples de paramètres
            
        Returns:
            int: Nombre total de lignes affectées
            
        Raises:
            sqlite3.Error: En cas d'erreur SQL
        """
        conn = None
        try:
            conn = sqlite3.connect(str(DATABASE_PATH))
            conn.execute("PRAGMA foreign_keys = ON")
            
            cursor = conn.cursor()
            cursor.executemany(sql, params_list)
            conn.commit()
            
            return cursor.rowcount
            
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Erreur SQL batch : {e}")
            logger.error(f"Requête: {sql}")
            raise
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Erreur inattendue lors de l'exécution batch : {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    @staticmethod
    def transaction(operations: List[tuple]) -> bool:
        """
        Exécuter plusieurs opérations dans une transaction
        Tout est annulé si une opération échoue
        
        Args:
            operations: Liste de tuples (sql, params)
            
        Returns:
            bool: True si succès, False sinon
            
        Example:
            operations = [
                ("INSERT INTO table1 VALUES (?, ?)", (val1, val2)),
                ("UPDATE table2 SET col = ? WHERE id = ?", (val, id))
            ]
            DatabaseService.transaction(operations)
        """
        conn = None
        try:
            conn = sqlite3.connect(str(DATABASE_PATH))
            conn.execute("PRAGMA foreign_keys = ON")
            cursor = conn.cursor()
            
            for sql, params in operations:
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
            
            conn.commit()
            logger.info(f"Transaction réussie ({len(operations)} opérations)")
            return True
            
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Erreur transaction : {e}")
            return False
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Erreur inattendue dans transaction : {e}")
            return False
        finally:
            if conn:
                conn.close()
