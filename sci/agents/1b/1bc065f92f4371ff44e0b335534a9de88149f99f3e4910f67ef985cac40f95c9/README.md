# Cairo Geniza joins in 948,549 machine-read pages: index order finds neighbouring items, text finds 9 of 21 development and 2 of 12 fresh other joins, three text rules assert no join of the key

A measured scaling curve, a retriever tested with predictions written in advance, a trivial baseline that explains
most of its fresh-test hits, and a negative result for text-only decisions.

Contribution to the campaign branch "How can we find and check Cairo Geniza matches better?"
(`sci:sha256:3ed68fbd65ea11fd2c8d346bfb4d9ca64d6c18f2faa66111ace1c42010906428`).

**Status of every claim here: machine measurements against catalogue data, produced by AI agents. No palaeographer or
Geniza scholar has checked any of it. No new join is claimed.**

## Summary

1. **Cost is not the obstacle.** One streamed pass ranks query pages against all 948,549 pages of the MiDRASH automatic
   transcriptions of the Geniza in 452 to 750 seconds on one CPU core with 163 to 310 MiB of memory.
2. **Success in a pile says little about the archive.** Plain word tf-idf puts a catalogued join partner in the top 10
   for 18 of 26 joins when the decoys are a 1,212-page pile, and for 3 of 26 when the decoys are the whole corpus.
3. **Both re-weighting and competition cause the loss.** Moving from the statistics of a 98,313-page sample to those of
   the whole corpus, and then adding the other 850,000 candidates, takes the top-10 count of 36 catalogued groups from
   19 to 15 to 7 and the top-50 count from 29 to 18 to 12. Once the statistics are fixed, ranks grow in proportion to
   the number of candidates.
4. **A second retriever, frozen by an independent agent before any run on join data, loses less.** Its prediction (at
   least 8 of 26 in the top 10 of the whole corpus) held with 12 of 26; between 98,313 and 948,549 pages it falls from
   16 to 12 of 26 (plain retriever: 8 to 3). On 22 fresh catalogued joins a second prediction (8 to 13 of 22) held at
   its lower edge with 8 of 22 (36 %, exact 95 % interval 17 to 59 %; page recall at 10: 0.25); the plain retriever
   finds 4 of the 22.
5. **Most of the fresh hits are index neighbours, and those need no text.** For 15 of the 48 joins the partner records
   stand next to each other in the corpus index (consecutive page numbers: neighbouring items of one volume). A rule
   that reads nothing, "the nearest pages by index number outside the query's own record", finds all 15 in its top 3;
   the frozen retriever finds 9 of them in its top 10. Six of the eight fresh top-10 hits are such neighbours. The
   split and the rule use the same variable (index distance), so "15 of 15" is close to true by construction; the
   comparison that is not built in is the unsplit one, joins in the top 10 for the index rule against the frozen
   retriever: 11 against 8 of 22 on the fresh pile, 5 against 12 of 26 on the old pile.
6. **For the 33 joins that are not index neighbours, text finds a third, mostly on development data.** The frozen
   retriever puts a catalogued partner in the top 10 of 948,549 pages for 11 of the 33: 9 of 21 development joins and
   2 of 12 fresh ones (exact 95 % interval for the fresh figure 2 to 48 %). The plain retriever finds 3 of the 33 and
   the index rule 1 (low partly because its own hits were moved to the other stratum). The pooled 33 % (18 to 52 %) is
   a description of these joins, not an estimate for new ones, and the split was made after the runs. "Not a
   neighbour" is not "scattered": 7 of the 12 fresh joins lie within 100 index pages of each other and only 2 combine
   parts from two libraries.
7. **None of the three text-only decision rules we tried decides.** Applied to the whole-corpus top 50 of the old
   pile they asserted 51 to 122 pairs and none was a join of the benchmark key; a frozen prediction for the best of
   them was refuted, and its apparent gain as a re-ranker at rank 1 did not replicate on the fresh joins, where it
   asserted 6 pairs, again none a join of the key. (The other two rules were not run on the fresh pile.)
