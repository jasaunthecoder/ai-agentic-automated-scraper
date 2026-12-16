"""Add role_clean + role_source columns to the dailyremote jobs CSV.

Order of precedence:
  1. site  - the site's own role tag, mapped onto the allowed list
  2. rule  - keyword rules on the job title
  3. ai    - labels Claude assigned from title + summary, stored in role_ai_labels.csv

Original columns are copied unchanged; output goes to a separate _clean CSV.
Usage: python add_role_clean.py [in_csv] [out_csv]
Rows that reach step 3 without a label are written to role_ai_todo.csv for labelling.
"""
import csv
import re
import sys
from collections import Counter

IN_CSV = sys.argv[1] if len(sys.argv) > 1 else "dailyremote_data_analyst_jobs.csv"
OUT_CSV = sys.argv[2] if len(sys.argv) > 2 else "dailyremote_data_analyst_jobs_clean.csv"
AI_LABELS = "role_ai_labels.csv"
AI_TODO = "role_ai_todo.csv"

ALLOWED = ["Data Analyst", "Business Analyst", "BI Analyst", "Data Engineer",
           "Data Scientist", "Analytics Engineer", "Other"]

# 1. site role -> allowed list. Any site role not listed here maps to Other.
SITE_MAP = {
    "Data Analyst": "Data Analyst",
    "Business Analyst": "Business Analyst",
    "Business Systems Analyst": "Business Analyst",
    "Data Business Analyst": "Business Analyst",
    "Business Intelligence Analyst": "BI Analyst",
    "Data Engineer": "Data Engineer",
    "Data Scientist": "Data Scientist",
    "Analytics Engineer": "Analytics Engineer",
}

# 2. title keyword rules, first match wins (case-insensitive).
TITLE_RULES = [
    (r"analytics engineer", "Analytics Engineer"),
    (r"data engineer\b", "Data Engineer"),
    (r"data scientist", "Data Scientist"),
    (r"\bBI\b|business intelligence|power ?bi", "BI Analyst"),
    (r"business analyst", "Business Analyst"),
    (r"data analyst|data (and|&) (insights?|reporting) analyst|data insights? analyst"
     r"|(data )?reporting analyst|data visuali[sz]ation analyst", "Data Analyst"),
]


def classify(row, ai_labels):
    site = row["role"].strip()
    if site:
        return SITE_MAP.get(site, "Other"), "site"
    for pattern, role in TITLE_RULES:
        if re.search(pattern, row["title"], re.I):
            return role, "rule"
    if row["job_id"] in ai_labels:
        return ai_labels[row["job_id"]], "ai"
    return "", ""


def main():
    ai_labels = {}
    try:
        for r in csv.DictReader(open(AI_LABELS, encoding="utf-8-sig")):
            assert r["role_clean"] in ALLOWED, f"bad label {r}"
            ai_labels[r["job_id"]] = r["role_clean"]
    except FileNotFoundError:
        pass

    rows = list(csv.DictReader(open(IN_CSV, encoding="utf-8-sig")))
    cols = list(rows[0].keys())
    todo = []
    for r in rows:
        r["role_clean"], r["role_source"] = classify(r, ai_labels)
        if not r["role_clean"]:
            todo.append(r)

    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["role_clean", "role_source"])
        w.writeheader()
        w.writerows(rows)

    if todo:
        with open(AI_TODO, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["job_id", "title", "summary"], extrasaction="ignore")
            w.writeheader()
            w.writerows(todo)
        print(f"{len(todo)} rows still need an AI label -> {AI_TODO}")

    print(f"{len(rows)} rows -> {OUT_CSV}")
    print("role_clean:", Counter(r["role_clean"] or "(unlabelled)" for r in rows).most_common())
    print("role_source:", Counter(r["role_source"] or "(none)" for r in rows).most_common())
    print("by role and source:")
    for (role, src), n in sorted(Counter((r["role_clean"], r["role_source"]) for r in rows).items()):
        print(f"  {role or '(unlabelled)':20s} {src or '-':5s} {n}")


if __name__ == "__main__":
    main()
