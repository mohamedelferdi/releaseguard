def chunk_text(text, max_chars=900, overlap=150):
    # On enlève les espaces/retours à la ligne inutiles au début et à la fin
    # du texte, pour ne pas gaspiller de caractères avec du vide.
    text = text.strip()

    # Cas simple : si le texte est déjà plus court que la taille max d'un
    # chunk, pas besoin de découper — on renvoie le texte tel quel, dans
    # une liste à un seul élément (pour garder un type de retour cohérent :
    # la fonction renvoie TOUJOURS une liste, même s'il n'y a qu'un chunk).
    if len(text) <= max_chars:
        return [text]

    # Liste vide qui va accueillir tous les morceaux découpés au fur et à
    # mesure.
    chunks = []

    # `start` représente l'index (la position) où commence le morceau
    # qu'on est en train de découper. On commence au tout début du texte,
    # donc à l'index 0.
    start = 0

    # Boucle "tant que" : on continue à découper tant qu'il reste du texte
    # à traiter, c'est-à-dire tant que `start` n'a pas dépassé la longueur
    # totale du texte.
    while start < len(text):

        # `end` est la position où s'arrête le morceau actuel : on prend
        # `max_chars` caractères à partir de `start`.
        end = start + max_chars

        # `text[start:end]` est une opération de "slicing" en Python :
        # ça extrait la portion du texte entre les positions `start` et
        # `end` (sans dépasser la fin réelle du texte, Python gère ça
        # automatiquement même si `end` dépasse la longueur totale).
        chunk = text[start:end]

        # On enlève les espaces superflus en début/fin de CE morceau
        # précis (utile car le découpage peut tomber en plein milieu
        # d'un espace ou d'un saut de ligne).
        chunks.append(chunk.strip())

        # Condition d'arrêt : si `end` a atteint ou dépassé la fin réelle
        # du texte, ça veut dire qu'on vient de traiter le DERNIER
        # morceau — inutile de continuer la boucle, on sort avec `break`.
        if end >= len(text):
            break

        # Sinon, on prépare le prochain morceau. Au lieu de repartir
        # exactement où le morceau précédent s'est arrêté (`start = end`),
        # on RECULE de `overlap` caractères. C'est ÇA qui crée le
        # chevauchement : les derniers `overlap` caractères du morceau
        # précédent seront aussi les premiers caractères du morceau
        # suivant.
        start = end - overlap

    # On filtre les chunks vides qui auraient pu se glisser dans la liste
    # (par sécurité, ex: si le texte contient des espaces en trop qui
    # deviennent des chunks vides après .strip()), puis on renvoie la
    # liste complète de tous les morceaux.
    return [c for c in chunks if c]


import os
from dataclasses import dataclass, field

# La structure de données pour un chunk, vue ensemble plus tôt.
@dataclass
class Document:
    doc_id: str              # identifiant unique du chunk, ex: "INC-2024-001.md#0"
    source_path: str          # chemin complet du fichier d'origine
    source_type: str          # "incident", "changelog" ou "ticket"
    text: str                  # le texte du chunk
    metadata: dict = field(default_factory=dict)
    # `metadata` est un dictionnaire "bonus" pour stocker des infos
    # secondaires (comme le nom du fichier, le numéro du chunk) sans
    # surcharger les champs principaux. `field(default_factory=dict)`
    # est une astuce obligatoire avec les dataclasses : on ne peut pas
    # écrire directement `metadata: dict = {}` car Python partagerait
    # ALORS le même dictionnaire entre tous les objets Document créés
    # (un piège classique). `default_factory=dict` dit "crée un NOUVEAU
    # dictionnaire vide à chaque fois qu'un Document est créé".


