"""python3 -I tests/test_retr_corpus.py  (run from the sprint directory)"""
import sys, os, ast, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
os.chdir(ROOT)
import retr_corpus as rc
import retr_corpus_score as sc


def ref_feats(mode):
    """feats() taken from the reference script's source, without running the script."""
    tree = ast.parse(open('src/track_retr_sparse.py', encoding='utf-8').read())
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == 'feats')
            or (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'FOLD')]
    ns = {'MODE': mode}
    exec(compile(ast.Module(body=keep, type_ignores=[]), 'ref', 'exec'), ns)
    return ns['feats']


TEXTS = ['שלום עליכם ][ ורחמים\nת וכ דט\'ר אדלך', 'כתאבי אטאל אללה בקאך, ואדאם עזך ך ם ן', '', '][ a b 12']
# six pages: 1/3 and 2/4 are cross-record partners; page 5 is same-record as page 1; page 6 is noise
ROWS = [(1, 'A', 1, 'מרגלית ספינה כלום'), (2, 'B', 1, 'פלפל קנטאר כלום'), (3, 'C', 1, 'מרגלית ספינה כלום'),
        (4, 'D', 1, 'פלפל קנטאר כלום'), (5, 'A', 2, 'מרגלית ספינה כלום'), (6, 'E', 1, 'אחר לגמרי כלום')]
KEY = {'u%d' % i: {'group': g, 'nli_id': r[1], 'page_id': i}
       for (i, g), r in zip([(1, 'g1'), (2, 'g2'), (3, 'g1'), (4, 'g2'), (5, 'g1'), (6, 'n')], ROWS)}


def run(maxdf):
    q = [('u%d' % r[0], r[1], r[3]) for r in ROWS]
    return rc.build(lambda: iter(ROWS), q, 'w', maxdf, 20)


class T(unittest.TestCase):
    def test_features_equal_reference(self):
        for mode in ('w', 'wc4'):
            f = ref_feats(mode)
            vocab = {x: i for i, x in enumerate(sorted(set().union(*[f(t) for t in TEXTS])))}
            tok = rc.Tokens(mode, vocab, (1 << 30) - 1)
            for t in TEXTS:
                self.assertEqual(rc.feats(t, mode), f(t))
                self.assertEqual(tok.page(t)[1], {vocab[x] for x in f(t)})

    def test_df_cap(self):
        _, info = run(5)     # the common word is on 6 pages
        self.assertEqual(info['features_over_cap'], 1)
        res, info = run(6)   # kept, but idf = log(6/6) = 0
        self.assertEqual(info['features_over_cap'], 0)
        res, info = run(2)   # the words of pages 1,3,5 are on 3 pages: dropped
        self.assertEqual(res['u1'], [])
        self.assertEqual([x[1] for x in res['u2']], [4])

    def test_same_record_excluded(self):
        res, _ = run(5)
        self.assertEqual([x[1] for x in res['u1']], [3])
        self.assertEqual([x[1] for x in res['u3']], [1, 5])
        self.assertAlmostEqual(res['u3'][0][0], 1.0, places=5)

    def test_scorer(self):
        res, _ = run(5)
        ranked = {u: [x[1] for x in v] for u, v in res.items()}
        s = sc.score(KEY, ranked, {1, 2, 3, 4, 5, 6})
        self.assertEqual((s['join_groups'], s['query_pages_with_partner'], s['groups_at_1'], s['page_recall_at_1']),
                         (2, 5, 2, 1.0))
        s = sc.score(KEY, {'u1': [6, 3]}, {1, 3, 6})
        self.assertEqual((s['groups_at_1'], s['groups_at_3'], s['partner_pages_in_corpus'], s['groups_retrievable']),
                         (0, 1, 2, 1))


if __name__ == '__main__':
    unittest.main()
