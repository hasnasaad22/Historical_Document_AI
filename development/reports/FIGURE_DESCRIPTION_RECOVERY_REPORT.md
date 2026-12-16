# Figure description recovery

16 December 2026 · Two scans from `data_sample` · CPU sample run

**5 of 5 figures have descriptions in both JSONL files.** All five use linked catalog text. None needed an unavailable message. All five still require visual review, with `review` and `needs_vlm` set to true. The full collection was excluded from this run.

## Cause

The missing values originated during generation. In `16a2acf`, only the optional visual worker populated descriptions. The saved [early development run](../outputs/pages.jsonl) has five nulls. Commit `0e94411` added catalog excerpts in `objects.relationships`. Commit `3cd8061` tightened matching and prevented visual results from replacing catalog descriptions. The [latest pre-fix sample](../../critical_comparison/outputs/pages.jsonl) already had five valid excerpts.

A figure without a unique match, a product name and a catalog description could still receive no text when the optional worker was disabled, failed or returned no answer. Associated captions alone did not fill that gap. Page validation accepted null, and both writers carried it through. The separate training target intentionally omits figure descriptions and remains unchanged.

## Before and after

The table shows the early run and the exact new output for `1797258376040.jpg`. Each final value also matches the latest pre-fix sample. The second scan, `1797258380216.jpg`, had zero figures in both runs.

| Figure | Printed reference | Catalog entry | Early run | Final description |
| --- | --- | --- | --- | --- |
| f1 | 116 | e1 | `null` | Air Pump, with lever handle, frame of solid mahogany, highly polished. |
| f2 | 117 | e3 | `null` | Air Pump, Rotatory, for compressing and exhausting gases. |
| f3 | 118 | e4 | `null` | Air Pump, Rotatory, double wheel. |
| f5 | 119 | e5 | `null` | Air Pump with Receiver, for compressed air, No 1. |
| f4 | 120 | e6 | `null` | Air Pump with Receiver. |

The catalog is the source for material, function and model wording. Each record identifies it through `description_source = linked_catalog_text` and `description_entry`. These claims remain unverified visually.

## Changes

- `src/objects.py` moved the excerpt logic from `relationships` into `figure_context`. It reads existing links and captions. `describe_figures` preserves populated descriptions and fills gaps from a unique catalog link or an attributed printed caption. Without reliable evidence it records “Figure description unavailable. Manual review required.” and flags the figure.
- `src/optional.py` updated `vlm` to use the exact figure crop and label supporting caption and catalog text. A confident visual description takes priority for a new figure. Uncertain or empty answers leave room for the fallback.
- `src/pipeline.py` calls the same completion logic in `process` before final checkpoint validation and in `export` for pages that may have resumed from saved evidence.
- `src/handover.py` updates `project` to fill gaps on a copy when exporting older evidence and keep unavailable figures in the unresolved list. Export-only leaves the original raw file intact.
- `tests/test_handover.py` adds `test_figure_descriptions_in_both_exports` for catalog, caption, unavailable and preserved descriptions.

## Verification

- The offline suite passed all 48 tests, including the new regression test.
- Clearing all five description fields and their provenance in memory on the latest sample reproduced the missing values. The fix restored the exact five descriptions and catalog IDs. Existing populated records remained unchanged.
- A simulated visual worker received pixel-identical crops from the catalog scan. The test covered labeled context, a confident answer, uncertain, null and blank responses, and preservation of an existing description. Live visual inference was disabled on CPU. The installed GPU has 4 GiB total and the existing worker requires 10 GiB free.
- Both scans completed from scratch with zero failures and zero asset issues. [pages.jsonl](../../runs/figure_recovery/outputs/pages.jsonl) and [extracted_pages.jsonl](../../runs/figure_recovery/outputs/extracted_pages.jsonl) passed model validation. All five descriptions, source fields, IDs, boxes, references, catalog links and review flags matched across the exports. The packaged JSONL files matched the loose files byte for byte.
- The simplified JSONL was byte-identical to `critical_comparison/outputs/extracted_pages.jsonl`. The raw records differed only in elapsed times, peak memory and cache keys. The five PNGs matched the previous crops byte for byte and the corresponding scan pixels exactly.

No unrelated components changed. OCR, preprocessing, layout, reading order, detection, boxes, catalog data, measurements, pricing, identifiers, watermark handling, excluded OCR, schemas, models, dependencies, settings and launch commands are unchanged. The new run used `runs/figure_recovery`. All earlier results were preserved.
