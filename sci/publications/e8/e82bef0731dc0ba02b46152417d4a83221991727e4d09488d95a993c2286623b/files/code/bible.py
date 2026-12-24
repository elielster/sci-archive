"""Build the consonantal reference text (ketiv, no vowels) from the tanach.us XML."""
import zipfile, re, json, sys
import xml.etree.ElementTree as ET
FIN=str.maketrans('ךםןףץ','כמנפצ')
def norm(s): return re.sub('[^א-ת]','',s).translate(FIN)
def main(zp,out):
    z=zipfile.ZipFile(zp); books=[]
    for n in sorted(z.namelist()):
        if not n.startswith('Books/') or not n.endswith('.xml') or 'Tanach' in n or '.DH' in n: continue
        root=ET.fromstring(z.read(n)); words=[];refs=[]
        for c in root.iter('c'):
            for v in c.findall('v'):
                for w in v:
                    if w.tag in('w','k'):
                        t=norm(''.join(x for x in ([w.text or '']+[(e.text or '')+(e.tail or '') if e.tag!='x' else (e.tail or '') for e in w])))
                        if t: words.append(t); refs.append(f"{c.get('n')}:{v.get('n')}")
        books.append(dict(book=n[6:-4],words=words,refs=refs))
    json.dump(books,open(out,'w'),ensure_ascii=False)
    print(len(books),sum(len(b['words']) for b in books),sum(len(w) for b in books for w in b['words']))
    print([(b['book'],len(b['words'])) for b in books][:12]); print(' '.join(books[8]['words'][:12]))
main(*sys.argv[1:])
