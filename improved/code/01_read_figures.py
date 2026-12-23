"""Read the plotted values of Figure 4.6 (PDF page 33) and Figure A A.1 (PDF page 60) off the images in the paper's PDF.
Usage: python3 code/01_read_figures.py <paper.pdf> <out.tsv>
The axis is calibrated on the grid lines; a point is the middle of the coloured line at the column of its year."""
import sys, io, csv, math
import fitz, numpy as np
from PIL import Image
pdf, out = sys.argv[1:3]
doc = fitz.open(pdf)
def image(page, k):
    return np.array(Image.open(io.BytesIO(doc.extract_image(doc[page-1].get_images()[k][0])['image'])).convert('RGB')).astype(int)
def gridlines(im, x0, x1):
    grey = (abs(im[:, x0:x1] - 217).max(axis=2) < 14).mean(axis=1)
    ys = [y for y in range(5, im.shape[0]-5) if grey[y] > .55]
    groups = []
    for y in ys:
        if groups and y - groups[-1][-1] <= 1: groups[-1].append(y)
        else: groups.append([y])
    return [np.mean(g) for g in groups]
def longest_run(ys):
    """The longest unbroken run of rows: a lone pixel on the edge of another line has a colour close to the light line's."""
    runs = []
    for y in ys:
        if runs and y - runs[-1][-1] == 1: runs[-1].append(y)
        else: runs.append([y])
    return max(runs, key=len) if runs else []
def centre(im, x, rgb, tol=60, lo=0, hi=None, top=None, one_run=False):
    col = [y for y in range(lo, hi or im.shape[0]) if abs(im[y, x] - rgb).max() < tol]
    if one_run: col = longest_run(col)
    if col and top is not None: return col[0] + top, len(col)
    return (np.mean(col), len(col)) if col else (float('nan'), 0)
rows = []
def series(im, name, rgb, xs, conv, tol=60, spread=0, top=None, one_run=False):
    for yr, x in zip(range(2010, 2021), xs):
        c = [centre(im, int(round(x))+dx, np.array(rgb), tol, top=top, one_run=one_run) for dx in range(-spread, spread+1)]
        c = [y for y, n in c if n]
        rows.append((name, yr, conv(np.mean(c)) if c else float('nan')))
im = image(33, 0); g = gridlines(im, 90, 710); print('Figure 4.6 grid', g, im.shape)
step = (g[5]-g[0])/5; f46 = lambda y: (g[5]-y)/step*0.1
w = (713-87)/11; xs = [87+w*(i+.5) for i in range(11)]
series(im, 'cited_genai_share_pct', (79,129,189), xs, f46)
series(im, 'breakthrough_genai_share_pct', (183,221,232), xs, f46, 25, one_run=True)
im = image(60, 0); g = gridlines(im, 95, 740); print('Figure A A.1 grid', g, im.shape)
step = (g[4]-g[0])/4; fa1 = lambda y: 10**((g[4]-y)/step)
w = (743-90)/11; xs = [90+w*(i+.5) for i in range(11)]
series(im, 'total_genai', (79,129,189), xs, fa1, top=2)     # the dotted lines cover its lower edge: upper edge plus half of its 5 pixels
series(im, 'cited3_genai', (155,187,89), xs, fa1, 45, 5)
series(im, 'cited5_genai', (192,80,77), xs, fa1, 45, 5)
with open(out, 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['series','year','value'])
    for r in rows: w.writerow([r[0], r[1], f'{r[2]:.4f}'])
