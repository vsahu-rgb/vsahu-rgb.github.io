#!/usr/bin/env python3
"""Keep the publication and software lists in _data/ in step with the registries.

Runs before every Jekyll build (see .github/workflows/jekyll.yml) and can be run
by hand for a local preview:

    python3 scripts/sync_publications.py

ORCID supplies the papers, preprints, figshare records and peer reviews. Zenodo
supplies the software releases and datasets, grouped by concept so that only the
latest version of each appears. Figshare catches anything that has not been
added to ORCID yet. If a source cannot be reached, the file it feeds is left
untouched.
"""

import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

ORCID = "0009-0008-5790-1818"
ZENODO_QUERY = 'metadata.creators.person_or_org.name:"Sahu, Vihaan"'
FIGSHARE_AUTHOR_ID = "22558175"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "_data")
USER_AGENT = "vsahu-rgb.github.io (https://vsahu-rgb.github.io)"

PUBLICATION_CATEGORY = {
    "journal-article": "journal",
    "proceedings-article": "conferences",
    "conference-paper": "conferences",
    "conference-abstract": "conferences",
    "conference-poster": "conferences",
    "book": "books",
    "book-chapter": "books",
    "book-review": "books",
    "edited-book": "books",
    "monograph": "books",
    "preprint": "preprints",
    "working-paper": "preprints",
}

SOFTWARE_TYPE = {
    "software": ("software", "Software"),
    "online-resource": ("software", "Web resource"),
    "data-set": ("dataset", "Dataset"),
}

_github_cache = {}
_journal_cache = {}


def fetch_json(url, accept="application/json"):
    headers = {"Accept": accept, "User-Agent": USER_AGENT}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": USER_AGENT}
    request = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def value(field):
    return field.get("value") if isinstance(field, dict) else field


def clean(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"\s+([,.;:!?])", r"\1", text)


def first_sentence(text, limit=320):
    text = clean(text)
    match = re.match(r"(.+?[.!?])(\s|$)", text)
    if match:
        text = match.group(1)
    if len(text) > limit:
        text = text[: limit - 3].rsplit(" ", 1)[0] + "..."
    return text


def short_author(name):
    name = clean(name)
    if not name:
        return ""
    if "," in name:
        family, _, given = name.partition(",")
    else:
        parts = name.split()
        family, given = parts[-1], " ".join(parts[:-1])
    initials = " ".join(word[0] + "." for word in given.split() if word)
    return (family.strip() + ", " + initials).strip().rstrip(",")


def format_authors(names):
    short = [short_author(name) for name in names if clean(name)]
    if not short:
        return ""
    if len(short) == 1:
        return short[0]
    return ", ".join(short[:-1]) + ", &amp; " + short[-1]


def normalized_title(title):
    return re.sub(r"[^a-z0-9]+", "", (title or "").lower())


def journal_info(issn):
    if issn not in _journal_cache:
        info = {}
        if issn:
            try:
                message = fetch_json("https://api.crossref.org/journals/%s" % issn).get("message") or {}
                info = {"title": clean(message.get("title")), "publisher": clean(message.get("publisher"))}
            except Exception:
                info = {}
        _journal_cache[issn] = info
    return _journal_cache[issn]


def normalized_doi(doi):
    doi = re.sub(r"^https?://doi\.org/", "", (doi or "").lower())
    return re.sub(r"\.v\d+$", "", doi)


def year_of(text):
    text = (text or "")[:4]
    return int(text) if text.isdigit() else 0


def github_url(text):
    match = re.search(r"https://github\.com/([^/\s)\"'<]+)/([^/\s)\"'<]+)", text or "")
    return "https://github.com/%s/%s" % (match.group(1), match.group(2).rstrip(". ,;")) if match else ""


def github_description(url):
    if not url:
        return ""
    if url not in _github_cache:
        match = re.match(r"https://github\.com/([^/]+)/([^/]+)$", url)
        description = ""
        if match:
            try:
                payload = fetch_json("https://api.github.com/repos/%s/%s" % match.groups())
                description = clean(payload.get("description"))
            except Exception:
                description = ""
        _github_cache[url] = description
    return _github_cache[url]


def publication_date(*parts):
    year, month, day = (int(part) if part and str(part).isdigit() else 0 for part in parts)
    return "%04d-%02d-%02d" % (year, month or 1, day or 1) if year else ""


