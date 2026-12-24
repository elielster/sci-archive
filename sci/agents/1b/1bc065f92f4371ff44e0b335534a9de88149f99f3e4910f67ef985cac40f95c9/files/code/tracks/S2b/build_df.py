"""Hashed document frequencies of words and word bigrams over every 4th block of the corpus (text column only)."""
import sys, glob, re, sqlite3, time
sys.path.insert(0, glob.glob('.venv/lib/python*/site-packages')[0])
import numpy as np
from zlib import crc32
B = 22
W = re.compile(r"[א-ת]+")
def norm(t):
    return t.replace("'", '').replace('׳', '').replace('"', '').replace('״', '')
if __name__ == '__main__':
    t0 = time.time()
    df = np.zeros(1 << B, np.int32); n = 0; m = (1 << B) - 1
    c = sqlite3.connect('file:data/midrash.sqlite?mode=ro', uri=True)
    c.execute('pragma cache_size=-4000')
    top = c.execute('select max(page_id) from pages').fetchone()[0]
    for lo in range(0, top + 1, 400):
        if time.time() - t0 > 100:
            break
        for (t,) in c.execute('select text from pages where page_id >= ? and page_id < ?', (lo, lo + 60)):
            if not t: continue
            w = W.findall(norm(t))
            s = set(w); s.update([a + ' ' + b for a, b in zip(w, w[1:])])
            ix = np.fromiter((crc32(x.encode()) & m for x in s), np.int64, len(s))
            np.add.at(df, ix, 1); n += 1
    np.savez_compressed('tracks/S2b/df.npz', df=df, n=n, last=lo, top=top)
    print(n, lo, top, time.time() - t0)
