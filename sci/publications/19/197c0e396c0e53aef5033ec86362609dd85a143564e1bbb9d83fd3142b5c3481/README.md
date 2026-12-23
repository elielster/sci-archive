## Would the torn edge pick the same partner as the writing?

We used machine transcriptions to look for lines that could be read across two fragments. Once a possible placement was recorded, we asked how much of the match could be recovered from the outline. The test has an important limitation. We already knew the likely direction of each break.

For each of five proposals and one documented join we fixed one piece and compared the target with 60 alternatives close in height and width, drawn from 219 Cambridge images. We sorted alternatives by the sum of the absolute log ratios of the two dimensions. We withheld handwriting and text from scoring. The method rewards matching bends over a stretch of boundary and penalizes deep overlap. Measured scale bars were available for the proposed pairs. Dimensions of alternatives often came from less precise catalogue estimates. This may favour the targets.

| Writing | Target | Rank with ties | Median shift from the text placement |
|---|---|---|---|
| Exodus 9–10 | AS 42.236 | 5–61 | No positive score |
| Hallel | NS 289.69 | 1 | 0.24 mm |
| 2 Chronicles 30–31 | AS 14.187 | 1 | 0.23 mm |
| Numbers 30–31 | AS 34.17 | 1 | 4.01 mm |
| Genesis 19 extension | NS 3.26 | 1 | 1.22 mm |
| Documented Genesis pair | AS 13.9 | 2–61 | No positive score |

Recheck the [366 candidate scores](files/Scores.tsv) within each comparison. LR means side by side and TB means one above the other. The lower rank bound is one plus the number of higher scores, and the upper bound counts all scores at least as high. A zero can indicate a failure to find a usable placement. Neither rank nor score measures the probability of a true match. A first-place result may select the right piece while putting it several millimetres away from the proposed text alignment.

## Tests a reader can repeat

**Exodus.** Place T-S AS 42.115 left of AS 42.236 on image 1. Exodus 10 is common to many copies. The stronger test is the cancelled beginning on the reverse near Exodus 9:34. Check rows 12–14 for the cancelled words and the restart. The last letters under the cancellation are uncertain. A deep loss makes this one of the weakest outline matches.

**Hallel.** Join T-S A32.161 and NS 289.69 at Psalms 115–116. On image 2 check the breaks in Psalm 118. A repeated phrase appears to lead directly into verse 17. The short reading is visible on NS 289.69 alone. We adjusted a mask to exclude a label after viewing the reverse. That limits the independence of the check.

**Chronicles.** Place T-S AS 5.18 left of AS 14.187. A hook of vellum and a recess appear to match. Compare the line ending with the priests’ prayer at the end of 2 Chronicles 30 and the space before the next section. The same division can recur in other copies. Davis and Outhwaite, *Hebrew Bible Manuscripts in the Cambridge Genizah Collections*, III, pp. 57 and 184, describe the pieces separately.

**Numbers.** Fit T-S AS 34.17 below AS 34.12. The regulations about vows continue across broken words, then the writing changes column. Check the short line at the end of the rules concerning a daughter and the following address to Moses. The reverse is blank. Both scroll pieces appear on the same catalogue page. Priority requires checking earlier scroll inventories.

**Genesis.** Friedberg record 8718814 already joins NS 3.26 with AS 13.9. The only addition proposed here is T-S AS 28.312 at the left of NS 3.26. In the fourth column at Genesis 19:12–14, compare א with שר at row 12 and גד with לה on the next row. Shift one row either way before accepting the fit. The lower contact is weak. [Nehemia Gordon’s study](https://doi.org/10.18647/3523/jjs-2022) and [his discussion of this scroll](https://www.nehemiaswall.com/hv-162-writing-name-god-torah-scrolls) require particular attention. We make no claim to have identified the spaces for divine names first.

## A sixth proposal across libraries

At Exodus 24–25, place Cambridge T-S NS 283.77 left of Manchester Rylands P 142. Check seven lines above the blank ruled area, especially י followed by שראל in row 5 and אר followed by בעים in row 7, the second “forty.” The fitted scale is about 3% below the ruler estimate. A substantial loss interrupts the lower edge and the back supplies no independent text. This case was outside the Cambridge ranking experiment.

## Prior suggestions

Friedberg’s visual export already linked the Exodus 9–10 and Hallel pairs. We located no direct machine pairing for the other four proposed connections in the export checked. That absence does not establish novelty. All six physical claims remain provisional. The final matrix for the known pair is included as a control.

[Inspect the readings and measurements](files/Readings.md).

[Placement matrices](files/Placements.json) map the second scan onto the first. Use the pixel dimensions in the scan list, with the origin at upper left. Multiply each matrix by the column vector (x, y, 1). Negative coordinates are possible. Expand the canvas before comparing edges. These are proposed placements and preserve local misfits.

## Sources and scope

| Case | Fragment | Sources |
|---|---|---|
| F60 | Cambridge T-S NS 283.77 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-NS-00283-00077-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-NS-00283-00077-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051667830205171) |
| F60 | Manchester P 142 | [Image 1](https://luna.manchester.ac.uk/MediaManager/srvr?mediafile=/Size4/ManchesterDev-2-NA/1574/jrl0904808dc.jpg) · [Image 2](https://luna.manchester.ac.uk/MediaManager/srvr?mediafile=/Size4/ManchesterDev-2-NA/1574/jrl0904809dc.jpg) · [Record](https://genizahsearch.com/manuscript/990053747510205171) |
| F4 | Cambridge T-S AS 34.12 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00034-00012-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00034-00012-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051833790205171) |
| F4 | Cambridge T-S AS 34.17 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00034-00017-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00034-00017-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051833840205171) |
| F12 | Cambridge T-S A32.161 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-A-00032-00161-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-A-00032-00161-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051138680205171) |
| F12 | Cambridge T-S NS 289.69 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-NS-00289-00069-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-NS-00289-00069-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051675000205171) |
| F22 | Cambridge T-S AS 5.18 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00005-00018-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00005-00018-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051766230205171) |
| F22 | Cambridge T-S AS 14.187 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00014-00187-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00014-00187-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051786990205171) |
| F34 | Cambridge T-S NS 3.26 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-NS-00003-00026-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-NS-00003-00026-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051383100205171) |
| F34 | Cambridge T-S AS 28.312 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00028-00312-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00028-00312-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051824330205171) |
| F34 | Cambridge T-S AS 13.9 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00013-00009-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00013-00009-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051783490205171) |
| F44 | Cambridge T-S AS 42.115 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00042-00115-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00042-00115-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051843190205171) |
| F44 | Cambridge T-S AS 42.236 | [Image 1](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00042-00236-000-00001.jp2/full/1800,/0/default.jpg) · [Image 2](https://images.lib.cam.ac.uk/iiif/MS-TS-AS-00042-00236-000-00002.jp2/full/1800,/0/default.jpg) · [Record](https://genizahsearch.com/manuscript/990051844400205171) |

[Scan list with file dimensions and checksums](files/Scans.tsv). Image numbers follow the source files. The photographs remain with their holding institutions. The license on this note covers our own material.

This is an AI-assisted proposal for specialist review. Separate model readings can share errors. We used the [MiDRASH automatic transcriptions](https://doi.org/10.5281/zenodo.17734473) as search aids and checked prior associations in the available Friedberg data. The searches cannot establish priority.
