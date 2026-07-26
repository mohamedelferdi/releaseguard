import argparse
import os

from ingestion import load_corpus
from retriever import TfidfRetriever
from llm_client import OfflineRuleClient, AnthropicClient, MistralClient
from agents import ReleaseOrchestrator


def build_pipeline():
    # os.path.dirname(os.path.abspath(__file__)) : calcule le dossier
    # où SE TROUVE ce fichier cli.py, peu importe d'où on lance la
    # commande. C'est la version "propre" du problème de chemin qu'on
    # a rencontré plusieurs fois ce soir (le "../data" qui dépendait
    # d'où on était placé).
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(script_dir, "..", "data")

    docs = load_corpus(data_dir)

    retriever = TfidfRetriever()
    retriever.fit(docs)

    # Sélection automatique du backend LLM selon les clés disponibles
    # dans l'environnement — priorité Anthropic, puis Mistral, puis
    # hors-ligne si aucune clé n'est trouvée. Ça évite de devoir
    # modifier le code à chaque fois qu'on change de backend : il
    # suffit de changer quelle variable d'environnement est exportée.
    if os.environ.get("ANTHROPIC_API_KEY"):
        llm = AnthropicClient()
    elif os.environ.get("MISTRAL_API_KEY"):
        llm = MistralClient()
    else:
        llm = OfflineRuleClient()

    orchestrator = ReleaseOrchestrator(retriever, llm)
    return orchestrator, len(docs), llm


def main():
    # argparse : librairie standard Python pour gérer les arguments
    # passés en ligne de commande (ce qu'on tape après le nom du
    # script). Ça transforme "python cli.py --query 'texte'" en une
    # vraie interface propre, avec gestion automatique des erreurs
    # (ex: si on oublie --query) et un message d'aide généré tout seul
    # (accessible avec "python cli.py --help").
    parser = argparse.ArgumentParser(description="ReleaseGuard CLI")

    parser.add_argument(
        "--query",
        type=str,
        required=True,   # obligatoire : le script refuse de démarrer sans
        help="Description du changement à analyser",
    )

    args = parser.parse_args()

    orchestrator, n_docs, llm = build_pipeline()
    print(f"[{n_docs} chunks indexés — backend : {type(llm).__name__}]\n")

    report = orchestrator.generate_report(args.query)

    print("=" * 60)
    print("RAPPORT DE RELEASE")
    print("=" * 60)
    print(f"\nChangement : {report.query}\n")
    print(f"Corrélation :\n{report.correlation_summary}\n")
    print(f"Risque :\n{report.risk_assessment}\n")


# Convention Python vue plus tôt : ce bloc ne s'exécute QUE si on lance
# ce fichier directement (python3 cli.py), pas s'il est importé ailleurs.
if __name__ == "__main__":
    main()