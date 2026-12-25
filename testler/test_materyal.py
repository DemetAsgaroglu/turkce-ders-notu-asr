# materyal indirme: 429'da yeniden deneme, alt sayfalar ve eksik zorunlu konuda durma (ağ kullanılmaz)

import io
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kod" / "rag"))

import materyal_indir as m  # noqa: E402


def fake_wiki(missing=(), limited=1):
    state = {"429": limited}

    def urlopen(request, timeout=0):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(request.full_url).query))
        if state["429"]:
            state["429"] -= 1
            raise urllib.error.HTTPError(request.full_url, 429, "Too Many Requests", {"Retry-After": "1"}, None)
        if query.get("list") == "allpages":
            body = {"allpages": [{"title": query["apprefix"] + "Bölüm"}]}
        elif query["titles"] in missing:
            body = {"pages": {"-1": {"title": query["titles"]}}}
        else:
            body = {"pages": {"7": {"pageid": 7, "title": query["titles"], "extract": "örnek metin"}}}
        return io.BytesIO(json.dumps({"query": body}).encode())
    return urlopen


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    monkeypatch.setattr(m.time, "sleep", lambda s: None)
    monkeypatch.setattr(m, "OUTPUT", tmp_path)


def test_retry_and_subpages(monkeypatch, tmp_path):
    monkeypatch.setattr(m.urllib.request, "urlopen", fake_wiki(limited=3))
    m.main()
    assert len(list(tmp_path.glob("*.txt"))) == len(m.PAGES) + 2
    assert (tmp_path / "materyal_listesi.csv").exists()


def test_missing_required_topic_stops(monkeypatch, tmp_path):
    monkeypatch.setattr(m.urllib.request, "urlopen", fake_wiki(missing=("İşaretçi (bilgisayar programlama)",)))
    with pytest.raises(SystemExit):
        m.main()
    assert not list(tmp_path.glob("*.txt"))
