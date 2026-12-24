"""Classify the documented PGP relation between two NLI records (offline, read-only).

python3 -I src/pgp_relations.py <nli_id_a> <nli_id_b>        (from the sprint directory)
python3 -I src/pgp_relations.py --shelf "T-S 12.91" "T-S NS J 272"

Classes, first that applies: UNRESOLVED, SAME_SHELF (equal), JOIN, SAME_SHELF (parent/child), MENTIONED,
CO_MENTIONED (a third PGP description, on neither record, names both shelfmarks or both PGPIDs), ADJACENT,
NOT_IN_PGP, UNLINKED. Flag PARTNER_ADJACENT: b is not a PGP join partner of a, but its shelfmark
is next (running number +-1) to one. "a" is the query side for the flag.
"""
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, 'src'))
from shelfmark import clean, parse  # noqa: E402

# NLI library name (prefix) -> (shelfmark already starts like this, prefix to add otherwise)
PREFIX = [('British Library', 'BL', 'BL '), ('The British Library', 'BL', 'BL '),
          ('The Bodleian', 'Bodl', 'Bodl. MS '), ('Mosseri', 'Moss', 'Moss. '),
          ('Library of the Allia', 'AIU', 'AIU '), ('The University of Ma', 'JRL', 'JRL ')]


def nli_shelf(library, shelf):
    """NLI catalogue spelling -> PGP-like spelling."""
    # JTS rows carry a doubled prefix in shelfmark_norm: "ENA Ms. ENA NS 17.25"
    s = re.sub(r'^\s*(?:ENA\s+)?ms\.?\s+', '', shelf or '', flags=re.I).strip()
    if not s:
        return ''
    library = library or ''
    if library.startswith('Cambridge') and re.match(r'(Or|Add)\b', s):
        return 'CUL ' + s
    s = re.sub(r'^EVR\b\.?', 'Yevr.', s)
    if library.startswith('Austrian National'):
        s = re.sub(r'^Rainer Collection\s+', 'PER ', s)
    if library.startswith('Library of Geneva'):
        s = re.sub(r'^gen\b\.?\s*', 'Geneva ', s, flags=re.I)
    for lib, has, add in PREFIX:
        if library.startswith(lib) and not s.startswith(has):
            return add + s
    return s


def tokens(s):
    """Spelling-free key: runs of letters and digits; 'MS' and Mosseri spelling variants removed."""
    t = re.findall(r'[a-z]+|\d+', s.lower())
    return tuple('moss' if x == 'mosseri' else x for x in t if x != 'ms')


def key(shelf):
    s = re.sub(r'^\s*ms\.?\s+', '', shelf, flags=re.I)
    s = re.sub(r'^(?=Or\.? ?108[01])', 'CUL ', s)     # Or. 1080/1081 are Cambridge series
    s = re.sub(r'^(?=Or)', 'BL ', s)
    return tokens(parse(s).key)


def is_parent(a, b):
    """a is a parent of b: b only adds item numbers, e.g. Or. 5566D -> Or. 5566D.24."""
    return len(a) >= 3 and len(b) > len(a) and b[:len(a)] == a and all(x.isdigit() for x in b[len(a):])


def adjacent(a, b):
    return (len(a) == len(b) and len(a) >= 2 and a[:-1] == b[:-1] and a[-1].isdigit() and b[-1].isdigit()
            and abs(int(a[-1]) - int(b[-1])) == 1)


def mentions(text, k):
    """Does free text name the shelfmark with key k (not as the start of a longer number)?"""
    if k and k[0] in ('cul', 'bl', 'bodl'):
        k = k[1:]
    if len(k) < 2:
        return False
    found = list(re.finditer(r'[a-z]+|\d+', clean_text(text)))
    words = [('moss' if m[0] == 'mosseri' else m[0]) for m in found]
    low = clean_text(text)
    keep = [i for i, w in enumerate(words) if w != 'ms']
    words2 = [words[i] for i in keep]
    n = len(k)
    for i in range(len(words2) - n + 1):
        if tuple(words2[i:i + n]) == k:
            end = found[keep[i + n - 1]].end()
            if not re.match(r'[./,]\d', low[end:end + 2]):
                return True
    return False


def named_pgpids(text):
    '''Document numbers a description names: "PGPID 5417", "PGPIDs 508 and 1783".'''
    out = set()
    for m in re.finditer(r'\bPGP\s?IDs?\b[\s#:]*(\d+(?:\s*(?:,|and\b|&)\s*(?:PGPID\s*)?\d{3,}\b)*)', text or '', re.I):
        out.update(int(x) for x in re.findall(r'\d+', m[1]))
    return out


def clean_text(text):
    return re.sub(r'\bts\b', 't s', (text or '').lower())


