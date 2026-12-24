# S2a log (24 Dec 2026, 09:40:49 - 09:55 UTC)

CRITIQUE.md, PROPOSAL.md and the first retr.py were written before any run and the first two are unchanged since.
Final `retr.py` sha256 951eee56b6dd2f9649111ceef9d4311687632f5319f1a4b902b8f51b2027ebca. No private file was opened.
All runs: `python3 -I tracks/S2a/sweep.py <mod> <tag> name:base|new:--opt=v` (sequential, through src/track_run.py at 400 MiB,
scored by src/s2_dev_score.py). One line per run in `runs.txt`, resources in `run_*.json`, TSVs in `.tmp/S2a_*.tsv`.

## All runs (390 queries, 184 records; top 1/3/10/50)
| mod | variant | queries | records | wall s | peak MiB |
|---|---|---|---|---|---|
| 100 | baseline | 123/164/211/280 | 65/81/103/136 | 26 | 206 |
| 100 | as proposed (hub 1) | 124/154/178/194 | 71/89/101/111 | 32 | 145 |
| 100 | hub 0.3 | 149/195/241/285 | 79/102/120/137 | 27 | 145 |
| 100 | **hub 0 (final)** | 143/196/235/292 | 81/105/125/148 | 29 | 145 |
| 100 | words only, hub 1 | 111/138/161/183 | 62/74/86/97 | 22 | 120 |
| 100 | hub 0, idf power 3 | 142/197/237/288 | 81/105/123/143 | 29 | 145 |
| 100 | hub 0, b 0.8 | 133/193/243/299 | 73/101/126/145 | 31 | 145 |
| 10 | baseline | 70/84/129/204 | 32/39/65/99 | 74 | 226 |
| 10 | baseline, cap 20 | 54/74/104/142 | 29/36/51/69 | 72 | 244 |
| 10 | as proposed (hub 1) | 83/114/141/172 | 51/69/80/99 | 86 | 154 |
| 10 | hub 0.3 | 111/156/198/255 | 65/86/100/126 | 86 | 154 |
| 10 | **hub 0 (final)** | 120/162/204/263 | 71/91/112/134 | 97 | 153 |

## Predictions
- More top-10 queries than the baseline at mod 10: held, both as proposed (141) and in the final form (204) against 129.
- **Hub correction (step 4): REFUTED.** Off is better than on: 204 against 141 at mod 10.
- Cap diagnosis: **narrowly missed.** Cap 20 loses 25 of 129 top-10 queries (19.4 %); I had asked for at least 20 %. The cap has
  a real cost, but a tenfold cut does not reproduce the 8 -> 3 fall of the private row. The cap is a part of the collapse,
  competition or something else is the rest. CRITIQUE section 1 leans too hard on the cap.
- Full scale (at least 8 of 26, refuted below 6): untested here; stands unchanged for the final code.

## Change after the proposal
One: default `--hub` 1.0 -> 0.0, chosen after seeing mod 100 and confirmed at mod 10 on the SAME queries. `--hub 1` gives the
version as proposed. Idf power and b were tried and left at their proposed values.

## What is not separated
The final method differs from the baseline in five ways: 4-grams, relative cap, page-length damping instead of cosine, exhaustive
scoring, dropping of near-copies of the query. Only the hub term was ablated. In particular wc4 with a high cap in the
baseline scorer was not run, so I cannot say that this beats the director's 14-of-26 variant at 98k. It does remove
that variant's memory problem. The near-copy rule (over 50 % of the query's evidence mass) dropped 427 pages at mod 10 for 390
queries, 390 of which can be the query pages themselves; its effect on ranks was not measured, nor whether it ever drops a true partner.

## Cost
About 992 pages/s over both passes at mod 10 with 390 queries. Extrapolated to 948,549 pages: about 16 minutes. This is NOT measured,
and pass 2 grows with the number and length of queries, so a batch of 1,000 or more pages may pass 20 minutes. Memory should
grow only by the page-length array (4 bytes a page), the token cache (capped) and the record table; also not measured.

## What the proxy can and cannot tell
- It can compare retrievers for robustness to more decoys: from about 10k (mod 100) to 96k pages (mod 10) the top 10 falls 235 -> 204 (final) and 211 -> 129
  (baseline).
- It cannot predict the private number. Two sides of one sheet share hand, names, subject and catalogue record; torn halves
  may not. The other side is also imaged and transcribed under the same conditions, so shared HTR errors help 4-grams here.
- Queries of one record are not independent; records are the safer count.
- Six variants of mine were compared on one query set, without a held-out part. The gap to the baseline is large against that, the gaps between
  variants of mine (idf power, b, hub 0.3 at mod 100) are not.
