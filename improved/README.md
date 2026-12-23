# Share of generative AI among cited patent families in the United States

Code for Figure 4.6 of Calvino, Haerle and Liu, "Is Generative AI a General Purpose Technology?" (OECD Artificial Intelligence Papers
No. 40, 2025, https://doi.org/10.1787/704e2d12-en). The authors published no code and no data. See [the report](../IMPROVEMENT-REPORT.md).

## Scripts, in order
| script | what it does |
|---|---|
| code/01_read_figures.py | reads the plotted values of Figures 4.6 and A A.1 off the paper's PDF (targets, never inputs) |
| code/02_fetch.py | downloads the small PatentsView files from Zenodo and checks their MD5 |
| code/03_reduce_citations.py | reads the two citation files as a stream and keeps the lines that can matter |
| code/04_build.py | families, publication years, citations within three years, shares |
| code/05_checks.py | compares with the paper, writes out/checks.txt |
| code/06_second_count.py | a separate count of cited applications of 2010 |
| code/07_second_count_families.py | a separate count of the default rule, all years |

## Inputs
- The generative AI families of the World Intellectual Property Organization: https://www.wipo.int/edocs/pubdocs/en/wipo-pub-2007-tech1.xlsx, saved in inputs/wipo/. Public.
- PatentsView, final release of 31 December 2024, United States Patent and Trademark Office: https://zenodo.org/records/15783125. Public, CC BY 4.0.
- The paper, for script 01 only: https://doi.org/10.1787/704e2d12-en.

Addresses, dates and hashes are in inputs/SOURCES.tsv.

## Run
Python 3.11 with pandas, numpy, scipy, pyarrow, openpyxl, PyMuPDF and Pillow.

    python3 code/01_read_figures.py paper.pdf out/printed_values.tsv
    python3 code/02_fetch.py inputs/patentsview
    python3 code/03_reduce_citations.py patent inputs/reduced/cite_patent.parquet
    python3 code/03_reduce_citations.py application inputs/reduced/cite_application.parquet
    python3 code/04_build.py inputs out
    python3 code/05_checks.py out
    python3 code/06_second_count.py inputs out
    python3 code/07_second_count_families.py inputs out

Downloads: 4.7 GB in all, 1.5 GB kept, about 45 minutes. The calculation takes about 6 minutes and 4 GB of memory; the two second counts take about 8 minutes more.
`bash test/run_test.sh` runs the calculation on tiny made-up files with a known answer.

## Rules and switches
The rules are in out/choices.tsv. There are no switches to set: script 04 computes the default rule and five others in one run
(out/shares.tsv, out/shares_variants.tsv).
