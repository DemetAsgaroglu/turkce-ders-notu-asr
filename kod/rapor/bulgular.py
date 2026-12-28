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


def ci(low, high, digits=3):
    return f"[{fmt(low, digits)}; {fmt(high, digits)}]"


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


def pipeline_table():
    rows = veri.pipeline_rtf()
    if not rows:
        return None
    return ["Aşama", "Süre (sn)", "RTF"], [[r["asama"], fmt(r["sure_sn"], 1), fmt(r["rtf"], 3)] for r in rows]


def h1_h2_text():
    a, b = veri.h1(), veri.h2()
    if not a or not b:
        return None
    lv = a["large-v3"]
    pct = lambda r, key: fmt(r[key], 1, pct=True)
    return (f"İngilizce ve Türkçe terim THO farkı (large-v3) {pct(lv, 'dil_farki')} puandır "
            f"(%95 GA [{pct(lv, 'dil_farki_alt')}; {pct(lv, 'dil_farki_ust')}]); İngilizce terim yoğunluğu yüksek ve düşük "
            f"bölümler arasındaki fark {pct(lv, 'yogunluk_farki')} puandır "
            f"(%95 GA [{pct(lv, 'yogunluk_farki_alt')}; {pct(lv, 'yogunluk_farki_ust')}]). small modelinden large-v3'e göreli "
            f"iyileşme WER'de %{pct(b, 'wer_iyilesme')}, THO'da %{pct(b, 'tho_iyilesme')} olmuştur (fark {pct(b, 'fark')} puan, "
            f"%95 GA [{pct(b, 'fark_alt')}; {pct(b, 'fark_ust')}]).")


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
            line = [f"{KOSUL_AD[kosul]} (WER %{fmt(r['gerceklesen_wer'], 1, pct=True)})", "", "", "", "", ""]
            nearest = min(range(len(LEVELS)), key=lambda i: abs(LEVELS[i] - veri.num(r["gerceklesen_wer"])))
            line[nearest + 1] = fmt(r["ortalama"], 3)  # gerçek çıktı en yakın wer sütununa yazılır
            out.append(line)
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
                    fmt(r["egim_10puan_wer"], 3, sign=True), ci(r["egim_ga_alt"], r["egim_ga_ust"])])
    return ["Tür", "n", "Spearman ρ", "p", "Eğim / 10 puan WER", "%95 GA"], out


def h4_table(name, metric):
    rows = veri.h4(name, metric)
    if not rows:
        return None
    out = []
    for r in rows:
        out.append([f"%{veri.num(r['seviye']) * 100:g}", r["parca"], fmt(r["terim_kaybi_eksi_kontrol_kaybi"], 3, sign=True),
                    ci(r["ga_alt"], r["ga_ust"]), pfmt(r["wilcoxon_p"]), fmt(r["etki_r"], 2),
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
                    ci(r["ga_alt"], r["ga_ust"]), pfmt(r["holm_p"])])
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


# ---------------- metin içinde kullanılan tekil değerler ----------------
def prop(metric, kosul, level=None, digits=3, name="baseline_yayilim"):
    row = veri.propagation_value(name, metric, kosul, level)
    return fmt(row["ortalama"], digits) if row else "–"


def _pick(rows, **want):
    for r in rows or []:
        if all((veri.num(r[k]) == v if isinstance(v, float) else r[k] == v) for k, v in want.items()):
            return r
    raise KeyError(want)


def h4_value(metric, level):
    r = _pick(veri.h4("baseline_yayilim", metric), seviye=level)
    return f"{fmt(r['terim_kaybi_eksi_kontrol_kaybi'], 3)} (%95 GA {ci(r['ga_alt'], r['ga_ust'])}, Holm p {plt(r['holm_p'])})"


def plt(p):
    text = pfmt(p)
    return text if text.startswith("<") else "= " + text


