"""OOF comparison of model variants: correct pairs / queries when 1, 3, 5, 10, 20 wrong pairs are allowed."""
import sys, glob, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, glob.glob('.venv/lib/python*/site-packages')[0])
sys.path.insert(0, 'tracks/S2b')
import numpy as np
from zlib import crc32
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier as H
from decide import NAMES
T = {}
for l in open('tracks/common/s2_dev/truth.tsv'):
    u, r, p = l.split(); T[u] = r


def load(f):
    z = np.load(f); K = [k.split('\t') for k in z['keys']]
    return z['X'].astype(float), K, np.array([T[k[0]] == k[1] for k in K]), np.array([crc32(T[k[0]].encode()) % 5 for k in K])


X, K, y, g = load('.tmp/S2b/f.npz'); X2, K2, y2, g2 = load('.tmp/S2b/ft.npz')
U = np.array([k[0] for k in K])


def lr(A, b, B, keep):
    m = A.mean(0); s = A.std(0) + 1e-6
    k = [NAMES.index(n) for n in keep]
    c = LogisticRegression(C=0.3, max_iter=500).fit(((A - m) / s)[:, k], b)
    return c.decision_function(((B - m) / s)[:, k])


def gb(A, b, B, keep):
    k = [NAMES.index(n) for n in keep]
    return H(max_iter=120, learning_rate=0.05, max_leaf_nodes=6, min_samples_leaf=40, l2_regularization=5, random_state=0).fit(A[:, k], b).decision_function(B[:, k])


def show(name, s, yy=y, uu=U):
    o = np.argsort(-s); fp = np.cumsum(~yy[o]); r = []
    for m in (0, 1, 3, 5, 10, 20):
        n = int(np.searchsorted(fp, m, side='right')); c = o[:n][yy[o[:n]]]
        r.append('%d:%d/%d' % (m, len(c), len(set(uu[c]))))
    print(name.ljust(26), ' '.join(r), flush=True)


def oof(fn, keep, torn=False, test=None):
    B, gb_ = (X, g) if test is None else test
    s = np.zeros(len(B))
    for f in range(5):
        A = X[g != f]; b = y[g != f]
        if torn: A = np.vstack([A, X2[g2 != f]]); b = np.append(b, y2[g2 != f])
        s[gb_ == f] = fn(A, b, B[gb_ == f], keep)
    return s


a = NAMES
show('LR all', oof(lr, a)); L = oof(lr, a)
show('LR + torn', oof(lr, a, True))
for n in ('global_ev', 'longrun', 'copyfrac', 'd_linelen', 'fuzzy', 'z', 'margin3', 'ev_minus_top'):
    show('LR minus ' + n, oof(lr, [x for x in a if x != n]))
show('LR no layout', oof(lr, [x for x in a if not x.startswith('d_')]))
show('LR no impostor', oof(lr, [x for x in a if x not in ('margin3', 'z', 'retr_ratio')]))
G = oof(gb, a); show('GB all', G); show('GB+LR', G + L)
show('retr only', X[:, NAMES.index('retr_ratio')])
U2 = np.array([k[0] for k in K2])
nr = [x for x in a if not x.startswith('retr')]
show('torn pages, LR', oof(lr, nr, True, (X2, g2)), y2, U2)
