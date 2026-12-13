import json
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

import ai_agent.logging.logger as log
import ai_agent.display.style_print as sp

# ==========================================
# CONFIGURATION
# ==========================================

from ai_agent.getenv import dossier_actuel, HISTORY_MODE

DATA_DIR = Path(dossier_actuel) / "data"
CACHE_DIR = Path(dossier_actuel) / "cache"
JSON_FILE = DATA_DIR / "chat_history.json"
DB_FILE = DATA_DIR / "history.db"
MODE_CACHE_FILE = CACHE_DIR / "history_mode.json"
AUTO_MIGRATE = True


# ==========================================
# 1. FORMAT DE DONNÉES UNIFIÉ & ABSTRACTION
# ==========================================

def normaliser_message(msg: Dict[str, Any]) -> Dict[str, str]:
    """Uniformise les clés entre les formats JSON et SQLite."""
    date_val = (
        msg.get("date")
        or msg.get("heure")
        or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    contenu_val = msg.get("message") or msg.get("contenu") or ""
    role_val = msg.get("role") or "user"

    return {
        "date": str(date_val),
        "role": str(role_val),
        "message": str(contenu_val),
    }


# ==========================================
# 2. COMPOSANTS DE STOCKAGE
# ==========================================

class JSONStorage:
    def __init__(self, filepath: Path = JSON_FILE):
        self.filepath = Path(filepath)

    def lire(self) -> List[Dict[str, str]]:
        try:
            with self.filepath.open("r", encoding="utf-8") as fichier:
                data = json.load(fichier)
                if isinstance(data, list):
                    return [
                        normaliser_message(item)
                        for item in data
                        if isinstance(item, dict)
                    ]
                return []
        except FileNotFoundError:
            return []
        except (json.JSONDecodeError, OSError) as e:
            error = f"[JSON] Erreur de lecture : {e}"
            log.log_error(error)
            sp.print_erreur(error)
            return []

    def ecrire_tout(self, conversation: List[Dict[str, str]]) -> None:
        try:
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            with self.filepath.open("w", encoding="utf-8") as fichier:
                json.dump(conversation, fichier, indent=4, ensure_ascii=False)
        except (OSError, TypeError, ValueError) as e:
            error = f"[JSON] Erreur lors de l'écriture : {e}"
            log.log_error(error)
            sp.print_erreur(error)

    def logger_message(
        self, message: str, role: str, date: Optional[str] = None
    ) -> None:
        historique = self.lire()
        nouveau_msg = normaliser_message({
            "date": date or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "role": role,
            "message": message,
        })
        historique.append(nouveau_msg)
        self.ecrire_tout(historique)

    def vider_historique(self) -> None:
        self.ecrire_tout([])


class SQLiteStorage:
    def __init__(self, db_path: Path = DB_FILE):
        self.db_path = Path(db_path)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with closing(self._get_connection()) as conn:
                with conn:
                    conn.execute("""
                        CREATE TABLE IF NOT EXISTS conversation (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            date DATETIME NOT NULL,
                            role VARCHAR NOT NULL,
                            contenu VARCHAR NOT NULL
                        )
                    """)
        except sqlite3.Error as e:
            error = f"[SQLite] Erreur d'initialisation : {e}"
            log.log_error(error)
            sp.print_erreur(error)
            raise

    def lire(self) -> List[Dict[str, str]]:
        try:
            with closing(self._get_connection()) as conn:
                cursor = conn.execute(
                    "SELECT date, role, contenu FROM conversation ORDER BY id ASC"
                )
                return [
                    normaliser_message({
                        "date": row[0],
                        "role": row[1],
                        "contenu": row[2],
                    })
                    for row in cursor.fetchall()
                ]
        except sqlite3.Error as e:
            error = f"[SQLite] Erreur de lecture : {e}"
            log.log_error(error)
            sp.print_erreur(error)
            return []

    def logger_message(
        self, message: str, role: str, date: Optional[str] = None
    ) -> None:
        try:
            date_str = date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with closing(self._get_connection()) as conn:
                with conn:
                    conn.execute(
                        "INSERT INTO conversation (date, role, contenu) VALUES (?, ?, ?)",
                        (date_str, role, message),
                    )
        except sqlite3.Error as e:
            error = f"[SQLite] Erreur d'écriture : {e}"
            log.log_error(error)
            sp.print_erreur(error)

    def vider_historique(self) -> None:
        try:
            with closing(self._get_connection()) as conn:
                with conn:
                    conn.execute("DELETE FROM conversation")
        except sqlite3.Error as e:
            error = f"[SQLite] Erreur d'effacement : {e}"
            log.log_error(error)
            sp.print_erreur(error)


# ==========================================
# 3. SYNCHRONISATION DES STOCKAGES
# ==========================================

class DataMigrator:
    @staticmethod
    def _cle(message: Dict[str, str]) -> Tuple[str, str, str]:
        return message["date"], message["role"], message["message"]

    @staticmethod
    def migrer(source, destination) -> int:
        """Ajoute à destination les occurrences absentes de source."""
        donnees_source = source.lire()
        donnees_dest = destination.lire()

        # Counter conserve aussi le nombre d'occurrences de messages identiques.
        occurrences_dest = Counter(
            DataMigrator._cle(message) for message in donnees_dest
        )
        occurrences_source = Counter()
        migres = 0

        for message in donnees_source:
            cle = DataMigrator._cle(message)
            occurrences_source[cle] += 1

            if occurrences_source[cle] > occurrences_dest[cle]:
                destination.logger_message(
                    message=message["message"],
                    role=message["role"],
                    date=message["date"],
                )
                occurrences_dest[cle] += 1
                migres += 1

        if migres:
            log.log_info(f"[Migration] {migres} message(s) migré(s) à l'historique.", "system")

        return migres

    @staticmethod
    def synchroniser(json_backend, sqlite_backend) -> int:
        """Fusionne les deux historiques dans les deux stockages."""
        total = DataMigrator.migrer(json_backend, sqlite_backend)
        total += DataMigrator.migrer(sqlite_backend, json_backend)
        return total


# ==========================================
# 4. ROUTEUR AVEC CACHE DU DERNIER MODE
# ==========================================

class HistoryRouter:
    def __init__(self):
        self.json_backend = JSONStorage(JSON_FILE)
        self.sqlite_backend = SQLiteStorage(DB_FILE)
        self._mode = self._charger_mode()

        if AUTO_MIGRATE:
            DataMigrator.synchroniser(
                self.json_backend,
                self.sqlite_backend,
            )

        # Initialise le cache si celui-ci n'existait pas ou était invalide.
        self._sauvegarder_mode(self._mode)

    @property
    def mode(self) -> str:
        return self._mode

    def _charger_mode(self) -> str:
        """Priorité au dernier mode enregistré, puis à HISTORY_MODE."""
        try:
            with MODE_CACHE_FILE.open("r", encoding="utf-8") as fichier:
                mode = json.load(fichier).get("mode", "").lower()
                if mode in ("json", "sqlite"):
                    return mode
        except (FileNotFoundError, json.JSONDecodeError, OSError, AttributeError):
            pass

        mode_config = str(HISTORY_MODE).lower()
        return mode_config if mode_config in ("json", "sqlite") else "sqlite"

    def _sauvegarder_mode(self, mode: str) -> None:
        """Enregistre le dernier mode utilisé de façon persistante."""
        try:
            MODE_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            fichier_temp = MODE_CACHE_FILE.with_suffix(".tmp")
            with fichier_temp.open("w", encoding="utf-8") as fichier:
                json.dump({"mode": mode}, fichier, indent=4)
            fichier_temp.replace(MODE_CACHE_FILE)
        except OSError as e:
            print(f"[Historique] Erreur d'enregistrement du mode : {e}")

    def set_mode(self, nouveau_mode: str, migrer: Optional[bool] = None) -> None:
        """Change le backend actif, synchronise les données si demandé et mémorise le mode."""
        nouveau_mode = nouveau_mode.lower()
        if nouveau_mode not in ("json", "sqlite"):
            raise ValueError("Le mode doit être 'json' ou 'sqlite'.")

        do_migrate = AUTO_MIGRATE if migrer is None else migrer

        if do_migrate:
            DataMigrator.synchroniser(
                self.json_backend,
                self.sqlite_backend,
            )

        self._mode = nouveau_mode
        self._sauvegarder_mode(self._mode)

    @property
    def backend_actuel(self):
        return self.json_backend if self._mode == "json" else self.sqlite_backend

    # --- API publique du routeur ---

    def logger_message(self, message: str, role: str) -> None:
        self.backend_actuel.logger_message(message, role)

    def lire(self) -> List[Dict[str, str]]:
        return self.backend_actuel.lire()

    def vider_historique(self) -> None:
        self.backend_actuel.vider_historique()