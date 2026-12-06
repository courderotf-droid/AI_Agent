from colorama import init, Fore, Style
import ai_agent.display.gestion_erreurs as erreurs

#Définitions
formatage_message_arret = Fore.LIGHTBLUE_EX
formatage_message_auto = Style.BRIGHT + Fore.LIGHTBLUE_EX
formatage_roles = Style.DIM
formatage_commandes = Fore.WHITE
formatage_erreurs = Style.DIM + Fore.LIGHTMAGENTA_EX
formatage_avertissements = Style.DIM + Fore.YELLOW

try:
    init(autoreset=True)

    def affichage_demarage():
        from ai_agent.getenv import LLM_ENGINE, LLAMACPP_IP, LLAMACPP_PORT, HISTORIQUE, MODE_TEST
        from itertools import zip_longest

        print()

        ## Config
        logo_conf = {
            "Style": Style.BRIGHT,
            "Fore": Fore.MAGENTA
        }

        version_conf = {
            "Fore": Fore.BLUE
        }

        separator_conf = {
            "Fore": Fore.LIGHTWHITE_EX
        }

        information_conf = {
            "Style": Style.BRIGHT
        }
        #

        reset = Style.RESET_ALL

        adresse_moteur = (
            f"http://{LLAMACPP_IP}:{LLAMACPP_PORT}"
            if LLM_ENGINE == "llama.cpp"
            else "http://localhost:1234"
        )

        logo = r"""
        _    ___       _                    _
       / \  |_ _|     / \   __ _  ___ _ __ | |_
      / _ \  | |     / _ \ / _` |/ _ \ '_ \| __|
     / ___ \ | |    / ___ \ (_| |  __/ | | | |_
    /_/   \_\___|  /_/   \_\__, |\___|_| |_|\__|
                           |___/
    """.strip("\n").splitlines()

        version = [
            "  ██      ██████",
            " ███     ██    ██",
            "  ██     ██    ██",
            "  ██     ██    ██",
            "██████ ▄  ██████"
        ]

        informations = {
            "Moteur" : f"{LLM_ENGINE} (adresse: {adresse_moteur})",
            "Interface" :  "Terminal",
            "Historique" : f"{"activé" if HISTORIQUE else "désactivé"}",
            "Mode test" : f"{"activé" if MODE_TEST else "désactivé"}",
        }

        def aligner_informations():
            information_keys = []
            information_values = []

            for key, value in informations.items():
                information_keys.append(key)
                information_values.append(value)

            largeur_cle_info = max(map(len, information_keys))

            informations_alignees = []

            for gauche, droite in zip_longest(information_keys, information_values):
                gauche = f"{gauche:<{largeur_cle_info}}"
                informations_alignees.append(f"{gauche}: {droite}")

            return informations_alignees

        informations_alignees = aligner_informations()

        largeur_logo = max(map(len, logo))
        largeur_version = max(map(len, version))

        for gauche, milieu, droite in zip_longest(
                logo, version, informations_alignees, fillvalue=""
        ):
            gauche = f"{gauche:<{largeur_logo}}"
            milieu = f"{milieu:<{largeur_version + 2}}"

            print(
                f"{logo_conf["Style"]}{logo_conf["Fore"]}{gauche}{reset}"                                        # logo
                f"{" " * 2}{version_conf["Fore"]}{milieu}{reset}"                                                # version
                f"{" " * 2}{(separator_conf["Fore"] + "|") if droite else ""}{reset}"  # separator
                f"{" " * 3}{information_conf["Style"]}{droite}"                        # information
            )

    def print_message_arret(message):
        print(formatage_message_arret + str(message))

    #Messages automatiques
    def print_message_auto(message):
        print(formatage_message_auto + str(message))

    ##

    def print_role(role):
        print(formatage_roles + str(role))

    def input_role(role):
        entree = input(formatage_roles + role)
        return entree

    #Commandes
    def print_c(message):
        print(formatage_commandes + str(message))

    def input_c(question):
        reponse = input(formatage_commandes + question)
        return reponse

    ##

    def print_erreur(erreur):
        print(formatage_erreurs + str(erreur))

    def print_avertissement(avertissement):
        print(formatage_avertissements + str(avertissement))

except Exception as e:

    erreurs.gerer_erreur(e)