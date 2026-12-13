```

                _    ___       _                    _       ██      ██████
               / \  |_ _|     / \   __ _  ___ _ __ | |     ███     ██    ██
              / _ \  | |     / _ \ / _` |/ _ \ '_ \| __|    ██     ██    ██
             / ___ \ | |    / ___ \ (_| |  __/ | | | |_     ██     ██    ██
            /_/   \_\___|  /_/   \_\__, |\___|_| |_|\__|  ██████ ▄  ██████
                                   |___/
```
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**AI Agent** est un projet encore non abouti pour une plateforme modulaire et évolutive pour l'orchestration d'agents conversationnels intelligents. Le projet intègre des capacités de communication avec des modèles locaux via **Ollama** et **llama.cpp**, une passerelle de messagerie **Telegram**, ainsi qu'un historique d'interactions (**JSON / SQLite**) pour une gestion robuste des données.

---

## 📂 Structure du Projet
```
text
ai_agent/
├── apis/                              ## Modules d'intégration API
│   │
│   ├── lien_telegram.py               # Gestion du bot Telegram
│   ├── llamacpp_api.py                # Interface llama.cpp
│   └── ollama_api.py                  # Interface Ollama
│
├── data/                              ## Fichiers de données de données et de configuration
│   │
│   ├── chat_history.json              # Historique au format JSON
│   ├── prompts.json                   # Configuration des prompts système (non-inclus)
│   └── history.db                     # Historique sous forme de base SQLite (non-inclus)
│
├── cache/                             ## Stockage des fichiers temporaires et données mises en cache
│   │
│   └── history_mode.json              # Dernier mode JSON/SQLite utilisé pour l'historique (non-inclus)
│
├── display/                           ## Gestion des retours console
│   │
│   ├── gestion_erreurs.py             # Gestion centralisée des erreurs
│   └── style_print.py                 # Mise en forme des logs console
│
├── logging/                           ## Gestion et persistance de l'historique et des logs
│   │
│   ├── history_logs.py                # Gestion et persistance de l'historique
│   ├── logger.py                      # Système de journalisation
│   └── logs.log                       # Fichier de logs (non-inclus)
│
├── commands.py                        # Gestionnaire de commandes utilisateur
├── context.py                         # Gestion du contexte conversationnel
├── getenv.py                          # Chargement des variables d'environnement
├── licence.txt                        # Fichier de licence
├── main.py                            # Point d'entrée de l'application
├── vars.py                            # Variables communes et globales
├── requirements.txt                   # Dépendances du projet
└── settings.env                       # Configuration des variables d'environnement (non-inclus)
```
---

## ✨ Fonctionnalités
- **Intégration Locale** : Support des modèles via Ollama et llama.cpp.
- **Passerelle Telegram** : Interaction en temps réel via l'API Telegram.
- **Persistance des interactions** : 
    - Support **SQLite** pour la gestion structurée des conversations.
    - Sauvegarde JSON flexible pour l'historique (`chat_history.json`).
- **Gestion Avancée** : Système de journalisation (`logging/`) et gestion centralisée des exceptions (`gestion_erreurs.py`).
- **Configuration Flexible** : Personnalisation via `settings.env` et `prompts.json`.

---

## ⚙️ Installation & Configuration

### 1. Cloner le dépôt
```
# shell
git clone https://github.com/courderotf-droid/AI_Agent
cd ai_agent
```
### 2. Environnement virtuel
```
# shell
python -m venv .venv

# Activation
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
```
### 3. Installation des dépendances
```
# shell
pip install -r requirements.txt
```
### 4. Configuration complète (Installation Guidée)

#### A. Le fichier `settings.env`
Créez un fichier `settings.env` à la racine avec le contenu suivant :
```
# env

MODE_TEST=False

# Telegram
TELEGRAM=False
TOKEN=
CHAT_ID=

# Choix du moteur
LLM_ENGINE=llama.cpp #ollama

# Ollama
OLLAMA_MODELE=

# llama.cpp
LLAMACPP_IP=
LLAMACPP_PORT=

# Choix du stockage pour l'historique
HISTORY_MODE=json #sqlite
```
*Note : Gardez ce fichier strictement confidentiel.*

#### B. Initialisation des données
Le dossier `data/` doit être prêt. Si l'application ne les génère pas automatiquement, créez les fichiers :
1) **`data/chat_history.json`** : contenu initial `[]`.
2) `cache/history_mode.json`

---

## 🚀 Utilisation
Lancez l'agent via le point d'entrée principal :
```
# shell
python main.py
```
---

## 📄 Licence
Ce projet est sous licence [MIT](licence.txt).