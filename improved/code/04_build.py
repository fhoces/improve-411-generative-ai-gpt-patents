"""Families, first publication years, citations within three years, and the share of generative AI families among cited families.
Usage: python3 code/04_build.py inputs out
Reads inputs/wipo (family list), inputs/patentsview (documents, links) and inputs/reduced (citations). Writes out/shares.tsv,
out/shares_variants.tsv, out/family_check.tsv and out/build.log. Rules: README.md and out/choices.tsv."""
import sys, re, collections
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
inp, out = sys.argv[1:3]
LOG = open(f'{out}/build.log', 'w')
def say(*a): print(*a, flush=True); print(*a, file=LOG, flush=True)
YEARS = range(2010, 2021)
def read(name, cols, keep=None):
    """A PatentsView file in chunks, only the lines that `keep` accepts."""
    parts = []
    for d in pd.read_csv(f'{inp}/patentsview/{name}.tsv.zip', sep='\t', dtype=str, keep_default_na=False, usecols=cols, chunksize=1_000_000):
        parts.append(keep(d) if keep else d)
    return pd.concat(parts, ignore_index=True)

# Documents and applications are held as integers. Patents: their number. Published applications: 11 digits, year first.
# Designs, reissues and plants: a number above every other. Applications: their eight digits.
CODE = {'D': 10**12, 'RE': 2 * 10**12, 'PP': 3 * 10**12}
def number(x):
    v = pd.to_numeric(x, errors='coerce').astype('float64'); q = v.isna()
    if q.any():
        m = x[q].str.extract(r'^(D|RE|PP)0*(\d+)$'); v[q] = m[0].map(CODE) + pd.to_numeric(m[1])
    return v.fillna(-1).astype('int64')
def digits(x): return pd.to_numeric(x.str.replace(r'\D', '', regex=True).str[-15:], errors='coerce').fillna(-1).astype('int64')
def days(x): return (pd.to_datetime(x, errors='coerce').to_numpy().astype('datetime64[D]').astype('int64')).astype('int64')

# 1. Documents: one row per United States publication (application or grant), with its application number.
def small_a(d): return pd.DataFrame({'doc': number(d.patent_id), 'app': digits(d.application_id)}).query('doc >= 0')
def small_p(d): return pd.DataFrame({'doc': number(d.patent_id), 'day': days(d.patent_date), 'util': d.patent_type == 'utility'})
def small_g(d): return pd.DataFrame({'doc': number(d.pgpub_id), 'app': digits(d.application_id), 'day': days(d.published_date), 'util': d.patent_type == 'utility'})
g = read('g_application', ['application_id', 'patent_id'], small_a).merge(read('g_patent', ['patent_id', 'patent_type', 'patent_date'], small_p), on='doc')
docs = pd.concat([g, read('pg_published_application', ['pgpub_id', 'application_id', 'patent_type', 'published_date'], small_g)], ignore_index=True)
del g
bad = (docs.doc < 0) | (docs.day < -100000); say('documents', len(docs), 'dropped, no usable date', int(bad.sum()))
docs = docs[~bad].drop_duplicates('doc').sort_values('doc', ignore_index=True)
DAY2010 = int(np.datetime64('2010-01-01').astype('int64'))
p10 = int(docs.doc[(docs.doc < 10**10) & (docs.day >= DAY2010) & docs.util].min())
say('first utility patent number of 2010:', p10, '(03_reduce_citations.py uses 7640598)'); assert p10 == 7640598
DOC, APP = docs.doc.to_numpy(), docs.app.to_numpy()
def row(x):
    """Row of a document code, -1 when the document is unknown."""
    x = np.asarray(x, dtype='int64'); k = np.searchsorted(DOC, x); k[k == len(DOC)] = 0
    return np.where(DOC[k] == x, k, -1)

