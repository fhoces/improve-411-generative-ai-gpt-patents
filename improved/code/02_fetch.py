"""Download the small PatentsView files (USPTO, final release of 31 December 2024, CC BY 4.0, Zenodo record 15783125).
Usage: python3 code/02_fetch.py inputs/patentsview
Every file is checked against the MD5 that Zenodo lists. The two citation files are handled by 03_reduce_citations.py."""
import sys, os, json, hashlib, urllib.request, subprocess
out = sys.argv[1]
want = ['g_application.tsv.zip','g_patent.tsv.zip','pg_published_application.tsv.zip',
        'g_us_rel_doc.tsv.zip','pg_us_rel_doc.tsv.zip','g_foreign_priority.tsv.zip','pg_foreign_priority.tsv.zip',
        '_README.pdf']
rec = json.load(urllib.request.urlopen('https://zenodo.org/api/records/15783125'))
info = {f['key']: f for f in rec['files']}
for k in want:
    p = os.path.join(out, k); md5 = info[k]['checksum'].split(':')[1]
    if not (os.path.exists(p) and hashlib.md5(open(p,'rb').read()).hexdigest() == md5):
        subprocess.run(['curl','-sS','-L','--retry','3','-o',p,f'https://zenodo.org/records/15783125/files/{k}?download=1'], check=True)
        assert hashlib.md5(open(p,'rb').read()).hexdigest() == md5, k
    print(k, os.path.getsize(p), md5, 'ok', flush=True)