def _infer_source_type(path):
    # BUT : deviner si un fichier est un incident, un changelog ou un
    # ticket, juste en regardant son CHEMIN (le dossier dans lequel il
    # se trouve), sans avoir besoin d'ouvrir le fichier.
    #
    # `path` ressemble à "data/incidents/INC-2024-001.md" — on vérifie
    # simplement si le mot "incidents" apparaît quelque part dans cette
    # chaîne de caractères.
    if "incidents" in path:
        return "incident"
    if "changelogs" in path:
        return "changelog"
    if "tickets" in path:
        return "ticket"
    return "unknown"
    # Le "unknown" est une sécurité : si jamais un fichier .md traîne
    # dans un dossier inattendu, le programme ne plante pas, il classe
    # juste le document comme "type inconnu" plutôt que de lever une
    # erreur.


def load_corpus(data_dir):
    # Liste vide qui va accueillir TOUS les Document de TOUS les
    # fichiers, une fois la fonction terminée.
    documents = []

    # os.walk(data_dir) parcourt data_dir ET tous ses sous-dossiers.
    # À chaque tour de boucle, il donne TROIS informations :
    # - root  : le dossier actuellement visité (ex: "data/incidents")
    # - _     : la liste des sous-dossiers dans root (on ne s'en sert
    #           pas ici, d'où le nom "_" — convention Python pour dire
    #           "cette valeur, je m'en fiche, je ne l'utilise pas")
    # - files : la liste des FICHIERS présents dans root
    for root, _, files in os.walk(data_dir):

        # `sorted(files)` trie les fichiers par ordre alphabétique.
        # Pas obligatoire, mais ça rend le résultat prévisible et
        # reproductible d'une exécution à l'autre (utile pour déboguer
        # et pour que tes tests donnent toujours le même résultat).
        for filename in sorted(files):

            # On ignore tout fichier qui ne finit pas par ".md" — par
            # exemple si jamais un fichier système ou temporaire
            # traînait dans le dossier.
            if not filename.endswith(".md"):
                continue

            # os.path.join assemble proprement un chemin complet à
            # partir du dossier et du nom de fichier, en gérant tout
            # seul les "/" — plus fiable que de coller les chaînes à
            # la main avec un "+".
            full_path = os.path.join(root, filename)

            # On détermine le type de document via la fonction vue
            # juste au-dessus.
            source_type = _infer_source_type(full_path)

            # Ouverture et lecture du fichier. encoding="utf-8" est
            # important : ça garantit que les accents français (é, è,
            # à...) sont lus correctement, sinon Python peut planter ou
            # afficher des caractères bizarres sur certains systèmes.
            with open(full_path, "r", encoding="utf-8") as f:
                raw_text = f.read()
            # Le `with` garantit que le fichier est automatiquement
            # refermé proprement à la fin du bloc, même si une erreur
            # survient pendant la lecture.

            # On découpe ce texte brut en chunks avec la fonction
            # qu'on a déjà écrite et testée.
            chunks = chunk_text(raw_text)

            # Pour chaque chunk obtenu, on crée un objet Document et on
            # l'ajoute à la liste globale.
            # enumerate(chunks) donne à la fois l'INDEX (i = 0, 1, 2...)
            # ET le contenu (chunk) à chaque tour de boucle — pratique
            # pour construire l'identifiant unique du chunk.
            for i, chunk in enumerate(chunks):
                documents.append(
                    Document(
                        doc_id=f"{filename}#{i}",
                        source_path=full_path,
                        source_type=source_type,
                        text=chunk,
                        metadata={"filename": filename, "chunk_index": i},
                    )
                )

    # Une fois TOUS les fichiers et TOUS leurs chunks traités, on
    # renvoie la liste complète.
    return documents

if __name__ == "__main__":
    texte_test = "a" * 2000
    resultat = chunk_text(texte_test, max_chars=900, overlap=150)
    print(len(resultat))
    print(len(resultat[0]))
    print(len(resultat[-1]))

    print("---")

    docs = load_corpus("data")
    print(f"Nombre total de chunks : {len(docs)}")
    for doc in docs[:3]:
        print(doc.doc_id, "-", doc.source_type)