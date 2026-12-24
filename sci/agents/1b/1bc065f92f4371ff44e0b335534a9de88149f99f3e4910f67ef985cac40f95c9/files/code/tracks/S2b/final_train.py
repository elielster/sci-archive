"""Final model: mean of the 5 record-fold boosted trees (5 seeds not used). Threshold = out-of-fold score admitting at most 3 wrong pairs;
strict = at most 0 wrong. Writes model.pkl and the out-of-fold decisions dev_out.tsv."""
import sys, pickle
sys.path.insert(0, 'tracks/S2b')
sys.argv = sys.argv[:1]
from compare import *
print('---- final candidates')
nolog = [x for x in a if x != 'retr_log']
show('GB no retr_log', oof(gb, nolog))
show('GB no retr at all', oof(gb, nr))
show('GB no impostor', oof(gb, [x for x in nolog if x not in ('margin3', 'z', 'retr_ratio')]))
show('GB no layout', oof(gb, [x for x in nolog if not x.startswith('d_')]))
idx = [NAMES.index(n) for n in nolog]; ms = []; s = np.zeros(len(y))
for f in range(5):
    m = H(max_iter=120, learning_rate=0.05, max_leaf_nodes=6, min_samples_leaf=40, l2_regularization=5, random_state=0).fit(X[g != f][:, idx], y[g != f])
    ms.append(m); s[g == f] = m.decision_function(X[g == f][:, idx])
wrong = np.sort(s[~y])[::-1]
thr = float(np.min(s[s > wrong[3]])); strict = float(np.min(s[s > wrong[0]])) if (s > wrong[0]).any() else float(wrong[0]) + 1e-6
pickle.dump(dict(models=ms, idx=idx, thr=thr, strict=strict), open('tracks/S2b/model.pkl', 'wb'))
with open('tracks/S2b/dev_out.tsv', 'w') as fo:
    for k, v in zip(K, s): fo.write('\t'.join(k + ['%.5f' % v, '1' if v >= thr else '0']) + '\n')
print('thr', thr, 'strict', strict)
