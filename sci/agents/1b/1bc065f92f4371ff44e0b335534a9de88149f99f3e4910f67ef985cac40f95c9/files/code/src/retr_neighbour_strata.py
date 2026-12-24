"""Split join-retrieval results by corpus-index neighbourhood.

python3 -I src/retr_neighbour_strata.py <key.jsonl> <ranked.tsv> <out.json> [--db data/midrash.sqlite]

Join groups and partner pages are those of src/retr_corpus_score.py (groups with >= 2 nli_id; partner = key page of the
same group under another nli_id). Totals are cross-checked against that scorer's score().
min_gap  = smallest page_id distance between KEY pages of different member records; adjacent = (min_gap == 1).
min_gap_record / adjacent_record = the same over ALL corpus pages of the member records (needs the db; read-only).
"""
import os, sys, json, argparse, sqlite3, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retr_corpus_score import score

KS = (1, 3, 10, 50)


def load_key(path):
    with open(path, encoding='utf-8') as f:
        return {r['uid']: r for r in map(json.loads, f)}


def join_groups(key):
    groups = collections.defaultdict(list)
    for u, r in key.items():
        groups[r['group']].append(u)
    return {g: us for g, us in groups.items() if len({key[u]['nli_id'] for u in us}) >= 2}


def partners_of(key, us, u):
    return {key[v]['page_id'] for v in us if key[v]['nli_id'] != key[u]['nli_id']}


def gap(pages_by_record):
    """Smallest |a-b| over pages of different records (merge of the sorted union)."""
    xs = sorted((p, n) for n, ps in pages_by_record.items() for p in ps)
    # the closest cross-record pair is always adjacent in sorted order
    ds = [b[0] - a[0] for a, b in zip(xs, xs[1:]) if a[1] != b[1]]
    return min(ds) if ds else None


def band(g):
    return '1' if g <= 1 else '2-10' if g <= 10 else '11-100' if g <= 100 else 'over100'


def stratify(key, ranked, db=None):
    """ranked: uid -> [page_id] best first. Returns the result dict."""
    conn = sqlite3.connect('file:%s?mode=ro' % db, uri=True) if db else None
    if conn:
        conn.execute('PRAGMA cache_size=-4000')
    per = []
    for g, us in sorted(join_groups(key).items()):
        recs = collections.defaultdict(list)
        for u in us:
            recs[str(key[u]['nli_id'])].append(key[u]['page_id'])
        ranks = {}
        for u in us:
            ps = partners_of(key, us, u)
            if ps:
                ranks[u] = next((i + 1 for i, p in enumerate(ranked.get(u, [])) if p in ps), None)
        found = [r for r in ranks.values() if r]
        e = dict(group=g, libraries='/'.join(sorted({key[u].get('library') or 'unknown' for u in us})),
                 min_gap=gap(recs), best_rank=min(found) if found else None,
                 query_pages=len(ranks), query_pages_hit10=sum(1 for r in found if r <= 10))
        e['adjacent'] = e['min_gap'] == 1
        if conn:
            full = {n: [r[0] for r in conn.execute('SELECT page_id FROM pages WHERE nli_id = ?', (n,))] for n in recs}
            e['min_gap_record'] = gap(full)
            e['adjacent_record'] = e['min_gap_record'] == 1
        per.append(e)

    def agg(es):
        d = dict(joins=len(es))
        for k in KS:
            d['hits_at_%d' % k] = sum(1 for e in es if e['best_rank'] and e['best_rank'] <= k)
        d['query_pages'] = sum(e['query_pages'] for e in es)
        d['query_pages_hit10'] = sum(e['query_pages_hit10'] for e in es)
        d['page_recall_at_10'] = round(d['query_pages_hit10'] / d['query_pages'], 4) if d['query_pages'] else None
        return d

    strata = {'all': agg(per), 'adjacent': agg([e for e in per if e['adjacent']]),
              'non_adjacent': agg([e for e in per if not e['adjacent']])}
    for b in ('1', '2-10', '11-100', 'over100'):
        strata['gap_' + b] = agg([e for e in per if band(e['min_gap']) == b])
    if conn:
        strata['record_adjacent'] = agg([e for e in per if e['adjacent_record']])
        strata['record_non_adjacent'] = agg([e for e in per if not e['adjacent_record']])
    for lib in sorted({e['libraries'] for e in per}):
        es = [e for e in per if e['libraries'] == lib]
        strata['lib:' + lib] = agg(es)
        strata['lib:%s|adjacent' % lib] = agg([e for e in es if e['adjacent']])
        strata['lib:%s|non_adjacent' % lib] = agg([e for e in es if not e['adjacent']])

    s = score(key, ranked, set())
    for k in KS:
        assert s['groups_at_%d' % k] == strata['all']['hits_at_%d' % k], ('disagrees with retr_corpus_score', k)
    assert s['join_groups'] == len(per)
    return dict(strata=strata, groups=per)


def table(res):
    print('%-34s %5s %4s %4s %4s %4s %s' % ('stratum', 'joins', '@1', '@3', '@10', '@50', 'pageR@10'))
    for name, d in res['strata'].items():
        print('%-34s %5d %4d %4d %4d %4d %s' % (name, d['joins'], d['hits_at_1'], d['hits_at_3'], d['hits_at_10'],
              d['hits_at_50'], '-' if d['page_recall_at_10'] is None else
              '%.3f (%d/%d)' % (d['page_recall_at_10'], d['query_pages_hit10'], d['query_pages'])))


def write(res, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('key')
    ap.add_argument('ranked')
    ap.add_argument('out')
    ap.add_argument('--db', default='data/midrash.sqlite')
    a = ap.parse_args()
    ranked = collections.defaultdict(list)
    with open(a.ranked, encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\n').split('\t')
            ranked[p[0]].append(int(p[4]))
    res = stratify(load_key(a.key), ranked, a.db)
    res['inputs'] = dict(key=a.key, ranked=a.ranked, db=a.db)
    write(res, a.out)
    table(res)


if __name__ == '__main__':
    main()
