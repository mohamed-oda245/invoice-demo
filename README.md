# Invoice automation demo (Arabic, RTL)

[![claims check](https://github.com/mohamed-oda245/invoice-demo/actions/workflows/check.yml/badge.svg)](https://github.com/mohamed-oda245/invoice-demo/actions/workflows/check.yml)

Sixty supplier invoices in, a checked sheet out, with the run log and the exceptions table visible on the page itself.

**Live:** https://mohamed-oda245.github.io/invoice-demo/

![The demo page](preview.png)

## What it does

- matches every invoice to its purchase order
- checks the VAT line against 14%
- flags impossible dates, duplicate invoices, and invoices with no purchase order
- writes one status per invoice: ready to pay, for review, or duplicate
- keeps a run log of every step, and a separate exceptions table with the reason for each

## The numbers, from the CSVs in `data/`

- 60 invoices in, 60 rows out
- 37 ready to pay, 15 for review, 8 duplicates
- 15 exceptions: 8 above the purchase order by more than 5%, 3 impossible dates, 2 with the wrong VAT, 2 with no purchase order
- the money totals on the page are VAT-inclusive and reconcile to `data/invoices_processed.csv`

## The check

`python3 check_claims.py` reads the CSVs in `data/` and recomputes every number above: the counts, the status split, the exception breakdown, and the two money totals printed on the page. It fails if `README.md` or `index.html` disagrees with the data, so this README cannot quote an older run.

It was shown to fail before the badge went up, twice: changing "37 ready to pay" to "38" here failed with `ready in README: data says 37, claim says 38`, and moving one invoice from ready to review in `data/invoices_processed.csv` failed on four counts and both totals.

`.github/workflows/check.yml` runs it on every push to `main`, and the badge at the top is that run.

## Files

| File | What it is |
|---|---|
| `data/invoices_raw.csv` | the 60 invoices as they arrived |
| `data/invoices_processed.csv` | the same 60 after checking, with status and reason per invoice |
| `data/run_log.csv` | one line per step of the run |
| `data/exceptions.csv` | every invoice that needs a human, with the reason |
| `index.html` | the page; it reads the four files with relative paths, so the `data` folder name matters |
| `check_claims.py` | recomputes every number in this README and on the page from the CSVs |

## What is invented

All of it. The 60 invoices and 40 purchase orders use fictional supplier names, and no real customer data is in this repo. The figures on the page are computed from these files on every run.

## What it is not

Not a production system and not connected to any accounting package. The page is static: it ships the outputs rather than running the pipeline. The author's `build.py` and `page.py`, used to regenerate those outputs, are not part of this repo.

Built by [the5vs](https://the5vs-site.vercel.app).
