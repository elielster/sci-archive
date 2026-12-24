"""Normalize and parse Cairo Geniza shelfmarks (stdlib only).

parse("T-S 13J20.5") -> Shelfmark(library="CUL", collection="T-S 13J",
                                 key="T-S 13J20.5", ...)
`key` is a spelling-normalized identifier; side words (recto/verso) and
"(alt: ...)" notes are moved out of it. A "+" join is split by split_joins().
"""
import re
import unicodedata
from typing import NamedTuple


class Shelfmark(NamedTuple):
    raw: str
    library: str      # short code, "" if unrecognized
    collection: str   # e.g. "T-S 13J", "ENA NS", "Moss. IV"
    key: str
    side: str         # "", "recto", "verso", "recto+verso"
    alt: str
    is_range: bool


ROMAN = r"(?:[IVXL]+a?)"

# (pattern on the cleaned string, library, collection template)
RULES = [
    (r"T-S (NS J)", "CUL", "T-S {0}"),
    (r"T-S (AS|NS|Ar|Misc)(?![a-z])", "CUL", "T-S {0}"),
    (r"T-S (\d+J)", "CUL", "T-S {0}"),
    (r"T-S ([A-K])(?=[ .]?\d)", "CUL", "T-S {0}"),
    (r"T-S (\d+)(?![\dJ])", "CUL", "T-S {0}"),
    (r"T-S", "CUL", "T-S"),
    (r"CUL (Or|Add)(?![a-z])", "CUL", "CUL {0}."),
    (r"CUL", "CUL", "CUL"),
    (r"L-G (Ar\. ?I{1,2}|Misc|Bible|Lit|Talm)(?![A-Za-z])", "CUL & Bodl.", "L-G {0}"),
    (r"L-G", "CUL & Bodl.", "L-G"),
    (r"ENA NS", "JTS", "ENA NS"),
    (r"ENA(?![a-z])", "JTS", "ENA"),
    (r"JTS (MS|Krengel|Schechter|Marshall)(?![a-z])", "JTS", "JTS {0}"),
    (r"JTS", "JTS", "JTS"),
    (r"Moss\. (%s)(?=[ ,.]|$)" % ROMAN, "Mosseri", "Moss. {0}"),
    (r"Moss\.", "Mosseri", "Moss."),
    (r"Bodl\. MS (heb|Arab|Opp\. Add|Poc)\.? ?([a-g])(?![a-z])", "Bodl.", "Bodl. MS {0}. {1}"),
    (r"Bodl\.", "Bodl.", "Bodl."),
    (r"BL OR", "BL", "BL OR"),
    (r"BL(?![a-z])", "BL", "BL"),
    (r"AIU (%s(?:\.[A-F](?![a-z]))?)" % ROMAN, "AIU", "AIU {0}"),
    (r"AIU", "AIU", "AIU"),
    (r"JRL (Genizah Ar|Gaster|SERIES [A-Z]|AF|[A-Z])(?![a-z])", "JRL", "JRL {0}"),
    (r"JRL", "JRL", "JRL"),
    (r"Halper(?![a-z])", "CAJS", "Halper"),
    (r"CAJS", "CAJS", "CAJS"),
    (r"(Yevr\.-Arab\. I{1,2}|Yevr\. I{1,3} [A-K]|Yevr\. I?V|Yevr\.)(?![A-Za-z])", "NLR", "{0}"),
    (r"DK(?![a-z])", "MTA", "DK"),
    (r"NLI(?![a-z])", "NLI", "NLI"),
    (r"HUC(?![a-z])", "HUC", "HUC"),
    (r"PUL(?![a-z])", "PUL", "PUL"),
    (r"MIAC(?![a-z])", "MIAC", "MIAC"),
    (r"PER (H|Ar)(?![a-z])", "ONB", "PER {0}"),
    (r"p\. Heid\.", "Heidelberg", "p. Heid."),
    (r"Stras\.", "BNUS", "Stras."),
    (r"UU(?![a-z])", "UU", "UU"),
    (r"F (?=19\d\d\.)", "Freer", "Freer F"),
]
RULES = [(re.compile(p), lib, coll) for p, lib, coll in RULES]


def clean(raw):
    s = unicodedata.normalize("NFC", raw)
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ")
    s = re.sub(r"\s+", " ", s).strip(" ;")
    s = re.sub(r"^(T\s?-?\s?S|TS)(?![A-Za-z])\.?\s*", "T-S ", s, flags=re.I)
    s = re.sub(r"^T-S (as|ns|ar|misc)(?![a-z])",
               lambda m: "T-S " + {"as": "AS", "ns": "NS", "ar": "Ar", "misc": "Misc"}[m[1].lower()],
               s, flags=re.I)
    s = re.sub(r"^T-S (\d+) J(?![a-z])", r"T-S \1J", s)  # historic "13 J"
    s = re.sub(r"^BL\s+Or\.?\s*(?=\d)", "BL OR ", s, flags=re.I)
    s = re.sub(r"^Mosseri\b\.?|^Moss\b\.?", "Moss.", s)
    s = re.sub(r"^(Moss\. %s), *" % ROMAN, r"\1,", s)
    s = re.sub(r"^Bod(?:l|leian)?\.? MS\.? Heb\.? ?", "Bodl. MS heb. ", s, flags=re.I)
    s = re.sub(r"^ENA\s*NS\b", "ENA NS", s, flags=re.I)
    return s


def parse(raw):
    s = clean(raw)
    alt = ""
    m = re.search(r" ?\(alt[.:]? ?([^)]*)\)", s)
    if m:
        alt = m[1].strip()
        s = (s[:m.start()] + s[m.end():]).strip()
    sides = []

    def take(m):
        sides.append("recto" if m[1].lower().startswith("r") else "verso")
        return ""

    s = re.sub(r"[ ,]*\(?\b(recto|verso)\b\)?", take, s, flags=re.I).strip(" ,")
    library, collection = "", ""
    for pattern, lib, template in RULES:
        m = pattern.match(s)
        if m:
            library, collection = lib, template.format(*m.groups())
            break
    # Digits, dash, digits at the end: a folio/item range such as c 13/6-8.
    is_range = bool(re.search(r"[./ ,]\d+ ?- ?\d+[a-z]?$", s))
    return Shelfmark(raw, library, collection, s, "+".join(sorted(set(sides))), alt, is_range)


def split_joins(raw):
    """Split a PGP document shelfmark string on "+" into member strings."""
    return [p.strip() for p in (raw or "").split("+") if p.strip()]


def members(raw):
    """Parsed members of a "+" string, de-duplicated by canonical key."""
    out = {}
    for part in split_joins(raw):
        p = parse(part)
        out.setdefault(p.key, p)
    return list(out.values())