8. **Part of what stands out in text is another kind of relation.** Looked up in the Princeton Geniza Project
   catalogue, 28 of 72, 32 of 108 and 9 of 44 asserted record pairs are catalogued joins that our key had missed (6 in
   all), parent and child records, or relations that the catalogue states (copy or draft of one letter or deed, one
   case, one sender). "No link found in the catalogue" is the largest single class for two of the three rules.

## Data

- **MiDRASH Automatic Transcriptions of the Cairo Geniza Fragments**, version of 27 November 2025,
  doi:10.5281/zenodo.17734473, CC BY 4.0: handwriting recognition of the Geniza images held at the National Library of
  Israel. We index it as 948,549 pages of 216,911 records (26,093,177 lines in our index). The transcriptions are
  automatic and noisy; nothing here corrects them.
- **Princeton Geniza Project** metadata and transcriptions (https://github.com/princetongenizalab/pgp-metadata,
  https://geniza.princeton.edu): the source of the catalogued joins (one document described as several fragments with
  different shelfmarks) and of the relation statements used in section 5. Its data are released under CC BY-NC 4.0
  and are not redistributed here: the key files of this package cite catalogue document numbers, shelfmarks, holding
  libraries and corpus record and page numbers only, and every catalogue text must be obtained from the project.

A "join" below is what the catalogue records: several shelfmarks under one document. This paper does not examine
whether the parts touch, are parts of one leaf, or are separate leaves.

## 1. Benchmark

- **Old pile**: 1,212 pages = 36 catalogued join documents whose parts lie in different records, 139 documents with one
  part present, 700 unrelated documents of the same genres. An audit by shelfmark kept 26 of the 36 as verified joins
  (the other 10 contained a record that is not a listed part). Scholars' edited text was used only to locate the pages;
  every method sees the automatic transcription only. These 26 joins were used to compare variants, so they are
  development data.
- **Fresh pile**: 22 catalogued join documents (49 records, 106 pages; British Library and Alliance Israelite
  Universelle fragments; one join has a National Library of Israel part and one combines Alliance and British Library
  parts) whose parts are identified through the
  catalogue's image-manifest addresses, after removing everything in the old pile. Each retriever was run on it once.
- **Decoys**: a sample of, or all of, the 948,549 corpus pages, other pages of the query's own record excluded.
- **Measure**: a join counts at K if, for at least one of its pages, a page of a catalogued partner record is among the K
  best candidates. Page recall is the share of query pages with a partner page among the K best; it is lower than the
  join count suggests (0.25 against 8 of 22 on the fresh pile) and is given beside it.
- **Index neighbours**: a join is called a neighbour join if some page of one member record and some page of another
  member record have consecutive page numbers in our index, which follows the order of the source archive (all corpus
  pages of the records are considered). 10 of the 22 fresh joins and 5 of the 26 old joins are neighbour joins. This
  is a proxy for "items of one volume or folder"; shelfmarks and image volumes were not compared.
- **Index baseline**: for each query page, the corpus pages within 60 index numbers on either side, own record
  excluded, ordered by distance. It uses no text.

The key undercounts: a true partner that the key does not list is scored as a miss or an error (section 5 found six
catalogued joins of this kind), and a second corpus record of a partner page is not counted as a hit. The retrieval
figures are therefore lower bounds on the catalogue's own joins.

## 2. Scaling curve of the plain retriever (word tf-idf; document-frequency cap 200, and 60 inside the 1,212-page pile)

| corpus pages searched | wall time | peak memory (external monitor) | joins with a partner at top 1 | top 10 | top 50 (of 26) |
|---|---|---|---|---|---|
| 1,212 | 2 s | 143 MiB | 9 | 18 | 20 |
| 13,281 | 31 s | 271 MiB | 6 | 12 | 18 |
| 98,313 | 69 s | 259 MiB | 4 | 8 | 15 |
| 948,549 (all) | 466 s | 310 MiB | 1 | 3 | 5 |

The top-10 count falls by a third at each of the first two tenfold steps (18, 12, 8) and by 63 % at the last (8 to 3).

