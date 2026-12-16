# Extraction quality improvement report

16 December 2026 · Windows CPU · Two development scans

Both scans completed. The five individual equipment crops, printed reference values and six item/price pairs match the preserved run. Five illustrations now carry short descriptions derived from the linked catalog text. Both pages remain in the human review queue. No training examples were exported.

[Baseline JSONL](../development/outputs/pages.jsonl) · [Revised JSONL](../development_quality/outputs/pages.jsonl) · [Review queue](../development_quality/outputs/review_queue/index.jsonl) · [Comparison checks](comparison.json) · [Baseline SHA-256 manifest](baseline_sha256.json)

## What changed on the scans

| Observable result | Baseline | Revised |
|---|---:|---:|
| Complete pages | 2 | 2 |
| Figure crops / printed references | 5 / 5 | 5 / 5 |
| Derived figure descriptions | 0 | 5 |
| Catalog entries / prices | 6 / 6 | 6 / 6 |
| Catalog links / populated entry reference fields | 5 / 0 | 5 / 5 |
| Structured price lists / rows / columns | 0 / 0 / 0 | 1 / 6 / 3 |
| Printed / explicitly inferred currencies | 1 / 0 | 1 / 5 |
| OCR lines in document content, catalog / prose | 48 / 96 | 33 / 49 |
| Text blocks, catalog / prose | 40 / 60 | 25 / 11 |
| Ordered blocks, catalog / prose | 40 / 22 | 25 / 11 |
| Adjacent-page blocks in canonical text | 38 | 0 |
| Prose paragraph blocks | 11 | 8 |
| Footnote classifications across both pages | 8 | 0 |
| Catalog headings | 3 | 1 |
| Explicit figure reference blocks / book signatures | 0 / 0 | 5 / 1 |
| Approved training records | 0 | 0 |

These are counts from two development pages. Fewer blocks reflect reconciliation, exclusions and paragraph grouping. No independently reviewed ground truth was available for CER, WER, precision or recall.

### Catalog scan · 1797258376040.jpg

| Original OCR overlay | Refined OCR overlay |
|---|---|
| ![Original OCR including the circular stamp](../development/outputs/visualizations/p_8d999c68e9c64b743e56_ocr.png) | ![Accepted readings with the reference labels intact](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_ocr.png) |

[Boundary](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_target.png) · [Raw polygons](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_raw_ocr.png) · [Exclusion reasons](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_suppressed.png) · [Typed blocks](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_blocks.png) · [Figures](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_figures.png) · [Price list](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_catalog.png) · [Order](../development_quality/outputs/visualizations/p_8d999c68e9c64b743e56_order.png)

The model labeled nearly the whole printed frame as one image. The previous block rules treated the pump handle reading `T` and stamp fragments `d` and `Hal` as headings. Small item numbers such as `118t.` and a dotted leader became footnotes. Now the only heading is the column label `No.`, the printed page number is `3`, and each figure number is a reference label. A probable binding shadow occupies x = 15–26 in the otherwise empty margin. No OCR was discarded on that basis.

### Prose scan · 1797258380216.jpg

| Original order and block types | Revised order | Revised block types |
|---|---|---|
| ![Original prose blocks and clipped column](../development/outputs/visualizations/p_a0d3daf82b6429d8e65e_order.png) | ![Reconstructed reading order](../development_quality/outputs/visualizations/p_a0d3daf82b6429d8e65e_order.png) | ![Header, paragraphs, signature and catchword](../development_quality/outputs/visualizations/p_a0d3daf82b6429d8e65e_blocks.png) |

[Boundary and gutter](../development_quality/outputs/visualizations/p_a0d3daf82b6429d8e65e_target.png) · [Raw polygons](../development_quality/outputs/visualizations/p_a0d3daf82b6429d8e65e_raw_ocr.png) · [Refined OCR](../development_quality/outputs/visualizations/p_a0d3daf82b6429d8e65e_ocr.png) · [Exclusions](../development_quality/outputs/visualizations/p_a0d3daf82b6429d8e65e_suppressed.png)

The old edge test gave 38 clipped blocks null order but still included them in document content. The new boundary estimate is [57, 69, 700, 1237] in stored image pixels. A shadow at x = 57–64 separates repeated left-edge clipping from the main lines. The 38 readings remain in `excluded_ocr`. The header `BUTTER` and catchword `diffolve` survive. The separate letter and digit form one signature `O 3`. The competing `0 3` reading is retained as evidence. A partial `antimony.` no longer interrupts the complete line. Seven regional slivers in the baseline had disrupted paragraphs or acquired spurious footnote types.

