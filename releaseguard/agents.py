from dataclasses import dataclass


@dataclass
class ReleaseReport:
    # Structure qui regroupe TOUT le résultat final d'une analyse, pour
    # ne pas avoir à faire circuler 4 variables séparées entre les
    # fonctions — un seul objet propre à la place.
    query: str                    # la question posée au départ
    retrieved_context: list        # les chunks retrouvés par le retriever
    correlation_summary: str      # le résumé produit par AnalystAgent
    risk_assessment: str          # le verdict produit par RiskAgent


class AnalystAgent:
    # Prompt système : les instructions FIXES données au LLM à chaque
    # appel, qui définissent son rôle. On les sépare du contenu variable
    # (la question posée à chaque fois) pour plus de clarté.
    SYSTEM_PROMPT = (
        "Tu es un assistant qui corrèle un changement à venir avec "
        "l'historique d'incidents et de changelogs. Résume en 2-3 "
        "phrases les liens pertinents, sans inventer d'information "
        "absente du contexte fourni."
    )

    def __init__(self, retriever, llm):
        # On stocke les deux dépendances dont cet agent a besoin pour
        # fonctionner : un retriever (pour chercher) et un llm (pour
        # générer du texte). On les reçoit de l'extérieur (plutôt que
        # de les créer nous-mêmes ici) — ça s'appelle l'injection de
        # dépendances, et ça permet de changer facilement de retriever
        # ou de LLM sans toucher au code de cette classe.
        self.retriever = retriever
        self.llm = llm

    def analyze(self, change_description, top_k=4):
        # Étape 1 : chercher les chunks pertinents via le retriever
        # qu'on a déjà construit et testé.
        results = self.retriever.query(change_description, top_k=top_k)

        # Étape 2 : assembler ces chunks en un seul bloc de texte
        # lisible, qu'on va donner au LLM comme "preuves" sur
        # lesquelles baser sa réponse.
        context_block = "\n\n".join(
            f"[{r.document.source_type}] {r.document.text}" for r in results
        )

        # Étape 3 : construire le prompt complet envoyé au LLM,
        # combinant la question et le contexte trouvé.
        prompt = (
            f"Changement à venir : {change_description}\n\n"
            f"Contexte historique : {context_block if context_block else 'Aucun'}\n\n"
            "Résume les liens pertinents."
        )

        # Étape 4 : appeler le LLM (ou le mode hors-ligne) pour obtenir
        # la réponse générée.
        summary = self.llm.complete(prompt, system=self.SYSTEM_PROMPT)

        # On renvoie à la fois le résumé ET les résultats bruts trouvés
        # (le RiskAgent aura besoin des deux).
        return summary, results


class RiskAgent:
    SYSTEM_PROMPT = (
        "Tu es un assistant qui évalue le niveau de risque (FAIBLE, "
        "MOYEN, ÉLEVÉ) d'un changement, à partir du contexte fourni, "
        "et proposes une recommandation concrète."
    )

    def __init__(self, llm):
        self.llm = llm

    def assess(self, change_description, correlation_summary):
        prompt = (
            f"Changement : {change_description}\n\n"
            f"Corrélation avec l'historique : {correlation_summary}\n\n"
            "Donne le niveau de risque et une recommandation."
        )
        return self.llm.complete(prompt, system=self.SYSTEM_PROMPT)


class ReleaseOrchestrator:
    # Cette classe ne fait rien de "métier" elle-même — son seul rôle
    # est d'ENCHAÎNER les deux agents dans le bon ordre. C'est ce qu'on
    # appelle un orchestrateur : il coordonne, il ne calcule pas.
    def __init__(self, retriever, llm):
        self.analyst = AnalystAgent(retriever, llm)
        self.risk_agent = RiskAgent(llm)

    def generate_report(self, change_description):
        # D'abord l'analyse de corrélation...
        summary, context = self.analyst.analyze(change_description)
        # ...puis, avec ce résultat, l'évaluation du risque.
        risk = self.risk_agent.assess(change_description, summary)

        # On regroupe tout dans l'objet ReleaseReport défini plus haut.
        return ReleaseReport(
            query=change_description,
            retrieved_context=context,
            correlation_summary=summary,
            risk_assessment=risk,
        )