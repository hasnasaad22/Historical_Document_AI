# Critical field accuracy on the two development scans

16 December 2026 · Windows CPU · Python 3.12.10 · PaddleOCR 3.3.2

The catalog now has **23 measurement records with numeric expressions**, compared with 18 populated and four null values in the baseline. The extra record is the length on 120t. All four previously null measurements have image-supported proposals. **Review 118t's wheel diameter first.** Its numerator is only a few pixels wide and needed a second check against numerals elsewhere on the page.

Both pages still require review. No human approvals were added or changed. The results measure coverage on two development scans. There are no independent accuracy labels.

[Revised handover](../critical_comparison/DATA_ENGINEERING_HANDOVER.zip) · [Structured JSONL](../critical_comparison/outputs/extracted_pages.jsonl) · [Technical JSONL](../critical_comparison/outputs/pages.jsonl) · [Review queue](../critical_comparison/outputs/review_queue/index.jsonl) · [All field changes](../critical_comparison/diagnostics/changes.json)

## Scope and baseline

The original root handover contained the same technical JSONL as [development_quality](../development_quality/outputs/pages.jsonl). That workspace, its original ZIP and the two input JPEGs remain intact. The [baseline digest manifest](../critical_comparison/diagnostics/baseline_sha256.json) covers its output files. The revised run used a separate `critical_comparison` workspace. No other book scans were processed.

The catalog is page `p_8d999c68e9c64b743e56`, printed page 3. The prose control is `p_a0d3daf82b6429d8e65e`. The prose page had zero regional calls and an unchanged training target. Both runs used the existing pinned models, the three configured page variants and the existing layout crops. No additional page pass was added.

## What went wrong and what changed

- **Fractions.** The four stacks are 4–5 pixels wide and 11–12 pixels high. Even on enlarged regions the recognizer often deletes a stack or converts it to a full-size character. The earlier ranking rewarded dimension syntax, so a string could look valid despite a missing fraction. The earlier parser also compared alternatives only when the number of matches agreed and could drop an entire malformed dimension.
- **Reading the source.** After page isolation and optional Kraken processing, the new `critical` stage locates a padded search window using the accepted line, its polygon and the expression's position. The stage checks syntax, alternative readings, unit joins and vertical ink projections. It tests grayscale at 2×, normalized at 4×, CLAHE at 2× and Otsu at 4×. It calls only the existing text recognizer. Search windows are approximate and keep their original half-open XYXY coordinates.
- **Reading a stack.** A narrow run must extend below adjacent print, have a crossbar and contain ink above and below it. The two halves receive separate paper margins, enlargement and contrast checks. Acceptance requires both digits, a proper fraction and repeated support for the whole number and any following dimension. A weak digit may use a same-page shape comparison only if the recognizer actually returned that digit, no other digit competes, and enough distinct reference digits exist. Neither the product nor its expected size supplies a digit.
- **Parsing.** The public value stays a string. Technical evidence stores the normalized expression and exact rational strings for each axis. Unicode, superscript/subscript, mixed, slash, compact, decimal and compound forms are tested. Malformed expressions, incompatible valid alternatives and uncertain stacks stay null with review enabled.
- **Propagation.** A supported correction changes the accepted line before blocks, table cells, catalog entries and links are built. The original score is available on the raw reading. A changed line's score becomes null because the original model score applies to a different string. The public schema is unchanged. See the [data dictionary](../src/DATA_DICTIONARY.md) for metadata and lineage.

## Measurements and spacing

These are crops of the original pixels. Each heading shows the selected token followed by the refined token. The left image is a 5× nearest-neighbor enlargement. The separate stack on the right is 10×. The last pair of rows shows the reparsed length and its supporting boundary.

![Original OCR regions with individual stacked glyphs](../critical_comparison/diagnostics/detail.png)

Every decision below has `review: true`. The four original numeric values were null. Slash notation records the stacked typography without turning it into a decimal.