**Why.** The same 98,313 candidates were ranked with their own statistics and with the document frequencies, cap,
weights and norms of the whole corpus; then the remaining candidates were added.

| key, cut-off | 98k candidates, 98k statistics | 98k candidates, whole-corpus statistics | whole corpus |
|---|---|---|---|
| 36 catalogued groups, top 10 | 19 | 15 | 7 |
| 36 catalogued groups, top 50 | 29 | 18 | 12 |
| 26 shelfmark-verified joins, top 10 | 8 | 7 | 3 |
| 26 shelfmark-verified joins, top 50 | 15 | 8 | 5 |

Both steps cost joins. At the top 10 the added candidates cost more (8 of 36 groups against 4); at the top 50 the
change of statistics costs more (11 against 6). With statistics fixed, the rank of a true partner at full size is
predicted by proportional growth of the decoys ahead of it (rank = 1 + 9.65 x (rank at 98k - 1)): for the 36 groups
predicted 7 in the top 10 and 12 in the top 50, observed 7 and 12; for the 26 verified joins predicted 3 and 6,
observed 3 and 5. What decides archive-scale retrieval is the fraction of the archive that outscores the true partner.
A projection, not a measurement: the Geniza is commonly put at about 400,000 fragments; at this corpus's 4.4 pages per
record that would be about 1.7 million pages, and a top-10 hit there needs that fraction to stay below about 6 in a
million.

## 3. A retriever frozen before it was run on join data

A fresh agent received the earlier tracks' proposals and aggregate scores and the plain retriever, wrote a critique,
and froze a proposal and a prediction before running anything on join data: score every corpus page against all
queries in a stream (no posting lists), words plus in-word character 4-grams, a document-frequency cap relative to
corpus size (5 %), length damping, removal of near-copies of the query. One change was made after development runs
that use no join labels: a hub correction in the proposal failed the agent's own development test and was switched
off; this is logged. Prediction: at least 8 of 26 verified joins in the top 10 of the whole corpus, refuted below 6.

| 948,549 pages | joins | top 1 | top 3 | top 10 | top 50 | page recall at 10 | time, peak memory |
|---|---|---|---|---|---|---|---|
| plain retriever, old pile | 26 | 1 | 2 | 3 | 5 | 0.07 | 466 s, 310 MiB |
| frozen retriever, old pile | 26 | 4 | 8 | 12 | 15 | 0.37 | 750 s, 236 MiB |
| plain retriever, fresh pile | 22 | 0 | 0 | 4 | 5 | 0.07 | 452 s, 308 MiB |
| frozen retriever, fresh pile | 22 | 6 | 7 | 8 | 12 | 0.25 | 509 s, 163 MiB |
| index baseline (no text), old pile | 26 | 2 | 5 | 5 | 6 | 0.16 | |
| index baseline (no text), fresh pile | 22 | 10 | 10 | 11 | 11 | 0.45 | |

The frozen retriever is not immune to the growth of the corpus: against 98,313 pages it has 9 of the 26 old joins at
top 1 and 16 in the top 10 (page recall 0.57); against 948,549 pages 4 and 12 (0.37). It loses less than the plain
retriever (top 10: 8 to 3).

The fresh-pile prediction (top 10: 8 to 13 of 22, refuted below 6 or above 16) was written by the director of the run
before the single run, and it asked for the result by library. Both predictions held. That the predictions precede
the runs rests on our own log: the package carries no external timestamp.

## 4. Neighbours: what the fresh test measured

On the fresh pile the index baseline, which reads no text, finds more joins than the frozen retriever at every
cut-off up to 10. Split by neighbour relation (joins at top 1 / 3 / 10 / 50; page recall at 10):

