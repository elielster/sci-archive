"""Archive-scale version of src/track_retr_sparse.py: rank corpus pages for the query pages only, in bounded memory.

python3 -I src/retr_corpus.py --out tracks/private/x.tsv [--mode w|wc4] [--mod M | --pile-only] [--maxdf 200]
       [--topk 50] [--bits 24] [--queries f] [--key f] [--db f] [--meta f.json]

Two passes over the kept pages.
 pass 1: exact df and posting list for every query feature (list dropped once df > maxdf); hashed df (crc32 & (2^bits-1),
         one hash, uint32 counters) for ALL features.
 pass 2: page norm = sqrt(sum idf^2 over its features with 2 <= hashed df <= maxdf). A collision only raises a hashed df
         (idf in the norm slightly low, or the feature dropped from the norm). The norm is floored by the exact idf^2 sum
         of the page's kept query features, so a collision cannot push a score above the exact-feature bound.
Score = sum idf^2 over shared kept features / (norm_q * norm_c), idf = log(N/df). Same-record pages are excluded.
The key is read only for the list of records to force into the sample and for the same-record exclusion.
TSV columns: query uid, nli_id, page, score, page_id.
"""
import sys, json, math, time, zlib, sqlite3, argparse, resource, glob
from array import array

sys.path.insert(0, (glob.glob('.venv/lib/python*/site-packages') or [''])[0])
import numpy as np

FOLD = str.maketrans('ךםןףץ', 'כמנפצ')


def feats(text, mode='w'):
    """Copy of feats() in src/track_retr_sparse.py (mode passed as an argument)."""
    ws = [''.join(ch for ch in w.translate(FOLD) if 'א' <= ch <= 'ת') for w in text.split()]
    ws = [w for w in ws if len(w) >= 2]
    bag = set()
    if mode in ('w', 'wb', 'wc4'):
        bag.update(ws)
    if mode == 'wb':
        bag.update(a + ' ' + b for a, b in zip(ws, ws[1:]))
    if mode in ('c4', 'wc4'):
        for w in ws:
            p = '_' + w + '_'
            bag.update('#' + p[i:i + 4] for i in range(len(p) - 3))
    return bag


class Tokens:
    """Per-token cache: token -> (hash ids of its features, its features that are in the query vocabulary).
    Valid for w, c4 and wc4, where a page's bag is the union of its tokens' bags (not for wb)."""

    def __init__(self, mode, vocab, mask, limit=200000):
        self.mode, self.vocab, self.mask, self.limit, self.c = mode, vocab, mask, limit, {}

    def page(self, text):
        hs, vs, c = set(), set(), self.c
        for t in (text or '').split():
            e = c.get(t)
            if e is None:
                f = feats(t, self.mode)
                e = (tuple(zlib.crc32(x.encode()) & self.mask for x in f),
                     tuple(self.vocab[x] for x in f if x in self.vocab))
                if len(c) >= self.limit:
                    c.clear()
                c[t] = e
            hs.update(e[0])
            vs.update(e[1])
        return hs, vs