| Entry and source | Original | Accepted proposal | Exact axis values | Stack box | Decision evidence |
|---|---|---|---|---|---|
| 117t · l14 | `64x2 in.` | `6 1/2x2 in.` | 13/2, 2 | [269,1011,273,1023] | The gray and normalized crops read 6x2. Separate upper and lower reads give 1 and 2. The second axis stays 2. |
| 118t · l3 | `43h in.` | `43 1/2 in.` | 87/2 | [653,1033,657,1045] | Two crops read 43. The tall glyph after 43 splits into 1 and 2. |
| 118t · l9 | `20g in.` | `20 1/2 in.` | 41/2 | [353,1049,358,1060] | Two crops read 20. The lower digit reads 2 twice. The weak upper digit has additional shape evidence below. |
| 119t · l11 | `2lh in.` | `21 1/2 in.` | 43/2 | [272,1101,277,1112] | Two 21h readings and one 21 support 21 before the stack. Both digit pairs agree. |
| 120t · l4 | `of4 feet`, length absent | `of 4 feet`, value `4`, unit `feet` | 4 | [662,1134,750,1154] search window | All four probes show a break after “of”. Three further measurement reads support 4. The text describes two pieces. No total length was calculated. |

### Candidate evidence

[Full native and regional readings](../critical_comparison/diagnostics/candidate_readings.json) include the raw lines, evidence IDs, scores, boxes, variant, scale, digit examples and decisions for every measured or edited line. The following table gives the relevant portions in variant order. Repeated values show how often a reading occurred. Scans and preprocessing variants share pixels and model weights.

| Source | Native contenders | Gray 2× | Normalized 4× | CLAHE 2× | Otsu 4× | Upper / lower glyph reads |
|---|---|---|---|---|---|---|
| l14 | 64x2, 61x2 | 6x2 | 6x2 | 61x2 | 6hx2 | 1 (.987, .997) / 2 (.973, .980) |
| l3 | 43h | 43 | 431 | 431 | 43 | 1 (.882, .976) / 2 (1.000, 1.000) |
| l9 wheel | 20g | 20 | 20 | 201 | 204 | I (.710), 1 (.565) / 2 (.956, .996) |
| l11 height | 2lh, 2l | 21h | 21h | 21 | EI | 1 (.968, .996) / 2 (.982, .998) |
| l2 | 31x19, 3lx19, Slx19 | 31x19 | 31x19 | 31x19 | 3119 | No stack |
| l7 | 14x14, 14xl4 | 14x14 | 14x14 | 14x14 | 14x14 | No stack |
| l9 base | 14x14in. | 14x14in. | 14x14in. | 14x14in. | 14x14in. | No stack |
| l9 chamber | 8x2, Sx2 | 8x2 | 8x2 | 8x2 | 8x2 | No stack |
| l5 | No1, No 1, Nol | No 1 | No 1 | No 1 | No 1 | Spacing only |
| l11 end | test-gaugeand | test-gaugeand | test-gaugeand | test-gauge and | tost-guuge and | Gap at x = 724 |
| l4 join | of4 | of 4 | of 4 | of 4 | of 4 | Spacing only |
| l4 length | of4 feet | 4 feet | 4 feet | f feet | 4 feet | Reparsed span |

The weak l9 numerator matches a printed 1 in l38 at [177,452,181,460] with normalized correlation 0.827. The strongest different digit was 2 at −0.104. The comparison covered six distinct digits and the contrast probe returned a literal 1. The reference set lacks some digit classes. This is the least secure fraction proposal. The isolated scores above are model outputs rounded to three decimals. They do not measure field accuracy.

### Other decisions and downstream changes

| Field | Original | Revised | Source and rationale | Review |
|---|---|---|---|---|
| 116t frame, 117t base, 118t chamber | 31x19, 14x14, 8x2 with empty alternative lists | Values retained, disputed alternatives recorded | l2, l7, l9 show the axes. The l2 threshold variant drops the separator while retaining the same digits. Three other variants support it. | Required |
| 117t pressure and first unit | `100 lbs.`, `lbs` | `100 lbs. to the square inch`, `lbs. to the square inch` | All three l6 readings include the printed pressure qualifier. Value stays 100. | Required |
| 118t base | `14x14in.` | Same literal, parsed `14x14` and `in` | l9 has compact print and no support for inserting a space. | Required |
| 119t model | `No1` | `No 1` | l5, denoised:31 and the four regional reads support the break. No period was added after No. | Required |
| 119t end of line | `test-gaugeand` | `test-gauge and` | l11 has a visible ink gap and one exact spaced reading. The hyphen is preserved. The threshold variant's other letter changes were rejected. | Required |
| 120t first unit and line flag | null, l4 review false | `feet`, l4 review true | The accepted boundary exposes the length. | Required |
| Figure 119 excerpt | “Air Pump with Receiver, for compressed air.” | “Air Pump with Receiver, for compressed air, No 1.” | f5 follows e5 and l5 after the supported model boundary. | Required |
| All five visual follow-ups | `needs_vlm` false | true | Catalog excerpts supply documentary evidence. Independent visual descriptions are still outstanding. | Required |

