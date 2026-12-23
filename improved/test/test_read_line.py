"""Made-up image: a dark line with one blended pixel on its edge, and a light line below. The light line must be read at its own height (row 30).
Usage: python3 test/test_read_line.py"""
import ast, os
import numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code', '01_read_figures.py')).read()
ns = {'np': np}
exec(compile(ast.Module([n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)], []), 'f', 'exec'), ns)
im = np.full((40, 1, 3), 255); im[6:10, 0] = (79, 129, 189); im[5, 0] = (183, 210, 225); im[28:33, 0] = (183, 221, 232)
got = ns['centre'](im, 0, np.array((183, 221, 232)), 25, one_run=True)[0]
assert got == 30, got
print('light line read at its own height: passed')