def build(rows_fn, queries, mode='w', maxdf=200, bits=24, log=lambda *a: None):
    """rows_fn() yields (page_id, nli_id, page, text), same order each call.
    queries: list of (uid, nli_id, text). Returns (results, info); results[uid] = [(score, page_id, nli_id, page)]."""
    assert mode in ('w', 'c4', 'wc4')
    vocab, qf = {}, []
    for uid, rec, text in queries:
        qf.append([vocab.setdefault(x, len(vocab)) for x in sorted(feats(text, mode))])
    V = len(vocab)
    tok = Tokens(mode, vocab, (1 << bits) - 1)
    hdf = np.zeros(1 << bits, dtype=np.uint32)
    df = array('I', bytes(4 * V))
    post = [array('I') for _ in range(V)]
    recs, recid = [], {}
    prec, ppage, pid = array('I'), array('I'), array('I')
    buf = array('I')

    def flush():
        if buf:
            ids, n = np.unique(np.frombuffer(buf, dtype=np.uint32), return_counts=True)
            hdf[ids] += n.astype(np.uint32)
            del buf[:]

    t0 = time.time()
    N = 0
    for page_id, nli, page, text in rows_fn():
        r = recid.get(nli)
        if r is None:
            r = recid[nli] = len(recs)
            recs.append(nli)
        prec.append(r)
        ppage.append(int(page or 0))
        pid.append(page_id)
        hs, vs = tok.page(text)
        buf.extend(hs)
        for v in vs:
            df[v] += 1
            p = post[v]
            if p is not None:
                if df[v] > maxdf:
                    post[v] = None
                elif CAND[0] is None or CAND[0](page_id, nli):
                    p.append(N)
        N += 1
        if len(buf) > 2000000:
            flush()
        if N % 100000 == 0:
            log('pass1', N, round(time.time() - t0, 1))
    flush()
    t1 = time.time()
    log('pass1 done', N, round(t1 - t0, 1))

    wt = np.zeros(1 << bits, dtype=np.float32)
    for s in range(0, 1 << bits, 1 << 20):     # in chunks: no table-sized float64 temporaries
        h, w = hdf[s:s + (1 << 20)], wt[s:s + (1 << 20)]
        ok = (h >= 2) & (h <= maxdf)
        w[ok] = np.log(N / h[ok]) ** 2
    del hdf, h, w, ok
    norm2 = np.zeros(N, dtype=np.float32)
    lens = array('I')
    start = 0

    def flush2():
        nonlocal start
        if lens:
            ln = np.frombuffer(lens, dtype=np.uint32)
            if buf:
                owner = np.repeat(np.arange(len(ln)), ln)
                norm2[start:start + len(ln)] = np.bincount(owner, wt[np.frombuffer(buf, dtype=np.uint32)], len(ln))
            start += len(ln)
            del ln
            del lens[:]
            del buf[:]

    n2 = 0
    for page_id, nli, page, text in rows_fn():
        assert pid[n2] == page_id
        hs, vs = tok.page(text)
        buf.extend(hs)
        lens.append(len(hs))
        n2 += 1
        if len(buf) > 2000000:
            flush2()
    flush2()
    del wt
    t2 = time.time()
    log('pass2 done', n2, round(t2 - t1, 1))

    idf2 = [0.0] * V
    exact = np.zeros(N, dtype=np.float32)
    n_post = 0
    for v in range(V):
        if post[v] is not None and df[v] >= 2:
            idf2[v] = math.log(N / df[v]) ** 2
            a = np.frombuffer(post[v], dtype=np.uint32)
            exact[a] += idf2[v]
            n_post += len(a)
    norm = np.sqrt(np.maximum(norm2, exact))
    norm[norm == 0] = 1.0
    del norm2, exact
    prec_np = np.frombuffer(prec, dtype=np.uint32)

    results = {}
    for (uid, rec, text), fs in zip(queries, qf):
        kept = [v for v in fs if idf2[v] > 0]
        if not kept:
            results[uid] = []
            continue
        parts = [np.frombuffer(post[v], dtype=np.uint32) for v in kept]
        idx = np.concatenate(parts)
        w = np.repeat([idf2[v] for v in kept], [len(a) for a in parts])
        cand, inv = np.unique(idx, return_inverse=True)
        acc = np.bincount(inv, w)
        own = recid.get(rec)
        if own is not None:
            m = prec_np[cand] != own
            cand, acc = cand[m], acc[m]
        if SCORE[0].startswith('sum'):      # director's variant: no length normalisation of the candidate (evidence, not similarity)
            sc = acc.copy()
        else:
            sc = acc / (math.sqrt(sum(idf2[v] for v in kept)) * norm[cand])
        if SCORE[0].endswith('3'):          # require at least 3 shared kept features (two rare words on a tiny page are not enough)
            cnt = np.bincount(inv, minlength=len(m) if own is not None else len(cand))
            if own is not None:
                cnt = cnt[m]
            sc = np.where(cnt >= 3, sc, 0.0)
        order = np.lexsort((cand, -sc))[:50 if TOPK[0] is None else TOPK[0]]
        results[uid] = [(float(sc[i]), pid[cand[i]], recs[prec[cand[i]]], ppage[cand[i]]) for i in order]
    t3 = time.time()
    log('scoring done', round(t3 - t2, 1))
    info = dict(corpus_pages=N, query_pages=len(queries), query_features=V,
                features_kept=sum(1 for x in idf2 if x > 0), features_over_cap=sum(1 for p in post if p is None),
                postings=n_post, mode=mode, maxdf=maxdf, hash_bits=bits, pass1_s=round(t1 - t0, 1),
                pass2_s=round(t2 - t1, 1), score_s=round(t3 - t2, 1))
    return results, info