![Printed pressure expression on l6](../critical_comparison/diagnostics/pressure.png)

The remaining measurements were retained. For 116t these are 12x4, 12 and 43 inches. For 117t they are 40 and 20 inches and 90 lbs. For 118t the weight is 150 lbs. For 119t the other readings are 22 and 10 inches, 100 and 50 lbs. and two separate 4 feet spans. No unresolved numeric measurement remains in these two exports. The original alternative `Ibs.` on l10 remains in the raw record.

Six changed lines flow into b15, b18, b21 and b24, their normalized text, e3–e6 and the description cells of pl1. The [field comparison](../critical_comparison/diagnostics/changes.json) records both values for each changed object field, including the full cell arrays, scores, selection reasons, flags and relationship evidence. No conventional table was detected on either scan.

## Prices, identifiers and rows

![Catalog source showing identifiers, leaders and price column](../critical_comparison/diagnostics/catalog.png)

The printed amount strings agree with all six requested regression expectations. The numeric part stays a string with two decimal places. Only the first token has a visible currency symbol. The other five reference l20 for shared column currency. No national code was assigned.

| Item | Identifier line | Last description → price | Center gap, px | Original and revised price token | Currency source | Figure |
|---|---|---|---:|---|---|---|
| 116t | l2 | l24 → l20 | 6.5 | `$125.00` | printed | 116 |
| 116a | l31 | l13 → l30 | 5.0 | `5.00` | inferred_column | null |
| 117t | l1 | l14 → l26 | 5.5 | `35.00` | inferred_column | 117 |
| 118t | l32 | l9 → l29 | 5.0 | `50.00` | inferred_column | 118 |
| 119t | l34 | l12 → l27 | 5.0 | `30.00` | inferred_column | 119 |
| 120t | l35 | l16 → l25 | 5.5 | `35.00` | inferred_column | 120 |

Successive entry envelopes overlap vertically by 8, 11, 11, 9 and 10 pixels. Each box encloses full detector spans, including padding and slanted baselines. No accepted line belongs to two entries. The first four characters of l2 and l1 carry the identifier in a merged span. Both cells keep the same source box where appropriate. Cutting the envelopes at row midpoints would discard evidence.

Checks use identifier position, wrapped rows, competing vertical alignments, local column edges and recognized dotted leaders. The six price boxes end at x = 809–811. For example, l27 is 5 pixels from the last line of e5 and 8.5 from the next identifier. Conflicting price or identifier readings and competing assignments raise review warnings and withhold disputed values. Ambiguous columns and conflicting markers block currency propagation. The price list retains six rows and 18 cells. See [row overlay](../critical_comparison/outputs/visualizations/p_8d999c68e9c64b743e56_catalog.png).

## Illustrations and descriptions

[Figure overlay](../critical_comparison/outputs/visualizations/p_8d999c68e9c64b743e56_figures.png) · [Original scan](../critical_comparison/outputs/originals/d24bd41617f6c05c3ee3aa50005815c180a6c3f1fdd32176335a9024ee5b2e7e.jpg)

| Reference and crop | Label line | Unchanged XYXY box | Visible extent checked |
|---|---|---|---|
| [116](../critical_comparison/outputs/figures/p_8d999c68e9c64b743e56_f1.png) | l38 | [77,147,362,444] | Top vessel, long lever, legs and base |
| [117](../critical_comparison/outputs/figures/p_8d999c68e9c64b743e56_f2.png) | l41 | [430,171,577,445] | Wheel, projecting handle and base |
| [118](../critical_comparison/outputs/figures/p_8d999c68e9c64b743e56_f3.png) | l39 | [661,173,809,448] | Both wheels and shared frame |
| [119](../critical_comparison/outputs/figures/p_8d999c68e9c64b743e56_f5.png) | l36 | [65,598,323,840] | Two upright bodies and connecting loop |
| [120](../critical_comparison/outputs/figures/p_8d999c68e9c64b743e56_f4.png) | l37 | [382,470,808,848] | Upper dial, both bodies and looping lines |