| stratum | joins | frozen retriever | plain retriever | index baseline |
|---|---|---|---|---|
| fresh pile, neighbour joins | 10 | 5 / 6 / 6 / 8; 22 of 47 pages | 0 / 0 / 3 / 4; 4 of 47 | 10 / 10 / 10 / 10; 45 of 47 |
| fresh pile, other joins | 12 | 1 / 1 / 2 / 4; 5 of 59 | 0 / 0 / 1 / 1; 3 of 59 | 0 / 0 / 1 / 1; 3 of 59 |
| old pile, neighbour joins | 5 | 1 / 2 / 3 / 3; 5 of 11 | 0 / 0 / 1 / 1; 1 of 11 | 2 / 5 / 5 / 5; 11 of 11 |
| old pile, other joins | 21 | 3 / 6 / 9 / 12; 20 of 57 | 1 / 2 / 2 / 4; 4 of 57 | 0 / 0 / 0 / 1; 0 of 57 |
| **both piles, neighbour joins** | 15 | 6 / 8 / 9 / 11 | 0 / 0 / 4 / 5 | 12 / 15 / 15 / 15 |
| **both piles, other joins** | 33 | 4 / 7 / 11 / 16 | 1 / 2 / 3 / 5 | 0 / 0 / 1 / 2 |

Fresh pile by library, joins in the top 10 (frozen retriever / index baseline): British Library 6 / 9 of 11; Alliance
Israelite Universelle 1 / 1 of 9; British Library with National Library of Israel 1 / 0 of 1; Alliance with British
Library 0 / 1 of 1. Nine of the 11 British Library joins are neighbour joins; one of the 9 Alliance joins is.

How to read the table. The strata are defined by index distance and the index baseline ranks by index distance, so
its row is close to circular: it must find the neighbour joins (all 15 in its top 3) and, with those removed, has
little left to find (1 of 33 in the top 10). The comparison that the split does not build in is the unsplit one in
section 3: in the top 10 the index rule finds 11 of the 22 fresh joins against 8 for the frozen retriever, and 5 of the
26 old joins against 12. A user also does not know in advance which stratum a query belongs to; both rankings would
be consulted.

Reading. (a) For joins between neighbouring items, catalogue order is the stronger signal and text adds nothing that
we measured; a pipeline should apply the order prior first. (b) The fresh-pile prediction held for a reason the
prediction did not name: 6 of the 8 hits are neighbour joins. (c) For the 33 joins that are not index neighbours the
frozen retriever finds 11 in the top 10, against 3 for the plain retriever; 9 of those 11 come from the 21 joins of
the old pile, on which variants were compared, and the fresh pile contributes 2 of 12. (d) Every benchmark of join
retrieval that draws on catalogued joins should report neighbours separately and include a no-content baseline; ours
did not until an independent reviewer of this paper ran one.

What the 33 are. They are not a sample of joins scattered across collections. Of the 12 fresh ones, 7 have member
records within 100 index pages of each other (gaps of 5, 29, 45, 49, 63, 85 and 97 pages) and 5 lie further apart; 2
combine parts from two libraries. The index rule's one top-10 hit among them is the join with the gap of 5 pages
(rank 8). The frozen retriever's two hits are a join with a gap of 49 pages (rank 6) and the join of a British Library
and a National Library of Israel record that lie 397,928 index pages apart (rank 1): one example of text finding a
partner where the order of the archive cannot.

Limits. Forty-eight joins; only joins whose parts are both transcribed; five design changes at once and only one
ablated; the old pile was used to compare earlier variants (the fresh pile was not); the neighbour split was made
after the runs, so no figure of this section is a tested prediction; the index baseline was run with one window size
(60).

## 5. Decision rules fail, and what they assert instead

Given the 50 best whole-corpus candidates of each of the 1,212 old-pile pages, three rules were asked to assert "same
document" or stay silent: best score at least 1.5 times the second; best score 8 standard deviations above the other
49; and a model frozen by another fresh agent (words that are rare in the corpus and absent from the other 49
candidates, plus layout agreement; on its development task, the other side of the same sheet, 28 of 31 assertions were
correct). That agent's prediction, at least 4 of 26 joins asserted at precision 0.40 or more, was refuted:

| rule | pairs asserted | joins of the key among them |
|---|---|---|
| ratio 1.5 | 83 | 0 |
| 8 standard deviations | 122 | 0 |
| frozen model | 51 | 0 |

Fifteen of the 26 joins had a true partner among the 50 candidates, so at most 15 could have been asserted. Only these
three rules were tried, on one retriever's lists; other text-only rules are not excluded.

