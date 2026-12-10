#!/usr/bin/env python3
"""Write the data-driven sections of the CV from the website's content.

Usage: scripts/.venv/bin/python scripts/build_cv.py   (or: make cv)

Output goes to cv/generated/, which is not committed. The LaTeX layout and the
hand-written sections are in cv/. Run build_publications.py first.
"""
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CV = ROOT / "cv"
OUT = CV / "generated"
SITE = "https://tntech-ngin.net"
ME = "Susmit Shannigrahi"

SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
UNICODE = {"—": "---", "–": "--", "“": "``", "”": "''", "‘": "`", "’": "'", "…": r"\ldots{}",
           "·": r"\textperiodcentered{}", "≤": r"$\leq$", "≥": r"$\geq$", "×": r"$\times$", "→": r"$\rightarrow$"}


def tex(text):
    """Plain text from the website, made safe for LaTeX."""
    text = re.sub(r'"([^"]*)"', "“\\1”", str(text))
    return "".join(SPECIAL.get(c) or UNICODE.get(c) or c for c in text)


def tex_url(url):
    if url.startswith("/"):
        url = SITE + url
    return url.replace("%", r"\%").replace("#", r"\#").replace("&", r"\&")


def markdown(text):
    """One line of website markdown: links and bold, everything else plain."""
    parts = re.split(r"(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*)", text)
    out = []
    for part in parts:
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part)
        if link:
            out.append(r"\href{%s}{%s}" % (tex_url(link[2]), tex(link[1])))
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(r"\textbf{%s}" % tex(part[2:-2]))
        else:
            out.append(tex(part))
    return "".join(out)


