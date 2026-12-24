# Director's prediction for the single private run of tracks/S2b/decide.py (written before the run, cycle 10)

Frozen files: decide.py sha256 f275f6a4..., model.pkl c5a6589d..., df.npz ee9758de..., PROPOSAL.md add161a5...
S2b's own prediction: >= 4 of 26 joins asserted correctly at precision >= 0.40; refuted below 3 joins or below precision 0.25.

Director (from T40: no torn partner stands out by retrieval score; the stand-out candidates are other documented relations):
- default threshold: at most 2 of 26 joins asserted correctly; precision against the join-only key below 0.15;
- `--thr strict`: 0 or 1 join;
- of the unlabelled asserted pairs with both shelfmarks resolved, at least half will be a relation that PGP documents or that
  is evident from the two descriptions (copy, same case, same writer and addressee, parent / child record).
If S2b reaches 4 joins at precision 0.40 my reading of T40 (text cannot decide physical joins) is wrong for a third of the
retrievable joins and the decision stage deserves the next investment instead of images.
