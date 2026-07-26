from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from dataclasses import dataclass


@dataclass
class RetrievalResult:
    document: object   # l'objet Document trouvé (celui de ingestion.py)
    score: float         # son score de similarité avec la requête (0 à 1)


class TfidfRetriever:
    def __init__(self):
        # On crée l'objet qui va apprendre le vocabulaire du corpus et
        # transformer du texte en vecteurs.
        #
        # ngram_range=(1, 2) : on indexe pas seulement les mots seuls
        # ("cache", "Jenkins"), mais aussi les paires de mots consécutifs
        # ("cache Jenkins"). Pourquoi : des expressions techniques
        # composées ("breaking change", "schema change") ont un sens
        # précis en tant que paire, qu'on perdrait en les regardant mot
        # par mot séparément.
        #
        # lowercase=True : "Jenkins" et "jenkins" sont traités comme le
        # même mot, pour ne pas rater un match à cause de la casse.
        self.vectorizer = TfidfVectorizer(lowercase=True, ngram_range=(1, 2))

        # On garde une copie de la liste de Document originaux, pour
        # pouvoir remonter du "vecteur numéro 5" au vrai Document qu'il
        # représente.
        self.documents = []

        # La matrice qui contiendra tous les vecteurs, une fois fit()
        # appelé. None pour l'instant = "pas encore calculée".
        self.matrix = None

    def fit(self, documents):
        # "fit" = "entraîner" le vectorizer sur TON corpus précis :
        # il apprend quels mots existent, et calcule leur importance
        # relative (IDF) à partir de TES documents. C'est indispensable
        # AVANT de pouvoir transformer quoi que ce soit en vecteur.
        self.documents = documents

        # On extrait juste le texte de chaque Document (le vectorizer
        # ne comprend pas les objets Document, juste des chaînes de
        # caractères brutes).
        corpus = [doc.text for doc in documents]

        # fit_transform fait DEUX choses en une ligne :
        # 1. "fit" : apprend le vocabulaire du corpus
        # 2. "transform" : convertit immédiatement chaque texte du
        #    corpus en vecteur TF-IDF
        # Le résultat est une matrice : une ligne par document, une
        # colonne par mot du vocabulaire.
        self.matrix = self.vectorizer.fit_transform(corpus)

    def query(self, text, top_k=5):
        # top_k : combien de résultats les plus pertinents on veut
        # récupérer (par défaut les 5 meilleurs).

        # Sécurité : si fit() n'a jamais été appelé, impossible de
        # chercher quoi que ce soit — on lève une erreur claire plutôt
        # que de planter avec un message cryptique plus loin.
        if self.matrix is None:
            raise RuntimeError("Il faut appeler fit() avant query().")

        # IMPORTANT : on utilise transform() (pas fit_transform()) ici.
        # On ne veut PAS réapprendre un nouveau vocabulaire à partir de
        # la question — on veut la transformer en utilisant le
        # vocabulaire déjà appris sur le corpus. Sinon, le vecteur de
        # la question et les vecteurs des documents ne seraient pas
        # comparables (ils ne parleraient pas le "même langage" de
        # colonnes).
        query_vector = self.vectorizer.transform([text])

        # cosine_similarity compare le vecteur de la question à TOUS
        # les vecteurs de la matrice d'un coup, et renvoie un tableau
        # de scores (un par document). Le [0] extrait la seule ligne
        # de résultat qui nous intéresse (celle de notre unique
        # question).
        scores = cosine_similarity(query_vector, self.matrix)[0]

        # argsort() trie les INDICES par score croissant. [::-1]
        # inverse l'ordre pour avoir les scores les plus hauts en
        # premier. [:top_k] ne garde que les meilleurs.
        ranked_indices = scores.argsort()[::-1][:top_k]

        # On construit la liste finale de résultats, en associant
        # chaque indice au vrai Document correspondant et à son score.
        results = []
        for i in ranked_indices:
            if scores[i] > 0.0:   # on ignore les scores nuls (aucun rapport)
                results.append(RetrievalResult(document=self.documents[i], score=float(scores[i])))

        return results  