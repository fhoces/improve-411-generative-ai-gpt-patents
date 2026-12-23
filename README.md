# Improvement of "Is Generative AI a General Purpose Technology?: Implications for Productivity and Policy" (Calvino, Haerle and Liu)

OECD Artificial Intelligence Papers No. 40, June 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that computes Figure 4.6 (the share of generative AI among cited patent families filed in the United States) from public
files. The share rises as in the paper and comes out higher: 0.10 percent against about 0.06 in 2010, 0.66 against about 0.48 in 2020.
Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1787/704e2d12-en. The authors published no code and no data for it. Section 2 of the report lists the
  places searched.
- **Generative AI patent families** (World Intellectual Property Organization, public): https://www.wipo.int/edocs/pubdocs/en/wipo-pub-2007-tech1.xlsx.
- **PatentsView, release of 31 December 2024** (United States Patent and Trademark Office, public, CC BY 4.0): https://zenodo.org/records/15783125.
  It stands in for the OECD database.
- **OECD Intellectual Property Database, March 2025**, which the authors used: http://oe.cd/ipstats. Not obtained; the conditions of access were not checked.

## Running

Python 3.11 with pandas, numpy, scipy, pyarrow, openpyxl, PyMuPDF and Pillow. From `improved/`:

    bash test/run_test.sh                      # made-up files, a few seconds
    python3 code/02_fetch.py inputs/patentsview
    python3 code/03_reduce_citations.py patent inputs/reduced/cite_patent.parquet
    python3 code/03_reduce_citations.py application inputs/reduced/cite_application.parquet
    python3 code/04_build.py inputs out        # about 6 minutes, 4 GB of memory
    python3 code/05_checks.py out              # comparison with the paper

Save the family list in `inputs/wipo/` first, and make the folders `inputs/patentsview` and `inputs/reduced`. The downloads are 4.7 GB. The other scripts are in `improved/README.md`.