TOPK = [None]
SCORE = ['cos']
CAND = [None]     # optional predicate (page_id, nli_id) -> bool: only these pages get postings (may be returned as candidates);
#                   df, cap, idf and norms still come from every row (GEN-20261224-08A isolation test, --cand-mod)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    ap.add_argument('--mode', default='w', choices=['w', 'c4', 'wc4'])
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--mod', type=int, default=100)
    g.add_argument('--pile-only', action='store_true')
    ap.add_argument('--maxdf', type=int, default=200)
    ap.add_argument('--topk', type=int, default=50)
    ap.add_argument('--bits', type=int, default=24)
    ap.add_argument('--queries', default='tracks/private/joins/pile.jsonl')
    ap.add_argument('--key', default='tracks/private/joins_key.jsonl')
    ap.add_argument('--db', default='data/midrash.sqlite')
    ap.add_argument('--score', default='cos', choices=['cos', 'cos3', 'sum', 'sum3'])
    ap.add_argument('--cand-mod', type=int, default=0,
                    help='with --mod 1: statistics from all pages, candidates only page_id %% M == 0 or a key record')
    a = ap.parse_args()
    TOPK[0] = a.topk
    SCORE[0] = a.score
    t0 = time.time()
    with open(a.key, encoding='utf-8') as f:
        key = {r['uid']: r for r in map(json.loads, f)}
    with open(a.queries, encoding='utf-8') as f:
        queries = [(d['uid'], key[d['uid']]['nli_id'], d['text']) for d in map(json.loads, f)]
    conn = sqlite3.connect('file:%s?mode=ro' % a.db, uri=True)
    conn.execute('PRAGMA cache_size=-20000')
    sql = 'SELECT page_id, nli_id, page, text FROM pages'
    params = []
    if a.pile_only:
        params = sorted(r['page_id'] for r in key.values())
        sql += ' WHERE page_id IN (%s)' % ','.join('?' * len(params))
    elif a.mod > 1:
        params = sorted(set(str(r.get('force_nli', r['nli_id'])) for r in key.values()))
        sql += ' WHERE page_id %% %d = 0 OR nli_id IN (%s)' % (a.mod, ','.join('?' * len(params)))
    sql += ' ORDER BY page_id'
    if a.cand_mod > 1:
        forced = set(str(r.get('force_nli', r['nli_id'])) for r in key.values())
        cm = a.cand_mod
        CAND[0] = lambda page_id, nli: page_id % cm == 0 or str(nli) in forced
    want ={r['page_id']: r for r in key.values()}
    present, same_text = set(), [0]
    qtext = {want_u: t for want_u, _, t in queries}
    by_pid = {r['page_id']: u for u, r in key.items()}

    def rows():
        for row in conn.execute(sql, params):
            if row[0] in want and row[0] not in present:
                present.add(row[0])
                same_text[0] += qtext.get(by_pid[row[0]]) == row[3]
            yield row

    res, info = build(rows, queries, a.mode, a.maxdf, a.bits, log=lambda *x: print(*x, flush=True))
    with open(a.out, 'w') as g:
        for uid, _, _ in queries:
            for s, page_id, nli, page in res[uid]:
                g.write('%s\t%s\t%d\t%.5f\t%d\n' % (uid, nli, page, s, page_id))
    info.update(mod=None if a.pile_only else a.mod, pile_only=a.pile_only, topk=a.topk,
                key_pages_present=len(present), query_text_identical_to_db=same_text[0],
                total_s=round(time.time() - t0, 1), peak_rss_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
    info['pages_per_s_both_passes'] = round(info['corpus_pages'] / max(0.1, info['pass1_s'] + info['pass2_s']))
    with open(a.meta or a.out + '.meta.json', 'w') as g:
        json.dump(dict(info, present_page_ids=sorted(present)), g)
    print(json.dumps(info))


if __name__ == '__main__':
    main()
