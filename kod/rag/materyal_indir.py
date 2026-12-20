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
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "veri" / "materyal"

# (site, sayfa başlığı, konu) - konular video başlıklarından gelir
PAGES = [
    ("tr.wikipedia.org", "İşaretçi (programlama)", "C işaretçiler"),
    ("tr.wikipedia.org", "Dizi (veri yapısı)", "C diziler"),
    ("tr.wikipedia.org", "Kabarcık sıralaması", "bubble sort"),
    ("tr.wikipedia.org", "C (programlama dili)", "C programlama"),
    ("tr.wikipedia.org", "Bağlı liste", "bağlı listeler"),
    ("tr.wikipedia.org", "Yığın (veri yapısı)", "yığın"),
    ("tr.wikipedia.org", "Kuyruk (veri yapısı)", "kuyruk"),
    ("tr.wikipedia.org", "Nesne yönelimli programlama", "nesne tabanlı programlama"),
    ("tr.wikipedia.org", "Python (programlama dili)", "Python"),
    ("tr.wikipedia.org", "Küme (matematik)", "set veri türü"),
    ("tr.wikipedia.org", "Veri yapısı", "veri yapıları"),
    ("tr.wikipedia.org", "Altyordam", "fonksiyonlar"),
    ("tr.wikibooks.org", "C Programlama Dili", "C programlama"),
    ("tr.wikibooks.org", "Python", "Python"),
]
LICENSE = "CC BY-SA 4.0"
USER_AGENT = "ders-notu-asr-arastirma/1.0 (akademik proje)"


def fetch_extract(site, title):
    params = {"action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1,
              "titles": title, "format": "json"}
    url = f"https://{site}/w/api.php?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        pages = json.load(response)["query"]["pages"]
    page = next(iter(pages.values()))
    return page.get("title", title), page.get("extract", ""), page.get("pageid")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for site, title, topic in PAGES:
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
        time.sleep(1)
    with open(OUTPUT / "materyal_listesi.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
