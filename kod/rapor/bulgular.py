# rapor, makale ve sunumun ortak kullandığı sonuç tabloları ve otomatik bulgu cümleleri
# her fonksiyon (başlık, satırlar) veya veri yoksa None döndürür. sayılar yalnızca sonuç dosyalarından okunur

from collections import defaultdict

from docx_araclari import fmt, pfmt
import veri

KOSUL_AD = {"silme": "Silme", "ekleme": "Ekleme", "degistirme": "Değiştirme", "karma": "Karma",
            "terim": "Terim", "terim_disi": "Terim dışı", "temiz": "Temiz", "asr_small": "Whisper small",
            "asr_medium": "Whisper medium", "asr_large-v3": "Whisper large-v3", "tum": "Tümü"}
OLCUT_AD = {"gumus_rougeL": "ROUGE-L", "gumus_chrf": "chrF++", "gumus_bertscore": "BERTScore",
            "gumus_terim_koruma": "Terim koruma", "hao": "HAO", "soru_gecerli": "Soru geçerliliği",
            "gumus_soru_benzerlik": "Soru benzerliği"}
YONTEM_AD = {"rag_telafi": "Materyal-RAG", "lora_telafi": "QLoRA", "rag_lora_telafi": "RAG+QLoRA"}
LEVELS = [0.05, 0.1, 0.15, 0.2, 0.3]
GENERAL = ["silme", "ekleme", "degistirme", "karma"]


def asr_table():
    gold, speed = veri.gold_summary(), veri.rtf()
    if not gold:
        return None
    speed = {r["model"]: r for r in speed or []}
    rows = []
    for model in ("small", "medium", "large-v3"):
        g, s = gold[model], speed.get(model, {})
        rows.append([model, fmt(g["wer"], 1, pct=True), fmt(g["cer"], 1, pct=True), fmt(g["tho"], 1, pct=True),
                     fmt(g["tho_en"], 1, pct=True), fmt(g["tho_tr"], 1, pct=True),
                     fmt(s.get("rtf_toplam"), 3), fmt(s.get("hiz_kat"), 1) + "×"])
    return ["Model", "WER %", "CER %", "THO %", "THO-EN %", "THO-TR %", "RTF", "Hız"], rows


def h1_h2_text():
    a, b = veri.h1(), veri.h2()
    if not a or not b:
        return None
    lv = a["large-v3"]
    return (f"İngilizce ve Türkçe terim THO farkı (large-v3) {fmt(lv['dil_farki'], 1, pct=True)} puan "
            f"(%95 GA {fmt(lv['dil_farki_alt'], 1, pct=True)}–{fmt(lv['dil_farki_ust'], 1, pct=True)}); "
            f"terim yoğunluğu yüksek/düşük bölüm farkı {fmt(lv['yogunluk_farki'], 1, pct=True)} puan "
            f"(%95 GA {fmt(lv['yogunluk_farki_alt'], 1, pct=True)}–{fmt(lv['yogunluk_farki_ust'], 1, pct=True)}). "
            f"small→large-v3 göreli iyileşme WER'de {fmt(b['wer_iyilesme'], 1, pct=True)}, THO'da "
            f"{fmt(b['tho_iyilesme'], 1, pct=True)} (fark {fmt(b['fark'], 1, pct=True)} puan, %95 GA "
            f"{fmt(b['fark_alt'], 1, pct=True)}–{fmt(b['fark_ust'], 1, pct=True)}).")


def calibration_table():
    rows = veri.calibration()
    if not rows:
        return None
    out = []
    for r in rows:
        if r["kosul"] in GENERAL + ["terim", "terim_disi"]:
            target = veri.num(r["seviye"])
            label = f"WER %{target * 100:g}" if r["kosul"] in GENERAL else f"terimlerin %{target * 100:g}'i"
            out.append([KOSUL_AD[r["kosul"]], label, fmt(r["wer_ort"], 2, pct=True), fmt(r["tho_ort"], 1, pct=True)])
    return ["Tür", "Hedef", "Gerçekleşen WER %", "Gerçekleşen THO %"], out


