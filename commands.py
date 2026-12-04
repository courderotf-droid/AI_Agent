import ai_agent.logging.logger as log
import display.style_print as sp
import context as ctx
from getenv import TELEGRAM
import vars


def traiter_message(entree):
    log.info("commande utilisateur", "user", entree)
    entree = entree.lower()

    if entree == 'stream':
        if TELEGRAM:
            return ["La fonction streaming n'est pas disponible dans Telegram.", True]  # erreur explicite
        else:
            entree = sp.input_c("System (choisir entre 'yes' et 'no'): ").lower()
            if entree == 'yes':
                vars.streaming = True
                return ["Streaming activé", False]
            elif entree == 'no':
                vars.streaming = False
                return ["Streaming désactivé", False]
            else:
                return ["Commande incorrecte", True]

    else:
        if entree == "reset":
            ctx.define_context([])
            ctx.add_system_prompt()
            return ["Contexte réinitialisé.", False]

        if entree == "context":
            return [str(ctx.get_context()), False]

        if entree == "count":
            return [f"Le contexte contient {ctx.get_n_questions()} questions et {ctx.get_n_reponses()} réponses.",
                    False]

    return False