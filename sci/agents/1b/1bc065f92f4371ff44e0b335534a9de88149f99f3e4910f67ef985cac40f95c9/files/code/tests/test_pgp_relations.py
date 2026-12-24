"""Offline tests (needs data/corpus.sqlite, data/nli_meta.sqlite): python3 -I tests/test_pgp_relations.py"""
import os
import sys
import unittest

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))
from pgp_relations import Relations, key, mentions, named_pgpids, nli_shelf  # noqa: E402


class Spelling(unittest.TestCase):
    def test_variants(self):
        for a, b in [('Ms. T-S 13 J 6.26', 'T-S 13J6.26'), ('T-S NS J 271', 'T-S NS J271'),
                     ('CUL Or.1080 J273', 'CUL Or. 1080 J 273'), ('BL OR 5566D.24', 'BL Or. 5566 D.24')]:
            self.assertEqual(key(a), key(b), (a, b))
        self.assertEqual(key(nli_shelf('Cambridge University Library', 'Ms. Or. 1080 J 273')), key('CUL Or.1080 J273'))
        self.assertEqual(key(nli_shelf('The British Library', 'Ms. Or. 5566D.24')), key('BL OR 5566D.24'))

    def test_library_prefixes(self):
        jts = 'The Jewish Theological Seminary of America'
        for raw in ('ENA Ms. ENA NS 17.25', 'Ms. ENA NS 17.25', 'ENA NS 17.25'):
            self.assertEqual(nli_shelf(jts, raw), 'ENA NS 17.25')
        self.assertEqual(key(nli_shelf('Austrian National Library', 'Rainer Collection H 169')), key('PER H 169'))
        self.assertEqual(key(nli_shelf('Library of Geneva', 'Ms. gen 141')), key('Geneva 141'))
        self.assertEqual(key(nli_shelf('Mosseri, Jacques', 'Ms. VII 155')), key('Moss. VII,155'))

    def test_named_pgpids(self):
        self.assertEqual(named_pgpids('see PGPID 7885.'), {7885})
        self.assertEqual(named_pgpids('(PGPID 9104)'), {9104})
        self.assertEqual(named_pgpids('PGPIDs 508 and 1783'), {508, 1783})
        self.assertEqual(named_pgpids('PGPID 5417, 12th century'), {5417})

    def test_mentions(self):
        self.assertTrue(mentions('see T-S 10 J 17.29.', key('T-S 10J17.29')))
        self.assertTrue(mentions('join: TS 12.5', key('T-S 12.5')))
        self.assertFalse(mentions('see T-S 12.55', key('T-S 12.5')))
        self.assertFalse(mentions('see T-S 12.5.1', key('T-S 12.5')))


class Pairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Relations()

    def check(self, a, b, want, flag=None):
        cls, flags = self.r.classify_shelf(a, b)
        self.assertIn(cls, want, (a, b, cls))
        if flag:
            self.assertIn(flag, flags, (a, b))

    def test_hand_checked(self):
        self.check('T-S K 25.252', 'T-S 24.66', ['MENTIONED'])
        self.check('T-S 20.152', 'T-S 12.5', ['MENTIONED'])
        self.check('T-S 10 J 5.18', 'T-S 13 J 2.6', ['MENTIONED'])
        self.check('T-S 12.91', 'T-S NS J 272', ['JOIN'])
        self.check('T-S 12.91', 'T-S NS J 271', ['UNLINKED', 'ADJACENT'], 'PARTNER_ADJACENT')
        self.check('T-S 13 J 6.26', 'ENA NS 17.25', ['UNLINKED'])
        self.check('T-S 10 J 14.2', 'T-S 10 J 13.6', ['UNLINKED'])
        self.check('Or. 5566D.24', 'Or. 5566D', ['SAME_SHELF'])

    def test_pgpid_reference(self):
        self.check('T-S 18 J 2.7', 'T-S 12.416', ['MENTIONED'])
        self.check('T-S 8 J 18.2', 'T-S 10 J 15.3', ['MENTIONED'])

    def test_co_mentioned(self):
        # PGP 26519 names "T-S Misc.35.11 (PGPID 1357)" and "Moss. VII,142 (PGPID 898)"
        self.check('T-S Misc.35.11', 'Moss. VII,142', ['CO_MENTIONED'])
        self.check('Moss. VII,142', 'T-S Misc.35.11', ['CO_MENTIONED'])
        self.assertIn(26519, self.r.co_mentions(key('T-S Misc.35.11'), key('Moss. VII,142')))
        self.assertFalse(self.r.co_mentions(key('T-S 13 J 6.26'), key('ENA NS 17.25')))

    def test_nli_path_jts(self):
        ids = [i for (i,) in self.r.nli.execute(
            "SELECT nli_id FROM nli_meta WHERE library LIKE '%Jewish Theological%' AND shelfmark LIKE '%ENA NS 17.25'")]
        # the record may be absent from the snapshot; the spelling is then tested through a stand-in row
        shelves = [self.r.shelf(i) for i in ids] or [nli_shelf('The Jewish Theological Seminary of America',
                                                              'ENA Ms. ENA NS 17.25')]
        for s in shelves:
            self.check('T-S 13 J 6.26', s, ['UNLINKED'])

    def test_other(self):
        self.check('', 'T-S 12.5', ['UNRESOLVED'])
        self.check('EVR II B 25', 'EVR II B 26', ['ADJACENT'])


if __name__ == '__main__':
    unittest.main()
