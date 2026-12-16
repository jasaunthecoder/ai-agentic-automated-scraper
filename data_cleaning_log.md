# Data Cleaning Log

Every change to the scraped datasets, newest first. Each entry gives the date, what changed, why, and how many rows were affected.

---

## 2026-12-16: Added `role_clean` and `role_source` to the dailyremote jobs

**Dataset:** `dailyremote_data_analyst_jobs.csv` → `dailyremote_data_analyst_jobs_clean.csv`
**Script:** `add_role_clean.py` (AI labels in `role_ai_labels.csv`)

**What changed**
- Two new columns. The original columns are unchanged; the script checks that all 804 rows match the source CSV.
- `role_clean` uses only these values: Data Analyst, Business Analyst, BI Analyst, Data Engineer, Data Scientist, Analytics Engineer, Other.
- `role_source` says where the label came from. The script tries these in order:
  1. **site**: the site's own role tag.
     - Mapped onto the list: Business Systems Analyst and Data Business Analyst → Business Analyst; Business Intelligence Analyst → BI Analyst.
     - Any other site role becomes Other: Systems, Security, Marketing, Research, Compliance and Financial Analyst, AI Engineer, Project Manager.
  2. **rule**: keyword rules on the title, first match wins, e.g. "BI" / "Power BI" → BI Analyst, "data analyst" / "reporting analyst" → Data Analyst.
  3. **ai**: Claude classified the job from its title and summary. Each label and its reason is in `role_ai_labels.csv`.
     - Analysis, reporting or SQL data-quality profiling → Data Analyst
     - Building pipelines or a data platform → Data Engineer
     - Predictive or ML modeling → Data Scientist
     - Requirements bridging → Business Analyst
     - dbt models → Analytics Engineer
     - Governance, privacy, security, migration, support, market research, procurement and clinical risk → Other

**Why:** The site's role tag is missing on 167 rows and uses about 15 different names. One fixed list makes it possible to count and filter jobs by role.

**Rows affected:** all 804 got the new columns.

| role_source | rows |
|---|---|
| site | 637 (7 renamed to fit the list, 18 → Other) |
| rule | 23 |
| ai | 144 |

| role_clean | site | rule | ai | total |
|---|---|---|---|---|
| Data Analyst | 584 | 13 | 26 | 623 |
| Other | 18 | 0 | 95 | 113 |
| Business Analyst | 23 | 0 | 4 | 27 |
| BI Analyst | 3 | 10 | 2 | 15 |
| Data Scientist | 5 | 0 | 8 | 13 |
| Data Engineer | 4 | 0 | 8 | 12 |
| Analytics Engineer | 0 | 0 | 1 | 1 |

---

## 2026-12-16: Initial parse of dailyremote search results

**Dataset:** `dailyremote_data_analyst_jobs.csv`
**Script:** `parse_dailyremote.py` (input: `data/dailyremote/raw/page_01.md` – `page_27.md`)

**What changed / why**
- **Deduplicated on `job_id`.** A job could appear on two pages if the listings shifted during the scrape. Rows affected: 0 duplicates found; 804 unique of 804.
- **Salary converted to numbers.** "$100K - $120K per year" became `salary_min` 100000, `salary_max` 120000, `salary_period` year, so salaries can be sorted and filtered. Rows affected: 335 have a salary; the other 469 list none.
- **Currency left blank when the site shows none.** For example "India 1200K per year" has no currency symbol, and guessing could give the wrong currency. Rows affected: 19.
- **Multi-country locations kept as shown.** For example "Germany, France, Italy +1 more"; the full country list isn't on the search page. Rows affected: 18 (with "+N more").
- **Experience normalized.** "2-5 yrs exp" became "2-5 yrs". Rows affected: 753.
- **Skills joined with "; ".** Rows affected: 765.