def orcid_entry(work):
    title = clean(value((work.get("title") or {}).get("title")))
    published = work.get("publication-date") or {}
    year = value(published.get("year"))
    timestamp = publication_date(year, value(published.get("month")), value(published.get("day")))

    doi = ""
    for identifier in (work.get("external-ids") or {}).get("external-id") or []:
        if identifier.get("external-id-type") == "doi":
            doi = (identifier.get("external-id-value") or "").strip()
            break

    authors = []
    for contributor in (work.get("contributors") or {}).get("contributor") or []:
        name = value(contributor.get("credit-name")) or value(contributor.get("name"))
        if clean(name):
            authors.append(clean(name))

    return {
        "title": title,
        "type": work.get("type") or "",
        "year": int(year) if year and str(year).isdigit() else 0,
        "date": timestamp,
        "venue": clean(value(work.get("journal-title"))),
        "doi": doi,
        "url": "https://doi.org/" + doi if doi else (value(work.get("url")) or None),
        "authors": authors,
        "summary": clean(work.get("short-description")),
    }


def orcid_items():
    base = "https://pub.orcid.org/v3.0/" + ORCID
    groups = fetch_json(base + "/works")["group"]
    entries = []
    for group in groups:
        code = group["work-summary"][0]["put-code"]
        entries.append(orcid_entry(fetch_json(base + "/work/%s" % code)))
        time.sleep(0.15)
    return entries


def citation(item):
    authors = format_authors(item["authors"])
    year = item["year"] or "n.d."
    parts = ["%s (%s)." % (authors, year) if authors else "(%s)." % year]
    title = item["title"]
    if not title.endswith((".", "?", "!")):
        title += "."
    parts.append(title)
    if item["category"] == "preprints":
        parts.append("Preprint.")
    elif item["venue"]:
        parts.append("<i>%s</i>." % item["venue"])
    if item["doi"]:
        parts.append("https://doi.org/" + item["doi"])
    return " ".join(parts)


def publications(entries):
    papers = []
    for item in entries:
        if not item["title"] or item["type"] in SOFTWARE_TYPE:
            continue
        entry = dict(item, category=PUBLICATION_CATEGORY.get(item["type"], "other"))
        entry["citation"] = citation(entry)
        papers.append(entry)

    published = {normalized_title(p["title"]) for p in papers if p["category"] != "preprints"}
    papers = [p for p in papers if p["category"] != "preprints" or normalized_title(p["title"]) not in published]
    papers.sort(key=lambda p: p["date"], reverse=True)
    return papers


def orcid_software(entries):
    tools = []
    for item in entries:
        kind = SOFTWARE_TYPE.get(item["type"])
        if not kind:
            continue
        tools.append(
            {
                "title": item["title"],
                "kind": kind[0],
                "label": kind[1],
                "version": None,
                "year": item["year"],
                "date": item["date"],
                "doi": item["doi"] or None,
                "url": item["url"] or None,
                "repo": github_url(item["summary"]) or None,
                "description": first_sentence(item["summary"]),
                "source": "orcid",
            }
        )
    return tools


def zenodo_items():
    query = urllib.parse.quote(ZENODO_QUERY)
    records = []
    page = 1
    while page <= 8:
        url = "https://zenodo.org/api/records?q=%s&size=25&page=%d&allversions=true&sort=mostrecent" % (query, page)
        hits = fetch_json(url, "application/vnd.inveniordm.v1+json")["hits"]["hits"]
        records.extend(hits)
        if len(hits) < 25:
            break
        page += 1

    concepts = {}
    for record in records:
        concepts.setdefault(record["parent"]["id"], []).append(record)

    items = []
    for versions in concepts.values():
        versions.sort(key=lambda r: ((r["metadata"].get("publication_date") or ""), str(r["id"])))
        latest = versions[-1]
        metadata = latest["metadata"]
        label = ((metadata.get("resource_type") or {}).get("title") or {}).get("en") or "Other"
        kind = {"Software": "software", "Dataset": "dataset"}.get(label, "other")
        doi = (((latest.get("parent") or {}).get("pids") or {}).get("doi") or {}).get("identifier", "")

        repo = ""
        for relation in ("isidenticalto", "issupplementto", "isdocumentedby"):
            for related in metadata.get("related_identifiers") or []:
                if (related.get("relation_type") or {}).get("id") == relation:
                    repo = github_url(related.get("identifier"))
                    if repo:
                        break
            if repo:
                break

        description = github_description(repo)
        if len(description) < 25:
            description = first_sentence(metadata.get("description")) or description

        items.append(
            {
                "title": clean(metadata.get("title")),
                "kind": kind,
                "label": label,
                "version": clean(metadata.get("version")) or None,
                "year": year_of(metadata.get("publication_date")),
                "date": metadata.get("publication_date") or "",
                "doi": doi or None,
                "url": "https://doi.org/" + doi if doi else None,
                "repo": repo or None,
                "description": description,
                "source": "zenodo",
            }
        )
    return items


