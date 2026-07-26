from retriever import TfidfRetriever
from ingestion import load_corpus
from llm_client import OfflineRuleClient
from agents import ReleaseOrchestrator

docs = load_corpus("../data")
retriever = TfidfRetriever()
retriever.fit(docs)

llm = OfflineRuleClient()
orchestrator = ReleaseOrchestrator(retriever, llm)

report = orchestrator.generate_report("Mise à jour Jenkins qui pourrait ralentir le pipeline")

print("Corrélation :", report.correlation_summary)
print("---")
print("Risque :", report.risk_assessment)