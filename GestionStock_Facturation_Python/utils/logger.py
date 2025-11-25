"""
Configuration du système de logging
"""
import logging
import logging.handlers
from config import LOG_FILE, LOG_MAX_SIZE, LOG_BACKUP_COUNT

def setup_logger():
    """Configurer le système de logging"""
    # Créer logger racine
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler fichier rotatif
    file_handler = logging.handlers.RotatingFileHandler(
        LOG_FILE,
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # Handler console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)
    
    # Ajouter handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