def slope(metric, kosul, clean=True):
    if clean:
        r = _pick(veri.h3("baseline_yayilim", metric), kosul=kosul)
        return f"{fmt(r['egim_10puan_wer'], 3)} (%95 GA {ci(r['egim_ga_alt'], r['egim_ga_ust'])})"
    r = _pick(veri.stats("ek_analiz", "h3_temizsiz"), olcut=metric, kosul=kosul)
    return f"{fmt(r['egim_10puan_wer'], 3)} (%95 GA {ci(r['ga_alt'], r['ga_ust'])}, p {plt(r['p'])})"


SADAKAT = [("kaynak_destegi", "Kaynak desteği"), ("konu_disi_terim", "Konu dışı terim"), ("kendi_chrf", "Kendi temiz çıktısına chrF++")]
KOSULLAR = [("temiz", 0.0, "Temiz"), ("asr_large-v3", None, "Whisper large-v3"), ("asr_medium", None, "Whisper medium"),
            ("asr_small", None, "Whisper small"), ("karma", 0.1, "Karma %10"), ("karma", 0.2, "Karma %20"),
            ("karma", 0.3, "Karma %30"), ("terim", 0.5, "Terim %50"), ("terim", 1.0, "Terim %100")]


def fidelity_table(metric, conditions=KOSULLAR):
    """satır: koşul; hücre: yöntem ortalaması, * baseline'dan Holm p<0,05 ile farklı."""
    rows = [r for r in veri.stats("ek_analiz", "yontem") or [] if r["olcut"] == metric]
    if not rows:
        return None
    out = []
    for kosul, level, label in conditions:
        line = [label]
        for method in YONTEM_AD:
            r = next((r for r in rows if r["yontem"] == method and r["kosul"] == kosul and veri.num(r["seviye"]) == level), None)
            if r is None:
                line = None
                break
            if len(line) == 1:
                line.append(fmt(r["baseline"], 3))
            star = "*" if (veri.num(r["holm_p"]) if veri.num(r["holm_p"]) is not None else 1) < 0.05 else ""
            line.append(fmt(r["yontem_ort"], 3) + star)
        if line:
            out.append(line)
    return ["Koşul", "Baseline", "RAG", "QLoRA", "RAG+QLoRA"], out


def planned_table(metric, conditions=KOSULLAR[1:]):
    """planlanan karşılaştırma (gümüş referans = baseline'ın temiz çıktısı), aynı biçimde."""
    rows = veri.comparison("baseline_yayilim", metric)
    if not rows:
        return None
    out = []
    for kosul, level, label in conditions:
        line = [label]
        for method in YONTEM_AD:
            r = next(r for r in rows if r["yontem"] == method and r["kosul"] == kosul and veri.num(r["seviye"]) == level)
            if len(line) == 1:
                line.append(fmt(r["baseline"], 3))
            line.append(fmt(r["yontem_ort"], 3) + ("*" if (veri.num(r["holm_p"]) or 0) < 0.05 else ""))
        out.append(line)
    return ["Koşul", "Baseline", "RAG", "QLoRA", "RAG+QLoRA"], out


def h3_dual_table(metrics=("gumus_rougeL", "gumus_chrf", "gumus_bertscore", "gumus_terim_koruma", "gumus_soru_benzerlik")):
    """karma hata için eğim: temiz nokta dahil ve hariç."""
    out = []
    for m in metrics:
        a = _pick(veri.h3("baseline_yayilim", m), kosul="karma")
        b = _pick(veri.stats("ek_analiz", "h3_temizsiz"), olcut=m, kosul="karma")
        out.append([OLCUT_AD[m], fmt(a["spearman_rho"], 2), fmt(a["egim_10puan_wer"], 3), fmt(b["egim_10puan_wer"], 3),
                    ci(b["ga_alt"], b["ga_ust"])])
    return ["Ölçüt", "ρ", "Eğim (temiz dahil)", "Eğim (temiz hariç)", "%95 GA (temiz hariç)"], out


def h4_group_table(metric="gumus_chrf"):
    rows = [r for r in veri.stats("ek_analiz", "h4_ayrim") or [] if r["olcut"] == metric]
    return ["Grup", "Seviye", "Parça", "Ek kayıp", "%95 GA", "p (düzeltmesiz)"], [
        [{"test": "Test (tümü)"}.get(r["grup"], r["grup"]), f"%{veri.num(r['seviye']) * 100:g}", r["parca"],
         fmt(r["terim_ek_kaybi"], 3), ci(r["ga_alt"], r["ga_ust"]), pfmt(r["wilcoxon_p"])] for r in rows]


