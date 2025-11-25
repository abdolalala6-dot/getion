"""
Script de migration pour ajouter la table fournisseurs et autres améliorations
"""
import sqlite3
import logging
from config import DATABASE_PATH

logger = logging.getLogger(__name__)

def add_fournisseurs_table():
    """Ajouter la table fournisseurs"""
    try:
        conn = sqlite3.connect(str(DATABASE_PATH))
        cursor = conn.cursor()
        
        # Table fournisseurs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fournisseurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                email TEXT,
                telephone TEXT,
                adresse TEXT,
                code_postal TEXT,
                ville TEXT,
                pays TEXT DEFAULT 'Tunisie',
                nif TEXT,
                rib TEXT,
                contact_nom TEXT,
                contact_telephone TEXT,
                delai_livraison INTEGER DEFAULT 7,
                conditions_paiement TEXT,
                actif INTEGER DEFAULT 1,
                date_creation DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Index
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_fournisseurs_code ON fournisseurs(code)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_fournisseurs_nom ON fournisseurs(nom)")
        
        # Données test fournisseurs tunisiens
        fournisseurs = [
            ('FOUR-001', 'Tech Wholesale Tunisia', 'contact@techwholesale.tn', '71 123 456', 'Zone Industrielle Ben Arous', '2013', 'Ben Arous', 'Tunisie', '11223344/A/M/000', 'TN59 1122 3344 5566 7788 9900 11', 'Ahmed Ben Salem', '98 765 432', 7, 'Paiement à 30 jours', 1),
            ('FOUR-002', 'Informatique Distribution', 'ventes@infodist.tn', '74 234 567', 'Avenue Majida Boulila', '3027', 'Sfax', 'Tunisie', '22334455/B/N/001', 'TN59 2233 4455 6677 8899 0011 22', 'Leila Trabelsi', '97 654 321', 5, 'Paiement comptant', 1),
            ('FOUR-003', 'Accessoires Plus', 'info@accessoiresplus.tn', '73 345 678', 'Rue de la République', '4000', 'Sousse', 'Tunisie', '33445566/C/P/002', 'TN59 3344 5566 7788 9900 1122 33', 'Mohamed Karray', '96 543 210', 10, 'Paiement à 45 jours', 1),
            ('FOUR-004', 'Papeterie Centrale', 'contact@papcentrale.tn', '71 456 789', 'Avenue Habib Bourguiba', '1000', 'Tunis', 'Tunisie', '44556677/D/Q/003', 'TN59 4455 6677 8899 0011 2233 44', 'Fatma Mansour', '95 432 109', 3, 'Paiement à 30 jours', 1),
            ('FOUR-005', 'Mobilier Bureau Pro', 'ventes@mobilierbureaupro.tn', '72 567 890', 'Route de Bizerte', '2080', 'Ariana', 'Tunisie', '55667788/E/R/004', 'TN59 5566 7788 9900 1122 3344 55', 'Karim Jaziri', '94 321 098', 14, 'Paiement à 60 jours', 1)
        ]
        
        cursor.executemany("""
            INSERT OR IGNORE INTO fournisseurs 
            (code, nom, email, telephone, adresse, code_postal, ville, pays, nif, rib, 
             contact_nom, contact_telephone, delai_livraison, conditions_paiement, actif)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, fournisseurs)
        
        conn.commit()
        conn.close()
        
        logger.info("Table fournisseurs créée et données insérées avec succès")
        return True
        
    except Exception as e:
        logger.error(f"Erreur lors de la migration fournisseurs : {e}")
        return False

def run_all_migrations():
    """Exécuter toutes les migrations"""
    logger.info("Exécution des migrations...")
    
    add_fournisseurs_table()
    
    logger.info("Toutes les migrations sont terminées")

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    run_all_migrations()
