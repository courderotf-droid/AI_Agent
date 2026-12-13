from pathlib import Path
from dotenv import load_dotenv
import os
from ai_agent.display import style_print as sp
import ai_agent.logging.logger as log

try:
    def erreur(message):
        sp.print_erreur(f"Erreur: {message}")
        log.erreur(message)

    dossier_actuel = Path(__file__).parent
    load_dotenv(dossier_actuel / "settings.env")

    MODE_TEST = os.getenv('MODE_TEST', 'False') == 'True'
    TELEGRAM = os.getenv('TELEGRAM', 'False') == 'True'
    HISTORIQUE = os.getenv('HISTORIQUE', 'False') == 'True'
    LLM_ENGINE = os.getenv('LLM_ENGINE')
    HISTORY_MODE = os.getenv('HISTORY_MODE')

    if LLM_ENGINE == 'ollama':
        OLLAMA_MODELE = os.getenv('OLLAMA_MODELE')
    elif LLM_ENGINE == 'llama.cpp':
        LLAMACPP_IP = os.getenv('LLAMACPP_IP')
        LLAMACPP_PORT = os.getenv('LLAMACPP_PORT')

except FileNotFoundError:
    erreur("Avertissement: fichier settings.env introuvable ou invalide")