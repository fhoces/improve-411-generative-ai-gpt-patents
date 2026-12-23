"""A second count of the default rule (families), written apart from 04_build.py: own reading of the files, own joining of families.
It also counts the families cited by a family first published in an earlier year, which the default rule leaves out.
Usage: python3 code/07_second_count_families.py inputs out     Writes out/second_count_families.tsv and out/documents_by_year.tsv. Compare with out/shares.tsv."""
import sys, re, numpy as np, pandas as pd, pyarrow.parquet as pq
inp, out = sys.argv[1:3]
def rd(n, cols): return pd.read_csv(f'{inp}/patentsview/{n}.tsv.zip', sep='\t', dtype=str, keep_default_na=False, usecols=cols, chunksize=1_000_000)
def num(s):
    v = pd.to_numeric(s, errors='coerce'); p = s.str.extract(r'^([A-Z]+)(\d+)$')
    return v.where(v.notna(), p[0].map({'D': 1e12, 'RE': 2e12, 'PP': 3e12}) + pd.to_numeric(p[1])).fillna(-9).astype('int64')
def ymd(s): return pd.to_numeric(s.str.replace('-', '')).astype('int32')
def appno(s): return pd.to_numeric(s.str.replace('/', ''), errors='coerce').fillna(-1).astype('int64')
# documents
P = pd.concat([pd.DataFrame({'doc': num(d.patent_id), 'ymd': ymd(d.patent_date), 'u': d.patent_type.eq('utility')}) for d in rd('g_patent', ['patent_id', 'patent_type', 'patent_date'])])
A = pd.concat([pd.DataFrame({'doc': num(d.patent_id), 'app': appno(d.application_id)}) for d in rd('g_application', ['patent_id', 'application_id'])])
P = P[P.doc > 0].merge(A.drop_duplicates('doc'), on='doc'); del A
Q = [pd.DataFrame({'doc': num(d.pgpub_id), 'ymd': ymd(d.published_date), 'u': d.patent_type.eq('utility'), 'app': appno(d.application_id)})
     for d in rd('pg_published_application', ['pgpub_id', 'application_id', 'patent_type', 'published_date'])]
