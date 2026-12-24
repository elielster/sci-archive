"""S2b decision stage: rarity-weighted, run-collapsed agreement judged against the query's own impostors.

python3 -I tracks/S2b/decide.py <queries.jsonl> <candidates.tsv> <out.tsv> [--feats f.npz] [--tear] [--thr x]
Never uses nli_id, page or page_id as evidence (page_id = text lookup only). --tear: stress test, query keeps its upper half of lines,
candidates their lower half. --feats: dump features (training) instead of deciding.
"""
import sys, glob, re, json, math, sqlite3, os
sys.path.insert(0, glob.glob('.venv/lib/python*/site-packages')[0])
import numpy as np
from zlib import crc32
from collections import Counter
HERE = 'tracks/S2b/'
W = re.compile(r"[א-ת]+")
M = (1 << 22) - 1
NAMES = ['ev', 'ev_minus_top', 'margin3', 'z', 'n_units', 'fuzzy', 'longrun', 'copyfrac', 'ev_norm', 'global_ev',
         'd_linelen', 'd_nlines', 'd_habits', 'd_arabic', 'retr_log', 'retr_ratio', 'minlen']
HAB = ["'", '"', '.', ':', '/', '[', ']', '׳', '״', ',']


def norm(t):
    for ch in "'׳\"״":
        t = t.replace(ch, '')
    return t


