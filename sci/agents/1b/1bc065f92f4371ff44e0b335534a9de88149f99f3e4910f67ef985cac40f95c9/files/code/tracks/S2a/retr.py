"""S2a: exhaustive, background-corrected streamed retrieval. Same CLI and TSV output as src/retr_corpus.py.

Pass 1: exact df of the query features, page lengths. Pass 2: every block of pages is scored against all queries (sparse
product) and forgotten; a bounded top list per query is kept. No posting lists, so the df cut is a share of N.
Extra options: --cap (share of N), --pow (idf power), --b (length damping), --hub (weight of the background level),
--dup (drop candidates covering more than this share of the query's evidence mass; 1 = off).
--maxdf, --bits and --score of the baseline are accepted and ignored.
TSV columns: query uid, nli_id, page, score, page_id.
"""
import sys, json, math, time, sqlite3, argparse, resource, glob
from array import array

sys.path.insert(0, (glob.glob('.venv/lib/python*/site-packages') or [''])[0])
import numpy as np
import scipy.sparse as sp

FOLD = str.maketrans('ךםןףץ', 'כמנפצ')


def token_feats(t, mode):
    w = ''.join(ch for ch in t.translate(FOLD) if 'א' <= ch <= 'ת')
    if len(w) < 2:
        return ()
    f = set()
    if mode in ('w', 'wc4'):
        f.add(w)
    if mode in ('c4', 'wc4'):
        p = '_' + w + '_'
        f.update('#' + p[i:i + 4] for i in range(len(p) - 3))
    return f


class Tokens:
    def __init__(self, mode, vocab, limit=150000):
        self.mode, self.vocab, self.limit, self.c = mode, vocab, limit, {}

    def page(self, text):
        out, n, c, vocab = set(), 0, self.c, self.vocab
        for t in (text or '').split():
            e = c.get(t)
            if e is None:
                f = token_feats(t, self.mode)
                e = (len(f), tuple(vocab[x] for x in f if x in vocab))
                if len(c) >= self.limit:
                    c.clear()
                c[t] = e
            n += e[0]
            if e[1]:
                out.update(e[1])
        return n, out


