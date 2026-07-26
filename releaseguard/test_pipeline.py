from ingestion import load_corpus, chunk_text
from retriever import TfidfRetriever
from llm_client import OfflineRuleClient
from agents import ReleaseOrchestrator


def test_chunking_respecte_la_taille_max():
    # On construit volontairement un texte long et répétitif, pour
    # forcer un découpage et vérifier que chaque morceau respecte bien
    # la limite fixée.
    texte_long = "mot " * 1000
    chunks = chunk_text(texte_long, max_chars=900, overlap=150)

    # assert : vérifie qu'une condition est vraie. Si elle est fausse,
    # pytest arrête le test et signale un échec avec le détail. C'est
    # le mécanisme central de tout test automatisé.
    assert all(len(c) <= 900 for c in chunks)
    assert len(chunks) > 1


def test_corpus_contient_les_trois_types():
    docs = load_corpus("../data")
    assert len(docs) > 0

    types_trouves = {d.source_type for d in docs}
    assert types_trouves == {"incident", "changelog", "ticket"}


def test_retriever_distingue_deux_sujets_differents():
    docs = load_corpus("../data")
    retriever = TfidfRetriever()
    retriever.fit(docs)

    resultats_jenkins = retriever.query("mise à jour Jenkins cache pipeline")
    resultats_ansible = retriever.query("fuite credentials Ansible sécurité")

    # On vérifie que le MEILLEUR résultat de chaque requête vient bien
    # du bon fichier — c'est le test qui prouve que la recherche
    # discrimine vraiment, pas juste "renvoie quelque chose".
    assert "089" in resultats_jenkins[0].document.doc_id or "001" in resultats_jenkins[0].document.doc_id
    assert "002" in resultats_ansible[0].document.doc_id


def test_orchestrator_produit_un_rapport_complet():
    docs = load_corpus("../data")
    retriever = TfidfRetriever()
    retriever.fit(docs)

    orchestrator = ReleaseOrchestrator(retriever, OfflineRuleClient())
    report = orchestrator.generate_report("Migration de schéma risquée")

    # On vérifie que chaque champ du rapport est bien rempli (pas vide),
    # sans se soucier du contenu exact — un test unitaire vérifie la
    # STRUCTURE et le comportement général, pas le contenu précis d'une
    # réponse générée (qui peut varier).
    assert report.correlation_summary
    assert report.risk_assessment
    assert len(report.retrieved_context) > 0