from retriever import TfidfRetriever
from ingestion import load_corpus
from llm_client import OfflineRuleClient, MistralClient
from agents import ReleaseOrchestrator
import time

docs = load_corpus("../data")
retriever = TfidfRetriever()
retriever.fit(docs)

question = "Mise à jour Jenkins qui pourrait ralentir le pipeline"

clients = {
    "Hors-ligne": OfflineRuleClient(),
    "Mistral": MistralClient(),
}

for nom, client in clients.items():
    print(f"\n===== {nom} =====")
    orchestrator = ReleaseOrchestrator(retriever, client)

    debut = time.time()
    report = orchestrator.generate_report(question)
    duree = time.time() - debut

    print(f"Temps de réponse : {duree:.2f}s")
    print(f"Corrélation : {report.correlation_summary}")
    print(f"Risque : {report.risk_assessment}")