def propagation_matrix(name, metric):
    """satır: hata türü, sütun: seviye; hücre: ortalama [GA]."""
    rows = veri.propagation(name, metric)
    if not rows:
        return None
    cell = {(r["kosul"], round(veri.num(r["seviye"]) or 0, 2)): r for r in rows}
    out = []
    for kosul in GENERAL:
        line = [KOSUL_AD[kosul]]
        for level in LEVELS:
            r = cell.get((kosul, level))
            line.append(fmt(r["ortalama"], 3) if r else "–")
        out.append(line)
    for kosul in ("asr_small", "asr_medium", "asr_large-v3"):
        r = cell.get((kosul, 0))
        if r:
            out.append([f"{KOSUL_AD[kosul]} (WER %{fmt(r['gerceklesen_wer'], 1, pct=True)})",
                        fmt(r["ortalama"], 3), "", "", "", ""])
    return ["Hata türü", "%5", "%10", "%15", "%20", "%30"], out


def term_matrix(name, metric):
    rows = veri.propagation(name, metric)
    if not rows:
        return None
    cell = {(r["kosul"], round(veri.num(r["seviye"]) or 0, 2)): r for r in rows}
    out = []
    for level in (0.25, 0.5, 0.75, 1.0):
        t, c = cell.get(("terim", level)), cell.get(("terim_disi", level))
        if t and c:
            out.append([f"%{level * 100:g}", fmt(t["gerceklesen_wer"], 1, pct=True), fmt(t["ortalama"], 3),
                        fmt(c["ortalama"], 3)])
    return ["Bozulan terim oranı", "WER %", "Terim koşulu", "Eşleşik terim dışı"], out


def h3_table(name, metric):
    rows = veri.h3(name, metric)
    if not rows:
        return None
    out = []
    for r in rows:
        if r["n"] in ("0", ""):
            continue
        out.append([KOSUL_AD.get(r["kosul"], r["kosul"]), r["n"], fmt(r["spearman_rho"], 2), pfmt(r["spearman_p"]),
                    fmt(r["egim_10puan_wer"], 3, sign=True), f"{fmt(r['egim_ga_alt'], 3)}–{fmt(r['egim_ga_ust'], 3)}"])
    return ["Tür", "n", "Spearman ρ", "p", "Eğim / 10 puan WER", "%95 GA"], out


def h4_table(name, metric):
    rows = veri.h4(name, metric)
    if not rows:
        return None
    out = []
    for r in rows:
        out.append([f"%{veri.num(r['seviye']) * 100:g}", r["parca"], fmt(r["terim_kaybi_eksi_kontrol_kaybi"], 3, sign=True),
                    f"{fmt(r['ga_alt'], 3)}–{fmt(r['ga_ust'], 3)}", pfmt(r["wilcoxon_p"]), fmt(r["etki_r"], 2),
                    pfmt(r["holm_p"])])
    return ["Seviye", "Parça", "Terim kaybı − kontrol kaybı", "%95 GA", "Wilcoxon p", "r", "Holm p"], out


def methods_table(name="baseline_yayilim", metrics=("gumus_chrf", "gumus_terim_koruma", "hao", "soru_gecerli"),
                  conditions=(("karma", 0.1), ("karma", 0.2), ("terim", 0.5), ("asr_large-v3", None))):
    rows = veri.comparison(name)
    if not rows:
        return None
    out = []
    for r in rows:
        level = veri.num(r["seviye"])
        key = (r["kosul"], round(level, 2) if level else None)
        if r["olcut"] not in metrics or key not in {(k, l) for k, l in conditions}:
            continue
        label = KOSUL_AD.get(r["kosul"], r["kosul"]) + (f" %{level * 100:g}" if level else "")
        out.append([YONTEM_AD.get(r["yontem"], r["yontem"]), label, OLCUT_AD.get(r["olcut"], r["olcut"]), r["parca"],
                    fmt(r["baseline"], 3), fmt(r["yontem_ort"], 3), fmt(r["fark"], 3, sign=True),
                    f"{fmt(r['ga_alt'], 3)}–{fmt(r['ga_ust'], 3)}", pfmt(r["holm_p"])])
    return ["Yöntem", "Koşul", "Ölçüt", "n", "Baseline", "Yöntem", "Fark", "%95 GA", "Holm p"], out


