#!/usr/bin/env python3
"""Convert bibliography/susmit_cv.bib into data/publications.yaml for Hugo.

Usage: scripts/.venv/bin/python scripts/build_publications.py
Re-run any time bibliography/susmit_cv.bib changes (the Makefile does this
automatically before `make serve` / `make build`).
"""
import math
import re
import sys
import unicodedata
from collections import OrderedDict
from pathlib import Path

import bibtexparser
import yaml
from bibtexparser.bparser import BibTexParser
from bibtexparser.customization import author, convert_to_unicode

ROOT = Path(__file__).resolve().parent.parent
BIB_PATH = ROOT / "bibliography" / "susmit_cv.bib"
OUT_PATH = ROOT / "data" / "publications.yaml"
META_PATH = ROOT / "data" / "paper_metadata.yaml"  # see fetch_paper_metadata.py

VENUE_FIELDS_BY_TYPE = {
    "article": ["journal"],
    "inproceedings": ["booktitle"],
    "conference": ["booktitle"],
    "incollection": ["booktitle"],
    "phdthesis": ["school"],
    "mastersthesis": ["school"],
    "techreport": ["institution"],
    "book": ["publisher"],
}
FALLBACK_VENUE_FIELDS = ["journal", "booktitle", "organization", "publisher", "howpublished", "institution", "school"]


def clean_text(value):
    if not value:
        return ""
    value = value.replace("--", "–")
    value = re.sub(r"\s+", " ", value).strip()
    value = value.strip("{}")
    return value


def format_author(raw):
    raw = clean_text(raw)
    if "," in raw:
        last, _, first = raw.partition(",")
        return f"{first.strip()} {last.strip()}".strip()
    return raw


def venue_for(record):
    entry_type = record.get("ENTRYTYPE", "").lower()
    for field in VENUE_FIELDS_BY_TYPE.get(entry_type, []):
        if record.get(field):
            return clean_text(record[field])
    for field in FALLBACK_VENUE_FIELDS:
        if record.get(field):
            return clean_text(record[field])
    return ""


def doi_for(record, meta):
    """DOI from the doi field or url, then a looked-up match, then the note field.

    Takes the raw bib record, so "--" inside a DOI is left alone. A publisher
    DOI wins over an arXiv one.
    """
    found = []
    for value in (record.get("doi"), record.get("url"), meta.get("doi"), record.get("note")):
        match = re.search(r"10\.\d{4,9}/[^\s{}\\\"]+", (value or "").replace("\\_", "_"))
        if match and match[0].rstrip(".,;") != meta.get("wrong_doi"):
            found.append(match[0].rstrip(".,;"))
    return next((d for d in found if not d.startswith("10.48550")), found[0] if found else "")


def published_venue(venue):
    """Drop "Accepted, to appear in" wording left over from before publication."""
    venue = re.sub(r"\(?\s*accepted,?\s*to\s*app?ear\s*(in|at)?\s*", "", venue, flags=re.I)
    return venue.strip(" ,)(") if venue.count("(") != venue.count(")") else venue.strip(" ,")


