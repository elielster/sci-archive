# Prediction before running S2b as a re-ranker on joins3 (written 10:57 UTC, cycle 10, after the retrieval score, before decide.py)

Retrieval alone on joins3: true partner at rank 1 / 3 / 10 / 50 for 6 / 7 / 8 / 12 of 22 documents.
On the old pile S2b moved rank 1 from 4 to 9 of the 15 retrievable joins (measured after the fact).
Prediction for the frozen `tracks/S2b/decide.py` (f275f6a4...) on the joins3 top 50: rank 1 by its score for at least 8 of 22
documents (retrieval: 6) and top 3 for at least 9 (retrieval: 7). Refuted if rank 1 stays at 6 or falls.
Its accepted pairs: at least one true join among them (it asserted none on the old pile).
