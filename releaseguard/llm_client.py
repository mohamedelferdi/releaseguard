import os


class OfflineRuleClient:
    RISK_KEYWORDS = {
        "credentials": 3,
        "sécurité": 3,
        "cache": 1,
        "pipeline": 1,
        "critique": 2,
    }

    def complete(self, prompt, system=""):
        texte = prompt.lower()
        trouves = [mot for mot in self.RISK_KEYWORDS if mot in texte]
        score = sum(self.RISK_KEYWORDS[mot] for mot in trouves)

        if score >= 4:
            niveau = "ÉLEVÉ"
        elif score >= 2:
            niveau = "MOYEN"
        else:
            niveau = "FAIBLE"

        return (
            f"[Mode hors-ligne] Niveau de risque estimé : {niveau}\n"
            f"Mots-clés détectés : {', '.join(trouves) if trouves else 'aucun'}"
        )


class AnthropicClient:
    def __init__(self, model="claude-sonnet-4-6"):
        self.model = model
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")

    def complete(self, prompt, system=""):
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY non défini.")

        import anthropic

        client = anthropic.Anthropic(api_key=self.api_key)
        response = client.messages.create(
            model=self.model,
            max_tokens=500,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if block.type == "text")


class MistralClient:
    def __init__(self, model="mistral-small-latest"):
        self.model = model
        self.api_key = os.environ.get("MISTRAL_API_KEY")

    def complete(self, prompt, system=""):
        if not self.api_key:
            raise RuntimeError("MISTRAL_API_KEY non défini.")

        import requests

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "messages": messages},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]