def load_yaml(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def front_matter(path):
    _, head, body = path.read_text(encoding="utf-8").split("---", 2)
    return yaml.safe_load(head), body


def environment(name, items):
    """A list environment; nothing at all when there are no items."""
    if not items:
        return ""
    return "\\begin{%s}\n%s\n\\end{%s}\n" % (name, "\n".join(r"\item " + i for i in items), name)


def write(name, *blocks):
    (OUT / name).write_text("\n".join(b for b in blocks if b) + "\n", encoding="utf-8")


# --- publications -----------------------------------------------------------

def publications(settings):
    entries = [e for year in load_yaml("data/publications.yaml") for e in year["entries"]]
    reports_tex = (CV / "tech_reports_whitepapers.tex").read_text(encoding="utf-8")
    thesis_tex = (CV / "thesis.tex").read_text(encoding="utf-8")
    listed_by_hand = set(re.findall(r"\\bibentry\{([^}]*)\}", reports_tex))

    def plain(text):
        return re.sub(r"[^a-z0-9]", "", text.lower())

    by_hand = plain(reports_tex + thesis_tex)
    preferred = {e["slug"]: e["key"] for e in entries if e["key"] in settings["prefer"]}
    journals, conferences, reports = [], [], []
    for e in entries:
        key = e["key"]
        mine = any("Shannigrahi" in a for a in e["authors"])
        # one entry per paper: the website's choice, unless data/cv.yaml names another
        chosen = preferred[e["slug"]] == key if e["slug"] in preferred else e["primary"]
        if not (chosen and mine) or key in listed_by_hand or key in settings["skip"]:
            continue
        item = r"\bibentry{%s}" % key
        if key in settings["conference"] or e["type"] in ("inproceedings", "conference", "incollection"):
            conferences.append(item)
        elif e["type"] == "article":
            journals.append(item)
        elif e["type"] in ("misc", "techreport") and plain(e["title"]) not in by_hand:
            reports.append(item)

    write("publications.tex",
          r"\section{Publications}", r"\vspace{1em}", r"\subsection{Refereed Articles}",
          r"\subsubsection{Peer Reviewed Journal Articles}", environment("etaremune", journals),
          r"\subsubsection{Peer Reviewed Conference Publications}", environment("etaremune", conferences),
          r"\vspace{1em}")
    write("new_reports.tex", "\n".join(r"\item " + i for i in reports))
    shutil.copy(ROOT / "bibliography" / "susmit_cv.bib", OUT / "susmit_cv.bib")


# --- grants -----------------------------------------------------------------

def grant_line(g):
    years = str(g.get("years", ""))
    if years.endswith("–"):
        years = years[:-1] + " – present"
    lead = [tex(g.get("cv_dates") or years)] if g.get("cv_dates") or years else []
    if g.get("role"):
        lead.append(r"\textbf{%s}" % tex(g["role"]))
    funder = tex(g["funder"]) + (r" \#%s" % tex(g["number"]) if g.get("number") else "")
    lead.append(funder)
    title = tex(g["title"])
    if g.get("award_url"):
        title = r"\href{%s}{%s}" % (tex_url(g["award_url"]), title)
    amount = str(g["amount"])
    if amount.startswith("approx."):
        money = "Approximate Value " + tex(amount.split(" ", 1)[1])
    else:
        money = "Total Amount: " + tex(amount)
    if g.get("share"):
        money += ", TNTech Amount: " + tex(g["share"])
    return "%s, %s \\\\ \\textbf{%s}" % (", ".join(lead), title, money)


def grants():
    rows = load_yaml("data/grants.yaml")
    teaching = [g for g in rows if g.get("kind") == "teaching"]
    current = [g for g in rows if g["status"] == "active" and g not in teaching]
    done = [g for g in rows if g not in current and g not in teaching]
    blocks = [r"\section{Grants}", r"\subsection{Grants as PI or Co-PI}", r"\hspace{2em}"]
    for heading, group, gap in (("Current Research Grants- External", current, "2em"),
                                ("Teaching/Service Grants- External", teaching, "1em"),
                                ("Completed Grants", done, "")):
        if group:
            blocks += [r"\subsection{%s}" % heading, environment("enumerate", [grant_line(g) for g in group])]
            if gap:
                blocks.append(r"\hspace{%s}" % gap)
    write("grants.tex", *blocks)


# --- teaching and software --------------------------------------------------

def level(code):
    numbers = [int(n) for n in re.findall(r"\d{4}", code)]
    if all(n >= 5000 for n in numbers):
        return "G"
    return "UG/G" if max(numbers) >= 4000 else "UG"


def teaching(settings):
    _, body = front_matter(ROOT / "content" / "teaching.md")
    semesters = body.split("## By semester", 1)[1].split("\n## ")[0]
    rows = []
    for line in semesters.splitlines():
        if not line.startswith("- "):
            continue
        m = re.fullmatch(r'- (\w+ \d{4}): ([^,]+), "([^"]+)", (\d+) students(?:, \[Website\]\(([^)]+)\))?', line.strip())
        if not m:
            raise SystemExit(f"content/teaching.md: cannot read this course line: {line}")
        semester, code, name, students, url = m.groups()
        star = "*" if f"{semester} {code}" in settings["new_preps"] else ""
        link = r"\href{%s}{Course Website}" % tex_url(url) if url else "-"
        rows.append(r"%s & %s (%s) & %s%s & %s & %s \\ \hline" % (semester, tex(code), level(code), tex(name), star, students, link))
    write("teaching.tex",
          r"\newpage", r"\section{Teaching}", r"\textbf{}", "New preps are marked with (*).", "",
          r"\begin{longtable}{|p{1.4cm}|p{2.1cm}|p{5.5cm}|p{1.6cm}|p{1.5cm}|}",
          r"\hline", r"\textbf{Semester} & \textbf{Course} & \textbf{Name} & \textbf{Students} & \textbf{URL} \\ \hline",
          *rows, r"\end{longtable}")


def software():
    items = []
    for s in load_yaml("data/software.yaml"):
        url = s["url"]
        if url.startswith("/"):
            url = SITE + url
        items.append(r"$\blacktriangleright$ \textbf{%s (%s)} - \url{%s} - %s"
                     % (tex(s["name"]), tex(s["funder"]), url, tex(s["description"].rstrip("."))))
    write("software.tex", r"\section{Software Projects}", r"\subsection{Software Projects}", environment("cvlist", items))


# --- talks ------------------------------------------------------------------

def talks():
    found = {"presentation": [], "invited-talk": []}
    for path in (ROOT / "content" / "talks").glob("*/index.md"):
        head, _ = front_matter(path)
        found[head["tag"]].append((str(head["date"]), path.parent.name, head))

    def line(head):
        where = head.get("summary") or head.get("venue", "")
        keynote = ""
        if where.startswith("Keynote, "):
            keynote, where = "(Keynote) ", where[len("Keynote, "):]
        year = str(head["date"])[:4]
        if year not in where:
            where += ", " + year
        people = ", ".join([ME] + (head.get("coauthors") or []))
        return r"%s%s, \textbf{%s}, %s" % (keynote, tex(people), tex(head["title"]), tex(where))

    for tag, name, heading in (("presentation", "presentations.tex", "Presentations"),
                               ("invited-talk", "invited_talks.tex", "Invited Talks")):
        rows = [line(h) for _, _, h in sorted(found[tag], key=lambda t: t[:2], reverse=True)]
        write(name, r"\section{%s}" % heading, environment("etaremune", rows))


# --- honors and service -----------------------------------------------------

def honors_sections():
    _, body = front_matter(ROOT / "content" / "honors.md")
    sections = {}
    for chunk in re.split(r"^## ", body, flags=re.M)[1:]:
        title, _, rest = chunk.partition("\n")
        sections[title.strip()] = [l.strip() for l in rest.splitlines() if l.strip()]
    return sections


def bullets(sections, title):
    if title not in sections:
        raise SystemExit(f"content/honors.md: section '## {title}' is missing")
    return [l[2:] for l in sections[title] if l.startswith("- ")]


YEARS = r"\d{4}(?:\s*[–-]\s*(?:\d{4}|present))?(?:,\s*\d{4})*"


def split_year(line):
    """("2025", text) for "text, 2025"; the year stays in the text when it is part of a name."""
    m = re.search(r",\s*(%s)\s*$" % YEARS, line)
    if m:
        return m[1], line[:m.start()]
    found = re.findall(r"\b20\d{2}\b", line)
    return (found[-1] if found else ""), line


def newest_first(rows):
    """Dated entries newest first, then ongoing appointments, then undated ones."""
    def key(row):
        years = row[0]
        group = 2 if not years else 1 if "present" in years else 0
        return (group, -int(years[:4]) if years else 0)
    return sorted(rows, key=key)


def dated(years, text):
    if not years:
        return text
    if "present" in years:
        return r"\textbf{%s - } %s" % (years[:4], text)
    return r"\textbf{%s.} %s" % (years.replace("–", "--"), text)


def roles(text):
    return re.sub(r"^(General Chair|TPC Chair|TPC Co-Chair|Editorial Board)", r"\\textbf{\1}", text)


def service():
    s = honors_sections()

    panels_per_year = []
    for line in bullets(s, "Review Panels"):
        m = re.search(r"^(.*),\s*(\d{4})\s*[–-]\s*(\d{4})$", line)
        years = range(int(m[3]), int(m[2]) - 1, -1) if m else [None]
        for year in years:
            if year:
                panels_per_year.append(r"\textbf{%d - %s}" % (year, tex(m[1])))
            else:
                year_, text = split_year(line)
                panels_per_year.append(dated(year_, tex(text)))

    chairs = [dated(y, roles(markdown(t))) for y, t in
              newest_first([split_year(l) for l in bullets(s, "Editorial Boards, Chairs & Panels")])]

    committees = []
    for years, text in newest_first([split_year(l) for l in bullets(s, "Technical Program Committees")]):
        if text.startswith("TPC member"):
            text = "Technical Program Committee Member" + text[len("TPC member"):]
        elif not text.startswith("TPC "):
            text = "Technical Program Committee Member, " + text
        committees.append(dated(years, roles(markdown(text))))

    facilitation = [dated(y, markdown(t)) for y, t in
                    newest_first([split_year(l) for l in bullets(s, "Workshop Facilitation")])]

    internal = []
    for line in bullets(s, "Internal Service — Tennessee Tech"):
        years, text = split_year(line)
        years = years.replace("–", "-").replace("present", "")
        internal.append(r"\textbf{%s} %s" % (years, markdown(text)) if years else markdown(text))

    write("service.tex",
          r"\section{Service/\\Outreach}", r"\subsection{Review Panels}", environment("cvlist", panels_per_year),
          r"\vspace{2em}", r"\subsection{External Services - Chairs, Editorial Boards, and Panels}",
          environment("cvlist", chairs), r"\subsubsection{TPC and Conference }", environment("cvlist", committees),
          r"\subsubsection{Workshop Facilitation}", environment("cvlist", facilitation),
          r"\subsection{Internal Services}", r"\subsubsection{Internal Committees, Tennessee Tech}",
          environment("cvlist", internal))

    write("panels_workshops.tex",
          r"\section{Panels and Workshops}", r"\subsection{Panels}",
          environment("enumerate", [markdown(l) for l in bullets(s, "Panels")]), r"\vspace{2em}",
          r"\subsection{Workshops}",
          environment("enumerate", [markdown(l) for l in bullets(s, "Workshops Attended")]), r"\vspace{2em}")

    reviewer = " ".join(s["Journal & Conference Reviewer"]).split("Partial list:", 1)[-1]
    write("reviews.tex", r"\section{Conference and Journal Reviewer}",
          r"\textbf{(This is a partial list) }" + ", ".join(tex(v.strip()) for v in reviewer.split("·") if v.strip()))

    write("awards.tex",
          r"\section{Professional Memberships}",
          environment("cvlist", [markdown(l) for l in bullets(s, "Professional Memberships")]), r"\vspace{1em}",
          r"\section*{Awards}", environment("enumerate", [markdown(l) for l in bullets(s, "Awards")]))


# --- students ---------------------------------------------------------------

def students():
    levels = {"phd": [], "ms": [], "undergraduate": []}
    for path in (ROOT / "content" / "team").glob("*/index.md"):
        head, _ = front_matter(path)
        if head.get("category") not in levels:
            continue
        for stint in [head] + (head.get("previous") or []):
            m = re.fullmatch(r"(\d{4})(?:\s*[–-]\s*(\d{4})?)?", str(stint["years"]).strip())
            if not m:
                raise SystemExit(f"{path.relative_to(ROOT)}: cannot read years: {stint['years']}")
            start = m[1]
            ongoing = "–" in str(stint["years"]) or "-" in str(stint["years"])
            end = m[2] or ("-" if ongoing else start)
            name = head["name"] + (" (REU)" if stint.get("reu") else "")
            levels[stint["category"]].append((start, "9999" if end == "-" else end, name, end))

    blocks = [r"\section{Advising and Thesis/Dissertation Committees}"]
    for key, label in (("phd", "PhD Students"), ("ms", "Masters Students"), ("undergraduate", "Undergraduate Students")):
        rows = sorted(levels[key], key=lambda r: (-int(r[0]), -int(r[1]), r[2]))
        # not a float, so each heading stays with its table
        blocks += [r"\textbf{%s:}\par\medskip" % label, r"{\centering", r"\begin{tabular}{|l|l|l|}", r"\hline",
                   r"Student Name & Start Date & End Date \\ \hline",
                   *[r"%s & %s & %s \\ \hline" % (tex(name), start, end) for start, _, name, end in rows],
                   r"\end{tabular}\par}", r"\bigskip"]
    blocks.append(r"\newpage")
    write("students.tex", *blocks)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    settings = load_yaml("data/cv.yaml")
    publications(settings)
    grants()
    teaching(settings)
    software()
    talks()
    service()
    students()
    print(f"wrote the CV sections to {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    sys.exit(main())
