# Benchmark — Comparaison des backends LLM

## Méthodologie
Même question posée aux trois backends via `ReleaseOrchestrator` :
"Mise à jour Jenkins qui pourrait ralentir le pipeline"

## Résultats

| Backend | Temps de réponse | Qualité du raisonnement |
|---|---|---|
| Hors-ligne (règles) | ~0.00s | Détection de mots-clés bruts, aucune synthèse contextuelle |
| Mistral (mistral-small-latest) | ~5.7s | Corrélation explicite avec les incidents sources (cite INC-2024-001, INC-2024-002), niveau de risque nuancé (MOYEN, justifié), recommandations concrètes et actionnables |
| Anthropic (Claude) | Non testé en conditions réelles | Code implémenté et fonctionnel (`AnthropicClient`), non exécuté faute de budget API disponible à ce stade |

## Observations

- Le mode hors-ligne valide l'architecture du pipeline (bout en bout,
  sans dépendance externe) mais ne produit aucun vrai raisonnement —
  c'est un fallback de démonstration, pas une solution de production.
- Mistral démontre la valeur du RAG : le contexte retrouvé par le
  retriever (les chunks pertinents) est correctement synthétisé et cité
  nommément, avec des recommandations qui vont au-delà d'un simple
  résumé (plan de rollback, secret manager, Configuration as Code).
- Le coût en latence (~5.7s pour 2 agents chaînés) serait un facteur à
  considérer pour une intégration dans un pipeline CI/CD nécessitant une
  réponse rapide — piste d'optimisation : paralléliser les deux appels
  agents quand c'est possible, ou utiliser un modèle plus petit/rapide
  pour un premier filtrage.