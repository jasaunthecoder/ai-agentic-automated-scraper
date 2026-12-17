# AI Web Scraper with Guardrails (Claude Code + Firecrawl MCP)

Claude Code turns websites into clean, traceable datasets using the Firecrawl MCP server. Written rules control what it may scrape and how much it may spend, and every change to the data is logged.

## Why I built this
I built the first version on Day 2 of Nate Herk's 7-Day AIS Challenge. Then I added my own guardrails, a data cleaning log and role labels. I'm training as a data analyst, and I wanted practice on real, messy data instead of clean practice files.

## What it did
- Scraped 27 pages of remote data analyst listings from DailyRemote into **804 unique jobs**.
- Parsed the salary text into numbers (335 jobs list a salary), cleaned up the experience ranges and joined each job's skills into one column.
- Gave every job a standard role from a fixed list (Data Analyst, Business Analyst, BI Analyst, Data Engineer, Data Scientist, Analytics Engineer, Other), and **recorded where each label came from**:

| Step | How the role is chosen | Jobs |
|---|---|---|
| 1. site | The site's own role tag, mapped onto the list | 637 |
| 2. rule | Keyword rules on the job title, first match wins | 23 |
| 3. ai | Claude reads the title and summary and picks a role, with a reason for each | 144 |

Fixed rules go first, and AI only handles what's left. Every AI label has its reason in `role_ai_labels.csv`, so a person can check it.

## What the data shows (a first look)
- 623 of the 804 jobs are Data Analyst roles. Of those, about **50% ask for SQL**, 48% for reporting and 30% for Python.
- 415 jobs list the United States as their location, and 24 say worldwide.
- For the 260 jobs that list a yearly salary in US dollars, the median midpoint is about **$110K**. That's only the listings that show pay, so read it as a rough guide, not a market average.

## Guardrails (from CLAUDE.md)
- Map the site, pick the pages, then scrape. Don't crawl a whole site.
- Ask me before any job over 50 pages or 100 credits, and always set a credit cap.
- Don't scrape sites that ban it, or anything behind a login.
- Never print or commit the API key. `.env` and `.mcp.json` are in `.gitignore`.

## Data lineage: how to trace any number back
- The raw scraped pages in `data/dailyremote/raw/` are never edited.
- The original columns are never overwritten. New columns are added next to them.
- `data_cleaning_log.md` records every change: the date, what changed, why, and how many rows.
- All the cleaning happens in scripts, so it can be rerun and checked.

## Files
| File | What it is |
|---|---|
| `CLAUDE.md` | Instructions and guardrails that Claude Code reads first |
| `firecrawl_cheat_sheet.md` | Which Firecrawl tool fits which job, key settings and credit costs |
| `parse_dailyremote.py` | Turns the raw pages into `dailyremote_data_analyst_jobs.csv` |
| `add_role_clean.py` | Adds `role_clean` and `role_source`, and checks that all 804 rows still match the source |
| `role_ai_labels.csv` | Claude's 144 role labels, each with its reason |
| `dailyremote_data_analyst_jobs_clean.csv` | The final dataset |
| `data_cleaning_log.md` | Every change, newest first |

## Run it yourself
You need Python 3, [Claude Code](https://claude.com/claude-code) and your own Firecrawl API key.

1. Clone the repo.
2. Create a `.env` file containing `FIRECRAWL_API_KEY=your-key`, and register the Firecrawl server in `.mcp.json`. Both files are gitignored.
3. Open the folder in Claude Code and ask it to scrape a site. It reads `CLAUDE.md` first.
4. To rebuild the dataset from the saved pages without spending any credits:
   ```bash
   python parse_dailyremote.py
   python add_role_clean.py
   ```

## What I'd add next
- A scheduled run that collects new listings each week and adds them to the dataset.
- Charts of skills and pay by role.