# 2. Families: applications joined by continuation, division or reissue links, or by the same set of foreign priorities.
KEEP = r'^(?:continuation|division|divisional|reissue|continuation-reissue)$'
edges = []; tally = collections.Counter()
for name, idc in (('g_us_rel_doc', 'patent_id'), ('pg_us_rel_doc', 'pgpub_id')):
    def links(r):
        tally.update(r.related_doc_type)
        r = r[r.related_doc_type.str.match(KEEP) & r.published_country.isin(['US', ''])]
        k = row(number(r[idc])); grant = r.related_doc_kind.str.contains('grant').to_numpy(); n = digits(r.related_doc_number).to_numpy()
        m = row(n); b = np.where(grant, np.where(m >= 0, APP[m], -1), n)
        ok = (k >= 0) & (b > 0) & (b < 10**8); return pd.DataFrame({'a': APP[k[ok]], 'b': b[ok]})
    edges.append(read(name, [idc, 'related_doc_number', 'published_country', 'related_doc_type', 'related_doc_kind'], links).drop_duplicates())
say('related documents', dict(tally.most_common(12)))
def prio(idc):
    def f(d):
        k = row(number(d[idc])); num6 = d.foreign_application_id.str.replace(r'\D', '', regex=True).str[-6:]
        key = pd.util.hash_array((d.foreign_country_filed + '|' + d.filing_date + '|' + num6).to_numpy(dtype=object))
        return pd.DataFrame({'app': APP[k], 'key': key})[k >= 0]
    return f
cols = ['foreign_application_id', 'filing_date', 'foreign_country_filed']
pr = pd.concat([read('g_foreign_priority', ['patent_id'] + cols, prio('patent_id')), read('pg_foreign_priority', ['pgpub_id'] + cols, prio('pgpub_id'))])
pr = pr.drop_duplicates()
sets = pr.groupby('app').key.agg(['sum', 'size']).reset_index()     # the sum of the hashes stands for the set
sets['first'] = sets.groupby(['sum', 'size']).app.transform('first')
e = sets[sets.app != sets['first']]; edges.append(pd.DataFrame({'a': e.app, 'b': e['first']})); del pr, sets, e
edges = pd.concat(edges, ignore_index=True)
apps = np.unique(np.concatenate([APP, edges.a.to_numpy(), edges.b.to_numpy()])); n = len(apps)
i, j = np.searchsorted(apps, edges.a), np.searchsorted(apps, edges.b)
k, lab = connected_components(coo_matrix((np.ones(len(i), dtype=np.int8), (i, j)), shape=(n, n)), directed=False)
docs['a'] = np.searchsorted(apps, APP); docs['f'] = lab[docs.a]; say('applications', docs.a.nunique(), 'families by our rule', docs.f.nunique())
del edges, apps, lab, i, j

# 3. The generative AI families of WIPO, with their United States documents.
w = pd.read_excel(f'{inp}/wipo/wipo-pub-2007-tech1.xlsx', sheet_name=0)
w = w[w.TECHNOLOGY_NAME == 'GenAI Total'].drop_duplicates('PATENT_FAMILY_ID')
mem = w['Family Members by Authority'].astype(str)
w = w[mem.str.contains(r'\bUS - ')]
rows = []
for fid, yr, m in zip(w.PATENT_FAMILY_ID, w.PUBLICATION_YEAR, w['Family Members by Authority'].astype(str)):
    for x in set(re.findall(r'\bUS([A-Z]*\d+)\.([A-Z]\d?)', m)):
        no, kind = x
        doc = int(no[:4] + no[4:].zfill(7)) if kind.startswith('A') and len(no) >= 10 else no
        rows.append((fid, int(yr), doc))
wd = pd.DataFrame(rows, columns=['wfam', 'wyear', 'doc']); wd['doc'] = number(wd.doc.astype(str)); wd['found'] = row(wd.doc) >= 0
say('WIPO families with a United States document', len(w), '; with a document number', wd.wfam.nunique(), '; with a document found', wd[wd.found].wfam.nunique())
s = wd[wd.wyear.between(2010, 2020)]
say('  published 2010 to 2020: families', s.wfam.nunique(), 'found', s[s.found].wfam.nunique(), '; documents', len(s), 'found', int(s.found.sum()))

# 4. Check of our family rule against WIPO's families.
c = wd[wd.found].merge(docs[['doc', 'f', 'a']], on='doc')
c = c[c.wyear.between(2010, 2020)]
nf, na = c.groupby('wfam').f.nunique(), c.groupby('wfam').a.nunique()
back = c.groupby('f').wfam.nunique()
fc = [('WIPO families checked', len(nf)), ('with more than one United States application', int((na > 1).sum())),
      ('of those, kept in one family by our rule', int(((na > 1) & (nf == 1)).sum())), ('families of our rule that hold two or more WIPO families', int((back > 1).sum())),
      ('families of our rule checked', len(back))]