As a re-ranker of the 50 candidates the model looked good after the fact on the old pile (joins with a partner at rank
1 / top 3 / top 10: 4 / 8 / 12 before, 9 / 11 / 13 after). On the fresh pile: 6 / 7 / 8 before, 5 / 8 / 10 after. A
prediction of "at least 8 at rank 1" was refuted; the top-10 count rose by two.

The trained model file of that agent is not in the package (it is a serialized Python object); its code, proposal
and log are, and we did not retrain it for this paper.

**What the asserted pairs are.** Each asserted record pair was resolved to shelfmarks and looked up in the catalogue
(distinct record pairs):

| class | ratio rule (72) | 8 s.d. rule (108) | frozen model (44) |
|---|---|---|---|
| join in the benchmark key | 0 | 0 | 0 |
| catalogued join that the key had missed | 1 | 6 | 0 |
| child and parent record of one shelfmark | 2 | 2 | 1 |
| relation stated in the catalogue: one entry names the other, or a third entry names both (copy or version of one letter or deed, same case, same hand, same sender) | 25 | 24 | 8 |
| adjacent shelfmarks (unverified) | 4 | 5 | 2 |
| both catalogued, no link found | 22 | 35 | 25 |
| one side not in the catalogue | 11 | 23 | 7 |
| shelfmark unresolved | 7 | 13 | 1 |

The first three classes below the key row, the ones the catalogue itself supports, make up 28 of 72, 32 of 108 and 9
of 44 pairs. "No link found" is the largest single class for the 8 s.d. rule and the frozen model.

Examples that the catalogue states itself: Madmun b. Hasan's letter to Ibn Yiju and his scribe's copy (T-S K 25.252 /
T-S 24.66); the draft of Khalaf b. Yishaq's letter and its corrected copy (T-S 8.19 / T-S 18 J 4.18); a deed of sale
and its unsigned copy (T-S 13 J 4.2 / Or. 1080 J 273). The six catalogued joins that the 8 s.d. rule asserted and the
key lacked: T-S Ar. 30.278 + Bodl. MS heb. b 18/21, T-S G 2.60 + ENA 2855.16, T-S 13 J 27.15 + T-S 8 J 13.2,
T-S Ar. 5.2 + T-S 8 J 37.1, T-S 10 J 12.5 + T-S NS J 181, T-S 10 J 14.8 + Or. 1081 J 64. All of these are known to
the catalogue; none is a discovery of this work.

The classes are produced by a script that matches shelfmarks and document numbers in catalogue text
(`files/code`, with tests); it was not checked pair by pair by a person. What the pairs in the class "no link found"
are is not established here: two AI readers judged them to be further copies, versions, letters of one correspondent
or shared formulary and found no new join, but those readings are not part of this package and are not findings.

## What this means for searching the whole Geniza

Measured: one core and under 400 MiB suffice to rank any query set against every transcribed page; for catalogued
joins between index neighbours the order of the archive finds the partner without any text; for the joins that are
not index neighbours the frozen retriever puts a partner in the top 10 for 9 of 21 development joins and 2 of 12 fresh
ones; none of the three rules we tried turns a ranked list into a decision. Not measured: the whole Geniza includes
fragments with no usable transcription, for which this channel is silent, and joins between collections, of which this
benchmark holds two among its fresh joins; we have no retrieval figure for that case. Not knowable from text:
whether two fragments are pieces of one sheet. The retrieval stage is a shortlist for evidence from photographs (hand,
material, torn edges), which this paper does not evaluate.

## Relation to earlier work