## Evidence and decisions

- The unchanged drawing proposals still use the provisional OCR union. After figure detection the refinement stage reconciles all projected detections independently. It considers intersection over smaller area, IoU, baseline alignment, text similarity, containment, native scores, repeated readings and completeness. The selected evidence ID comes first. Other readings and reasons remain linked, including exact repeats.
- Page isolation uses paper brightness, line heights, edge clipping, the dominant body and shadow persistence across horizontal bands. Both sides are examined. Weak clipping evidence triggers review and retains text. Coordinates stay in the original image space.
- Drawing overlap alone cannot suppress text. Confidence, relative size, line shape, ink density and label proximity provide additional evidence. A cluster of oversized pale readings with opposing slants identifies the curved watermark. Drawing-edge references are protected. Genuine annotations and technical symbols can remain in the document.
- Layout membership, indentation, neighboring rows and explicit markers inform block types and grouping. Native text and normalized text are separate. For example, the selected `corrofive` can normalize to `corrosive` because an aligned alternative contains that reading. The source and review note remain available.
- The catalog scan yielded 129 native predictions, 48 reconciled groups and 33 accepted lines. Eight groups are classified as watermark and seven as suppressed, including the isolated price leader. The prose scan yielded 326 predictions, 89 groups and 49 accepted lines. In addition to the 38 neighboring readings, two tiny uncertain fragments were set aside. All 455 native detections are accounted for once across accepted and excluded groups. The 318 additional readings are grouped evidence, including repeated predictions. They are not 318 distinct errors.
- The 51 accepted lines flagged for review include disagreements among variants. The human approval map is separate from machine decisions. Both catalog-derived and model-generated figure descriptions are omitted from training responses. The review queue records the current target hash and approval status.

## Figures and price list

The old links identified a repeated numeric series but never updated the corresponding entry fields. Unique matching links now populate both. Reference baselines and left-to-right position place 119 before 120 while preserving crop IDs and pixel boxes. Product names may inherit a base name from an aligned preceding row. The source line IDs record the inference. Each description has source `linked_catalog_text` and points to the relevant entry. Ambiguous or unlinked figures remain empty with `needs_vlm` set.

| Item | Price OCR | Currency evidence | Reference | Derived description |
|---|---|---|---|---|
| 116t | `$125.00` | Printed | 116 | Air Pump, with lever handle, frame of solid mahogany, highly polished. |
| 116a | `5.00` | Inferred from column | — | No associated figure |
| 117t | `35.00` | Inferred from column | 117 | Air Pump, Rotatory, for compressing and exhausting gases. |
| 118t | `50.00` | Inferred from column | 118 | Air Pump, Rotatory, double wheel. |
| 119t | `30.00` | Inferred from column | 119 | Air Pump with Receiver, for compressed air. |
| 120t | `35.00` | Inferred from column | 120 | Air Pump with Receiver. |

Item 116a remains separate from the illustrated pump. Its suffix lacks support in the repeated series. Five rows inherit the single printed dollar sign from the aligned price column. The literal price field retains only the detected characters. Currency inference abstains when printed symbols conflict. No national currency code was inferred.

The price list contains 18 cells with zero-based row and column indices, source line IDs and original boxes. Some OCR spans contain both item number and description. The corresponding cells share evidence. Column outlines are estimates from standalone cells. The literal entry preserves line breaks and OCR punctuation, while the extracted description removes price leaders.

## Runtime and resource use

| Measurement | Baseline | Revised |
|---|---:|---:|
| Full pipeline wall time | 178.94 s | 245.49 s |
| Catalog page | 56.67 s | 76.00 s |
| Prose page | 122.22 s | 169.39 s |
| Combined OCR stage | 170.00 s | 233.36 s |
| Combined visualization stage | 1.44 s | 3.00 s |
| New refinement stage | — | 0.23 s |
| Peak sampled resident memory | 903.45 MiB | 916.35 MiB |