pd.DataFrame(fc, columns=['item', 'count']).to_csv(f'{out}/family_check.tsv', sep='\t', index=False)
for r in fc: say('  family check:', *r)

# 5. Units. Documents on WIPO's list take WIPO's family; every other document takes ours.
def units(base):
    u = docs[base].to_numpy().astype('int64')
    m = wd[wd.found].drop_duplicates('doc'); r = row(m.doc); wcode = pd.Index(m.wfam.unique())
    u[r] = int(u.max()) + 1 + wcode.get_indexer(m.wfam)
    code, u = np.unique(u, return_inverse=True); N = len(code)
    genai = np.zeros(N, bool); genai[u[r]] = True
    day = docs.day.to_numpy(); fd = np.full(N, 10**9); np.minimum.at(fd, u, day)
    fy = fd.astype('datetime64[D]').astype('datetime64[Y]').astype(int) + 1970
    wy = fy.copy(); wy[u[r]] = m.wyear.to_numpy()
    util = np.zeros(N, bool); util[u[docs.util.to_numpy()]] = True
    return dict(u=u, N=N, genai=genai, fd=fd, fy=fy, wy=wy, util=util, day=day)

# 6. Citations: is a family cited within the window by a grant of another family?
def cited(U):
    f = {v: np.zeros(U['N'], bool) for v in ('year_wipo', 'year_us', 'grant_date', 'days')}; tot = lost = own = 0
    for name in ('cite_patent', 'cite_application'):
        pf = pq.ParquetFile(f'{inp}/reduced/{name}.parquet')
        for b in pf.iter_batches(2_000_000, columns=['citing', 'cited']):
            x, y = row(b.column(0).to_numpy()), row(b.column(1).to_numpy()); tot += len(x)
            ok = (x >= 0) & (y >= 0); lost += int((~ok).sum()); x, y = x[ok], y[ok]
            cu, du = U['u'][x], U['u'][y]; d = cu != du; own += int((~d).sum()); x, cu, du = x[d], cu[d], du[d]
            lag = U['fy'][cu] - U['wy'][du]; f['year_wipo'][du[(lag >= 0) & (lag <= 3)]] = True
            lag = U['fy'][cu] - U['fy'][du]; f['year_us'][du[(lag >= 0) & (lag <= 3)]] = True
            gy = U['day'][x].astype('datetime64[D]').astype('datetime64[Y]').astype(int) + 1970
            lag = gy - U['wy'][du]; f['grant_date'][du[(lag >= 0) & (lag <= 3)]] = True
            lag = U['fd'][cu] - U['fd'][du]; f['days'][du[(lag >= 0) & (lag <= 1096)]] = True
    say('citations read', tot, 'with an unknown document', lost, 'inside a family', own); return f

rows = []
def shares(label, U, flag, year, den):
    for y in YEARS:
        s = (U[year] == y) & den; cs = s & flag
        rows.append((label, y, int((s & U['genai']).sum()), int(s.sum()), int((cs & U['genai']).sum()), int(cs.sum()), 100 * (cs & U['genai']).sum() / cs.sum()))
U = units('f'); F = cited(U); every = np.ones(U['N'], bool)
den = U['util'] | U['genai']
shares('default', U, F['year_wipo'], 'wy', den)
shares('first United States publication for both', U, F['year_us'], 'fy', den)
shares('three years counted in days, United States dates', U, F['days'], 'fy', den)
shares('citing document dated by its grant', U, F['grant_date'], 'wy', den)
shares('designs, plants and reissues in the denominator', U, F['year_wipo'], 'wy', every)
V = units('a'); G = cited(V); shares('each application is its own family', V, G['year_wipo'], 'wy', V['util'] | V['genai'])
t = pd.DataFrame(rows, columns=['rule', 'year', 'genai_families', 'all_families', 'genai_cited', 'all_cited', 'share_pct'])
t.to_csv(f'{out}/shares_variants.tsv', sep='\t', index=False, float_format='%.5f')
t[t.rule == 'default'].drop(columns='rule').to_csv(f'{out}/shares.tsv', sep='\t', index=False, float_format='%.5f')
say(t[t.rule == 'default'].to_string(index=False))
