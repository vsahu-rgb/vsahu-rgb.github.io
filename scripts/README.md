# scripts/

Utility scripts for the site.

## `sync_publications.py`

Pulls the paper and preprint list and the peer review record from ORCID, and the software and dataset list from ORCID, Zenodo and figshare, then writes `_data/publications.json`, `_data/software.json` and `_data/peer_reviews.json`.

```
python3 scripts/sync_publications.py
```

Only the Python 3 standard library is needed. The deploy workflow runs it before each build. Set `GH_TOKEN` to a GitHub token if you run it often; without one it makes a few unauthenticated GitHub API calls to pick up repository descriptions.

## `make-og-image.py`

Generates the Open Graph / social preview image at `images/og-image.png` (1200x630 PNG) used by `_includes/seo.html` when a page does not define its own header image.

```
python3 scripts/make-og-image.py
```

Requirements:

- Python 3 with [Pillow](https://python-pillow.org) (`pip install Pillow`)
- A TrueType font; defaults to DejaVu Sans (`/usr/share/fonts/truetype/dejavu`),
  override with the `FONT_DIR` environment variable
- The site favicon at `images/favicon-512x512.png`; it is composited as the card logo

The output is byte-reproducible for a given Pillow/font version and is committed
to the repo, so the build itself does not need Pillow.
