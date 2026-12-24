"""Synthetic check of retr_neighbour_strata.py and retr_index_baseline.py. python3 -I tests/test_retr_neighbour.py

Groups: A adjacent (ids 10, 11) and hit; B distant (ids 100, 600) and hit at rank 2; C distant (ids 1000, 1050,
gap 50) and missed by the retriever; the index baseline ranks its partner 99th, so it is outside the top 50 too.
"""
import os, sys, json, sqlite3, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, '.tmp'), exist_ok=True)


def main():
    with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, '.tmp')) as d:
        p = lambda n: os.path.join(d, n)
        member = {'a1': ('A', 'r1', 10), 'a2': ('A', 'r2', 11), 'b1': ('B', 'r3', 100), 'b2': ('B', 'r4', 600),
                  'c1': ('C', 'r5', 1000), 'c2': ('C', 'r6', 1050)}
        owner = {pid: rec for _, rec, pid in member.values()}
        conn = sqlite3.connect(p('c.sqlite'))
        conn.execute('CREATE TABLE pages(page_id integer primary key, nli_id text)')
        conn.executemany('INSERT INTO pages VALUES(?,?)', [(i, owner.get(i, 'filler')) for i in range(1, 1201)])
        conn.commit()
        conn.close()
        with open(p('key.jsonl'), 'w') as f:
            for u, (g, rec, pid) in member.items():
                f.write(json.dumps(dict(uid=u, group=g, nli_id=rec, page_id=pid, library='L' + g)) + '\n')
        with open(p('r.tsv'), 'w') as f:
            for u, pid in (('a1', 11), ('b1', 5), ('b1', 600), ('c1', 7)):
                f.write('%s\tx\t1\t1.0\t%d\n' % (u, pid))

        def run(script, *args):
            subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'src', script), *args, '--db', p('c.sqlite')],
                           check=True, stdout=subprocess.DEVNULL)

        def check(out, name, joins, h1, h3, h10, h50, pages_hit10):
            with open(out) as f:
                s = json.load(f)['strata'][name]
            got = tuple(s[k] for k in ('joins', 'hits_at_1', 'hits_at_3', 'hits_at_10', 'hits_at_50', 'query_pages_hit10'))
            assert got == (joins, h1, h3, h10, h50, pages_hit10), (out, name, got)

        run('retr_neighbour_strata.py', p('key.jsonl'), p('r.tsv'), p('s.json'))
        check(p('s.json'), 'all', 3, 1, 2, 2, 2, 2)
        check(p('s.json'), 'adjacent', 1, 1, 1, 1, 1, 1)
        check(p('s.json'), 'non_adjacent', 2, 0, 1, 1, 1, 1)
        check(p('s.json'), 'gap_11-100', 1, 0, 0, 0, 0, 0)
        check(p('s.json'), 'gap_over100', 1, 0, 1, 1, 1, 1)
        check(p('s.json'), 'lib:LB', 1, 0, 1, 1, 1, 1)
        # baseline: A at rank 1 from both pages; B out of window; C partner is 50 ids away, both sides within
        # window 60: 49 nearer distances x 2 pages (no own-record pages among them) -> rank 99 or 100, past top 50
        run('retr_index_baseline.py', p('key.jsonl'), p('i.json'))
        check(p('i.json'), 'all', 3, 1, 1, 1, 1, 2)
        check(p('i.json'), 'non_adjacent', 2, 0, 0, 0, 0, 0)
        with open(p('i.json')) as f:
            ranks = {e['group']: e['best_rank'] for e in json.load(f)['groups']}
        assert ranks == {'A': 1, 'B': None, 'C': 98 + 1}, ranks
    print('PASS')


if __name__ == '__main__':
    main()
