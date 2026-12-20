# özet ve soru değerlendirme ölçütleri
# rouge-1/2/l: türkçe kelime ayırıcıyla (on_isleme.normalize_text) [lin 2004]
# chrf: karakter n-gram f-skoru; eklemeli türkçede kelime eşleşmesinden daha duyarlıdır [popović 2015]
# terim koruma: referans özetteki terimlerin aday özette korunma oranı (vizedeki ölçüt)
# hata aktarım oranı (hao): girdiye giren yanlış kelimelerin çıktıda aynen görünme oranı (bu çalışmada önerilir)
# soru geçerliliği: 3 soru, soru işareti, uzunluk ve girdiden kopyalama denetimi

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))

from on_isleme import match_terms, normalize_text  # noqa: E402


def ngram_f1(reference, candidate, size):
    ref = Counter(tuple(reference[i:i + size]) for i in range(len(reference) - size + 1))
    cand = Counter(tuple(candidate[i:i + size]) for i in range(len(candidate) - size + 1))
    overlap = sum((ref & cand).values())
    if not overlap:
        return 0.0
    precision, recall = overlap / sum(cand.values()), overlap / sum(ref.values())
    return 2 * precision * recall / (precision + recall)


def lcs_length(a, b):
    if not a or not b:
        return 0
    previous = [0] * (len(b) + 1)
    for x in a:
        current = [0]
        for j, y in enumerate(b, 1):
            current.append(previous[j - 1] + 1 if x == y else max(previous[j], current[j - 1]))
        previous = current
    return previous[-1]


def rouge_l(reference, candidate):
    lcs = lcs_length(reference, candidate)
    if not lcs:
        return 0.0
    precision, recall = lcs / len(candidate), lcs / len(reference)
    return 2 * precision * recall / (precision + recall)


def chrf(reference, candidate):
    from sacrebleu.metrics import CHRF
    if not reference.strip() or not candidate.strip():
        return 0.0
    return CHRF(word_order=2).sentence_score(candidate, [reference]).score / 100


def term_retention(reference_tokens, candidate_tokens, terms):
    ref, cand = match_terms(reference_tokens, terms), match_terms(candidate_tokens, terms)
    total = sum(ref.values())
    kept = sum(min(c, cand[t]) for t, c in ref.items())
    return kept, total


# temiz metinde olmayan ama gürültülü girdide olan kelimeler: girdiye giren yanlış kelimeler
def injected_tokens(clean_text, noisy_text):
    clean = set(normalize_text(clean_text))
    return {w for w in normalize_text(noisy_text) if w not in clean and len(w) >= 3}


def error_transfer(clean_text, noisy_text, output_text):
    wrong = injected_tokens(clean_text, noisy_text)
    if not wrong:
        return 0, 0
    produced = set(normalize_text(output_text))
    return len(wrong & produced), len(wrong)


def split_questions(text):
    lines = [re.sub(r"^\s*[\d\-*.)]+\s*", "", line).strip() for line in text.splitlines()]
    return [line for line in lines if line.endswith("?")]


def longest_common_run(a, b):
    best, previous = 0, [0] * (len(b) + 1)
    for x in a:
        current = [0]
        for j, y in enumerate(b, 1):
            value = previous[j - 1] + 1 if x == y else 0
            current.append(value)
            best = max(best, value)
        previous = current
    return best


# soru çıktısı geçerli mi: tam 3 soru, her biri 4-35 kelime, girdiden 8+ kelimelik kopya yok
def question_validity(text, source_text, copy_limit=8):
    questions = split_questions(text)
    source = normalize_text(source_text)
    reasons = []
    if len(questions) != 3:
        reasons.append(f"soru_sayisi={len(questions)}")
    for q in questions:
        tokens = normalize_text(q)
        if not 4 <= len(tokens) <= 35:
            reasons.append("uzunluk")
        if longest_common_run(tokens, source) >= copy_limit:
            reasons.append("kopya")
    return (not reasons), questions, reasons


def best_match_similarity(reference_questions, candidate_questions):
    if not candidate_questions or not reference_questions:
        return 0.0
    refs = [normalize_text(q) for q in reference_questions]
    scores = [max(rouge_l(r, normalize_text(c)) for r in refs) for c in candidate_questions]
    return sum(scores) / len(scores)
