# ReleaseGuard

**AI-powered release risk analysis — multi-agent RAG pipeline integrated into DevOps workflows.**

ReleaseGuard analyzes an incoming change (deployment, config update, dependency bump) against a corpus of historical incidents, changelogs, and tickets. It returns a correlation summary and a risk assessment (LOW / MEDIUM / HIGH) with actionable recommendations.

---

## Architecture

```
Change description
       |
       v
+---------------------------------------------+
|           ReleaseOrchestrator               |
|                                             |
|  +--------------------------------------+   |
|  |          AnalystAgent                |   |
|  |  1. TF-IDF retriever -> top-k chunks |   |
|  |  2. LLM correlation summary          |   |
|  +------------------+-------------------+   |
|                     | summary + context     |
|  +------------------v-------------------+   |
|  |            RiskAgent                 |   |
|  |  3. LLM risk level + recommendation  |   |
|  +--------------------------------------+   |
+---------------------------------------------+
       |
       v
  ReleaseReport (query, context, summary, risk)
```

### Components

| Module | Role |
|--------|------|
| `ingestion.py` | Loads and chunks markdown files from `data/` (incidents, changelogs, tickets) |
| `retriever.py` | TF-IDF retriever with cosine similarity and bigram support |
| `agents.py` | `AnalystAgent`, `RiskAgent`, `ReleaseOrchestrator` |
| `llm_client.py` | Pluggable LLM backends: Anthropic (Claude), Mistral, offline rule-based fallback |
| `cli.py` | CLI with automatic backend selection from environment variables |

---

## Quick Start

```bash
git clone https://github.com/mohamedelferdi/releaseguard.git
cd releaseguard
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Offline mode (no API key needed)
cd releaseguard
python cli.py --query "Jenkins update that might slow down the pipeline"

# With Mistral
MISTRAL_API_KEY=your_key python cli.py --query "Jenkins update"

# With Anthropic Claude
ANTHROPIC_API_KEY=your_key python cli.py --query "Jenkins update"
```

### Example output

```
[12 chunks indexed -- backend: MistralClient]

============================================================
RELEASE REPORT
============================================================

Change: Jenkins update that might slow down the pipeline

Correlation:
Directly related to INC-2024-002 (credential leak in Ansible logs) and
INC-2024-089 (pipeline slowdown after Jenkins upgrade). Changelog v2.1
documents a 40% latency increase on heavy jobs after a similar update.

Risk:
MEDIUM -- The Jenkins version jump matches a known incident pattern.
Recommendation: run the update on staging first, monitor job durations
for 24h before promoting to production. Consider pinning the version
in your Jenkinsfile.
```

---

## Tests

```bash
cd releaseguard
python -m pytest test_agents.py test_retriever.py test_pipeline.py -v
```

---

## LLM Backend Benchmark

Same query sent to all three backends: *"Jenkins update that might slow down the pipeline"*

| Backend | Response time | Reasoning quality |
|---------|--------------|-------------------|
| Offline (rules) | ~0.00s | Keyword detection only, no contextual synthesis |
| Mistral (mistral-small-latest) | ~5.7s | Explicit correlation with named incidents, nuanced risk level, actionable rollback plan |
| Anthropic Claude | Implemented | Full implementation in `AnthropicClient`, not benchmarked (API budget) |

The TF-IDF RAG retriever correctly surfaces relevant chunks that the LLM synthesizes -- validating the RAG approach over pure keyword matching.

---

## Tech Stack

- **Python 3** -- agents, retriever, ingestion, CLI
- **scikit-learn** -- TF-IDF vectorization, cosine similarity
- **Anthropic SDK** -- Claude integration
- **Mistral API** -- Mistral integration
- **pytest** -- test suite

---

## Author

**Mohamed El Ferdi** | [github.com/mohamedelferdi](https://github.com/mohamedelferdi) | Apprenti Ingenieur DevOps/DevSecOps & IA | EFREI Paris
