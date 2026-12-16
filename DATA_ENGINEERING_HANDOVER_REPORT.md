# Data engineering handover

16 December 2026 · Historical Document AI · Two development scans

**Both pages completed and both need human review.** Neither page has training
approval. This handover uses the revised extraction in `development_quality`.
The earlier `development` baseline is unchanged. No model inference ran on
either scan during the handover.

## What to send

The project root contains a ready-to-transfer snapshot, `DATA_ENGINEERING_HANDOVER.zip`.
Extract it as a unit. The paths below are relative to the extracted directory
or to `development_quality/` in the project. Start with the summary and dictionary.
Keep originals and evidence with the records. The raw metadata includes original
machine paths, so share the evidence only with authorized recipients.

| File or directory | Purpose |
|---|---|
| `outputs/extraction_summary.json` | Processing, blank, review and asset issue counts. |
| `outputs/extracted_pages.jsonl` | UTF-8 dataset for ingestion. One simplified record per page in source order. |
| `outputs/pages/<page_id>.json` | Indented copies of the same objects for inspection. |
| `outputs/review_required.jsonl` | Full simplified records selected for quality control. Both pages qualify, so this file currently matches the ingestion file. |
| `outputs/extracted_page.schema.json` | JSON Schema Draft 2020-12 for all three views. |
| `outputs/DATA_DICTIONARY.md` | Field types, provenance, coordinate rules, nulls, status values, review criteria and summary definitions. |
| `outputs/originals/` | Two byte-identical JPEG copies named by source SHA-256 and extension. |
| `outputs/figures/`, `outputs/symbols/` | Existing crops. Five figures and no detected symbols in this run. |
| `outputs/pages.jsonl`, `config/page.schema.json` | Unchanged technical evidence and its existing schema. Includes raw detections, alternatives, polygons, scores, excluded OCR, model and stage metadata. |
| `outputs/ocr/`, `outputs/layout/` | Native prediction JSON files for both pages. Preprocessed images and diagnostic overlays remain in the workspace. |
| `outputs/review_queue/index.jsonl`, `reports/excluded.jsonl` | Existing target hashes, approval state and reasons for excluding training records. |

`outputs/finetuning.jsonl` remains separate in the workspace and is empty.
The transfer ZIP excludes the training file and the approval configuration.
The ZIP is a snapshot of these two pages. Future pipeline runs refresh the
loose exports in their own workspace.

## Validation results

| Pages | Complete | Partial | Failed | Blank | Blank candidates | Review required | Asset issues |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 0 | 0 | 0 | 0 | 2 | 0 |

| Source and page ID | Dimensions | Printed number | Blocks | Accepted lines | Flagged lines | Excluded detections |
|---|---:|---|---:|---:|---:|---:|
| `1797258376040.jpg` · `p_8d999c68e9c64b743e56` | 900 × 1280 | `3` | 25 | 33 | 12 | 15 |
| `1797258380216.jpg` · `p_a0d3daf82b6429d8e65e` | 891 × 1280 | null | 11 | 49 | 39 | 40 |

- The raw file's SHA-256 before and after export was `3c4ff231cb2a2a613ec0ef7c5f917cec15db99bb104f9ff7a039d3b1af6ad5b6`. It retains 455 raw OCR detections. The separate training file remained zero bytes. The existing approval map remained empty and both recorded target hashes still match.
- Strict UTF-8 JSON parsing passed for all JSONL records. Both schemas passed Draft 2020-12 checks using the local validation environment. Both evidence records passed their schema and source model checks. Both simplified records, both individual files and both review records passed the new schema. Individual objects matched their JSONL counterparts.
- The 36 ordered blocks, original and normalized readings, six catalog entries, one six-row price list, ten relationships, five figures and 55 exclusions matched the evidence. Both original digests and dimensions matched. All five PNG crops matched the original pixels at their recorded boxes.
- The offline suite passed all 36 tests, including failed and partial records, review filtering, unavailable assets, Unicode, symbol links, table cells, selection changes, and hash-bound human approval. The Windows export-only run was repeatable. A separate uniform white fixture exercised the normal Windows batch path.
- The rebuilt Colab notebook passed notebook validation and compilation of all 20 code cells. The embedded source matched the project. A local run of its export and final validation on copied evidence reproduced the Windows files byte for byte. Hosted Colab, Drive mounting and GPU inference were not exercised.

## Recommended workflow

1. Validate each JSON object independently. Join by dataset and `page_id`, checking `sha256` against the source bytes. Resolve simplified `image` and `crop` paths from **`outputs/`**, including for individual page JSON. Raw crop references still resolve from the workspace root.
2. Work through `review_required.jsonl` against the scans. Use half-open pixel boxes in the stored raster, with the origin at top left. Follow each block's line IDs to the full page for alternatives and detection evidence. Keep excluded readings separate from accepted text.
3. Preserve original spellings, normalized text and provenance in separate fields. Keep missing values null. Store corrections in a separate versioned annotation file keyed by page ID, source digest and region ID. Generated files can be replaced on the next run.
4. Have a human verify each complete training target against the original scan. Only a human reviewer should map its page ID to the exact `target_hash` from the existing training queue in `config/approved.json`. Do not approve unresolved records. Corrections in annotations alone do not change a training target. Verify the actual corrected target and its current hash before approval.
5. Use the existing normal pipeline to regenerate the separate training file after review. Inspect `reports/excluded.jsonl` and the resulting targets. Changed image or target hashes invalidate prior approvals. Export-only does not read or update approvals or rebuild training examples.

## Specific review priorities and limits

- On the catalog page, verify references 116 through 120, item suffixes, measurements and price alignment. Five descriptions were derived from linked catalog text. One currency marker was printed and five were inferred from the column. Check seven suppressed readings and eight watermark exclusions.
- On the prose page, inspect the unverified reading order, historical spellings, 38 adjacent-page exclusions and two uncertain fragments. No page number was recovered.
- No independently reviewed ground truth is available. These checks establish structural consistency and traceability. OCR accuracy, reading order and link accuracy remain unmeasured. Neither scan produced a general table or a symbol detection. Those export cases were checked on fixtures.

## Rebuild without inference

From the project root in PowerShell, use the existing launcher with both paths.

```powershell
.\run_pipeline.bat "data_sample" "development_quality" --export-only
```

For a relocated run, specify both directories on the CLI.

```powershell
.\.venv\Scripts\python.exe -m src.cli --command export --input-dir data_sample --output-dir development_quality
```

In Colab, run `launch(config, 'export')` after setup and Drive mounting.
Export-only reads all saved pages independently of sample settings. It checks
existing original copies before looking in the input directory. A missing
or mismatched source or missing crop produces a null path and an asset issue.
Normal processing still checks the source code signature and may rerun older
checkpoints after a code change. Use export-only when only the handover needs refreshing.