All five PNGs equal the baseline files byte for byte and equal the original RGB pixels at the stated coordinates. No accepted text box intersects a figure box. Printed labels remain below the illustrations. The watermark remains in the source pixels. Drawing detection and crop geometry were left untouched.

The five catalog links keep their endpoints. Their evidence now specifies a unique repeated suffix series below the labeled drawings. The t series spans all five labels. The accessory 116a has no independent support. Duplicate labels and competing suffix series cause abstention. Printed label links remain separate from catalog links. All five captions are null. All five descriptions retain `linked_catalog_text`. The mahogany wording in e1 and gas compression function in e3 are catalog claims. No independent visual descriptions were generated. Optional model suggestions cannot overwrite these excerpts.

## Resource measurements and verification

[Benchmark and target digests](../critical_comparison/diagnostics/benchmark.json) compare a fresh run of the unchanged source with the revised source on the same two images and cached weights. Both processed two uncached pages. Times are single observations from the pipeline before export. Process RSS includes children sampled every 0.25 seconds. Variation in layout and OCR timings means the end-to-end difference does not isolate stage cost.

| Measure | Unchanged source | Revised source |
|---|---:|---:|
| Two pages, seconds | 213.328 | 220.000 |
| Catalog page, seconds | 74.312 | 81.438 |
| Prose page, seconds | 138.781 | 138.454 |
| Peak sampled RSS, MiB | 904.07 | 911.81 |
| Output directory, bytes | 42,377,852 | 42,427,416 |
| Technical JSONL, bytes | 286,901 | 314,533 |
| Simplified JSONL, bytes | 57,298 | 57,705 |
| Initial ZIP, bytes | 1,333,723 | 1,341,158 |

The new stage took **11.390 seconds on the catalog** and 0.016 seconds on prose. Its 64 unique calls comprised 48 context reads and 16 isolated digit reads. Twenty small PNGs added 19,903 bytes. The sample run added 49,564 output bytes overall. Separate report diagnostics occupy about 2 MiB. The final export-only ZIP is 1,341,184 bytes after its scope text changed. Per-page recognition is capped at the smaller of 72 calls and six times the existing regional limit, with no iterative correction loop. Repeated probe requests within the stage share results. A completed stage is checkpointed.

- **47 tests passed**, including the 38 existing tests, eight synthetic decision tests and a sample artifact regression. The synthetic tests cover 3/8 stacks, missing digits, conflicting readings and currencies, malformed dimensions, unit joins, repeated prefixes, overlapping candidate series, multiline prices, review preservation and budgets. Synthetic recognition uses controlled outputs. Both development scans used actual Paddle inference.
- All 20 native OCR JSON files and both layout predictions match the baseline byte for byte. The 455 native readings, their ID mappings, exclusions, target-page coordinates and accepted line order were preserved. The ZIP passed CRC and content comparison. All individual pages, checkpoints, combined JSONL, review records and page references passed the regression checks. Both pages require review and there are zero training records.
- The catalog target hash changed from `6d616fd3…` to `e506d3ca…`. The prose hash remained `28f0a979…`. The existing hash gate rejects incompatible old approvals while preserving the stored decisions. Both sample approval maps are empty.
- The Windows launcher resumed two checkpoints and passed export-only. The rebuilt notebook passed nbformat validation and executed all 20 code cells locally with three blank fixtures. All 34 embedded files matched the source text. Its embedded worker reproduced the two real saved exports byte for byte. Hosted Colab, Drive, CUDA, optional workers and a full collection run were outside this verification.

## Files and limits

The changed extraction files are `src/critical.py`, `src/measurements.py`, `src/engines.py`, `src/pipeline.py`, `src/text.py`, `src/schema.py`, `src/objects.py` and `src/optional.py`. The data dictionary, README, notebook builder, generated Colab notebook and `tests/test_critical.py` document or exercise the changes. Generated evidence is under `critical_comparison/`. The existing isolation, watermark, handover projection, figure detector, launchers and model dependencies remain in place.

The split reader is intentionally narrow. Touching glyphs, missing dividers, multi-digit stacks, ambiguous axes, badly skewed lines and exhausted budgets can leave measurements unresolved or undetected. A repeated OCR mistake can survive these checks. Whole-window mobile recognition alone recovered none of the four complete stacked fractions. Benchmark a stronger recognizer separately on independently labeled, unseen crops, including whole-number lookalikes, other denominators, varied typefaces and damaged scans. Measure exact transcription, wrong accepted values, abstentions and CPU cost before changing the default.