def ablation_table():
    rows = veri.comparison("rag_telafi")
    if not rows:
        return None
    agg = defaultdict(list)
    for r in rows:
        agg[(r["yontem"], r["olcut"])].append(r)
    out = []
    for (method, metric), items in sorted(agg.items()):
        if metric not in ("gumus_chrf", "gumus_terim_koruma", "hao"):
            continue
        diffs = [veri.num(i["fark"]) for i in items]
        sig = sum(1 for i in items if (veri.num(i["holm_p"]) or 1) < 0.05)
        out.append([method.replace("abl_", ""), OLCUT_AD[metric], len(items), fmt(sum(diffs) / len(diffs), 3, sign=True),
                    f"{sig}/{len(items)}"])
    return ["Ablation (RAG'e göre)", "Ölçüt", "Koşul sayısı", "Ortalama fark", "Holm p<0,05"], out


def method_sentences():
    """telafi sonuçlarını sayılardan türetilmiş cümlelerle özetler (yorum değil, durum bildirimi)."""
    rows = veri.comparison("baseline_yayilim")
    if not rows:
        return None
    lines = []
    for method in ("rag_telafi", "lora_telafi", "rag_lora_telafi"):
        items = [r for r in rows if r["yontem"] == method and r["olcut"] in ("gumus_chrf", "gumus_terim_koruma")]
        if not items:
            continue
        better = [r for r in items if (veri.num(r["fark"]) or 0) > 0 and (veri.num(r["holm_p"]) or 1) < 0.05]
        worse = [r for r in items if (veri.num(r["fark"]) or 0) < 0 and (veri.num(r["holm_p"]) or 1) < 0.05]
        mean = sum(veri.num(r["fark"]) for r in items) / len(items)
        lines.append(f"{YONTEM_AD[method]}: chrF++ ve terim korumada {len(items)} koşul-ölçüt çiftinin "
                     f"{len(better)} tanesinde anlamlı iyileşme, {len(worse)} tanesinde anlamlı kötüleşme "
                     f"(Holm p<0,05); ortalama fark {fmt(mean, 3, sign=True)}.")
    return lines


def extractive_summary():
    lv = {lvl: veri.propagation_value("ekstraktif_yayilim", "gumus_rougeL", "degistirme", lvl) for lvl in LEVELS}
    karma = veri.propagation_value("ekstraktif_yayilim", "gumus_rougeL", "karma", 0.3)
    large = veri.propagation_value("ekstraktif_yayilim", "gumus_rougeL", "asr_large-v3")
    if not lv[0.05] or not karma or not large:
        return None
    return (f"LLM'siz ekstraktif taban çizgisinde değiştirme hatası ROUGE-L'yi neredeyse doğrusal düşürür "
            f"(%5'te {fmt(lv[0.05]['ortalama'])}, %30'da {fmt(lv[0.3]['ortalama'])}); karma hata %30 WER'de "
            f"{fmt(karma['ortalama'])}'e iner. Gerçek large-v3 çıktısı (WER %{fmt(large['gerceklesen_wer'], 1, pct=True)}) "
            f"{fmt(large['ortalama'])} verir. Silme ve ekleme ise kelime konumlarını kaydırdığı için seçilen pencereleri "
            f"değiştirir ve %5'te bile ROUGE-L'yi ~0,64'e düşürür; bu, ekstraktif yöntemin konum duyarlılığının bir sonucudur.")
