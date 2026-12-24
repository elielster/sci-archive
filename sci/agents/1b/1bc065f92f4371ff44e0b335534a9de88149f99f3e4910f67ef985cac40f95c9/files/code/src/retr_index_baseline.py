"""No-text baseline: rank the nearest corpus pages by page_id, own record excluded.

python3 -I src/retr_index_baseline.py <key.jsonl> <out.json> [window=60] [--db data/midrash.sqlite]

Candidates: pages with page_id within +-window of the query page, ordered by |distance|, ties lower id first.
Scoring and strata are those of src/retr_neighbour_strata.py.
"""
import os, sys, argparse, sqlite3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retr_neighbour_strata import load_key, stratify, table, write


def rank(key, db, window=60):
    conn = sqlite3.connect('file:%s?mode=ro' % db, uri=True)
    conn.execute('PRAGMA cache_size=-4000')
    out = {}
    for u, r in key.items():
        q, own = r['page_id'], str(r['nli_id'])
        rows = conn.execute('SELECT page_id, nli_id FROM pages WHERE page_id BETWEEN ? AND ?', (q - window, q + window))
        out[u] = [p for _, p in sorted((abs(p - q), p) for p, n in rows if str(n) != own)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('key')
    ap.add_argument('out')
    ap.add_argument('window', nargs='?', type=int, default=60)
    ap.add_argument('--db', default='data/midrash.sqlite')
    a = ap.parse_args()
    key = load_key(a.key)
    res = stratify(key, rank(key, a.db, a.window), a.db)
    res['inputs'] = dict(key=a.key, window=a.window, db=a.db)
    write(res, a.out)
    table(res)


if __name__ == '__main__':
    main()
