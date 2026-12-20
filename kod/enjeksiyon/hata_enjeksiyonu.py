# altın transkripte kontrollü ve seed'li konuşma tanıma hatası enjekte eder
# hata türleri: silme, ekleme, değiştirme, karma (gerçek whisper s/d/i oranıyla) ve terim hataları
# aynı (metin, tür, seviye, seed, parça) girdisi her zaman aynı çıktıyı verir
# yöntem dayanağı: temiz metni asr hatalarını taklit ederek bozma [martucci 2021],
# hata türlerinin ayrı ayrı incelenmesi [shapira 2025]

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))

from on_isleme import SUFFIX, load_terms, normalize_text, word_matches  # noqa: E402

SEEDS = [13, 42, 2026]

# genel hata türleri için hedef kelime hata oranları
WER_LEVELS = [0.05, 0.10, 0.15, 0.20, 0.30]

# terim hatası için bozulan terim oranları (hedef tho)
TERM_LEVELS = [0.25, 0.50, 0.75, 1.00]

# terim bozulurken silinme olasılığı, kalanı fonetik değiştirmedir
TERM_DELETE_PROB = 0.25

# whisper'ın sık uydurduğu kısa kelimeler, ekleme hatasında kullanılır
INSERT_WORDS = ["bir", "bu", "ve", "da", "de", "şey", "o", "yani", "ne", "şu", "ki", "evet"]

# türkçede asr'nin karıştırdığı ses çiftleri (ötümlü-ötümsüz, ünlü uyumu)
PHONETIC_PAIRS = {
    "b": "p", "p": "b", "c": "ç", "ç": "c", "d": "t", "t": "d", "g": "k", "k": "g", "ğ": "g",
    "ı": "i", "i": "ı", "o": "ö", "ö": "o", "u": "ü", "ü": "u", "e": "a", "a": "e", "s": "z", "z": "s",
    "v": "f", "f": "v", "ş": "s", "m": "n", "n": "m",
}

# ingilizce terimin türkçe okunuşla yazılması (char -> çar, ampersand -> ampersent gibi)
# sıra önemlidir, uzun kalıplar önce uygulanır
TURKISH_SPELLING = [
    ("tion", "şın"), ("sion", "şın"), ("sh", "ş"), ("ch", "ç"), ("ph", "f"), ("th", "t"), ("ck", "k"),
    ("qu", "kv"), ("ee", "i"), ("oo", "u"), ("ea", "i"), ("ou", "au"), ("ay", "ey"), ("ow", "ov"),
    ("w", "v"), ("x", "ks"), ("q", "k"), ("y", "i"),
]


# ingilizce kelimeyi türkçe okunuşuna yaklaştırır
def turkish_spelling(word):
    result = word
    for source, target in TURKISH_SPELLING:
        result = result.replace(source, target)
    # c, e/i önünde s, diğer yerlerde k okunur
    result = "".join(
        ("s" if index + 1 < len(result) and result[index + 1] in "eiy" else "k") if char == "c" else char
        for index, char in enumerate(result)
    )
    # sondaki okunmayan e düşer (type -> typ gibi)
    if len(result) > 3 and result.endswith("e") and word.endswith("e"):
        result = result[:-1]
    return result


# bir harfi ses olarak yakın olanla değiştirir
def phonetic_swap(word, generator):
    positions = [index for index, char in enumerate(word) if char in PHONETIC_PAIRS]
    if not positions:
        return word + "n"
    index = generator.choice(positions)
    return word[:index] + PHONETIC_PAIRS[word[index]] + word[index + 1:]


# iki kelime arasındaki karakter düzeyi düzenleme uzaklığı
def char_distance(first, second):
    previous = list(range(len(second) + 1))
    for i, a in enumerate(first, 1):
        current = [i]
        for j, b in enumerate(second, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (a != b)))
        previous = current
    return previous[-1]


