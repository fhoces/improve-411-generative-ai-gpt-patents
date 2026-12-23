"""Tiny made-up files with a known answer, to test 04_build.py. MADE UP, FOR EXECUTION ONLY."""
import sys, os, zipfile, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
t = sys.argv[1]
def put(name, cols, rows):
    s = '\n'.join(['\t'.join(f'"{c}"' for c in cols)] + ['\t'.join(f'"{c}"' for c in r) for r in rows]) + '\n'
    with zipfile.ZipFile(f'{t}/patentsview/{name}.tsv.zip', 'w') as z: z.writestr(name + '.tsv', s)
# patents: id, application, type, date
P = [(7640598,'11000001','2010-01-05'),(7700001,'11000002','2010-06-01'),(7700002,'11000003','2010-06-01'),(8000001,'12000001','2012-05-01'),
     (8000002,'12000002','2014-06-01'),(8000003,'12000003','2013-03-01'),(8000004,'12000004','2012-07-01')]
put('g_patent', ['patent_id','patent_type','patent_date'], [(a,'utility',d) for a,b,d in P] + [('D0600001','design','2010-02-01')])
put('g_application', ['application_id','patent_id'], [(b,a) for a,b,d in P] + [('29000001','D0600001')])
put('pg_published_application', ['pgpub_id','application_id','patent_type','published_date'], [('20100000009','11000009','utility','2010-03-04')])
cols = ['related_doc_number','published_country','related_doc_type','related_doc_kind']
put('g_us_rel_doc', ['patent_id']+cols, [(8000004,'11000002','US','continuation','parent-doc'), (8000003,'7700002','US','continuation-in-part','parent-grant-document')])
put('pg_us_rel_doc', ['pgpub_id']+cols, [('20100000009','11000009','US','division','child-doc')])
fc = ['priority_claim_sequence','priority_claim_kind','foreign_application_id','filing_date','foreign_country_filed']
put('g_foreign_priority', ['patent_id']+fc, []); put('pg_foreign_priority', ['pgpub_id']+fc, [])
c = pd.DataFrame({'PATENT_FAMILY_ID':[1],'PUBLICATION_YEAR':[2010],'TECHNOLOGY_NAME':['GenAI Total'],'Family Members by Authority':['US - In force(US7640598.B2);CN - Pending(CN1.A)']})
c.to_excel(f'{t}/wipo/wipo-pub-2007-tech1.xlsx', index=False)
S = pa.schema([('citing',pa.int64()),('cited',pa.int64())])
def cite(n, r): pq.write_table(pa.table({'citing':[a for a,b in r],'cited':[b for a,b in r]}, schema=S), f'{t}/reduced/cite_{n}.parquet')
# 8000001 (2012) cites the generative AI patent: counts. 8000002 (2014) cites 7700002 (2010): four years, does not count.
# 8000004 is a continuation of 7700002's neighbour 7700001 and cites it: own family, does not count. 8000003 is a continuation in part of 7700002 and cites it: counts.
cite('patent', [(8000001,7640598),(8000002,7700002),(8000004,7700001),(8000003,7700002)])
cite('application', [(8000001,20100000009)])
# expected in 2010: families 4 (utility), cited 3 (7640598, 7700002, application 20100000009), generative AI cited 1
