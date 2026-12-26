# RIDA Radar – technical guide

[Read the latest briefing](../README.md#latest-briefing) · [Newsletter preparation](AI_NEWSLETTER.md)

## How it works

1. **Collect** links from configured webpages, news feeds and WHO's outbreak listing, plus manually supplied URLs.
2. **Keep an inbox** with stable URL identifiers, first-seen dates and any manually supplied publication or event dates.
3. **Build a briefing** with news from the previous 30 days, giving the last 7 days prominence and WHO global disease news priority over MalVax within each period. Upcoming events within 180 days appear in chronological order.
4. **Review and curate** the original sources before saving, sharing or selecting items for RIDA.

This is an early starter: collected links are discovery leads and may include irrelevant navigation links. Dates, claims and event status require verification against the original source.

## WHO source coverage

WHO discovery combines the RSS feed with the paginated headline listing and the Weekly Epidemiological Record (WER), since the feed can omit announcements. Headlines are followed until the 30-day cutoff or five pages. WER checks up to six linked HTML issues and uses each issue's explicit publication date; individual reports link directly to their article headings in the original issue. Duplicate WHO titles with the same publication date prefer the WER article. This avoids guessing report URLs from page ranges.

## ECDC and journal feeds

The scanner reads ECDC news, public health guidance and risk assessments. It screens PLOS Computational Biology, PLOS Medicine and eLife Epidemiology and Global Health using the article title and up to 1,000 characters of the feed summary. Journal records retain full titles and original publication dates. The summary is discarded after keyword matching. The public index applies a separate relevance check to the title and metadata.

## Modelling and research networks

The weekly sources also include AMMnet (home, events and newsletters), Measles Analytics Hub (home, news and calendar), VIMC (dated news feed), TB-MAC (home, meetings and newsletters), DNDi (dated news cards), and CEMA at the University of Nairobi (home and news). AMMnet's event cards supply explicit event dates and titles. Empty TB-MAC and DNDi RSS feeds are avoided in favour of their public pages. Undated pages remain discovery leads in the archive; incomplete dates such as a day and month without a year are not promoted to recent news or upcoming events.

Reader-facing output uses en dashes and places each source/publisher in parentheses after the link: `[Title](https://example.org/) (Publisher)`.

Additional financing sources are [the Global Fund's latest feed](https://www.theglobalfund.org/data/rss-feeds/latest/), [Gavi press releases](https://www.gavi.org/news-insights/media-room/press-releases), [World Bank health news](https://www.worldbank.org/en/topic/health/news), [Gates Foundation's media centre](https://www.gatesfoundation.org/ideas/media-center), and [Wellcome articles](https://wellcome.org/insights/articles). Financing keyword groups screen titles and available source summaries; Gates and World Bank additionally require a health-related match. Gates and World Bank's public listing APIs are discovered from their news pages rather than hardcoding changing listing IDs. These items share the existing 30-day news window and seven-day prominence, with no separate briefing section. Missing dates are never replaced by discovery dates. The GFF newsroom currently blocks automated requests and is not enabled.

## SNT Toolbox and Bluesquare

The weekly scanner reads the [SNT Toolbox RSS feed](https://www.snt-toolbox.org/feed/) and the latest 30 [Bluesquare blog](https://www.bluesquarehub.com/blog/) posts through the public WordPress API. It uses the RSS publication date and WordPress UTC publication date. Empty RSS feeds and WordPress responses without dated posts are reported as collection errors. The same URL retains any manual metadata and appears once.

Articles from these publishers can mention OpenMalaria or a product name without a disease keyword. The usual date windows, editorial exclusions and public filters still apply. The briefing keeps WHO priority. The public index orders news by publication date and events by start date.

## Conference monitoring

MIM Society, ASTMH, ECTMIH/FESTMIH, RSTMH and the EPIDEMICS infectious disease dynamics conference are monitored alongside the research networks. ASTMH uses dated homepage news/event cards and the next annual meeting from its archive; its empty client-rendered news/event listing pages are avoided. RSTMH currently returns HTTP 403 to automated requests: its configured pages will be retried weekly and failures reported in `data/errors.json`.

Verified MIM Kigali (26–30 April 2027), ECTMIH Barcelona (25–28 October 2027) and EPIDEMICS Singapore (5–8 December 2027) dates are in `config/manual_links.csv`. No publication dates are guessed. The existing 180-day event horizon still applies; late-2027 conferences enter the briefing when in range. Undated conference announcements remain discovery leads.

## Get started

From the repository root, using Python 3.12:

```sh
python -m pip install -r requirements.txt
python src/collect.py
python src/brief.py
python src/newsletter_ai.py --mode prepare
python src/public_feed.py
python src/opportunities.py
python src/publish.py
```

Open `output/latest.md` to review the briefing and check `data/errors.json` for failed sources, even if collection exits successfully.

The same rules apply to the newsletter packet (`python src/newsletter_ai.py --mode prepare`). Publication dates come from source feeds, explicit page metadata or manual entries. Undated links stay in the archive and are excluded from recent news; `first_seen` never substitutes for publication date. Historical data remains available, but malariasimulation and OpenMalaria release trackers remain excluded. The [manually selected SNT Toolbox article](https://www.snt-toolbox.org/openmalaria-emulator-snt-explorer/) retains its original date.

| File | Purpose |
| --- | --- |
| `config/sources.json` | Configure webpages and feeds to monitor. |
| `config/manual_links.csv` | Add explicit URLs, dates and notes, including public LinkedIn permalinks. |
| `data/items.json` | Persistent collection of discovered candidates. |
| `data/errors.json` | Source failures from the latest collection run. |
| `output/latest.md` | Full dated reading inbox. |
| `output/public.json` | Smaller public link index with dates, publishers and topics; no discovery notes or drafts. |
| `config/evergreen_backlog.json` | Supplied, editable content ideas with priority and progress status. |
| `output/opportunity_scan.json` | Timely source-linked prompts and a rotating evergreen planning list. |

## Weekly automation

The **RIDA Radar** GitHub Actions workflow runs each Monday at 06:15 UTC and can also be started manually on the default branch. It tests the code, collects sources, and builds the briefing, newsletter packet, public link index and editorial opportunities. It embeds selected links and a collapsed full briefing in the README, then prepares run notes. It commits the generated files as OpenAI Codex and publishes a GitHub Release. Enable Actions and allow repository contents write access for the commit and release steps. This repository is public; collection notes, backlog entries and planning packets must contain only information suitable for public access.

### Releases and tags

Every successful scheduled or manual workflow attempt publishes a release with a unique tag such as `radar-20261017T120000Z-123456789-1`: UTC timestamp, GitHub run ID and attempt number. Reruns get a distinct attempt number, including when the source content is unchanged. Reader-facing release titles use only the date, for example `RIDA Radar – radar-20261123`; the full unique tag remains in the URL and run notes. The tag targets the commit containing that run's README, data and outputs. A failed generation, test or push does not proceed to publication.

The release body contains only the full `output/latest.md` briefing, with `latest.md` as its sole uploaded attachment. Technical run notes, source errors, the public feed and editorial planning files remain in the repository. GitHub automatically adds source-code ZIP and TAR archives to repository releases; these are not uploaded attachments and cannot be removed individually. The release is marked Latest. The workflow uses its built-in `GITHUB_TOKEN` with `contents: write`; no additional release token is needed. Branch or tag protection rules must permit these workflow writes. Releases inherit the repository's visibility.

Local `python src/publish.py` refreshes the README and prepares `output/release_notes.md` without committing, tagging or contacting GitHub. The workflow handles remote publication. `RADAR_TAG` is optional locally; Actions supplies it automatically. Failed source requests are recorded as incomplete coverage in the notes while the run continues.

The README's `LATEST-BRIEFING` comment markers delimit the generated content; keep both markers and put manual edits outside them.

## What it does and does NOT do

- Collects links from public webpages, RSS feeds and WHO's public outbreak listing. Websites may block automated collection, change layout, or publish irrelevant navigation links. Results are **discovery leads**, not vetted updates.
- Records `first_seen`, preserves items across runs and avoids simple URL duplicates. `first_seen` is **not** a publication date.
- Reads publication dates from feeds and explicit page metadata, and accepts manually supplied publication and event dates; these must be checked against the source.
- Generates a Markdown inbox of dated updates and upcoming events. Undated discoveries remain in the archive.
- Does **not** extract full article texts, reliably parse dynamic sites, crawl LinkedIn, verify social-post dates, autonomously compose AI summaries, or post to LinkedIn. GitHub briefing releases are automatic; editorial sharing remains a human decision.
- LinkedIn links can be recorded manually if public permalinks are available. Do not use password/session scraping or violate platform access terms.
- Github Actions schedules can be delayed or skipped; do not use this workflow for deadline-critical alerts.

## Recommended development roadmap

1. Build source-specific RSS/API collectors for WHO news, event calendars and journals; improve event-date extraction and content relevance filtering.
2. Add a verified item schema (source date, event deadline, source permalink, LinkedIn permalink, checked timestamp) and tests.
3. Add a private weekly reading interface (CSV or Streamlit): save, attend, read, share, ignore.
4. Add opt-in AI curation fed with source text, not just titles. Require evidence links and flag uncertainty.
5. Generate separate personal briefing vs RIDA editorial candidates; allow approval and export to website Markdown, never autopost.

## Suggested categories

- Events and deadlines; Policy and guidance; Worth reading; Tools and methods; From the network (LinkedIn); For further exploration.

## Privacy, ownership and copyright

Keep this repository private initially. Reuse generic code, not employer proprietary assets or project information. Link back to original sources. Avoid redistributing full articles and copyrighted images. If using an external AI API, review the privacy and copyright implications of the material you send.

