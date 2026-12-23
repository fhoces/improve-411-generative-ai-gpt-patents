#!/bin/bash
# Made-up files, known answer: 4 families in 2010, 3 cited, 1 of them generative AI under the default rule; 4 cited when each application stands alone.
# The second count (07) must give the default numbers too. test_read_line.py tests the reading of a drawn line.
cd "$(dirname "$0")/.." && mkdir -p test/in/wipo test/in/patentsview test/in/reduced test/out
python3 test/make_test.py test/in && python3 -W ignore code/04_build.py test/in test/out > /dev/null && python3 -W ignore code/07_second_count_families.py test/in test/out > /dev/null && python3 - <<'P'
import pandas as pd
v = pd.read_csv('test/out/shares_variants.tsv', sep='\t'); v = v[v.year == 2010].set_index('rule')[['genai_families', 'all_families', 'genai_cited', 'all_cited']]
ok = v.loc['default'].tolist() == [1, 4, 1, 3] and v.loc['designs, plants and reissues in the denominator'].tolist() == [1, 5, 1, 3] and v.loc['each application is its own family'].tolist() == [1, 4, 1, 4]
t = pd.read_csv('test/out/second_count_families.tsv', sep='\t').set_index('year').loc[2010]; ok = ok and [int(x) for x in t.iloc[:4]] == [1, 4, 1, 3]
r = 'passed' if ok else 'failed'; open('test/RESULT.txt', 'w').write('MADE UP, FOR EXECUTION ONLY\nfamilies, window, own-family citations, continuation in part, denominator: ' + r + '\n'); print(r)
P
python3 test/test_read_line.py