def words(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.findall(r"[a-z0-9]+", text.lower())


def slug_for(title):
    slug = ""
    for word in words(title):
        if slug and len(slug) + len(word) > 70:
            break
        slug = f"{slug}-{word}" if slug else word
    return slug


def bibtex_for(pub, raw):
    fields = [("author", " and ".join(pub["authors"])), ("title", pub["title"])]
    venue_key = {"article": "journal", "inproceedings": "booktitle", "conference": "booktitle",
                 "mastersthesis": "school", "phdthesis": "school", "techreport": "institution"}.get(pub["type"], "howpublished")
    fields += [(venue_key, pub["venue"]), ("year", str(pub["year"] or ""))]
    fields += [(k, clean_text(raw.get(k, ""))) for k in ("volume", "number", "publisher")]
    fields += [("pages", pub["pages"].replace("–", "--")), ("doi", pub["doi"])]
    if pub["arxiv"]:
        fields += [("eprint", pub["arxiv"]), ("archivePrefix", "arXiv")]
    body = ",\n".join(f"  {k:<9} = {{{v}}}" for k, v in fields if v)
    return f"@{pub['type']}{{{pub['key']},\n{body}\n}}"


STOP = set("a an and are as at be by for from in into is it its of on or our over the their this to toward towards using use via we with can based approach study framework system systems network networks networking data paper".split())


def add_related(pubs, count=5):
    """Related papers: TF-IDF cosine similarity, title words and word pairs counting extra."""
    def terms(p):
        bag = {}
        for text, weight in ((p["title"], 4), (p["abstract"], 1)):
            seq = [w for w in words(text) if w not in STOP and len(w) > 2]
            for t in seq + [f"{a} {b}" for a, b in zip(seq, seq[1:])]:
                bag[t] = bag.get(t, 0) + weight
        return bag

    bags = {p["slug"]: terms(p) for p in pubs}
    seen = {}
    for bag in bags.values():
        for t in bag:
            seen[t] = seen.get(t, 0) + 1
    vectors = {}
    for slug, bag in bags.items():
        v = {t: (1 + math.log(n)) * math.log(len(bags) / seen[t]) for t, n in bag.items()}
        length = math.sqrt(sum(x * x for x in v.values())) or 1
        vectors[slug] = {t: x / length for t, x in v.items()}
    for p in pubs:
        mine = vectors[p["slug"]]
        score = {other: sum(x * v.get(t, 0) for t, x in mine.items())
                 for other, v in vectors.items() if other != p["slug"]}
        p["related"] = [k for k in sorted(score, key=lambda k: (-score[k], k)) if score[k] > 0.03][:count]


def customizations(record):
    record = convert_to_unicode(record)
    record = author(record)
    return record


def load_entries(customize=True):
    parser = BibTexParser(common_strings=True)
    if customize:
        parser.customization = customizations
    parser.ignore_nonstandard_types = False
    with open(BIB_PATH, encoding="utf-8") as f:
        db = bibtexparser.load(f, parser=parser)
    return db.entries


def main():
    if not BIB_PATH.exists():
        print(f"error: {BIB_PATH} not found", file=sys.stderr)
        sys.exit(1)

    entries = load_entries()

    seen_keys = {}
    for e in entries:
        key = e.get("ID", "")
        seen_keys[key] = seen_keys.get(key, 0) + 1
    dupes = [k for k, count in seen_keys.items() if count > 1]
    if dupes:
        print(f"warning: duplicate citekeys in {BIB_PATH.name}, all copies kept: {', '.join(dupes)}", file=sys.stderr)

    metadata = yaml.safe_load(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {}
    raw_by_key = {e.get("ID", ""): e for e in load_entries(customize=False)}
    # two different papers can share a citekey, so also index by (key, title)
    raw_entries = {(e.get("ID", ""), clean_text(e.get("title", ""))): e for e in load_entries(customize=False)}

    by_year = OrderedDict()
    for record in entries:
        year_raw = clean_text(record.get("year", ""))
        year = int(year_raw) if year_raw.isdigit() else None
        authors = [format_author(a) for a in record.get("author", [])]
        pub = {
            "key": record.get("ID", ""),
            "title": clean_text(record.get("title", "")),
            "authors": authors,
            "venue": published_venue(venue_for(record)),
            "year": year,
        }
        raw = raw_entries.get((pub["key"], pub["title"]), {}) or raw_by_key.get(pub["key"], {})
        pub["slug"] = slug_for(pub["title"])
        meta = metadata.get(pub["slug"], {})
        # an older entry for a paper that was later published under a longer title
        if meta.get("same_as"):
            pub["slug"] = meta["same_as"]
            meta = metadata.get(pub["slug"], {})
        pub["type"] = record.get("ENTRYTYPE", "misc").lower()
        pub["doi"] = doi_for(raw, meta)
        url = raw.get("url", "").strip().strip("{}")
        pub["link"] = url or (f"https://doi.org/{pub['doi']}" if pub["doi"] else "")
        from_url = re.search(r"arxiv(?:\.org/(?:abs|pdf)/|\.)(\d{4}\.\d{4,5})", url + " " + raw.get("doi", ""), re.I)
        eprint = clean_text(raw.get("eprint", ""))
        pub["arxiv"] = eprint or (from_url[1] if from_url else meta.get("arxiv", ""))
        pub["abstract"] = clean_text(record.get("abstract", "")) or meta.get("abstract", "")
        # the publisher's page range wins over the one typed into the bib
        pub["pages"] = clean_text(str(meta.get("pages", "")).replace("-", "–")) or clean_text(record.get("pages", ""))
        by_year.setdefault(year, []).append(pub)

    # One page per title. When a paper is listed twice, the page describes the
    # published version (has a DOI, is not a preprint, is the newest).
    flat = [p for pubs in by_year.values() for p in pubs]
    best = {}
    for p in flat:
        rank = (bool(p["doi"]) and not p["doi"].startswith("10.48550"), "arxiv" not in p["venue"].lower(),
                p["type"] != "techreport", bool(p["pages"]), p["year"] or 0)
        if p["slug"] not in best or rank > best[p["slug"]][0]:
            best[p["slug"]] = (rank, p)
    for p in flat:
        chosen = best[p["slug"]][1]
        for field in ("abstract", "arxiv"):
            chosen[field] = chosen[field] or p[field]
    pages = [p for _, p in best.values()]
    for p in flat:
        p["primary"] = best[p["slug"]][1] is p
        p["bibtex"] = bibtex_for(p, raw_entries.get((p["key"], p["title"]), {}) or raw_by_key.get(p["key"], {}))
    add_related(pages)

    year_groups = [
        {"year": year, "entries": pubs}
        for year, pubs in sorted(by_year.items(), key=lambda kv: (kv[0] is None, -(kv[0] or 0)))
    ]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        yaml.dump(year_groups, f, allow_unicode=True, sort_keys=False, width=1000)

    total = sum(len(g["entries"]) for g in year_groups)
    print(f"wrote {total} publications ({len(year_groups)} year groups) to {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