class Injector:
    """Seed'li hata enjeksiyonu. vocabulary: değiştirmede kullanılacak gerçek kelimeler.

    Sözlük test konuşmacılarından üretilmemelidir, aksi halde test bilgisi enjeksiyona sızar.
    """

    def __init__(self, vocabulary=None, sdi_ratio=(0.6, 0.25, 0.15)):
        self.terms = load_terms()
        self.vocabulary = sorted(set(vocabulary or []))
        self.by_initial = {}
        for word in self.vocabulary:
            self.by_initial.setdefault(word[:1], []).append(word)
        total = sum(sdi_ratio)
        self.sdi_ratio = tuple(value / total for value in sdi_ratio)

    # ---------- terim konumları ----------

    # yüzey kelimelerinde terim geçen konumları (başlangıç, bitiş, terim) olarak döndürür
    def term_spans(self, tokens):
        normalized = [" ".join(normalize_text(token)) for token in tokens]
        spans, position = [], 0
        while position < len(tokens):
            step = 1
            for term in self.terms:
                size = len(term["kelimeler"])
                window = normalized[position:position + size]
                if len(window) < size or not all(window):
                    continue
                if window[:-1] == term["kelimeler"][:-1] and word_matches(window[-1], term["kelimeler"][-1]):
                    spans.append((position, position + size, term["terim"]))
                    step = size
                    break
            position += step
        return spans

    # bozulmuş kelime hâlâ aynı terime eşleşiyor mu
    def still_term(self, word, term):
        norm = normalize_text(word)
        if not norm:
            return False
        forms = [t["kelimeler"] for t in self.terms if t["terim"] == term]
        return any(len(form) == 1 and word_matches(norm[-1], form[0]) for form in forms)

    # ---------- tek kelime işlemleri ----------

    # kelime sözlükteki herhangi bir terime eşleşiyor mu
    def is_term(self, word):
        return bool(self.term_spans([word]))

    # genel kelimeyi ASR benzeri biçimde değiştirir; sonuç yeni bir terim oluşturmamalıdır,
    # aksi halde terim dışı kontrol koşulu terim sayısını değiştirir
    def substitute_word(self, word, generator):
        for _ in range(10):
            candidate = self._substitute_once(word, generator)
            if not self.is_term(candidate):
                return candidate
        return word + "n"

    def _substitute_once(self, word, generator):
        strategy = generator.random()
        if strategy < 0.35 and len(word) > 4:
            # ek hatası: kelimenin sonundan 1-3 harf düşer (yaptık -> yaptı)
            cut = generator.randint(1, min(3, len(word) - 3))
            candidate = word[:-cut]
        elif strategy < 0.70 or not self.vocabulary:
            candidate = phonetic_swap(word, generator)
        else:
            # sözcük karışması: aynı harfle başlayan, yazımı yakın gerçek bir kelime
            pool = [w for w in self.by_initial.get(word[:1], []) if w != word and abs(len(w) - len(word)) <= 2]
            close = [w for w in pool if char_distance(w, word) <= 2]
            candidate = generator.choice(close or pool) if (close or pool) else phonetic_swap(word, generator)
        return candidate if candidate != word else phonetic_swap(word, generator)

    # terimi bozar: kök türkçe okunuşla yazılır, ek korunur; değişmezse ses değişimi yapılır
    def corrupt_term_word(self, word, term, generator):
        lower = word.replace("İ", "i").replace("I", "ı").lower()
        stem, suffix = lower, ""
        for form in sorted({" ".join(t["kelimeler"]).split()[-1] for t in self.terms if t["terim"] == term},
                           key=len, reverse=True):
            plain = lower.replace("'", "").replace("’", "")
            if plain.startswith(form) and SUFFIX.fullmatch(plain[len(form):]):
                stem, suffix = form, plain[len(form):]
                break
        candidate = turkish_spelling(stem)
        attempts = 0
        while (candidate == stem or self.still_term(candidate + suffix, term)) and attempts < 10:
            candidate = phonetic_swap(candidate, generator)
            attempts += 1
        return candidate + suffix

    # ---------- ana fonksiyon ----------

    def inject(self, text, error_type, level, seed, key=""):
        """text: temiz metin, error_type: silme|ekleme|degistirme|karma|terim|terim_disi.

        level: genel türlerde hedef WER, terim türlerinde bozulacak terim oranı.
        key: parça kimliği; aynı seed farklı parçalarda farklı ama tekrarlanabilir konumlar seçer.
        """
        generator = random.Random(f"{seed}|{key}|{error_type}|{level}")
        tokens = text.split()
        spans = self.term_spans(tokens)
        term_positions = {i for start, end, _ in spans for i in range(start, end)}
        plain_positions = [i for i in range(len(tokens)) if i not in term_positions]
        operations = []

        if error_type in ("terim", "terim_disi"):
            count = round(level * len(spans))
            chosen_spans = generator.sample(spans, count)
            if error_type == "terim":
                for start, end, term in chosen_spans:
                    position = generator.randrange(start, end)
                    if generator.random() < TERM_DELETE_PROB:
                        operations.append(("D", position, None))
                    else:
                        operations.append(("S", position, self.corrupt_term_word(tokens[position], term, generator)))
            else:
                # aynı sayıda terim dışı kelime aynı işlem karışımıyla bozulur (h4 kontrol koşulu)
                positions = generator.sample(plain_positions, min(count, len(plain_positions)))
                for position in positions:
                    if generator.random() < TERM_DELETE_PROB:
                        operations.append(("D", position, None))
                    else:
                        operations.append(("S", position, self.substitute_word(tokens[position], generator)))
        else:
            count = round(level * len(tokens))
            if error_type == "karma":
                kinds = generator.choices(["S", "D", "I"], weights=self.sdi_ratio, k=count)
                pool = list(range(len(tokens)))
            else:
                kinds = [{"silme": "D", "ekleme": "I", "degistirme": "S"}[error_type]] * count
                pool = plain_positions
            edit_positions = generator.sample(pool, min(sum(k != "I" for k in kinds), len(pool)))
            edit_iter = iter(edit_positions)
            for kind in kinds:
                if kind == "I":
                    position = generator.randrange(len(tokens) + 1)
                    if generator.random() < 0.5 and tokens:
                        new = tokens[min(position, len(tokens) - 1)]
                    else:
                        new = generator.choice(INSERT_WORDS)
                    operations.append(("I", position, new))
                    continue
                position = next(edit_iter, None)
                if position is None:
                    break
                if kind == "D":
                    operations.append(("D", position, None))
                else:
                    term = next((t for s, e, t in spans if s <= position < e), None)
                    new = (self.corrupt_term_word(tokens[position], term, generator) if term
                           else self.substitute_word(tokens[position], generator))
                    operations.append(("S", position, new))

        return apply_operations(tokens, operations), operations, len(spans)


# işlemleri metne uygular; eklemeler konumun önüne yapılır
def apply_operations(tokens, operations):
    substitutions = {pos: new for kind, pos, new in operations if kind == "S"}
    deletions = {pos for kind, pos, _ in operations if kind == "D"}
    insertions = {}
    for kind, pos, new in operations:
        if kind == "I":
            insertions.setdefault(pos, []).append(new)
    output = []
    for index, token in enumerate(tokens):
        output.extend(insertions.get(index, []))
        if index in deletions:
            continue
        output.append(substitutions.get(index, token))
    output.extend(insertions.get(len(tokens), []))
    return " ".join(output)
