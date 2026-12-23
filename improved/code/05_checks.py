"""Compare the results with the values read off the paper's figures. Usage: python3 code/05_checks.py out"""
import sys, pandas as pd
out = sys.argv[1]
s = pd.read_csv(f'{out}/shares.tsv', sep='\t').set_index('year'); v = pd.read_csv(f'{out}/shares_variants.tsv', sep='\t')
p = pd.read_csv(f'{out}/printed_values.tsv', sep='\t').pivot(index='year', columns='series', values='value')
L = []; gap = lambda a, b: 100 * (a / b - 1)
def block(title, ours, paper, fmt):
    L.append(title); L.append('year\tours\tpaper (read off the drawing)\tdifference, percent')
    for y in s.index: L.append(f'{y}\t{ours[y]:{fmt}}\t{paper[y]:{fmt}}\t{gap(ours[y], paper[y]):+.1f}')
    L.append('')
block('A. Generative AI families filed in the United States (Figure A A.1, total)', s.genai_families, p.total_genai, '.0f')
block('B. Generative AI families cited within three years (Figure A A.1)', s.genai_cited, p.cited3_genai, '.0f')
block('C. MAIN OUTPUT: share of generative AI families among cited families, percent (Figure 4.6)', s.share_pct, p.cited_genai_share_pct, '.4f')
implied = 100 * p.cited3_genai / p.cited_genai_share_pct
block('D. All cited families (paper: B divided by C, computed by us from two drawings)', s.all_cited, implied, '.0f')
a, b = gap(s.share_pct[2010], p.cited_genai_share_pct[2010]), gap(s.share_pct[2020], p.cited_genai_share_pct[2020])
rise = s.share_pct[2020] > s.share_pct[2010]
L.append(f'Verdict on the main output: 2010 {a:+.1f} percent, 2020 {b:+.1f} percent, rises: {rise}. Within 4 percent at both ends: {"YES" if max(abs(a), abs(b)) <= 4 and rise else "NO"}.')
L.append(''); L.append('E. Other rules (not used for the verdict): share in 2010 and 2020, and difference from the paper in percent')
for r, g in v.groupby('rule', sort=False):
    g = g.set_index('year').share_pct
    L.append(f'{r}\t{g[2010]:.4f}\t{g[2020]:.4f}\t{gap(g[2010], p.cited_genai_share_pct[2010]):+.1f}\t{gap(g[2020], p.cited_genai_share_pct[2020]):+.1f}')
open(f'{out}/checks.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