class Relations:
    def __init__(self, root=ROOT):
        def ro(name):
            return sqlite3.connect('file:%s?mode=ro' % os.path.join(root, 'data', name), uri=True)
        self.pgp = ro('corpus.sqlite')
        self.nli = ro('nli_meta.sqlite')
        self.docs_of = {}      # shelf key -> pgpids
        self.frags_of = {}     # pgpid -> shelf keys
        for sm, raw, ids in self.pgp.execute('SELECT shelfmark, raw_shelfmark, pgpids FROM fragments'):
            for s in {sm, raw} - {None, ''}:
                self.docs_of.setdefault(key(s), set()).update(int(x) for x in re.findall(r'\d+', ids or ''))
        for pg, sm in self.pgp.execute('SELECT pgpid, shelfmark FROM doc_fragments'):
            if sm:
                self.docs_of.setdefault(key(sm), set()).add(int(pg))
                self.frags_of.setdefault(int(pg), {})[key(sm)] = sm
        self._shelf = {}
        self._index = None     # (number -> pgpids using it, named pgpid -> naming pgpids), built on first use

    def shelf(self, nli_id):
        """PGP-like shelfmark of an NLI record, '' if unresolved."""
        if nli_id not in self._shelf:
            r = self.nli.execute('SELECT library, shelfmark, shelfmark_norm FROM nli_meta WHERE nli_id = ?',
                                 (nli_id,)).fetchone()
            self._shelf[nli_id] = nli_shelf(r[0], r[2] or r[1]) if r else ''
        return self._shelf[nli_id]

    def partners(self, k):
        """Shelf keys sharing a PGP document with k (k itself excluded)."""
        return {f for d in self.docs_of.get(k, ()) for f in self.frags_of.get(d, ())} - {k}

    def _mentioned(self, k_from, k_named):
        for d in self.docs_of.get(k_from, ()):
            r = self.pgp.execute('SELECT description FROM documents WHERE pgpid = ?', (d,)).fetchone()
            if r and (mentions(r[0], k_named) or named_pgpids(r[0]) & self.docs_of.get(k_named, set())):
                return True
        return False

    def _build_index(self):
        numbers, refs = {}, {}
        for d, text in self.pgp.execute('SELECT pgpid, description FROM documents'):
            for x in set(re.findall(r'\d+', text or '')):
                numbers.setdefault(x, set()).add(int(d))
            for x in named_pgpids(text):
                refs.setdefault(x, set()).add(int(d))
        self._index = numbers, refs

    def co_mentions(self, ka, kb):
        """PGPIDs of third documents whose description names both shelf keys, or a PGPID of each."""
        if self._index is None:
            self._build_index()
        numbers, refs = self._index
        da, db = self.docs_of.get(ka, set()), self.docs_of.get(kb, set())
        named_a = set().union(*(refs.get(x, set()) for x in da))
        named_b = set().union(*(refs.get(x, set()) for x in db))
        found = named_a & named_b
        digits = [x for x in ka + kb if x.isdigit()]
        if any(x.isdigit() for x in ka) and any(x.isdigit() for x in kb):
            for d in set.intersection(*(numbers.get(x, set()) for x in digits)) - found:
                r = self.pgp.execute('SELECT description FROM documents WHERE pgpid = ?', (d,)).fetchone()
                if r and mentions(r[0], ka) and mentions(r[0], kb):
                    found.add(d)
        return found - da - db

    def classify_shelf(self, a, b):
        """(class, set of flags) for two shelfmark strings."""
        if not a or not b:
            return 'UNRESOLVED', set()
        ka, kb = key(a), key(b)
        if not ka or not kb:
            return 'UNRESOLVED', set()
        if ka == kb:
            return 'SAME_SHELF', set()
        da, db = self.docs_of.get(ka, set()), self.docs_of.get(kb, set())
        if da & db:
            return 'JOIN', set()
        flags = {'PARTNER_ADJACENT'} if any(adjacent(p, kb) for p in self.partners(ka)) else set()
        if is_parent(ka, kb) or is_parent(kb, ka):
            return 'SAME_SHELF', flags
        if self._mentioned(ka, kb) or self._mentioned(kb, ka):
            return 'MENTIONED', flags
        if self.co_mentions(ka, kb):
            return 'CO_MENTIONED', flags
        if adjacent(ka, kb):
            return 'ADJACENT', flags
        if not da or not db:
            return 'NOT_IN_PGP', flags
        return 'UNLINKED', flags

    def classify(self, nli_a, nli_b):
        return self.classify_shelf(self.shelf(nli_a), self.shelf(nli_b))


def main(argv):
    r = Relations()
    if len(argv) == 3 and argv[0] == '--shelf':
        a, b = argv[1:]
    elif len(argv) == 2:
        a, b = r.shelf(argv[0]), r.shelf(argv[1])
    else:
        sys.exit(__doc__)
    cls, flags = r.classify_shelf(a, b)
    print('\t'.join([cls, ','.join(sorted(flags)), a, b]))


if __name__ == '__main__':
    main(sys.argv[1:])