The [final uncached run](../development_quality/reports/history/f1a2b8eadf6e87ed8b641b2278988bdf9f329bb945acc0204656216f3421fcb2/processing_report.json) took 66.55 s longer. The OCR stage accounts for 63.36 s of the difference with the same number of model calls and identical native JSON. Peak sampled memory increased by 12.90 MiB. These runs occurred at different times with other work on the CPU. The comparison cannot isolate a causal code overhead. The peak sampler polls at 250 ms intervals and can miss transient spikes. Pipeline timing excludes launcher startup and post-run evaluation. The [latest report](../development_quality/reports/processing_report.json) records the resume test.

## Verification

| Check | Observed result |
|---|---|
| Windows CPU | Both unchanged launchers returned exit code 0. Setup verified the installed environment, dependency consistency and a Paddle tensor operation. The final full batch completed both images with zero resumed. |
| Original evidence | All 95 files in the baseline manifest passed SHA-256 verification, including the two source images. The 20 native OCR and two layout JSON files and five figure PNGs matched byte for byte. Model identities and parameter hashes also matched. |
| Content integrity | Item and price strings, figure boxes and references matched the baseline. Every accepted line belongs to a single ordered block. The 18 cells, five paired links and figure description sources were checked against line and entry IDs. |
| Schema and checkpoints | Both pages passed Pydantic and Draft 2020-12 validation against [the emitted schema](../development_quality/config/page.schema.json). Checkpoint payloads matched the JSONL. |
| Invalidation and resume | Both cache keys changed after a source revision. Earlier cold reports remain in [report history](../development_quality/reports/history/). The unchanged launcher then resumed both pages in 0.109 s of pipeline time with identical JSONL bytes. Temporary fixtures also verified configuration changes, changed inputs, damaged checkpoints, partial-stage recovery and approval preservation. |
| Test suite | 32 tests passed including mirrored gutter, uncertain isolation, grouped and clipped readings, historical normalization, catchword alignment, genuine drawing annotations, conflicting currencies, explicit fractions and the actual workspace comparison. |
| Colab notebook | The rebuilt 40-cell notebook passed nbformat validation. With the CPU selected and the development workspace configured, all 20 code cells executed locally, 28 bundled files matched the source tree, 12 galleries rendered and both checkpoints resumed. The hosted GPU, Drive mount and Colab package bootstrap remain untested here. |

## Files and workflow

| File | Purpose |
|---|---|
| `src/engines.py`, `src/refinement.py` | Preserve native OCR and projected evidence, isolate pages, reconcile and classify detections |
| `src/text.py`, `src/objects.py`, `src/optional.py` | Reconstruct blocks and price rows, order figures, link descriptions and reserve optional VLM work for unresolved figures |
| `src/schema.py`, `src/pipeline.py` | Schema 1.1 with legacy 1.0 support, evidence validation, stage order, report history, review and training boundaries |
| `src/imaging.py`, `src/views.py` | Separate quality overlays with legends and spaced badges |
| `tests/test_quality.py` | Synthetic edge cases and local baseline comparison |
| `README.md`, `build_notebook.py`, `Historical_Document_AI_Colab.ipynb` | Review guide and synchronized notebook source and galleries |

The original `development` tree remains the baseline. The separate `development_quality` workspace contains outputs, native predictions, visualizations, checkpoints, reports, schema and source snapshot. Changed reports are archived by content hash under the report folder’s `history` directory. Existing launchers, dependency pins and model choices are unchanged. No external inference service, additional model, training or fine-tuning was used.

## Remaining errors and next checks

1. Review the four unresolved measurement strings against larger scans. The OCR gives competing `64x2 in.` and `61x2 in.` readings and the malformed `43h in.`, `20g in.` and `2lh in.`. Their structured values stay null. The parser recognizes explicit slash and Unicode fractions. It cannot reliably recover stacked fractions missing from every OCR variant. Other measurements still require verification. The joined token `of4` prevents extraction of one length.
2. Check the historical type manually. Missing letters in `ome`, `ublimations` and `preented`, the mixed-case `CausriciTy`, and long-s confusions persist. Literal fields are OCR transcriptions and may lose spacing or typography. The last illustration has a generic product description because its row refers back to earlier text.
3. Validate on independent left- and right-hand pages, genuine footnotes, dense engraved labels, faint straight stamps and multiple price columns. The gutter is an approximate band, and page edges are rectangular. Ambiguous stamps, thin rules, clipped marginalia, merged cells and overlapping symbols remain potential errors. Keep all approvals manual and collect independent reviewed pages before reporting accuracy.
