"""A second count, written apart from 04_build.py: United States applications with a utility document, first published in 2010, cited
within three publication years by a grant of another application.
Usage: python3 code/06_second_count.py inputs out   Compare with the rule "each application is its own family" in out/shares_variants.tsv."""
import sys, pandas as pd, pyarrow.parquet as pq
inp, out = sys.argv[1:3]
def r(n, cols, f):
    return pd.concat([f(d) for d in pd.read_csv(f'{inp}/patentsview/{n}.tsv.zip', sep='\t', dtype=str, usecols=cols, keep_default_na=False, chunksize=500_000)])
n = lambda s: pd.to_numeric(s, errors='coerce').fillna(-1).astype('int64')
def doc(idc, day): return lambda d: pd.DataFrame({'doc': n(d[idc]), 'y': d[day].str[:4].astype('int16'), 'u': d.patent_type == 'utility'})
g = r('g_patent', ['patent_id', 'patent_type', 'patent_date'], doc('patent_id', 'patent_date')).query('doc > 0')
a = r('g_application', ['patent_id', 'application_id'], lambda d: pd.DataFrame({'doc': n(d.patent_id), 'app': n(d.application_id)})).query('doc > 0 and app > 0')
g = g.merge(a, on='doc'); del a
p = r('pg_published_application', ['pgpub_id', 'application_id', 'patent_type', 'published_date'],
      lambda d: doc('pgpub_id', 'published_date')(d).assign(app=n(d.application_id)))
t = pd.concat([g, p]).groupby('app').agg(y=('y', 'min'), u=('u', 'any')); y = t.y
a2010 = set(t.index[(t.y == 2010) & t.u]); hit = set()
P, A = g.drop_duplicates('doc').set_index('doc').app, p.drop_duplicates('doc').set_index('doc').app; del g, p, t
for name, M in (('patent', P), ('application', A)):
    M = M[M.isin(a2010)]
    for b in pq.ParquetFile(f'{inp}/reduced/cite_{name}.parquet').iter_batches(2_000_000):
        d = b.to_pandas(); d = d[d.cited.isin(M.index)]; c = d.cited.map(M); k = d.citing.map(P); ky = k.map(y)
        hit |= set(c[(k != c) & ky.between(2010, 2013)])
s = f'applications first published in 2010: {len(a2010):,}; cited within three years by another application: {len(hit):,}'
print(s); open(f'{out}/second_count.txt', 'w').write(s + '\n')
