# Neta report card (pilot: Kovalam)

For the idea, sources, decisions and next steps, see [PROJECT.md](PROJECT.md).

Open `dashboard.html` in a browser. It works offline; only the source links need internet.

Live page: https://hafizyunus.github.io/NetaReportCard/ (after a refresh, commit and push to update it). It asks search engines not to index it; remove the `robots` line in `collect/template.html` to change that.

## Refresh
Run from the `collect` folder (Python 3.11+, no packages needed):

1. `python -X utf8 people_collect.py --refresh` : PRS, affidavits, funds, news (under a minute)
2. `python -X utf8 assembly_download.py` : new Assembly question lists. Add new session numbers to `SESSIONS` first. It waits 10 seconds between files because the site asks for that. It checks for newly added lists each time and reuses those already saved.
3. `python -X utf8 assembly_parse.py` : counts questions per MLA
4. `python -X utf8 build.py` : writes `dashboard.html`. It stops with a message if a new question has no translation, or a news theme has no source.

## Where things live
- `data/*.json` : collected numbers. Scripts only, no AI.
- `data/curated/*.json` : AI judgement: translations, topics, places, news summaries, case notes, party matching. Review and edit here.
- `data/raw/` : saved copies of source pages. Not in Git; the scripts download them again. For the map, see PROJECT.md.

## Still to do now that the page is public
Have someone check the criminal case notes and news summaries, compare the MP fund figures with the official MPLADS dashboard, and confirm MyNeta's reuse terms.
