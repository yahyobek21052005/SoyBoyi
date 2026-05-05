# MBC Scraper

This folder contains a standalone scraper for the official Murad Buildings website.

## What it does

- Crawls `mbc.uz` and `*.mbc.uz` pages starting from `https://mbc.uz/uz`
- Extracts cleaned page text
- Collects phones, emails, social links, headings, paragraphs, and internal links
- Tries to detect project cards with category, address, and handover information
- Saves both structured JSON and plain text files

## Run

```bash
venv/bin/python mbc_scraper/scrape_mbc.py --out-dir mbc_scraper/output
```

## Useful options

```bash
venv/bin/python mbc_scraper/scrape_mbc.py --max-pages 60
venv/bin/python mbc_scraper/scrape_mbc.py --start-url https://mbc.uz/uz/projects
venv/bin/python mbc_scraper/scrape_mbc.py --delay-seconds 0.5
```

## Output files

- `mbc_scraper/output/pages.json`: full structured data for every crawled page
- `mbc_scraper/output/pages.jsonl`: one JSON object per line
- `mbc_scraper/output/summary.json`: aggregated phones, socials, project cards, and crawl stats
- `mbc_scraper/output/texts/*.txt`: cleaned text for each page

## Next step for your agent

After scraping, load `pages.json` or `summary.json` into PostgreSQL or a vector store and make the agent answer company questions from this official data instead of DuckDuckGo snippets.
