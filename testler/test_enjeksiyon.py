# hata enjeksiyonu, parçalama ve veri ayrımı için birim testleri
# çalıştırma: python -m pytest testler -q

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kod" / "metrikler"))
sys.path.insert(0, str(ROOT / "kod" / "enjeksiyon"))

import pytest  # noqa: E402

from hata_enjeksiyonu import Injector, apply_operations, turkish_spelling  # noqa: E402
from hesapla import edit_operations  # noqa: E402
from on_isleme import load_terms, match_terms, normalize_text  # noqa: E402

TEXT = ("şimdi array'in boyutunu tutuyoruz sonra pointer ile adresini alıyoruz bu döngü içinde "
        "her eleman için printf ile değeri yazdırıyoruz ve stack yapısına push ediyoruz "
        "bu bubble sort algoritması en büyük elemanı sona taşıyor") * 3


@pytest.fixture(scope="module")
def injector():
    return Injector(["bellek", "belki", "yazdık", "yazıyor", "eleman", "elemanı", "döngüde"])


def wer(clean, noisy):
    s, d, i, _ = edit_operations(normalize_text(clean), normalize_text(noisy))
    return (s + d + i) / len(normalize_text(clean))


def test_same_seed_same_output(injector):
    a = injector.inject(TEXT, "karma", 0.2, 42, key="p1")[0]
    b = injector.inject(TEXT, "karma", 0.2, 42, key="p1")[0]
    assert a == b


def test_different_seed_different_output(injector):
    a = injector.inject(TEXT, "karma", 0.2, 13, key="p1")[0]
    b = injector.inject(TEXT, "karma", 0.2, 2026, key="p1")[0]
    assert a != b


@pytest.mark.parametrize("error_type", ["silme", "ekleme", "degistirme", "karma"])
@pytest.mark.parametrize("level", [0.05, 0.1, 0.2, 0.3])
def test_realized_wer_close_to_target(injector, error_type, level):
    noisy = injector.inject(TEXT, error_type, level, 42, key="p")[0]
    # hizalama birden çok işlemi birleştirebildiği için gerçekleşen oran hedefin biraz altında olabilir
    assert abs(wer(TEXT, noisy) - level) <= 0.05


def test_term_errors_touch_only_terms(injector):
    terms = load_terms()
    clean_terms = match_terms(normalize_text(TEXT), terms)
    noisy = injector.inject(TEXT, "terim", 1.0, 42, key="p")[0]
    noisy_terms = match_terms(normalize_text(noisy), terms)
    # tüm terimler bozulmuş olmalı
    assert sum(min(c, noisy_terms[t]) for t, c in clean_terms.items()) == 0


def test_term_and_control_change_same_number_of_words(injector):
    _, term_ops, _ = injector.inject(TEXT, "terim", 0.5, 42, key="p")
    _, control_ops, _ = injector.inject(TEXT, "terim_disi", 0.5, 42, key="p")
    assert len(term_ops) == len(control_ops)


def test_control_keeps_all_terms(injector):
    terms = load_terms()
    clean_terms = match_terms(normalize_text(TEXT), terms)
    noisy = injector.inject(TEXT, "terim_disi", 1.0, 42, key="p")[0]
    assert match_terms(normalize_text(noisy), terms) == clean_terms


def test_turkish_spelling():
    assert turkish_spelling("char") == "çar"
    assert turkish_spelling("push") == "puş"
    assert turkish_spelling("queue") != "queue"


def test_apply_operations_order():
    tokens = ["a", "b", "c"]
    assert apply_operations(tokens, [("D", 1, None), ("I", 0, "x"), ("S", 2, "z")]) == "x a z"