D = pd.concat([P] + Q, ignore_index=True).sort_values('doc').drop_duplicates('doc').reset_index(drop=True); del P, Q
doc, app = D.doc.to_numpy(), D.app.to_numpy()
def at(x): x = np.asarray(x); k = np.minimum(np.searchsorted(doc, x), len(doc) - 1); return np.where(doc[k] == x, k, -1)
# how many utility documents the files hold in each year
q = D[D.u & (D.ymd // 10000).between(2010, 2020)]
pd.crosstab(q.ymd // 10000, np.where(q.doc > 2e10, 'applications_published', 'patents_granted')).rename_axis(index='year', columns=None).to_csv(f'{out}/documents_by_year.tsv', sep='\t'); del q
# links between applications
kinds = {'continuation', 'division', 'divisional', 'reissue', 'continuation-reissue'}; E = []
for n, c in (('g_us_rel_doc', 'patent_id'), ('pg_us_rel_doc', 'pgpub_id')):
    for d in rd(n, [c, 'related_doc_number', 'published_country', 'related_doc_type', 'related_doc_kind']):
        d = d[d.related_doc_type.isin(kinds) & d.published_country.isin(['US', ''])]
        if not len(d): continue
        k = at(num(d[c])); v = num(d.related_doc_number.str.replace('[/,]', '', regex=True)).to_numpy(); m = at(v)
        b = np.where(d.related_doc_kind.str.contains('grant').to_numpy(), np.where(m >= 0, app[m], -1), v)
        ok = (k >= 0) & (b > 0) & (b < 1e8); E.append(np.unique(np.c_[app[k[ok]], b[ok]], axis=0))
F = []
for n, c in (('g_foreign_priority', 'patent_id'), ('pg_foreign_priority', 'pgpub_id')):
    for d in rd(n, [c, 'foreign_application_id', 'filing_date', 'foreign_country_filed']):
        if not len(d): continue
        k = at(num(d[c])); s = d.foreign_country_filed + d.filing_date + '#' + d.foreign_application_id.str.replace(r'\D', '', regex=True).str[-6:]
        F.append(pd.DataFrame({'app': app[k], 'h': pd.util.hash_pandas_object(s, index=False).to_numpy()})[k >= 0].drop_duplicates())
if F:
    F = pd.concat(F).drop_duplicates(); F['h2'] = (F.h * np.uint64(0x9E3779B97F4A7C15)) ^ (F.h >> np.uint64(29))
    S = F.groupby('app').agg(x=('h2', 'sum'), lo=('h', 'min'), hi=('h', 'max'), n=('h', 'size')).reset_index()
    S['rep'] = S.groupby(['x', 'lo', 'hi', 'n']).app.transform('min'); E.append(S.loc[S.app != S.rep, ['app', 'rep']].to_numpy()); del F, S
E = np.concatenate(E).astype('int64'); U = np.unique(np.concatenate([app, E.ravel()])); a, b = np.searchsorted(U, E[:, 0]), np.searchsorted(U, E[:, 1])
L = np.arange(len(U))
while True:     # every application takes the smallest label among those it is linked to, until nothing changes
    m = np.minimum(L[a], L[b]); N = L.copy()
    for t in (L[a], L[b], a, b): np.minimum.at(N, t, m)
    N = N[N]; N = N[N]
    if (N == L).all(): break
    L = N
fam = L[np.searchsorted(U, app)].copy(); del U, E, a, b, L, N
# generative AI families of WIPO
w = pd.read_excel(f'{inp}/wipo/wipo-pub-2007-tech1.xlsx'); w = w[w.TECHNOLOGY_NAME.eq('GenAI Total')].drop_duplicates('PATENT_FAMILY_ID')
g = [(i, y, z[:4] + z[4:].zfill(7) if k[0] == 'A' and len(z) >= 10 else z)
     for i, y, m in w[['PATENT_FAMILY_ID', 'PUBLICATION_YEAR', 'Family Members by Authority']].itertuples(index=False)
     for part in str(m).split(';') if part.strip().startswith('US') for z, k in re.findall(r'US(\w+)\.(\w+)', part)]
g = pd.DataFrame(g, columns=['w', 'y', 'd']).drop_duplicates('d'); g['k'] = at(num(g.d)); g = g[g.k >= 0]
wid = pd.factorize(g.w)[0]; base = int(fam.max()) + 1; fam[g.k] = base + wid; NF = base + wid.max() + 1
first = np.full(NF, 9999); np.minimum.at(first, fam, (D.ymd // 10000).to_numpy()); yr = first.copy(); yr[base + wid] = g.y.to_numpy()
ut = np.zeros(NF, bool); ut[fam[D.u.to_numpy()]] = True; ut[base:] = True; G = np.arange(NF) >= base
hit, early = np.zeros(NF, bool), np.zeros(NF, bool)
for n in ('cite_patent', 'cite_application'):
    for t in pq.ParquetFile(f'{inp}/reduced/{n}.parquet').iter_batches(3_000_000):
        p, c = at(t['citing'].to_numpy()), at(t['cited'].to_numpy()); ok = (p >= 0) & (c >= 0); p, c = fam[p[ok]], fam[c[ok]]
        ok = p != c; p, c = p[ok], c[ok]; lag = first[p] - yr[c]; hit[c[(lag >= 0) & (lag < 4)]] = True; early[c[lag < 4]] = True
rows = []
for y in range(2010, 2021):
    s = (yr == y) & ut; n = lambda x: int((s & x).sum())
    rows.append((y, n(G), int(s.sum()), n(hit & G), n(hit), 100 * n(hit & G) / max(n(hit), 1), n(early & G), n(early), 100 * n(early & G) / max(n(early), 1)))
t = pd.DataFrame(rows, columns=['year', 'genai_families', 'all_families', 'genai_cited', 'all_cited', 'share_pct', 'genai_cited_with_earlier_citing', 'all_cited_with_earlier_citing', 'share_pct_with_earlier_citing'])
t.to_csv(f'{out}/second_count_families.tsv', sep='\t', index=False, float_format='%.5f'); print(t.to_string(index=False))
