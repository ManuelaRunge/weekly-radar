# RIDA Radar – public index and editorial review

## Three different outputs

**Full inbox (`output/latest.md`)** is a dated list of discovery leads from the last 30 days plus upcoming events. It is not automatically quality-assured. It remains available in a collapsed README section and in releases.

**Public source index (`output/public.json` and README)** lists all eligible links with their dates, publishers and topics. News appears newest first within the two time windows. Upcoming events appear soonest first. WHO priority applies to the briefing. No private notes, AI summaries or first-person observations are exported. A listing is not an endorsement and should not be presented as a validated finding.

**Editorial opportunities (`output/opportunity_scan.json`)** provide two lanes: timely source-linked candidate hooks and evergreen original content ideas. Suggested angles are questions for later source review and should not be copied unchanged into published commentary. Its backlog (`config/evergreen_backlog.json`) is public and should contain only general, non-confidential ideas.

## Generate the outputs

After the collector, full briefing and newsletter packet, the weekly workflow runs `src/public_feed.py`, `src/opportunities.py`, and `src/publish.py`. These steps need no AI API key and do not post to social platforms. Source lists, collection history and editorial states remain in their existing files.

See the [local setup commands](TECHNICAL.md#get-started). Run `python src/public_feed.py` and `python src/opportunities.py` against an existing inbox to preview the two JSON outputs without network access. `python src/publish.py` updates the README and run notes. Only the GitHub workflow's release step publishes a release and tag.

## Website integration

The Astro `/weekly-radar/` page uses the following feed.

`https://raw.githubusercontent.com/ManuelaRunge/weekly-radar/main/output/public.json`

The file has `schema_version`, `generated_date`, `notice` and `sections[]`, each with an `id`, `title`, `description` and `items[]`. Each item contains `title`, `url`, `date`, `publisher` and `topic`. Website code should display only these fields, not the unfiltered `data/items.json` archive.

Website code can consume this dedicated feed instead of duplicating filters over the full archive. Display its notice and generation date, and link the release archive. `previous_week` is the stable section ID for the older-news group; its documented window is 8–30 days. The public index has no fixed item limit. Featured status keeps a link in the longer briefing beyond its usual section limit. All links still expire at the end of their date window. All records contain only `title`, `url`, `date`, `publisher` and `topic`.

After the release is published, the scanner calls `refresh-website.yml` with its tag. A separate job sends a commit carrying that tag to the website's `radar-refresh` branch. The website requests the standard Pages deployment from `master`, refreshing the current page, archive and downloads together. Failed scans do not send a signal.

The scanner secret `RADAR_WEBSITE_DEPLOY_KEY` matches the website deploy key named “Weekly Radar refresh signal”. It has repository write access. Only the isolated notification job receives it. The job makes a fast-forward push to `radar-refresh` and does not check out scanner code. To retry a missed notification, run “Notify website of Radar release” on main with the existing release tag. This does not repeat collection or create a release.

## Human editorial gate

Do not automatically publish summaries of scientific findings, medical or policy conclusions, promotional copy or personal reflections. Verify the linked documents, then write a distinctly sourced and attributed post or article for personal LinkedIn or RIDA. When the source cannot be read, the item remains a discovery lead.

## Backlog maintenance

Edit the `status` values in `config/evergreen_backlog.json`: `backlog`, `drafting`, `reviewed`, `published` or `archived`. Published and archived ideas are excluded from the rotating weekly suggestions, but remain in the backlog file for history. The generator highlights a maximum of five at a time, prioritising higher-priority ideas and rotating those with equal priority.
