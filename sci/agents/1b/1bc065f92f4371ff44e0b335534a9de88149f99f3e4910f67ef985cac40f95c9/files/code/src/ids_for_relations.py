"""Print the NLI record ids that src/nli_resolve.py must fetch for the relation lookup, one per line.

python3 -I src/ids_for_relations.py <key.jsonl> <decisions.tsv> [...]
Takes every record id of the key and every record id of an accepted decision row (column 2; accept flag in column 7).
"""
import json, sys

ids = set()
key = {}
for line in open(sys.argv[1], encoding='utf-8'):
    r = json.loads(line)
    key[r['uid']] = r['nli_id']
for name in sys.argv[2:]:
    for line in open(name, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if p[6] == '1':
            ids.add(p[1])
            ids.add(key[p[0]])
print('\n'.join(sorted(ids)))