class Page:
    def __init__(s, t):
        lines = [l for l in t.split('\n') if l.strip()]
        s.w = W.findall(norm(t)); s.set = set(s.w)
        ll = sorted(len(l) for l in lines) or [1]
        s.ll = ll[(3 * len(ll)) // 4]; s.nl = max(1, len(lines))
        n = max(1, len(t))
        s.hab = np.sqrt(np.array([t.count(h) for h in HAB]) / n)
        s.ar = sum(1 for x in s.w if x.startswith('אל')) / max(1, len(s.w))
        s.big = set(zip(s.w, s.w[1:]))


def tear(t, upper):
    l = t.split('\n'); h = len(l) // 2
    return '\n'.join(l[:h] if upper else l[h:])


def dels(x):
    return [x[:i] + x[i + 1:] for i in range(len(x))] + [x]


class Decider:
    def __init__(s):
        z = np.load(HERE + 'df.npz'); s.df = z['df']; s.N = float(z['n']); s.c = {}

    def idf(s, x):
        v = s.c.get(x)
        if v is None:
            if len(s.c) > 200000: s.c.clear()
            v = s.c[x] = math.log(s.N / (1.0 + s.df[crc32(x.encode()) & M]))
        return v

    def query(s, q, cands):
        """q Page, cands list of (Page, retr) -> feature matrix"""
        ldf = Counter()
        for p, _ in cands: ldf.update(q.set & p.set)
        nc = len(cands); F = np.zeros((nc, len(NAMES)))
        rare_q = [x for x in q.set if len(x) >= 5 and s.idf(x) > 7.5]
        dq = {}
        for x in rare_q:
            for d in dels(x): dq.setdefault(d, set()).add(x)
        for i, (p, r) in enumerate(cands):
            sh = q.set & p.set
            # runs of shared words that are contiguous in both pages: one unit of evidence each
            units = {}; run = []; longest = 0; cov = 0; prev = None
            def close(run):
                if not run: return
                b = max(run, key=lambda x: wt[x])
                if wt[b] > 0: units[b] = wt[b]
            wt = {}; g = 0.0
            for x in sh:
                if len(x) < 2: wt[x] = 0.0; continue
                v = s.idf(x)
                g += max(0.0, v - 3.0)
                # genre-conditional rarity: frequency among the other candidates replaces the corpus frequency when higher
                loc = math.log((nc + 1.0) / (ldf[x] - 1 + 0.5)) + 3.0
                wt[x] = max(0.0, min(v, loc) - 3.5)
            for x in q.w:
                if x in sh:
                    if run and (prev, x) in p.big: run.append(x)
                    else:
                        close(run); run = [x]
                    longest = max(longest, len(run)); cov += len(run) > 2
                else:
                    close(run); run = []
                prev = x
            close(run)
            ev = sum(units.values()); top = max(units.values()) if units else 0.0
            fz = set()
            for y in p.set:
                if len(y) >= 5 and y not in q.set:
                    for d in dels(y):
                        if d in dq:
                            for x in dq[d]:
                                if x not in p.set and s.idf(y) > 7.5: fz.add(x)
            L = math.sqrt(max(1, len(q.set)) * max(1, len(p.set)))
            F[i] = [math.log1p(ev), math.log1p(ev - top), 0, 0, math.log1p(sum(1 for v in units.values() if v > 1.5)),
                    math.log1p(len(fz)), math.log1p(longest), cov / max(1, len(q.w)), ev / L, math.log1p(g),
                    abs(math.log(q.ll / p.ll)), abs(math.log(q.nl / p.nl)), float(np.abs(q.hab - p.hab).sum()), abs(q.ar - p.ar),
                    math.log(max(r, 1e-3)), 0, math.log(1 + min(len(q.set), len(p.set)))]
        if nc:
            e = F[:, 0]; o = np.sort(e)[::-1]; o = np.append(o, [0.0, 0.0, 0.0])
            for i in range(nc):
                # third best of the OTHERS, so one other true part does not suppress this one
                F[i, 2] = e[i] - (o[3] if e[i] >= o[2] else o[2])
            F[:, 3] = (e - np.median(e)) / (0.15 + 1.4826 * np.median(np.abs(e - np.median(e))))
            F[:, 3] = np.clip(F[:, 3], -5, 15)
            rr = F[:, 14]; F[:, 15] = rr - np.median(rr)
        return F


def is_self(q, p):
    """same page or second photograph: near-identical word sequence"""
    if not q.set: return not p.set
    j = len(q.set & p.set) / max(1, len(q.set | p.set))
    return j > 0.8


def main():
    a = sys.argv[1:]; torn = '--tear' in a
    if torn: a.remove('--tear')
    opt = {}
    for k in ('--feats', '--thr'):
        if k in a:
            i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    Q = {}
    for l in open(a[0]):
        d = json.loads(l); Q[d['uid']] = d['text']
    D = Decider()
    model = None
    if '--feats' not in opt:
        import pickle
        model = pickle.load(open(HERE + 'model.pkl', 'rb'))
    db = sqlite3.connect('file:data/midrash.sqlite?mode=ro', uri=True); db.execute('pragma cache_size=-4000')
    out = open(a[2], 'w'); X = []; keys = []

    def flush(u, rows):
        if u not in Q: return
        full = Page(Q[u]); q = Page(tear(Q[u], True)) if torn else full
        keep = []; cs = []
        for r in rows:
            t = db.execute('select text from pages where page_id=?', (int(r[4]),)).fetchone()
            t = (t[0] if t else '') or ''
            p = Page(t)
            if is_self(full, p): continue
            if torn: p = Page(tear(t, False))
            keep.append(r); cs.append((p, float(r[3])))
        F = D.query(q, cs)
        if model is None:
            X.append(F.astype(np.float32)); keys.extend(keep); return
        z = sum(m.decision_function(F[:, model['idx']]) for m in model['models']) / len(model['models']) if cs else []
        t = opt.get('--thr', 'thr')  # 'thr' (default), 'strict', or a number
        thr = float(model[t]) if t in model else float(t)
        for r, v in zip(keep, z):
            out.write('\t'.join(r + ['%.5f' % v, '1' if v >= thr else '0']) + '\n')
    cur = None; rows = []
    for l in open(a[1]):
        r = l.rstrip('\n').split('\t')
        if r[0] != cur:
            if cur is not None: flush(cur, rows)
            cur = r[0]; rows = []
        rows.append(r)
    if cur is not None: flush(cur, rows)
    out.close()
    if model is None:
        np.savez(opt['--feats'], X=np.concatenate(X), keys=np.array(['\t'.join(k) for k in keys]))


if __name__ == '__main__':
    main()
