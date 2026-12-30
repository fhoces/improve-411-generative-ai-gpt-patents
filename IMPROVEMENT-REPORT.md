# Improvement report: generative AI among cited patents

| | |
|---|---|
| Study | Is Generative AI a General Purpose Technology?: Implications for Productivity and Policy |
| Authors | Flavio Calvino, Daniel Haerle and Sarah Liu, 2025 |
| Version used | OECD Artificial Intelligence Papers No. 40, June 2025, https://doi.org/10.1787/704e2d12-en |
| Census score before | 2 of 6: no code or data published; the paper counts patents in a public OECD database |
| Census score after | 4 of 6: the whole calculation runs from public files and the share does not match; marks "our code", "stand-in data" |
| Date | 23 December 2026 |
| Done by | Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 8.39 dollars at API list prices: 5.87 for the searches, the code and its checks and 2.52 for the second check and this repository |

## 1. Summary
The authors published neither code nor data for the patent figures. This repository adds code that computes the main one, the share of generative AI among cited patent families filed in the United States, from the public family list the authors used and from public citation records that stand in for the OECD's database. The new score means that anyone can now run the calculation from start to end: the number of cited generative AI families comes close to the paper, but the share comes out higher, because our count of all cited families is smaller than the one the paper's drawings imply.

## 2. What the authors published
The paper only. Its patent figures are drawings with no table. Searched on 23 December 2026:
- GitHub, by title and by author: nothing.
- DataCite, which covers Harvard Dataverse, openICPSR, Zenodo and Dryad: nothing.
- OSF: refuses automated requests, not searched.
- The OECD page of the patent database (http://oe.cd/ipstats): refuses automated requests.
- The World Intellectual Property Organization (WIPO): its list of generative AI patent families, a source of the paper, is public.

## 3. What was improved
- Code for the main output, Figure 4.6, line "Cited GenAI share of all cited" (code/03 to code/05).
- The preparation of the public inputs (code/02 and code/03): the WIPO list, and PatentsView, the open database of the United States patent office, in place of the OECD's database.
- The values of Figures 4.6 and A A.1, read off the drawings (code/01, out/printed_values.tsv). They serve as targets only.

## 4. How it was checked
The first checks were run by the agent that wrote the code. A second agent, which had not built it, ran the calculation again from the reduced citation files (every output identical), reread the paper and wrote the family count in code/07.
- Family list: generative AI families filed in the United States by year against Figure A A.1. Within 2.1 percent in ten of the eleven years, 4.7 percent below in 2016. In 2010, 240 against about 241; in 2020, 1,694 against about 1,696. Passed, with 2016 just outside 4 percent.
- Documents: 14,430 of the 14,431 United States documents on the list for 2010 to 2020 are in PatentsView. Passed.
- Family rule: of 1,398 WIPO families with two or more United States applications, our rule keeps 1,234 whole. Fell short of a full match.
- Generative AI families cited within three years, against Figure A A.1: 201 against about 203 in 2010, 1,254 against about 1,161 in 2020; differences between -8.3 and +8.0 percent.
- Main output, share in percent, against Figure 4.6: 0.102 against about 0.059 in 2010 (73 percent higher), 0.658 against about 0.476 in 2020 (38 percent higher). It rises in both. **Not within 4 percent.** Every year is in out/checks.txt.
- Second count, written apart: applications first published in 2010, 348,811 against 348,835; cited within three years, 227,454 against 229,110. Passed (within 1 percent).
- Second count of the families themselves, written apart (code/07): cited families 198,023 against 198,005 in 2010, 190,577 against 190,547 in 2020; the share is 0.1015 percent in both counts in 2010, and 0.6580 against 0.6581 in 2020. Passed.
- Completeness of the files: PatentsView holds 332,990 utility applications published in 2010 and 219,848 utility patents granted in 2010. The numbers of every year are in out/documents_by_year.tsv; no year is thin.
- A test on tiny made-up files with a known answer: passed.

Where the miss comes from: the denominator. The paper does not print the number of all cited families. Dividing its cited generative AI families by its share gives about 346,000 in 2010 and 244,000 in 2020. We count 198,005 and 190,547. In 2010 to 2014 the implied number is larger than all the utility families we find with a first United States publication in that year, cited or not (290,788 in 2010). So missing citations from other patent offices cannot be the whole reason. The paper's other line gives the same sign: one generative AI family is about 0.0078 percent of all breakthrough patents in 2010, which makes about 12,800 of them, or 4.4 percent of the 290,788 families, where the paper speaks of the top 1 percent. The paper's denominator probably counts something else, or counts it in another way. Its words (Box 4.1 and the note of Figure 4.6: simple patent families filed at the United States office, published from 2010 to 2020, a 3-year citation window) are the ones our rule follows, and they settle no other rule. We did not adjust our rules to come closer.

## 5. What it does not do
- It does not use the OECD's patent database.
- It does not compute the second line of Figure 4.6 (breakthrough patents), whose drawn values are only read, or Figures 4.7 to 4.11.
- It does not test the paper's main claim, which is in words: that generative AI may qualify as a general-purpose technology.

## 6. Choices the paper does not state
All are in out/choices.tsv, and the main rules were fixed before any result. The ones that matter:
- Family: applications joined by a continuation, a division, a reissue or the same foreign priorities. Families on the WIPO list keep WIPO's definition.
- Year: WIPO's publication year for generative AI families, the first United States publication for the others.
- Cited within three years: the citing family was first published in the same year or up to three years later. Counting citing families first published earlier as well gives 0.099 percent in 2010 and 0.637 in 2020.
- Denominator: families with a utility patent or application.

Five other rules were computed. None is within 4 percent at both ends. The closest in 2020 treats each application as its own family (0.513, 8 percent higher), and it is 48 percent higher in 2010 (out/shares_variants.tsv).

## 7. How to get the data
- WIPO family list: public, one spreadsheet, https://www.wipo.int/edocs/pubdocs/en/wipo-pub-2007-tech1.xlsx.
- PatentsView, release of 31 December 2024: public, CC BY 4.0, https://zenodo.org/records/15783125.
- The OECD's Intellectual Property Database, March 2025: held by the OECD, http://oe.cd/ipstats. Not obtained; the conditions of access were not checked.

The repository holds no data.

## 8. How to run it
Python 3.11 with pandas, numpy, scipy, pyarrow, openpyxl, PyMuPDF and Pillow. From the folder `improved/`:

    python3 code/01_read_figures.py paper.pdf out/printed_values.tsv
    python3 code/02_fetch.py inputs/patentsview
    python3 code/03_reduce_citations.py patent inputs/reduced/cite_patent.parquet
    python3 code/03_reduce_citations.py application inputs/reduced/cite_application.parquet
    python3 code/04_build.py inputs out
    python3 code/05_checks.py out
    python3 code/06_second_count.py inputs out
    python3 code/07_second_count_families.py inputs out

The first command needs the paper's PDF; its result is already in out/printed_values.tsv. About 45 minutes of downloads and 15 minutes of computing, 4 GB of memory, 1.5 GB of disk.

## 9. Files
The authors published no files. Everything is in `improved/`.
- code/: the seven scripts. test/: the made-up tests and their result.
- out/: shares.tsv (main result), shares_variants.tsv (the default and the other rules), family_check.tsv, second_count.txt, second_count_families.tsv, documents_by_year.tsv, checks.txt, choices.tsv, printed_values.tsv, run logs.
- inputs/SOURCES.tsv: addresses, dates and hashes of the inputs.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
