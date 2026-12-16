# Historical Document AI

A Colab notebook and a serial Python pipeline for historical English scans. The local development export is in [development/outputs/pages.jsonl](development/outputs/pages.jsonl). Both scans are unverified. [Development notes](NOTES.md) describe the observed failures.

## Windows Quick Start

Use 64-bit Python 3.12. In Command Prompt, open the project folder.

1. Run `setup_environment.bat` once to create or verify the local CPU environment. Setup logs go to `.local\setup_environment.log`.
2. Run `run_pipeline.bat "D:\My_Dataset"` to process all supported images directly in the folder. The first run may download missing model weights.
3. Run the same command again to resume. Completed pages with valid checkpoints are skipped. Leave the output folder and its configuration in place.

Results go to `D:\My_Dataset\Document_AI_Output\outputs\pages.jsonl` and `finetuning.jsonl`. To choose a separate workspace, use `run_pipeline.bat "D:\My_Dataset" "E:\My Results"` and repeat both paths when resuming. Use one workspace per dataset. In PowerShell, prefix each batch filename with `.\`.

Exit code 0 means all pages completed. Code 4 means the export includes failed or partial pages. Inspect `logs\processing.log` and `reports\processing_report.json` in the output workspace. See the [Windows execution report](development/reports/WINDOWS_BATCH_EXECUTION_REPORT.md) for other codes and test results.

## Run on Google Colab

1. Put the original JPG, JPEG, PNG or WEBP files directly in **My Drive/book_image** or **My Drive/book_images**. The first nonempty directory wins. A custom `input_dir` overrides both.
2. Upload only [Historical_Document_AI_Colab.ipynb](Historical_Document_AI_Colab.ipynb) to Colab. Select a T4 if available. Leave `mode='sample'`, `sample_limit=2`, `device='auto'` and both optional workers off for the first pass.
3. Choose **Runtime → Run all** and authorize the Drive mount. The setup cell writes the embedded project to /content/hda_project, creates a separate Python 3.12 environment, checks Paddle and mirrors readable source under **My Drive/Historical_Document_AI**. Downloaded Paddle checkpoints persist in cache/models. Drive capacity should cover full-resolution variants, overlays, crops and JSON. Disable intermediate saves and visualization to reduce storage.
4. Compare the originals, raw layout, order and review overlays. Inspect `outputs/pages.jsonl`, `reports/processing_report.json` and `reports/excluded.jsonl`. Use `debug('ocr', filename)` for a preview from the selected input set. Use `diagnose(page_id)` for errors.
5. Set only `config['mode']='full'` in section 2 to process all selected files, then run all again. After a reset, reconnect and run from section 2. No kernel restart is normally needed because no kernel libraries are replaced. A fresh machine may need to reinstall the worker environment.

Every export replaces the two JSONL files with the current selection. Never run competing writers in the same output directory. Keep hand annotations in evaluation/ground_truth.jsonl, outside generated templates. Keep custom source changes outside the generated Drive mirror.

## Local CPU and CLI

Use a clean Python 3.12 environment with pip. On Windows use the virtual environment's Scripts/python.exe if it is not active.

```sh
python -m pip install paddlepaddle==3.2.2 -r requirements.txt
python -m pip check
python -m src.cli --input-dir data_sample --output-dir development --device cpu
python -m src.cli --input-dir scans --output-dir results --mode full --device cpu
python -m src.cli --config results/config/run.json --command validate
python -m src.cli --config results/config/run.json --command evaluate
```

From Python, call `from src.pipeline import run_pipeline` and `run_pipeline(dict(input_dir='scans', output_dir='results', mode='full', device='cpu'))`. The CLI also probes the environment and runs the evaluator. Use `--command inspect`, `--command first`, `--command debug --stage figures --filename scan_012.jpg --force` or `--command diagnose --page-id ID` with the same configuration. Source modules expose the stage functions directly. A preview can refresh intermediate artifacts. Keep a separate output directory for experiments with different settings.

The notebook bootstrap chooses one of the [Paddle CPU or CUDA installations](https://www.paddleocr.ai/main/en/version3.x/paddlepaddle_installation.html). It checks the driver against 550.54.14 for the [CUDA 12.6 wheel](https://www.paddlepaddle.org.cn/packages/stable/cu126/paddlepaddle-gpu/). Explicit GPU mode stops on incompatible hardware. Auto can fall back to CPU with diagnostics. Do not install both frameworks in one environment. The default worker uses no Torch. `requirements.txt` pins direct dependencies, and the environment report records resolved versions. Weights for the four baseline components use pinned repository revisions. Set `HDA_MODELS` only for a prepopulated local directory with a subdirectory per model containing inference.json, inference.yml and inference.pdiparams.

## Extraction and provenance

- [LayoutDetection](https://www.paddleocr.ai/v3.3.1/en/version3.x/module_usage/layout_analysis.html) loads [PP-DocLayout-L](https://huggingface.co/PaddlePaddle/PP-DocLayout-L). Predictor configuration is checked against the requested name. Native JSON keeps every returned box and full scores, and an optional official renderer may download a font. PP-DocLayoutV2 is an opt-in untested alternative. [V3 is documented in later releases](https://www.paddleocr.ai/v3.5.0/en/version3.x/module_usage/layout_analysis.html) and is outside this pinned baseline.
- PP-OCRv5_mobile_det and [en_PP-OCRv5_mobile_rec](https://www.paddleocr.ai/v3.6.0/en/version3.x/module_usage/text_recognition.html) process independent variants. The rank sums recognized lengths capped at 100 times squared confidence per line. The best variant seeds the provisional drawing mask. The refinement stage scores full-page and regional readings together using alignment, overlap, confidence, agreement and completeness. Independent reads can disagree and duplicate fragments can survive. No spell correction is applied. The English model often misses ſ.
- Masked ink components refine drawings. Price strings and item patterns group aligned entries. [SLANet_plus](https://www.paddleocr.ai/latest/en/version3.x/module_usage/table_structure_recognition.html) supplies table tokens and geometry. Its spans and OCR assignments are hypotheses. Spatial cells survive failed structure inference. Nulls denote unavailable information. All catalog fields retain supporting line IDs. Product names can inherit a base name from a preceding aligned row. Check product_source for the contributing lines. Units record the first matched unit. Full wording stays in the entry text.
- Optional [Kraken](https://kraken.re/7.3/user_guide/inference.html) 7.3 reads uncertain line crops with [CATMuS-Print Tiny](https://zenodo.org/records/10602357). Long-s variants are retained. No Kraken confidence is inferred from plain text. On local machines install Kraken separately and set kraken_bin to its executable.
- Optional [Qwen2.5-VL-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) has a [research license with noncommercial restrictions](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE). Review the terms before enabling. A separate local worker uses Torch 2.6.0 and [Transformers 4.51.3](https://huggingface.co/docs/transformers/v4.51.3/en/model_doc/qwen2_5_vl), FP16, bounded pixels and one crop per call. The [weights](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/tree/main) are about 7.5 GB. The 10 GiB free-VRAM threshold is an estimate, not a measured T4 minimum. Worker startup per page releases memory on exit but costs time. Set vlm_python for a custom installation. No scan is sent to an inference API.

## Files and conventions

The generated config/page.schema.json describes each UTF-8 page. Schema 1.1 reads earlier 1.0 exports and uses page IDs derived from filenames. Region IDs are local to their page. Coordinates refer to the stored pixel raster before any EXIF display rotation. XYXY edges are half-open, with origin at top left, x increasing right, y down. A crop is image[top:bottom, left:right]. OCR polygons are floating point. Boxes are rounded outward and clipped to page bounds. Raw model files use their input coordinates. The page metadata records variant/crop-to-original affine matrices and deskew angle. The layout input has identity geometry. Raw table cells are relative to their table origin. Text block order uses geometry. Separated neighboring-page readings stay in excluded_ocr. Uncertain boundaries retain text for review. Native order stays null if absent.

- checkpoints holds one validated page per filename. cache holds successful stage snapshots. Changed source, relevant configuration, model package versions or file bytes invalidate reuse. Completed pages skip inference. Partial pages resume from their last clean stage. Missing crops trigger reconstruction. Raw files from earlier runs can remain on disk. Use the JSONL as the current inventory.
- outputs contains preprocessed, layout, ocr, tables, figures, symbols, visualizations and review_queue folders. reports includes environment, processing, model timings, exclusions and notes. logs/processing.log contains tracebacks. Retry uses bounded backoff. Unix alarms may be delayed in native kernels. Windows checks elapsed time after a call. Optional subprocesses have timeouts. Google Drive replacement durability depends on the mount.
- Status complete means enabled processing succeeded. Partial preserves outstanding errors. Failed pages remain in the export. Uniform white pages are valid. Other blank candidates still go through OCR. Model confidence and automated completion are separate from transcription accuracy.

## Trusted training data

The default JSONL shape contains page_id, image, instruction and a structured response. The response includes text blocks, supporting OCR lines, tables, entries, drawings, symbols and links. Generated descriptions and scores are excluded. The messages alternative stores two role/content objects and the image path. Neither format starts training.

Review each candidate against the original. Only when every field is acceptable, map its page_id to its target_hash from outputs/review_queue/index.jsonl in config/approved.json and rerun. Each approval attests that review flags on that specific response have been resolved by a human. Changed targets or image hashes invalidate approval. Failed, duplicate, blank-candidate, unreadable and missing-text records remain excluded. Empty finetuning.jsonl is intentional until approvals exist. Unresolved errors require correction before approval.

## Ten-page evaluation

The full-mode selector proposes ten unique nondevelopment image hashes using content types, density, skew, uncertainty and spread across the file list. Check coverage of both documents by eye. Include failures if encountered to avoid optimistic selection. The selector cannot identify volumes reliably. Development excludes shipped sample hashes and prior sample runs under the same output directory.

Copy evaluation/ground_truth_template.jsonl to evaluation/ground_truth.jsonl. Preserve filename, page_id and sha256. Set reviewed true only after independent comparison. Use null for unannotated fields and [] for verified absence. The schema is evaluation/annotation.schema.json.

- text is the literal transcription, preserving spelling, punctuation, ſ and line breaks. Use one newline between ordered blocks. Exclude clipped facing-page fragments. CER uses Unicode code points, WER uses whitespace tokens. Rates divide total edit distance by total reference length.
- For text_blocks, figures, symbols, lines, tables and catalog_entries, supply an array of objects with unique id and bbox. Add type and integer order for text blocks, reference for figures, word for symbols. Tables use spans as lists of [row,column,rowspan,colspan] with zero-based indices. Use numeric as a dictionary of exact strings keyed by item_number, price or a table cell key such as "2,1".
- Relationships are [source_id,kind,target_id] triples using annotated endpoints. Annotate the corresponding objects, including reference lines. Matching uses descending IoU with unique partners at 0.50 or higher. Predictions are remapped to annotation IDs. The report includes detection precision/recall, matched IoU, block classification, ordered pairs, exact spans, values, references, symbol words and link precision/recall plus whole-set agreement. Missing matches count against annotated targets. Zero denominators produce null.
- Run section 19 or the evaluate CLI. Inspect reviewed count and per-metric denominators. Automated validity, completion, seconds, sampled process RSS and review rate use the export. Manual metrics use only reviewed eligible records. No human ground truth is shipped.

## Development checks

```sh
python -m pip install nbformat==5.10.4
python -m unittest discover -s tests -v
python build_notebook.py
python -m tests.notebook_local
python -m tests.table_smoke
```

The last two commands run real inference. They require the development scans or a generated table respectively and access to weights. The local notebook harness executes code cells in order, without emulating Colab. See [TESTING.md](TESTING.md) in the source distribution for execution evidence.

## Reviewing extraction quality

Use the same launchers. Keep each baseline in its own output folder. The two-page quality comparison uses `development_quality`. The notebook includes the same refinement code and the review galleries.

- `outputs/ocr` holds native predictions. In `pages.jsonl`, `raw_lines` maps each source and zero-based detection index into original image coordinates. The first ID in a line's `evidence_ids` is the selected reading. Other IDs point to alternate or partial readings with decision reasons.
- `target_page` records the estimated paper boundary and gutter. Check `excluded_ocr` for adjacent text, watermark readings, suppressed fragments and uncertain detections. Accepted lines can still need review. Blocks retain literal text, normalization notes, source line IDs and layout evidence.
- `price_lists` links zero-based row and column cells to catalog entries and lines. Merged OCR spans can support multiple cells. `price_text` stores the selected OCR price. An inferred currency cites the printed line separately. Conflicting measurements retain their text and have a null value.
- Figure IDs remain attached to crops when ordering changes. Check `description_entry` and the catalog link for every derived description. Descriptions stay outside the training target.
- In `outputs/visualizations`, compare the target, raw_ocr, ocr, suppressed, blocks, figures, catalog and order images. The colored legends sit below the original raster. Earlier versions of changed reports are preserved under `history` beside the reports.
