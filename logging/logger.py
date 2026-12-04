import logging
import sys
import ai_agent.display.style_print as sp
from ai_agent.getenv import dossier_actuel

def log_info(logger, action, source, *contenu):
    contenu_str = ' '.join(str(c) for c in contenu)
    logger.info(f"action: [{action}] | contenu: \"{contenu_str}\" | source: '{source}'")

def log_warning(logger, warning, source):
    logger.warning(f"{warning} | source: '{source}'")

def log_error(logger, erreur, action=None, source='system'):
    msg = f"{erreur} | action: [{action}] | source: '{source}'" if action else f"{erreur} | source: '{source}'"
    logger.error(msg)

def log_critical(logger, erreur, action=None, source='system'):
    msg = f"{erreur} | action: [{action}] | source: '{source}'" if action else f"{erreur} | source: '{source}'"
    logger.critical(msg)

def setup_logger():
    log_dir = dossier_actuel / 'logs/logs.log'
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Nettoyer les handlers existants pour éviter les doublons
    logger.handlers = []

    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / 'logs.log'
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        formatter = logging.Formatter(
            '%(asctime)s %(levelname)s %(message)s',
            datefmt='%d/%m/%Y %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError as e:
        logger.error(f"Impossible de créer ou d'écrire dans {log_dir}: {e}")

    # Restreindre les loggers bruyants
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)

    return logger

try:
    logger = setup_logger()

except Exception as e:
    # Dernier fallback : basicConfig vers stderr
    try:
        logging.basicConfig(
            level=logging.ERROR,
            format='%(asctime)s %(levelname)s %(message)s',
            datefmt='%d/%m/%Y %H:%M:%S'
        )
        logger = logging.getLogger()
        logger.error(f"Configuration du logger échouée: {e}")

    except Exception as fe:
        sp.formatage_erreurs(f"CRITIQUE ABSOLU: {fe}")
        sp.print_erreur("Arret du programme (logger impossible).")
        sys.exit(1)

# Wrappers sécurisés
def avertissement(avertissement, source='system'):
    log_warning(logger, avertissement, source)

def erreur(erreur, action=None, source='system'):
    log_error(logger, erreur, action, source)

def erreur_critique(erreur, action=None, source='system'):
    log_critical(logger, erreur, action, source)

def info(action, source='system', *contenu):
    log_info(logger, action, source, *contenu)