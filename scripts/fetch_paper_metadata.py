#!/usr/bin/env python3
"""Look up abstracts, DOIs and arXiv versions for the publications on the site.

Writes data/paper_metadata.yaml. A result is accepted only if the title
matches and an author surname matches. Entries already in the file are kept, so
hand edits survive. Run after adding publications:  python3 scripts/fetch_paper_metadata.py
"""
import difflib, html, json, re, time, unicodedata, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "paper_metadata.yaml"
UA = {"User-Agent": "site-paper-metadata/1.0"}


def get(url, tries=4, data=None):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, "Content-Type": "application/json"}, data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(4 * (i + 1))
        except Exception:
            time.sleep(4 * (i + 1))
    return None


def norm(t):
    t = unicodedata.normalize("NFKD", html.unescape(t or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", t.lower())


def same_title(a, b):
    a, b = norm(a), norm(b)
    return bool(a) and difflib.SequenceMatcher(None, a, b).ratio() >= 0.96


def same_people(ours, theirs):
    mine = {norm(a.split()[-1]) for a in ours if a.split()}
    return any(norm(x.split()[-1]) in mine for x in theirs if x and x.split())


def clean(s):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"^Abstract[:.\s—-]+", "", s, flags=re.I)


def crossref(p, doi):
    if doi:
        raw = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        items = [json.loads(raw)["message"]] if raw else []
        # a DOI that points at some other title is ignored, and the title is searched instead
        if not any(same_title(p["title"], (m.get("title") or [""])[0]) for m in items):
            return crossref(p, None)
    else:
        q = urllib.parse.urlencode({"query.bibliographic": p["title"], "rows": 5})
        raw = get("https://api.crossref.org/works?" + q)
        items = json.loads(raw)["message"]["items"] if raw else []
    for m in items:
        names = [f"{a.get('given','')} {a.get('family','')}" for a in m.get("author", [])]
        year = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
        if (same_title(p["title"], (m.get("title") or [""])[0]) and same_people(p["authors"], names)
                and (not year or not p.get("year") or abs(year - p["year"]) <= 1)):
            return {"doi": m.get("DOI"), "abstract": clean(m.get("abstract")), "pages": m.get("page")}
    return {}


def arxiv(p):
    words = re.findall(r"[A-Za-z0-9]+", p["title"])[:12]
    q = urllib.parse.urlencode({"search_query": " AND ".join("ti:" + w for w in words if len(w) > 2), "max_results": 5})
    raw = get("https://export.arxiv.org/api/query?" + q)
    time.sleep(3)
    if not raw:
        return {}
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for e in ET.fromstring(raw).findall("a:entry", ns):
        names = [n.text for n in e.findall("a:author/a:name", ns)]
        if same_title(p["title"], e.findtext("a:title", "", ns)) and same_people(p["authors"], names):
            ident = re.sub(r"v\d+$", "", e.findtext("a:id", "", ns).split("/abs/")[-1])
            return {"arxiv": ident, "abstract": clean(e.findtext("a:summary", "", ns))}
    return {}


def semantic_scholar(p):
    q = urllib.parse.urlencode({"query": p["title"], "fields": "title,abstract,authors,externalIds,openAccessPdf"})
    raw = get("https://api.semanticscholar.org/graph/v1/paper/search/match?" + q, tries=5)
    time.sleep(1.5)
    if not raw:
        return {}
    for m in json.loads(raw).get("data", []):
        if same_title(p["title"], m.get("title")) and same_people(p["authors"], [a["name"] for a in m.get("authors", [])]):
            ids = m.get("externalIds") or {}
            return {"abstract": clean(m.get("abstract")), "doi": ids.get("DOI"), "arxiv": ids.get("ArXiv"),
                    "oa_pdf": (m.get("openAccessPdf") or {}).get("url")}
    return {}


def main():
    done = yaml.safe_load(OUT.read_text()) if OUT.exists() else {}
    pubs = [p for g in yaml.safe_load((ROOT / "data" / "publications.yaml").read_text()) for p in g["entries"]]
    for n, p in enumerate(pubs, 1):
        if p["slug"] in done:
            continue
        doi = p.get("doi") or None
        rec = {}
        sources = [("crossref", crossref(p, doi)), ("arxiv", arxiv(p))]
        if not any(r.get("abstract") for _, r in sources):
            sources.append(("semanticscholar", semantic_scholar(p)))
        for name, r in sources:
            for k, v in r.items():
                if v and k not in rec and not (k == "abstract" and len(v) < 100):
                    rec[k] = v
                    if k == "abstract":
                        rec["abstract_source"] = name
        done[p["slug"]] = rec
        OUT.write_text(yaml.safe_dump(done, allow_unicode=True, sort_keys=True, width=1000))
        print(n, p["slug"], " ".join(k for k in ("abstract", "doi", "arxiv", "oa_pdf") if rec.get(k)) or "-", flush=True)
    have = lambda k: sum(1 for v in done.values() if v.get(k))
    print(f"total {len(done)}: abstract {have('abstract')}, doi {have('doi')}, arxiv {have('arxiv')}")


if __name__ == "__main__":
    main()