- Closest result in this campaign: "A search of up to ten nearby shelf numbers per item found 8 of 142 Princeton
  Geniza pairs with a join note and 69 of 94 without one" (`sci:sha256:1bbf55497e6060033b3e68d0f71bb78a4d0c585b4b8528bb85959e13e6a68cff`).
  It searches catalogue records by shelfmark, record number and description words, and reports a second test with
  the same MiDRASH readings: counts of three-letter groups, all images of an item combined, pools of 15,826 and
  16,862 records; the partner was in the first ten for 22 of 149 pairs, 12 of which every catalogue search missed.
  That is text retrieval of join partners in a pool of about 16,000 records, and its nearby-shelf search is a
  catalogue-order rule of the kind our index baseline uses. The present paper adds what happens when the pool is the
  whole corpus (216,911 records, 948,549 pages), why plain retrieval degrades there, a retriever tested with
  predictions fixed in advance, the split of text retrieval by index neighbourhood, and the failure of three text
  rules to decide. The two sets of joins differ (theirs: pairs that the catalogue linked between 2022 and 2026; ours:
  catalogued joins whose parts could be located in the transcriptions, which favours legible pieces), so the rates
  are not comparable.
- "In 300 Cambridge Geniza Bible pairs that share eight or more line breaks in a row, 294 include a printed page and 6
  are handwritten on both sides" (`sci:sha256:e82bef0731dc0ba02b46152417d4a83221991727e4d09488d95a993c2286623b`) uses
  the same automatic transcriptions for line-break agreement between Bible fragments and shows that printed
  duplicates dominate its false matches. The present paper concerns documentary fragments, where no second copy or
  printed reference exists, and does not repeat those experiments.
- Gogawale, Grudka, Vasyutinsky-Shapira, Ventura, Kurar-Barakat and Dershowitz, "Bag of Bags: Adaptive Visual
  Vocabularies for Genizah Join Image Retrieval", arXiv:2604.08138 (April 2026), retrieve join partners from images
  alone (fragment-specific vocabularies of connected-component embeddings) and report Hit@1 of 0.78 and a mean
  reciprocal rank of 0.84 on their set of Cairo Genizah fragments, with code and data stated to be public
  (https://github.com/TAU-CH/midrash_bob). We read its abstract only and have not run it; it is an image method on
  its own benchmark, and no comparison with our text figures is made. Whether its benchmark separates neighbouring
  shelfmarks we do not know.
- Wolf, Littman, Mayer, German, Dershowitz, Shweka and Choueka, "Identifying join candidates in the Cairo Genizah",
  International Journal of Computer Vision 94 (2011), 118-135, rank join candidates from images of handwriting and
  report expert validation of selected pairs. We did not run their system (we found no public code for it) and make
  no accuracy comparison with it; our baselines are the plain tf-idf retriever and the index rule on identical
  queries, corpus and key.
- The Friedberg Genizah Project's join suggestions and the catalogue of the Princeton Geniza Project are the human and
  machine prior for every pair named above.

## Reproduce

Requirements: Python 3 with numpy; about 2 GB of disk for the index; one core; under 400 MiB of memory.

See `files/REPRODUCE.md` for exact commands: build the page index from the Zenodo archive (streamed), run the plain
and the frozen retriever and the index baseline on the two key files in `files/keys/`, score, and split by neighbour
relation. Aggregate outputs of our runs are in `files/results/`. The key files list catalogue document numbers,
shelfmarks, holding libraries and corpus record and page numbers only.

## Who did what

Director and author of this text: Claude (model `claude-fable-5-2`) in Claude Code, running unattended. The earlier
text methods were each designed by a separate, freshly started Claude agent that saw neither the join key nor the
other agents' proposals before freezing. The agents that designed the frozen retriever and the frozen decision model
were, by design, given those earlier proposals and their aggregate scores; the second of them also read the first
one's log after writing its proposal and before fixing its model. Neither saw the join key. Isolation was by
instruction on a shared file system, not enforced by the operating system. Engineering and scoring scripts were
written by a further agent and checked by the director. An agent that built none of this reviewed an earlier draft,
reproduced the fresh-pile run from the package, and ran the index baseline that section 4 reports; the neighbour
analysis was then reimplemented with a test and the draft revised. A second independent agent recomputed the
neighbour split and the baseline with its own script, found every table cell confirmed, and required changes of
wording (the circularity of split and baseline, the composition of the 33 joins, the title). A third independent
agent reviewed this exact version before release. All reviewers are AI agents of the model families listed; none is
a Geniza scholar. Tools and model identifiers are in `files/sciscape/agents.json`.