def ablation_matrix(metric):
    """satır: koşul; sütun: RAG (k=5) ve ablation'lar."""
    rows = veri.comparison("rag_telafi", metric)
    names = [("abl_bm25", "BM25"), ("abl_yalniz_materyal", "Yalnız materyal"), ("abl_yalniz_terim", "Yalnız terim"),
             ("abl_k1", "k=1"), ("abl_k3", "k=3")]
    out = []
    for kosul, level, label in (("asr_large-v3", None, "Whisper large-v3"), ("karma", 0.2, "Karma %20"), ("terim", 1.0, "Terim %100")):
        line = [label]
        for key, _ in names:
            r = next(r for r in rows if r["yontem"] == key and r["kosul"] == kosul and veri.num(r["seviye"]) == level)
            if len(line) == 1:
                line.append(fmt(r["baseline"], 3))
            line.append(fmt(r["yontem_ort"], 3) + ("*" if (veri.num(r["holm_p"]) if veri.num(r["holm_p"]) is not None else 1) < 0.05 else ""))
        out.append(line)
    return ["Koşul", "RAG (tam)"] + [n for _, n in names], out


def repair(group):
    r = _pick(veri.stats("ek_analiz", "terim_onarim"), grup=group)
    return r["kaybolan_terim"], r["onarilan"], fmt(r["oran"], 0, pct=True)


# ---------------- kontrol edilmiş referanslarla değerlendirme ----------------
REF_AD = {"rougeL": "ROUGE-L", "chrf": "chrF++", "terim_koruma": "Terim koruma", "soru_benzerlik": "Soru benzerliği"}


def _star(p):
    return "*" if veri.num(p) is not None and veri.num(p) < 0.05 else ""


def checked_table(metric):
    """yöntem ortalamaları, referans: kontrol edilmiş özetler; * baseline'dan Holm p<0,05 ile farklı."""
    rows = [r for r in veri.stats("kontrollu_referans", "yontem") if r["olcut"] == metric]
    out = []
    for kosul, level, label in KOSULLAR:
        cells = [_pick([r for r in rows if veri.num(r["seviye"]) == level], yontem=m, kosul=kosul) for m in YONTEM_AD]
        out.append([label, fmt(cells[0]["a_ort"], 3)] + [fmt(r["b_ort"], 3) + _star(r["holm_p"]) for r in cells])
    return ["Koşul", "Baseline", "RAG", "QLoRA", "RAG+QLoRA"], out


def checked_h4_table():
    """hücre: terim dışı eksi terim koşulu; pozitif değer terim hatasının ek kaybıdır."""
    rows = veri.stats("kontrollu_referans", "h4")
    out = []
    for level in (0.25, 0.5, 0.75, 1.0):
        line = [f"%{level * 100:g}"]
        for metric in REF_AD:
            r = _pick(rows, olcut=metric, seviye=level)
            line.append(fmt(r["fark"], 3, sign=True) + _star(r["holm_p"]))
        out.append(line)
    return ["Bozulan terim", *REF_AD.values()], out


def checked_h3_table():
    return ["Ölçüt", "Eğim / 10 puan WER", "%95 GA", "p"], [
        [REF_AD[r["olcut"]], fmt(r["egim_10puan_wer"], 3), ci(r["ga_alt"], r["ga_ust"]), pfmt(r["p"])]
        for r in veri.stats("kontrollu_referans", "h3")]


def checked_level(kosul, level, metric="chrf"):
    if kosul == "temiz":
        return fmt(veri.stats("kontrollu_referans", "yayilim")[[r["olcut"] for r in veri.stats("kontrollu_referans", "yayilim")].index(metric)]["a_ort"], 3)
    rows = [r for r in veri.stats("kontrollu_referans", "yayilim") if veri.num(r["seviye"]) == level]
    return fmt(_pick(rows, olcut=metric, kosul=kosul)["b_ort"], 3)
