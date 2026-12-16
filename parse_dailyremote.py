"""Parse saved dailyremote.com search-result markdown pages into a CSV.

Usage: python parse_dailyremote.py [raw_dir] [out_csv]
Reads raw_dir/page_NN.md (markdown scraped with Firecrawl) and writes one row per job.
"""
import csv
import glob
import os
import re
import sys

RAW_DIR = sys.argv[1] if len(sys.argv) > 1 else "data/dailyremote/raw"
OUT_CSV = sys.argv[2] if len(sys.argv) > 2 else "dailyremote_data_analyst_jobs.csv"

BASE = "https://dailyremote.com"
TITLE_RE = re.compile(r"^## \[(?P<title>.+?)\]\((?P<url>https://dailyremote\.com/remote-job/[^)]*?-(?P<id>\d+))\)\s*$", re.M)
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
SALARY_RE = re.compile(
    r"(?P<cur>[$€£]?)(?P<lo>[\d.,]+)(?P<lok>[Kk]?)(?:\s*-\s*[$€£]?(?P<hi>[\d.,]+)(?P<hik>[Kk]?))?\s+per\s+(?P<per>year|month|week|day|hour)"
)
EXP_RE = re.compile(r"(\d+\s*-\s*\d+\+?|\d+\+?)\s*yrs exp")
JOB_TYPES = ["Full Time", "Part Time", "Contract", "Freelance", "Internship", "Temporary", "Other"]

COLUMNS = ["job_id", "title", "url", "job_type", "location", "salary_currency", "salary_min", "salary_max",
           "salary_period", "experience", "category", "role", "skills", "summary", "page"]


def to_num(num, k):
    if not num:
        return ""
    v = float(num.replace(",", ""))
    if k:
        v *= 1000
    return str(int(v)) if v == int(v) else str(v)


def parse_block(block):
    """block = text between a job's title line and its [APPLY] link."""
    row = {}
    lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
    if not lines:
        return row
    # line 0: job type, e.g. "Full Time·"
    first = re.sub(r"[·�\s]+$", "", lines[0])
    row["job_type"] = first if first in JOB_TYPES or len(first) < 25 else ""
    rest = lines[1:]

    # meta line: "<location><salary><exp> [Category](..) [Role](..)"
    meta = rest[0] if rest else ""
    links = LINK_RE.findall(meta)
    row["category"] = links[0][0] if len(links) > 0 else ""
    row["role"] = links[1][0] if len(links) > 1 else ""
    plain = LINK_RE.sub("", meta).strip()

    m = EXP_RE.search(plain)
    row["experience"] = m.group(1).replace(" ", "") + " yrs" if m else ""
    if m:
        plain = plain[:m.start()] + plain[m.end():]

    s = SALARY_RE.search(plain)
    if s:
        row["salary_currency"] = {"$": "USD", "€": "EUR", "£": "GBP"}.get(s.group("cur"), "")
        row["salary_min"] = to_num(s.group("lo"), s.group("lok"))
        row["salary_max"] = to_num(s.group("hi"), s.group("hik")) if s.group("hi") else ""
        row["salary_period"] = s.group("per")
        plain = plain[:s.start()]
    row["location"] = plain.strip()

    # summary = plain-text lines; skills = lines made only of tag links
    summary, skills = [], []
    for l in rest[1:]:
        tag_links = LINK_RE.findall(l)
        if tag_links and not LINK_RE.sub("", l).strip():
            skills += [t for t, _ in tag_links]
        else:
            summary.append(l)
    row["summary"] = " ".join(summary)
    row["skills"] = "; ".join(skills)
    return row


def main():
    rows, seen = [], set()
    for path in sorted(glob.glob(os.path.join(RAW_DIR, "page_*.md"))):
        page = int(re.search(r"page_(\d+)", path).group(1))
        md = open(path, encoding="utf-8").read()
        heads = list(TITLE_RE.finditer(md))
        for i, h in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(md)
            block = md[h.end():end]
            apply_at = block.find("[APPLY]")
            block = block[:apply_at] if apply_at != -1 else block.split("###")[0]
            if h.group("id") in seen:
                continue
            seen.add(h.group("id"))
            row = {c: "" for c in COLUMNS}
            row.update(parse_block(block))
            row.update(job_id=h.group("id"), title=h.group("title"), url=h.group("url"), page=page)
            rows.append(row)
    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} jobs -> {OUT_CSV}")
    for c in COLUMNS:
        filled = sum(1 for r in rows if str(r[c]).strip())
        print(f"  {c:16s} {filled / max(len(rows), 1):6.0%}")


if __name__ == "__main__":
    main()
