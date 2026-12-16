# Scraper project

This project is for getting anything from the web. Whenever a task needs data from a website, use the Firecrawl MCP server (`mcp__firecrawl__*`). It is connected and covers everything:

- **Scrape** any page as markdown, HTML, links, images or structured JSON
- **Screenshot** pages (full page or viewport)
- **Map** every URL on a site
- **Crawl** many pages at once
- **Search** the web, news, code docs and US law
- **Research** across several sites with the agent, returning structured data
- **Interact** with pages: click, scroll, fill forms
- **Parse** local PDFs, Word and Excel files
- **Look up** jobs, people and companies, product prices and Alexandria data providers
- **Batch** large jobs and export them to CSV, XLSX or JSON
- **Monitor** pages for changes

Before using any Firecrawl tool, read [firecrawl_cheat_sheet.md](firecrawl_cheat_sheet.md). It says which tool fits which job, the key arguments, credit costs, and how to save results. Save output files in this folder with descriptive names.

## Guardrails

- Prefer map → filter → scrape over crawl.
- Ask me before any job over 50 pages or 100 credits, and always set a credit cap on agent/research tools.
- Don't scrape sites that ban it (e.g. LinkedIn, Skool) or anything behind a login.
- Never print or commit the API key in `.env` or `.mcp.json`.

## Data cleaning log

Log every change to a scraped dataset in [data_cleaning_log.md](data_cleaning_log.md), newest first: date, what changed, why, rows affected. Keep cleaning logic in scripts, and never overwrite the original columns.

## Run log

At the end of each task, write a short run log: which Firecrawl tools were used, credits spent, and any improvised steps.