def build(rows_fn, queries, a, log):
    t0 = time.time()
    vocab, qi, qj = {}, [], []
    for i, (uid, rec, text) in enumerate(queries):
        fs = set()
        for t in text.split():
            fs.update(token_feats(t, a.mode))
        for x in sorted(fs):
            qi.append(i)
            qj.append(vocab.setdefault(x, len(vocab)))
    Q, V = len(queries), len(vocab)
    tok = Tokens(a.mode, vocab)
    df = np.zeros(V, dtype=np.int64)
    buf, lens = array('I'), array('I')
    N = 0
    for page_id, nli, page, text in rows_fn():
        n, vs = tok.page(text)
        lens.append(n)
        buf.extend(vs)
        N += 1
        if len(buf) > 1000000:
            df += np.bincount(np.frombuffer(buf, dtype=np.uint32), minlength=V)
            buf = array('I')
        if N % 100000 == 0:
            log('pass1', N, round(time.time() - t0, 1))
    if buf:
        df += np.bincount(np.frombuffer(buf, dtype=np.uint32), minlength=V)
    t1 = time.time()
    log('pass1 done', N, round(t1 - t0, 1))
    ln = np.frombuffer(lens, dtype=np.uint32).astype(np.float32)
    damp = 1.0 / (1.0 - a.b + a.b * ln / max(1.0, float(ln.mean())) + 0.25)   # 0.25: floor for tiny pages
    ok = (df >= 2) & (df <= max(200, a.cap * N))
    wt = np.zeros(V, dtype=np.float32)
    wt[ok] = np.log(N / df[ok]) ** a.pow
    qi, qj = np.array(qi), np.array(qj)
    m = ok[qj]
    W = sp.csr_matrix((wt[qj[m]], (qj[m], qi[m])), shape=(V, Q), dtype=np.float32)      # features x queries
    qmass = np.maximum(np.asarray(W.sum(axis=0)).ravel(), 1e-6)
    recs, recid = [], {}
    own = {}
    for i, (uid, rec, text) in enumerate(queries):
        own.setdefault(str(rec), []).append(i)
    K = a.topk
    tops = np.zeros((Q, K), dtype=np.float32)
    tpid = np.zeros((Q, K), dtype=np.int64)
    trec = np.zeros((Q, K), dtype=np.int64)
    tpage = np.zeros((Q, K), dtype=np.int64)
    ndup = 0
    lo, hi = 3, 13
    B = 1000

    def block(ptr, ids, meta, start):
        nonlocal ndup, tops, tpid, trec, tpage
        n = len(meta)
        P = sp.csr_matrix((np.ones(len(ids), dtype=np.float32), np.frombuffer(ids, dtype=np.uint32).astype(np.int32),
                           np.frombuffer(ptr, dtype=np.uint32).astype(np.int32)), shape=(n, V))
        S = (P @ W).toarray()                       # pages x queries
        dup = S > a.dup * qmass
        S *= damp[start:start + n, None]
        if a.hub and Q > hi:
            top = -np.partition(-S, hi, axis=1)[:, :hi]
            top.sort(axis=1)                        # ascending: best is last
            S -= a.hub * top[:, :hi - lo].mean(axis=1)[:, None]
        if a.dup < 1:
            ndup += int(dup.sum())
            S[dup] = 0
        for k, (p, nli, pg) in enumerate(meta):
            if nli in own:
                S[k, own[nli]] = 0
        S = S.T
        kk = min(K, n)
        part = np.argpartition(-S, kk - 1, axis=1)[:, :kk]
        sc = np.take_along_axis(S, part, 1)
        pidb = np.array([x[0] for x in meta])
        rb = np.array([recid.setdefault(x[1], len(recid)) for x in meta])
        pb = np.array([x[2] for x in meta])
        allS = np.concatenate([tops, sc], 1)
        sel = np.argsort(-allS, axis=1, kind='stable')[:, :K]
        tops = np.take_along_axis(allS, sel, 1)
        tpid = np.take_along_axis(np.concatenate([tpid, pidb[part]], 1), sel, 1)
        trec = np.take_along_axis(np.concatenate([trec, rb[part]], 1), sel, 1)
        tpage = np.take_along_axis(np.concatenate([tpage, pb[part]], 1), sel, 1)

    ptr, ids, meta, start = array('I', [0]), array('I'), [], 0
    for page_id, nli, page, text in rows_fn():
        n, vs = tok.page(text)
        ids.extend(vs)
        ptr.append(len(ids))
        meta.append((page_id, str(nli), int(page or 0)))
        if len(meta) == B:
            block(ptr, ids, meta, start)
            start += B
            ptr, ids, meta = array('I', [0]), array('I'), []
            if start % 100000 == 0:
                log('pass2', start, round(time.time() - t1, 1))
    if meta:
        block(ptr, ids, meta, start)
    t2 = time.time()
    recs = list(recid)
    results = {}
    for i, (uid, rec, text) in enumerate(queries):
        results[uid] = [(float(tops[i, k]), int(tpid[i, k]), recs[trec[i, k]], int(tpage[i, k]))
                        for k in range(K) if tops[i, k] > 0]
    info = dict(corpus_pages=N, query_pages=Q, query_features=V, features_kept=int(ok.sum()), dup_dropped=ndup,
                mode=a.mode, cap=a.cap, pow=a.pow, b=a.b, hub=a.hub, dup=a.dup,
                pass1_s=round(t1 - t0, 1), pass2_s=round(t2 - t1, 1))
    return results, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta')
    ap.add_argument('--mode', default='wc4', choices=['w', 'c4', 'wc4'])
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--mod', type=int, default=100)
    g.add_argument('--pile-only', action='store_true')
    ap.add_argument('--maxdf', type=int)
    ap.add_argument('--bits', type=int)
    ap.add_argument('--score')
    ap.add_argument('--topk', type=int, default=50)
    ap.add_argument('--queries', default='tracks/private/joins/pile.jsonl')
    ap.add_argument('--key', default='tracks/private/joins_key.jsonl')
    ap.add_argument('--db', default='data/midrash.sqlite')
    ap.add_argument('--cap', type=float, default=0.05)
    ap.add_argument('--pow', type=float, default=2.0)
    ap.add_argument('--b', type=float, default=0.5)
    ap.add_argument('--hub', type=float, default=0.0)   # proposal: 1.0; refuted on the proxy, see LOG.md
    ap.add_argument('--dup', type=float, default=0.5)
    a = ap.parse_args()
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
    want = set(r['page_id'] for r in key.values())
    present = set()

    def rows():
        for row in conn.execute(sql, params):
            if row[0] in want:
                present.add(row[0])
            yield row

    res, info = build(rows, queries, a, log=lambda *x: print(*x, flush=True))
    with open(a.out, 'w') as g:
        for uid, _, _ in queries:
            for s, page_id, nli, page in res[uid]:
                g.write('%s\t%s\t%d\t%.5f\t%d\n' % (uid, nli, page, s, page_id))
    info.update(mod=None if a.pile_only else a.mod, pile_only=a.pile_only, topk=a.topk, key_pages_present=len(present),
                total_s=round(time.time() - t0, 1), peak_rss_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
    info['pages_per_s_both_passes'] = round(info['corpus_pages'] / max(0.1, info['pass1_s'] + info['pass2_s']))
    with open(a.meta or a.out + '.meta.json', 'w') as g:
        json.dump(dict(info, present_page_ids=sorted(present)), g)
    print(json.dumps(info))


if __name__ == '__main__':
    main()
