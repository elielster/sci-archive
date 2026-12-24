"""Record-grouped 5-fold logistic model. train.py <feats.npz> <oof.tsv> [write] [drop=a,b] [only=a,b] [extra=feats2.npz] [target=0.95]"""
import sys, glob, json
sys.path.insert(0, glob.glob('.venv/lib/python*/site-packages')[0])
import numpy as np
from zlib import crc32
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, 'tracks/S2b')
from decide import NAMES
opt = dict(x.split('=') for x in sys.argv[3:] if '=' in x)
truth = {}
for l in open('tracks/common/s2_dev/truth.tsv'):
    u, r, p = l.split(); truth[u] = (r, p)


def load(f):
    z = np.load(f); K = [k.split('\t') for k in z['keys']]
    ok = [i for i, k in enumerate(K) if truth[k[0]][1] != k[4]]
    K = [K[i] for i in ok]
    return z['X'][ok].astype(float), K, np.array([truth[k[0]][0] == k[1] for k in K]), np.array([crc32(truth[k[0]][0].encode()) % 5 for k in K])


X, K, y, g = load(sys.argv[1])
use = np.ones(len(NAMES), bool)
for n in opt.get('drop', '').split(','):
    if n: use[NAMES.index(n)] = False
if 'only' in opt: use = np.array([n in opt['only'].split(',') for n in NAMES])
TX, Ty, Tg = X, y, g
if 'extra' in opt:
    X2, K2, y2, g2 = load(opt['extra']); TX = np.vstack([X, X2]); Ty = np.append(y, y2); Tg = np.append(g, g2)
mu = TX.mean(0); sd = TX.std(0) + 1e-6


def fit(idx):
    m = LogisticRegression(C=0.3, max_iter=500).fit(((TX - mu) / sd * use)[idx], Ty[idx]); return m.coef_[0] * use, float(m.intercept_[0])


s = np.zeros(len(y))
for f in range(5):
    w, b = fit(Tg != f); s[g == f] = ((X[g == f] - mu) / sd) @ w + b
o = np.argsort(-s); tp = np.cumsum(y[o]); pr = tp / np.arange(1, len(o) + 1); t = float(opt.get('target', 0.95))
ok = np.where(pr >= t)[0]; thr = float(s[o[ok[-1]]]) if len(ok) else 99.0
with open(sys.argv[2], 'w') as fo:
    for k, v in zip(K, s): fo.write('\t'.join(k + ['%.5f' % v, '1' if v >= thr else '0']) + '\n')
w, b = fit(np.ones(len(Ty), bool))
print('pos', int(y.sum()), 'thr', round(thr, 3)); print({n: round(float(v), 2) for n, v in zip(NAMES, w)})
if 'write' in sys.argv: json.dump(dict(mu=mu.tolist(), sd=sd.tolist(), w=w.tolist(), b=b, thr=thr, names=NAMES), open('tracks/S2b/model.json', 'w'))