def orcid_peer_reviews():
    payload = fetch_json("https://pub.orcid.org/v3.0/%s/peer-reviews" % ORCID)
    entries = []
    for group in payload.get("group") or []:
        summaries = []
        for review_group in group.get("peer-review-group") or []:
            summaries.extend(review_group.get("peer-review-summary") or [])
        if not summaries:
            continue

        issn = ""
        for identifier in (group.get("external-ids") or {}).get("external-id") or []:
            value = identifier.get("external-id-value") or ""
            if value.lower().startswith("issn:"):
                issn = value.split(":", 1)[1].strip()

        years = set()
        organizations = set()
        for summary in summaries:
            year = ((summary.get("completion-date") or {}).get("year") or {}).get("value")
            if year:
                years.add(str(year))
            name = (summary.get("convening-organization") or {}).get("name")
            if name:
                organizations.add(name)

        journal = journal_info(issn)
        years = sorted(years)
        entries.append(
            {
                "journal": journal.get("title") or ("ISSN " + issn if issn else ""),
                "publisher": journal.get("publisher") or (sorted(organizations)[0] if organizations else ""),
                "issn": issn,
                "reviews": len(summaries),
                "years": years,
                "year": int(years[-1]) if years and years[-1].isdigit() else 0,
            }
        )
    entries.sort(key=lambda e: (e["year"], e["journal"]), reverse=True)
    return entries


def figshare_items():
    found = {}
    for query in (ORCID, "Vihaan Sahu"):
        payload = post_json("https://api.figshare.com/v2/articles/search", {"search_for": query, "page_size": 100})
        for article in payload:
            found[article["id"]] = article

    items = []
    for article_id in found:
        article = fetch_json("https://api.figshare.com/v2/articles/%s" % article_id)
        authors = article.get("authors") or []
        mine = any(
            str(author.get("id")) == FIGSHARE_AUTHOR_ID or author.get("orcid_id") == ORCID or clean(author.get("full_name")).lower() == "vihaan sahu"
            for author in authors
        )
        if not mine:
            continue

        label = {"software": "Software", "online resource": "Web resource", "dataset": "Dataset"}.get(
            (article.get("defined_type_name") or "").lower(), "Other"
        )
        kind = {"Dataset": "dataset", "Software": "software", "Web resource": "software"}.get(label, "other")
        doi = article.get("doi") or None
        repo = github_url(article.get("description"))
        description = github_description(repo)
        if len(description) < 25:
            description = first_sentence(article.get("description")) or description

        items.append(
            {
                "title": clean(article.get("title")),
                "kind": kind,
                "label": label,
                "version": None,
                "year": year_of(article.get("published_date")),
                "date": (article.get("published_date") or "")[:10],
                "doi": doi,
                "url": "https://doi.org/" + doi if doi else (article.get("url_public_html") or None),
                "repo": repo or None,
                "description": description,
                "source": "figshare",
            }
        )
    return items


def write(name, items):
    path = os.path.join(DATA_DIR, name)
    payload = {"updated": date.today().isoformat(), "items": items}
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return path


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    orcid_ok = True
    try:
        entries = orcid_items()
    except Exception as error:
        orcid_ok = False
        entries = []
        print("orcid: %s" % error, file=sys.stderr)

    if orcid_ok:
        papers = publications(entries)
        write("publications.json", papers)
        print("publications: %d entries" % len(papers))
    else:
        print("publications: left unchanged", file=sys.stderr)

    if orcid_ok:
        try:
            reviews = orcid_peer_reviews()
            write("peer_reviews.json", reviews)
            print("peer reviews: %d journals" % len(reviews))
        except Exception as error:
            print("peer reviews: %s" % error, file=sys.stderr)

    zenodo_ok = True
    try:
        zenodo = zenodo_items()
    except Exception as error:
        zenodo_ok = False
        zenodo = []
        print("zenodo: %s" % error, file=sys.stderr)

    figshare_ok = True
    try:
        figshare = figshare_items()
    except Exception as error:
        figshare_ok = False
        figshare = []
        print("figshare: %s" % error, file=sys.stderr)

    if orcid_ok and zenodo_ok and figshare_ok:
        archived = {normalized_doi(t["doi"]) for t in zenodo + figshare if t["doi"]}
        tools = [t for t in orcid_software(entries) if not t["doi"] or normalized_doi(t["doi"]) not in archived]
        tools += zenodo + figshare
        tools.sort(key=lambda t: t["date"], reverse=True)
        write("software.json", tools)
        print("software: %d entries" % len(tools))
    else:
        print("software: left unchanged", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
