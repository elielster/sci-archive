"""Rebuild the two query piles (with text) from the id-only key files and the page index.

python3 -I src/pile_from_ids.py [--db data/midrash.sqlite] [--keys ../keys] [--out tracks/private]
Writes <out>/joins_key_verified.jsonl (26 verified joins), <out>/joins_key.jsonl (the 36-group key before the
shelfmark audit: role join_unverified read as join), <out>/joins/pile.jsonl, <out>/joins3_key.jsonl and
<out>/joins3/pile.jsonl. Text is read from the local index only.
"""
import argparse, json, os, sqlite3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default='data/midrash.sqlite')
    ap.add_argument('--keys', default='../keys')
    ap.add_argument('--out', default='tracks/private')
    a = ap.parse_args()
    db = sqlite3.connect('file:%s?mode=ro' % a.db, uri=True)
    os.makedirs(a.out + '/joins', exist_ok=True)
    os.makedirs(a.out + '/joins3', exist_ok=True)

    def rows(name):
        with open(os.path.join(a.keys, name), encoding='utf-8') as f:
            return [json.loads(l) for l in f]

    def write(path, items):
        with open(path, 'w', encoding='utf-8') as f:
            for r in items:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')

    def pile(path, key):
        def gen():
            for r in key:
                n, c, t = db.execute('select n_lines, n_chars, text from pages where page_id=?', (int(r['page_id']),)).fetchone()
                yield {'uid': r['uid'], 'n_lines': n, 'n_chars': c, 'text': t}
        write(path, gen())

    old = rows('joins_key_verified.jsonl')
    write(a.out + '/joins_key_verified.jsonl', old)
    orig = []
    for r in old:
        s = {k: v for k, v in r.items() if k != 'unscored_with'}
        if s['role'] == 'join_unverified':
            s['role'] = 'join'
            s['group'] = 'pgp%s' % s['pgpid']
        orig.append(s)
    write(a.out + '/joins_key.jsonl', orig)
    pile(a.out + '/joins/pile.jsonl', old)
    fresh = rows('joins3_key.jsonl')
    write(a.out + '/joins3_key.jsonl', fresh)
    pile(a.out + '/joins3/pile.jsonl', fresh)
    print('old pile pages', len(old), 'fresh pile pages', len(fresh))


if __name__ == '__main__':
    main()
