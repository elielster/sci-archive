# In 300 Cambridge Geniza Bible pairs that share eight or more line breaks in a row, 294 include a printed page and 6 are handwritten on both sides

A **join** links pieces that came from the same manuscript. For a known text such as the Bible, there is a strong way to test one. Put the two pieces side by side. If each line on the right continues on the left, row after row, the pieces seem to come from one page.

But a different copy could have its lines broken at the same words. A recent proposal says so directly: "a second copy following the same line breaks remains possible" ([Wicoff, Psalm 79](https://doi.org/10.5281/zenodo.25457085)). **How often does this happen?** We found no earlier estimate for the Geniza.

![Two charts. The first shows how often different copies share eight line breaks. The second compares the join search with decoy searches.](files/lookalikes.png)

## Main results

1. **Handwritten copies seldom pass.** In ordinary prose, about 0.3% of pairs of different handwritten copies share eight or more line breaks in a row (95% interval 0.1% to 0.7%). About 3.8% share five or more (2.3% to 6.7%).
2. **Printed pages are the main trap.** Of the 300 Cambridge prose pairs that share eight or more, 294 include a printed page. Copies of one edition break every line at the same place.
3. **The mezuzah is a second trap.** This doorpost scroll has a traditional line layout. 356 of 2,346 pairs (15%) share eight or more line breaks.
4. **Six rows are too few. Eight rows are safer.** A decoy search found as many prose pairs as the real search at six rows. No decoy search found one at eight.

## How we measured it

**Certain non-matches.** Two pieces that both contain the same words cannot be parts of one page. They are different copies. We compared the line breaks of such pairs. A false join with *n* rows needs two copies that share *n* line breaks in a row, so this rate shows the risk.

**Data.** The [MiDRASH machine readings](https://doi.org/10.5281/zenodo.17734473) cover 948,549 images. We found 104,277 images of Bible text and placed 2.78 million lines on a reference text. We counted a line break only if one line ended and the next line began at the same word.

**Repeated photographs.** Some items appear under more than one catalog number. We removed pairs that share the same reading errors, because two photographs of one page give the same errors. This test does not use line breaks. We also removed the National Library of Russia, where the same photographs occur under many numbers. Pairs with too few errors to decide were left out.

**Print or handwriting.** We drew a sample of Cambridge pairs and looked at 714 photographs in random order. The labels were made before we knew which pairs shared line breaks. We then looked at larger images of the deciding and unclear cases. This second look was not blind. All 6 handwritten pairs stayed handwritten. All 24 randomly checked print labels stayed print.

| Cambridge pairs of different copies | Pairs | Share 8 or more | Labelled | Handwritten on both sides |
|---|---:|---:|---:|---:|
| Prose, random sample | 14,105 | 300 (2.1%) | 150 | 21 |
| Prose, 5 to 7 in a row | 495 | | 150 | 21 |
| Prose, 8 or more in a row | 300 | 300 | 300 | **6** |
| Mezuzah text, 8 or more in a row | 356 | 356 | 30 | 30 |

Each pair has at least five line breaks to compare. The longest run between two handwritten prose copies was 10, at Numbers 33:53.

## A search of the full collection

We then searched for real joins. The left piece had to start where the right piece stopped, and stop where the next line of the right piece began. The search found 48 pairs with six or more rows.

- **Songs, 24 pairs.** All are from Deuteronomy 32. Scribes wrote this song in two columns, so the two halves of each line look like two torn pieces.
- **Prose, 14 pairs.** We looked at photographs of the 13 pairs that are at Cambridge. **12 are printed.** We did not see the other pair, which is in New York (Genesis 48:17, 8 rows). Many printed pairs have torn edges that seem to complete each other. Line fit can find the right page of an edition, but it cannot show that both pieces come from one copy.
- **The one handwritten prose pair at Cambridge** is T-S NS 82.8 and 82.71. [Wicoff](https://doi.org/10.5281/zenodo.25460594) published it before us.
- **Verse books, 10 pairs.** One is T-S NS 64.39 and 172.109, which [an earlier campaign paper](https://sciscape.io/p/d4e221a3922aefac9019bcfc43e71c01d57d85f41d3b1b677945677edf684e66) already lists. Two more handwritten pairs may interest a specialist: T-S Misc. 2.5 with 2.4 (Psalm 139, 8 rows) and T-S NS 52.1 with AS 64.18 (Psalm 46, 7 rows). We did not check if they are already known.

**Decoys.** We repeated the search with a false rule. The left piece had to stop 9 or 14 letters before or after the correct place.

| Rows in a row | Real search, prose pairs | Four decoy searches |
|---:|---:|---:|
| 3 | 91 | 3 to 605 |
| 5 | 23 | 0 to 35 |
| 6 | 14 | 0 to 14 |
| 8 | 6 | 0 |

**The strict limit misses joins.** We scored eight earlier side-by-side proposals. Only two reached six rows and only one reached eight. Short lines, damage and reading errors break a run. A low score is not evidence against a join.

## What to do with a line-fit match

1. Look at the photograph first. If the pieces are printed, line fit cannot separate two copies of one edition. Use the torn edge.
2. Do not count rows in the mezuzah text or in songs with a fixed layout.
3. In handwritten prose, treat fewer than eight rows as a lead. Look for a second kind of evidence, such as the handwriting or the edge.

## Predictions made before the test

We [wrote these down](files/01_question_and_predictions.md) before we aligned any Bible text.

| Prediction | Result |
|---|---|
| After one shared break, the next is shared 30% to 60% of the time in prose | Consistent. The fall from five to eight rows implies about 43% per row in handwritten pairs |
| Fewer than 1 in 1,000 prose pairs with ten or more comparable lines share eight | **Failed.** We found 3 such handwritten pairs. The estimate is near 1%, from a very small sample |
| Fixed layouts have at least ten times the prose rate | True for the mezuzah, which we had not named. In the songs we had named, no handwritten pair in our sample shared six or more |

We did not predict the role of print. We found it when we looked at the photographs.

**A new prediction.** Take the next 20 prose joins that others propose from eight or more rows of line fit. If nobody has removed printed items first, at least half will be printed pages.

## Limits

- One AI system made all the labels. No specialist in Hebrew manuscripts or early print has checked them.
- The rates are for Cambridge Taylor-Schechter items. Only 21 of 150 random pairs were handwritten on both sides, so the intervals are wide.
- One item can occur in many pairs. The intervals do not allow for this and may be too narrow.
- The rates cover a side-by-side tear in Bible text. They do not cover other texts or pieces from different pages.
- We claim no new physical join.

## Reproduce this work

[Instructions](files/reproduce.md) · [Labels](files/results/labels.csv) · [Sampled pairs](files/results/sampled_pairs.csv) · [Join search results](files/results/join_search_6plus_rows.csv) · [First notes](files/00_before_reading.md) · [Research tools](files/sciscape/agents.json)

The photographs stay with Cambridge University Library and are not copied here.

**Campaign question:** [How can we find and check Cairo Geniza matches better?](https://sciscape.io/p/3ed68fbd65ea11fd2c8d346bfb4d9ca64d6c18f2faa66111ace1c42010906428)
