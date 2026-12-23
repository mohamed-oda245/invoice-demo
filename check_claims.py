"""Recompute every number the README states and the page prints, from the CSVs in data/.

The page is static: it ships the outputs rather than running the pipeline, and the build
scripts are not in this repo. So the only thing that can go quietly stale is a number.
This script reads data/*.csv, recomputes the counts and the two money totals, and fails
if README.md or index.html disagrees with them. Standard library only.
"""
import csv
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

READY = "جاهزة للدفع"
REVIEW = "مراجعة"
DUPLICATE = "مكررة"

problems = []


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def money(value):
    return f"{Decimal(value).quantize(Decimal('1'), rounding=ROUND_HALF_UP):,}"


def want(label, got, expected):
    if got != expected:
        problems.append(f"{label}: data says {got!r}, claim says {expected!r}")


raw = rows("data/invoices_raw.csv")
proc = rows("data/invoices_processed.csv")
exc = rows("data/exceptions.csv")

want("invoices in", len(raw), 60)
want("rows out", len(proc), 60)

status = {}
for r in proc:
    status[r["status"]] = status.get(r["status"], 0) + 1

reasons = {}
for r in exc:
    reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1

totals = {READY: Decimal(0), REVIEW: Decimal(0)}
for r in proc:
    if r["status"] in totals:
        totals[r["status"]] += Decimal(r["amount"]) + Decimal(r["vat"] or 0)

# ---- the README's sentences ----
readme = open("README.md", encoding="utf-8").read()
m = re.search(r"(\d+) ready to pay, (\d+) for review, (\d+) duplicates", readme)
if not m:
    problems.append("README: the status-count sentence is missing")
else:
    want("ready in README", status.get(READY, 0), int(m.group(1)))
    want("review in README", status.get(REVIEW, 0), int(m.group(2)))
    want("duplicates in README", status.get(DUPLICATE, 0), int(m.group(3)))

m = re.search(
    r"(\d+) exceptions: (\d+) above the purchase order by more than 5%, "
    r"(\d+) impossible dates, (\d+) with the wrong VAT, (\d+) with no purchase order",
    readme,
)
if not m:
    problems.append("README: the exceptions sentence is missing")
else:
    want("exceptions in README", len(exc), int(m.group(1)))
    want("above-PO in README", reasons.get("أعلى من أمر الشراء بأكثر من 5%", 0), int(m.group(2)))
    want("impossible-date in README", reasons.get("تاريخ مستحيل", 0), int(m.group(3)))
    want("wrong-VAT in README", reasons.get("الضريبة مش 14%", 0), int(m.group(4)))
    want("no-PO in README", reasons.get("بدون أمر شراء", 0), int(m.group(5)))

# ---- the two totals the page prints ----
page = open("index.html", encoding="utf-8").read()
found = re.findall(r'<b class="num">([\d,]+)</b>', page)
if len(found) < 2:
    problems.append("index.html: the two money totals are not in the expected markup")
else:
    want("ready total on page", money(totals[READY]), found[0])
    want("review total on page", money(totals[REVIEW]), found[1])

if problems:
    print("claims do not match the data:")
    for p in problems:
        print("  -", p)
    sys.exit(1)

print(
    f"ok: {len(proc)} invoices, {status.get(READY, 0)} ready / {status.get(REVIEW, 0)} review / "
    f"{status.get(DUPLICATE, 0)} duplicate, {len(exc)} exceptions, "
    f"totals {money(totals[READY])} and {money(totals[REVIEW])} match the page"
)
