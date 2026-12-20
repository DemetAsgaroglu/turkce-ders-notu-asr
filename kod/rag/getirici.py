# materyal-rag getiricisi: ders materyalini parçalara böler ve gürültülü transkripte en yakın parçaları getirir
# yoğun getirme: multilingual-e5-base gömmeleri ve kosinüs benzerliği
# seyrek getirme (ablation): bm25, harici kütüphane gerektirmez
# terim ipuçları: yalnızca veriye bakmadan hazırlanmış ön sözlük (kaynak=on_sozluk) kullanılır;
# altın transkriptten sonra eklenen terimler test videolarından geldiği için telafide kullanılmaz

import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))

from on_isleme import TERM_PATH, normalize_text  # noqa: E402

MATERIAL_DIR = ROOT / "veri" / "materyal"
EMBED_MODEL = "intfloat/multilingual-e5-base"
PASSAGE_WORDS = 120
PASSAGE_OVERLAP = 30


def load_passages(material_dir=MATERIAL_DIR):
    passages = []
    for path in sorted(material_dir.glob("*.txt")):
        words = path.read_text(encoding="utf-8").split()
        step = PASSAGE_WORDS - PASSAGE_OVERLAP
        for start in range(0, max(len(words) - PASSAGE_OVERLAP, 1), step):
            piece = " ".join(words[start:start + PASSAGE_WORDS])
            if len(piece.split()) >= 30:
                passages.append({"kaynak": path.stem, "metin": piece})
    return passages


def allowed_terms():
    with open(TERM_PATH, encoding="utf-8-sig", newline="") as file:
        return [row["terim"] for row in csv.DictReader(file) if row.get("kaynak", "on_sozluk") == "on_sozluk"]


class BM25:
    def __init__(self, documents, k1=1.5, b=0.75):
        self.docs = [normalize_text(d) for d in documents]
        self.k1, self.b = k1, b
        self.avg = sum(len(d) for d in self.docs) / max(len(self.docs), 1)
        frequency = Counter(w for d in self.docs for w in set(d))
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in frequency.items()}
        self.counts = [Counter(d) for d in self.docs]

    def scores(self, query):
        terms = normalize_text(query)
        result = []
        for doc, counts in zip(self.docs, self.counts):
            score = 0.0
            for w in terms:
                if w in counts:
                    tf = counts[w]
                    score += self.idf[w] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * len(doc) / self.avg))
            result.append(score)
        return result


class Retriever:
    def __init__(self, method="yogun", material_dir=MATERIAL_DIR, device=None):
        self.method = method
        self.passages = load_passages(material_dir)
        if not self.passages:
            raise FileNotFoundError(f"materyal bulunamadı: {material_dir} (önce kod/rag/materyal_indir.py)")
        texts = [p["metin"] for p in self.passages]
        if method == "bm25":
            self.index = BM25(texts)
        else:
            from sentence_transformers import SentenceTransformer
            self.encoder = SentenceTransformer(EMBED_MODEL, device=device)
            # e5 modelleri sorgu ve belge için farklı önek bekler
            self.matrix = self.encoder.encode([f"passage: {t}" for t in texts], normalize_embeddings=True,
                                              batch_size=32, show_progress_bar=False)
        self.terms = allowed_terms()

    def search(self, query, k=3):
        if self.method == "bm25":
            scores = self.index.scores(query)
        else:
            vector = self.encoder.encode([f"query: {query}"], normalize_embeddings=True)[0]
            scores = (self.matrix @ vector).tolist()
        order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [{**self.passages[i], "skor": float(scores[i])} for i in order]

    # getirilen materyalde geçen ön sözlük terimleri ipucu olarak verilir
    def term_hints(self, passages, limit=15):
        text = " ".join(normalize_text(" ".join(p["metin"] for p in passages)))
        hints = [t for t in self.terms if re.search(rf"\b{re.escape(' '.join(normalize_text(t)))}", text)]
        return hints[:limit]
