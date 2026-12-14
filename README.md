# vsahu-rgb.github.io

**Made using:** [Academic Pages](https://academicpages.github.io)  
**Source repository:** [github.com/vsahu-rgb/vsahu-rgb.github.io](https://github.com/vsahu-rgb/vsahu-rgb.github.io)

Personal academic website of Vihaan Sahu, built on [Academic Pages](https://academicpages.github.io).

Two lists on the site are pulled in at build time instead of being edited by hand:

- **Publications** come from [ORCID](https://orcid.org/0009-0008-5790-1818).
- **Software** comes from ORCID, [Zenodo](https://zenodo.org) and [figshare](https://figshare.com/authors/Vihaan_Sahu/22558175), with the release versions of each project grouped so that only the latest one is listed.
- **Peer review** records come from ORCID, with journal names looked up through Crossref.

`scripts/sync_publications.py` does the fetching and writes `_data/publications.json`, `_data/software.json` and `_data/peer_reviews.json`. The workflow in `.github/workflows/jekyll.yml` runs it before every build, commits the refreshed files and rebuilds the site once a day, so a new paper or release shows up without anyone touching this repository. If a source cannot be reached, the JSON files already in the repo are used as they are.

## Running it locally

Ruby 3.1 or newer and Node are needed.

```bash
bundle install
npm install
npm run build:js
bundle exec jekyll serve
```

Then open http://localhost:4000. The Dockerfile and `docker-compose.yaml` are the template's dev container setup.

## Credits

- **Academic Pages** — [academicpages/academicpages.github.io](https://github.com/academicpages/academicpages.github.io)
- **Minimal Mistakes** — [mmistakes/minimal-mistakes](https://github.com/mmistakes/minimal-mistakes) (Academic Pages is a fork of it)
- **This site** — [vsahu-rgb/vsahu-rgb.github.io](https://github.com/vsahu-rgb/vsahu-rgb.github.io)

Both upstream themes are MIT licensed, see `LICENSE`.
