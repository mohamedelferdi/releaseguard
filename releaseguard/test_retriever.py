from retriever import TfidfRetriever
from ingestion import load_corpus

docs = load_corpus("../data")
print(f"Nombre de documents chargés : {len(docs)}")

retriever = TfidfRetriever()
retriever.fit(docs)

resultats = retriever.query("mise à jour Jenkins qui ralentit le pipeline")
for r in resultats:
    print(f"{r.document.doc_id} — score={r.score:.2f}")

resultats2 = retriever.query("fuite de mot de passe dans les logs Ansible")
for r in resultats2:
    print(f"{r.document.doc_id} — score={r.score:.2f}")