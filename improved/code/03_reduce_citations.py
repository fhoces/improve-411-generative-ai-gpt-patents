"""Read one PatentsView citation file as a stream, never saving it whole, and keep the lines the calculation can use.
Usage: python3 code/03_reduce_citations.py <patent|application> <out.parquet>
Kept: citing patent granted in 2010 or later, cited US document published in 2010 or later (a family first published in 2010 to 2020
has no earlier document). Designs, reissues and plants are kept whatever their year; 04_build.py dates them. Citing and cited documents are told by their numbers. The MD5 of the whole stream is compared with Zenodo's."""
import sys, io, json, time, zlib, hashlib, struct, urllib.request
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq
kind, out = sys.argv[1:3]
name = f'g_us_{kind}_citation.tsv.zip'
cited = {'patent': 'citation_patent_id', 'application': 'citation_document_number'}[kind]
FIRST_2010 = 7640598          # first utility patent granted in 2010 (checked against g_patent.tsv in 04_build.py)
CODE = {'D': 10**12, 'RE': 2 * 10**12, 'PP': 3 * 10**12}    # designs, reissues, plants: a number above every other document number
def number(x):
    v = pd.to_numeric(x, errors='coerce'); q = v.isna()
    if q.any():
        m = x[q].str.extract(r'^(D|RE|PP)0*(\d+)$')
        v[q] = m[0].map(CODE) + pd.to_numeric(m[1])
    return v
rec = json.load(urllib.request.urlopen('https://zenodo.org/api/records/15783125'))
info = {f['key']: f for f in rec['files']}[name]
url = f'https://zenodo.org/records/15783125/files/{name}?download=1'
size, md5 = info['size'], hashlib.md5()
def raw():
    pos, tries = 0, 0
    while pos < size:
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'Range': f'bytes={pos}-'}), timeout=120)
            assert pos == 0 or r.status == 206
            while True:
                b = r.read(1 << 20)
                if not b: break
                pos += len(b); md5.update(b); yield b
        except Exception as e:
            tries += 1; print('resume at', pos, repr(e)[:100], flush=True)
            if tries > 60: raise
            time.sleep(10)
class Unzipped(io.RawIOBase):
    """The first member of the zip, read forward only."""
    def __init__(s): s.g = raw(); s.d = zlib.decompressobj(-15); s.buf = b''; s.n = 0; s.start = False
    def readable(s): return True
    def readinto(s, b):
        while not s.buf:
            try: c = next(s.g)
            except StopIteration: return 0
            if not s.start:
                assert c[:4] == b'PK\x03\x04' and struct.unpack('<H', c[8:10])[0] == 8
                a, e = struct.unpack('<HH', c[26:30]); c = c[30+a+e:]; s.start = True
            if not s.d.eof: s.buf = s.d.decompress(c)
        k = min(len(b), len(s.buf)); b[:k] = s.buf[:k]; s.buf = s.buf[k:]; s.n += k; return k
SCHEMA = pa.schema([('citing', pa.int64()), ('cited', pa.int64())])
u = Unzipped(); w = pq.ParquetWriter(out, SCHEMA, compression='zstd'); seen = kept = 0; t = time.time()
for i, d in enumerate(pd.read_csv(io.BufferedReader(u, 1 << 22), sep='\t', dtype=str, usecols=['patent_id', cited],
                                  chunksize=2_000_000, keep_default_na=False)):
    seen += len(d)
    p, c = number(d['patent_id']), number(d[cited])
    ok = (p >= FIRST_2010) & (c >= (FIRST_2010 if kind == 'patent' else 20100000000))
    if kind == 'application': ok &= c < 20250000000
    kept += int(ok.sum())
    tb = pa.table({'citing': p[ok].astype('int64').to_numpy(), 'cited': c[ok].astype('int64').to_numpy()}, schema=SCHEMA)
    w.write_table(tb)
    if i % 10 == 0: print(f'{seen:,} lines, {kept:,} kept, {time.time()-t:.0f} s', flush=True)
w.close()
for _ in u.g: pass
print('lines', seen, 'kept', kept, 'md5', md5.hexdigest(), 'as listed' if md5.hexdigest() == info['checksum'].split(':')[1] else 'NOT AS LISTED')
