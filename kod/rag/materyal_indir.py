# rag için açık lisanslı ders materyalini indirir ve veri/materyal/ altına düz metin olarak yazar
# gerçek ders slaytları bulunamadığı için slayt yerine konuyla ilgili açık lisanslı metinler kullanılır;
# bu yöntem raporda "slayt-rag" değil "materyal-rag" olarak adlandırılır
# sayfa seçimi yalnızca video başlıklarındaki ders konularına göre yapılmıştır, transkript içeriğine bakılmamıştır
# lisans: vikipedi ve vikikitap metinleri cc by-sa 4.0'dır; kaynak ve lisans materyal_listesi.csv'de tutulur
# çalıştırma (internet gerekir): python kod/rag/materyal_indir.py

import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "veri" / "materyal"

# (site, sayfa başlığı, konu) - konular video başlıklarından gelir
PAGES = [
    ("tr.wikipedia.org", "İşaretçi (bilgisayar programlama)", "C işaretçiler"),
    ("tr.wikipedia.org", "Dizi (veri yapısı)", "C diziler"),
    ("tr.wikipedia.org", "Kabarcık sıralaması", "bubble sort"),
    ("tr.wikipedia.org", "C (programlama dili)", "C programlama"),
    ("tr.wikipedia.org", "Bağlı liste", "bağlı listeler"),
    ("tr.wikipedia.org", "Yığın (veri yapısı)", "yığın"),
    ("tr.wikipedia.org", "Kuyruk (veri yapısı)", "kuyruk"),
    ("tr.wikipedia.org", "Nesne yönelimli programlama", "nesne tabanlı programlama"),
    ("tr.wikipedia.org", "Python Programlama Dili", "Python"),
    ("tr.wikipedia.org", "Küme (matematik)", "set veri türü"),
    ("tr.wikipedia.org", "Veri yapısı", "veri yapıları"),
    ("tr.wikipedia.org", "Altyordam", "fonksiyonlar"),
    ("tr.wikibooks.org", "C Programlama Dili", "C programlama"),
    ("tr.wikibooks.org", "Python", "Python"),
]
# altın videoların doğrudan konuları; bunlardan biri inmezse rag adil ölçülemez, betik hata verir
REQUIRED = {"C işaretçiler", "C diziler", "bubble sort", "Python"}
RETRIES = 6
WAIT = 3  # istekler arası saniye; vikipedi hızlı istekleri 429 ile reddeder
LICENSE = "CC BY-SA 4.0"
USER_AGENT = "ders-notu-asr-arastirma/1.0 (akademik proje)"


def api(site, params):
    url = f"https://{site}/w/api.php?" + urllib.parse.urlencode({**params, "action": "query", "format": "json"})
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(RETRIES):
        time.sleep(WAIT)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)["query"]
        except urllib.error.HTTPError as error:
            if error.code != 429 and error.code < 500 or attempt == RETRIES - 1:
                raise
            wait = error.headers.get("Retry-After") if error.headers else None
            time.sleep(int(wait) if wait and wait.isdigit() else 10 * 2 ** attempt)
        except urllib.error.URLError:
            if attempt == RETRIES - 1:
                raise
            time.sleep(10)


def subpages(site, title):
    """vikikitap kitaplarının içeriği alt sayfalardadır (Kitap/Bölüm)."""
    found = api(site, {"list": "allpages", "apprefix": title + "/", "aplimit": 50})
    return [p["title"] for p in found["allpages"]]


def fetch_extract(site, title):
    pages = api(site, {"prop": "extracts", "explaintext": 1, "redirects": 1, "titles": title})["pages"]
    page = next(iter(pages.values()))
    return page.get("title", title), page.get("extract", ""), page.get("pageid")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    pages = []
    for site, title, topic in PAGES:
        pages.append((site, title, topic))
        if "wikibooks" in site:
            try:
                pages += [(site, sub, topic) for sub in subpages(site, title)]
            except Exception as error:
                print(f"alt sayfalar alınamadı: {title}: {error}")
    for site, title, topic in pages:
        try:
            real_title, text, page_id = fetch_extract(site, title)
        except Exception as error:  # ağ hatası tüm indirmeyi durdurmasın
            print(f"atlandı: {site} {title}: {error}")
            continue
        if not text or page_id is None:
            print(f"bulunamadı: {site} {title}")
            continue
        name = re.sub(r"[^\w]+", "_", f"{site.split('.')[1]}_{real_title}").strip("_")
        (OUTPUT / f"{name}.txt").write_text(text, encoding="utf-8")
        rows.append({"dosya": f"{name}.txt", "site": site, "baslik": real_title, "konu": topic,
                     "url": f"https://{site}/wiki/{urllib.parse.quote(real_title.replace(' ', '_'))}",
                     "lisans": LICENSE, "kelime": len(text.split()),
                     "indirme_tarihi": time.strftime("%Y-%m-%d")})
        print(f"{name}: {len(text.split())} kelime")
    missing = REQUIRED - {r["konu"] for r in rows}
    if missing:
        for path in OUTPUT.glob("*.txt"):  # yarım materyalle deney yapılmasın, sonraki çalıştırma baştan indirsin
            path.unlink()
        raise SystemExit(f"zorunlu konular indirilemedi: {sorted(missing)}")
    with open(OUTPUT / "materyal_listesi.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
