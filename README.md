# Historical Document AI

Turn scanned pages of historical English books, illustrated catalogs and price lists into searchable text and structured JSON. Give the pipeline a folder of page images. It reads **all supported images directly in that folder** and creates one record per file, including blanks, duplicates and failures.

## Quick Start

**Windows** · Install 64-bit Python 3.12, extract the project and open PowerShell in the folder containing the two batch files. Replace the example path with the folder containing your scans.

```powershell
.\setup_environment.bat
.\run_pipeline.bat "D:\Datasets\Historical_Books"
```

Open **`D:\Datasets\Historical_Books\Document_AI_Output\outputs\extraction_summary.json`**. Give the Data Engineer **`outputs\extracted_pages.jsonl`** with its assets, or send the new **`Document_AI_Output\DATA_ENGINEERING_HANDOVER.zip`**. Repeat the same run command after an interruption.

**Google Colab** · Put scans in My Drive → `book_image`. Upload [Historical_Document_AI_Colab.ipynb](Historical_Document_AI_Colab.ipynb) alone. Select a CPU or GPU runtime, check section 2, then run sections 2–6 and authorize Drive. Open My Drive → `Historical_Document_AI` → `outputs`.

**Already have results?** Extract the whole handover ZIP and open its `README.md` and `outputs/extraction_summary.json`. No Python setup or inference is needed to read them. The project-root [example ZIP](DATA_ENGINEERING_HANDOVER.zip) is a refreshed **two-page development snapshot**. It does not contain the approximately 300-page collection. Use the ZIP printed by your own run for delivery.

[Windows](#local-windows-setup) · [Colab](#google-colab-execution) · [Output files](#output-files) · [Data engineering](#data-engineering-handover) · [Settings](#configuration-reference) · [Troubleshooting](#troubleshooting)

## Project overview

Use one JPG, JPEG, PNG or WEBP file per scan. Extensions are case-insensitive. The pipeline sorts by filename and ignores subfolders, including generated output folders. Prepare separate images for PDF or TIFF pages first. It reads the source files without changing their names or bytes.

1. **Inventory and analysis** identify each page by filename, hash the original bytes, check image quality and recognize uniform white pages. Possible blanks still go through recognition.
2. **Layout and optical character recognition (OCR)** locate regions and read multiple image variants. The pipeline reconciles readings, maps them to original pixels and keeps alternatives and excluded detections.
3. **Structure** groups text into ordered blocks, looks for printed page numbers, tables, product entries, measurements, prices, figures and symbols, and proposes links. A scan may yield none of a particular object.
4. **Validation and export** save checkpoints, technical evidence, simplified records, the review subset, summary, reports and an optional ZIP. Extraction includes uncertain pages. Training examples have a separate human approval gate. No training runs here.

**`status = complete` means the enabled processing stages finished.** Neither completion nor schema validation verifies transcription, reading order, prices or links. Review the images before relying on the results.

## System requirements

| Area | Verified or enforced | Planning advice and limits |
|---|---|---|
| Windows | Launchers require 64-bit Python 3.12 with `venv` and pip. Local tests used Windows, Python 3.12.10 and an Intel i7-8850H. | Use a writable local folder. Other Python versions, native macOS/Linux installation and network shares have no verified launcher workflow. |
| CPU and GPU | Windows setup installs PaddlePaddle 3.2.2 CPU, PaddleOCR 3.3.2 and PaddleX 3.3.13. No GPU needed. | Hosted Colab targets Linux Python 3.12 workers. GPU and CPU bootstrap paths exist. Hosted installation, Drive persistence and CUDA inference remain unverified. |
| RAM | The local machine had 15.7 GiB usable RAM. There is no enforced RAM minimum. | Aim for 16 GB or more. Large scans and accumulated page evidence can need more. No full-collection memory measurement is available. |
| Storage | Keep space for the environment, weights, stage cache, checkpoints, verified copies, crops, overlays and ZIP. | Allow room for an older ZIP and a temporary new ZIP during replacement. Measure a small run at the intended resolution before sizing the full workspace. Check Drive quota too. |
| Internet | Initial package and missing weight downloads require network access. Colab requires online access and Drive permission. | Local cached weights can be reused. The optional official renderer can request a font. Downloads can recur in a fresh runtime. |
| Optional workers | Disabled by default. Kraken 7.3 uses CATMuS-Print Tiny. Qwen2.5-VL-3B-Instruct uses a separate Torch 2.6.0 / Transformers 4.51.3 worker with a guard of 10 GiB currently free CUDA memory. | Neither worker was exercised in this delivery. Check the [model license](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE) first. Budget additional space and VRAM. Windows setup installs neither worker. |

The [earlier Windows report](development/reports/WINDOWS_BATCH_EXECUTION_REPORT.md) and [quality comparison](reports/EXTRACTION_QUALITY_IMPROVEMENT_REPORT.md) describe previous real CPU runs. See the [delivery report](reports/USER_EXPERIENCE_AND_DOCUMENTATION_REPORT.md) for current checks. Full-collection execution and extraction accuracy have not been verified.

## Local Windows setup

1. Right-click the project ZIP, select **Extract All**, then open the extracted folder containing `setup_environment.bat`, `run_pipeline.bat`, `src` and `config`. Keep these together. Use the current delivery archive if several versions are available.
2. Click the File Explorer address bar, type `powershell` or `cmd`, and press Enter. The commands below work in either. Quote paths, especially those containing spaces.
3. Run `.\setup_environment.bat`. Wait for **SUCCESS. The CPU environment is ready.** Setup creates or checks `.venv`, checks pinned packages, imports the libraries and runs a CPU tensor calculation. No manual activation is needed. Running setup again reuses a compatible environment.
4. Put the images directly in a single folder. Run the first example below. Confirm the printed input, workspace and image count. Processing is serial and the first nonblank page may trigger downloads. Keep the window open.
5. Wait for the final summary and exit status. Open `outputs\extraction_summary.json` under the printed workspace. Check incomplete pages and asset issues before sharing the archive.

### Local execution examples

**Default output and resume** · For input files such as `D:\Datasets\Historical_Books\001.jpg` and `002.png`, this creates `D:\Datasets\Historical_Books\Document_AI_Output\`. The two filenames are examples. There is no file count limit.

```powershell
.\run_pipeline.bat "D:\Datasets\Historical_Books"
```

**Custom output** · This writes the main file to `D:\Results\Historical_Books\outputs\extracted_pages.jsonl`. Supply a workspace path, without adding `outputs` to the end.

```powershell
.\run_pipeline.bat "D:\Datasets\Historical_Books" "D:\Results\Historical_Books"
```

Choose one command and **repeat that exact command to resume**. Paths can be absolute or relative to the calling directory. Use a dedicated empty or new workspace per dataset. It must neither equal nor contain the input folder. Never run concurrent writers. The Windows launcher checks ownership in `config/run.json` and holds `.windows.lock` while working.

Compatible complete checkpoints with their required crops are reused. A partial page can restart at a clean cached stage. Changed files, paths, source code, relevant settings or model package versions can require reprocessing. Keep filenames stable. A new release can invalidate older checkpoint keys. Leave saved work in place.

**Export only** · Supply both paths and the final flag. The first example is for the default output above. The second applies to the original development workspace on its original machine.

```powershell
.\run_pipeline.bat "D:\Datasets\Historical_Books" "D:\Datasets\Historical_Books\Document_AI_Output" --export-only
.\run_pipeline.bat "data_sample" "development_quality" --export-only
```

This reads all saved `outputs/pages.jsonl` records and refreshes simplified files, copies and the optional ZIP. No model runs. Raw evidence, checkpoints, training and approvals stay unchanged. The launcher requires the existing input folder and matching workspace configuration. Compare the reported export scope with your intended dataset. If files were added, replaced or removed, run normally to process the changed selection.

**Help** · The batch help commands work before setup. The Python help command uses the installed environment.

```powershell
.\setup_environment.bat --help
.\run_pipeline.bat --help
.\.venv\Scripts\python.exe -m src.cli --help
```

## Google Colab execution

1. In Google Drive, create `My Drive/book_image` and upload the page images directly into it.
2. Open [Google Colab](https://colab.research.google.com/), choose **File → Upload notebook** and select `Historical_Document_AI_Colab.ipynb`. The notebook includes the code and dependency lists. No project ZIP is required.
3. Under **Runtime → Change runtime type**, select CPU or an available GPU such as T4. Leave `device` at `'auto'` to allow CPU fallback. The bootstrap checks the NVIDIA driver against 550.54.14 and probes Paddle. Explicit `'gpu'` requires a working GPU setup.
4. In **section 2**, check these entries in the existing `config` dictionary. Keep all other entries. The default `input_dir=None` tries `book_image`, then `book_images`, taking the first folder with supported scans. Use an explicit path to avoid ambiguity.

```python
config['input_dir'] = '/content/drive/MyDrive/book_image/'
config['output_dir'] = '/content/drive/MyDrive/Historical_Document_AI/'
config['mode'] = 'full'
```

5. Leave `output_dir` at the supplied path for the default workspace. For two test images set `mode` to `'sample'` and keep `sample_limit=2`. This selects up to two sorted files. Set `mode` back to `'full'` for all scans. Full mode ignores `sample_limit`. A new normal run refreshes exports for its selection.
6. Run sections **2–4** in order. The notebook unpacks its source, installs an isolated worker and prints the verified device. No kernel restart is normally needed. If prompted, restart, reconnect and run from section 2.
7. Run **section 5**, authorize Google Drive and check the workspace path. Run **section 6** once. Wait for the selected count, page progress and results. **Run all** also executes the optional inventory, galleries and evaluation after delivery.
8. Open `/content/drive/MyDrive/Historical_Document_AI/outputs/` in the mounted Drive or find `Historical_Document_AI/outputs` under My Drive. The ZIP sits beside `outputs`. Keep custom edits outside the generated source mirror.
9. After a disconnect, restore the same paths and settings, leave `resume=True` and `force=False`, then rerun sections 2–6. Keep checkpoints and results on Drive. Only use one session per workspace.
10. To rebuild exports from saved pages, run **2–5 only**, then run `launch(config, 'export')` in a new cell. Skip section 6 for this operation.

Local checks cover embedded files, code execution with fixtures and export behavior. Hosted installation, actual Drive mounting, GPU use and recovery after a hosted disconnect still require a Colab test.

## Output files

All paths below start at the **workspace**, the folder printed as output. Files for detected objects and optional diagnostics appear only when available.

```text
Document_AI_Output/
├── DATA_ENGINEERING_HANDOVER.zip        current snapshot when enabled
├── outputs/
│   ├── extraction_summary.json         start here for counts and asset issues
│   ├── extracted_pages.jsonl           primary Data Engineer file
│   ├── pages/<page_id>.json            one indented copy of each simplified record
│   ├── review_required.jsonl           full simplified rows for human review
│   ├── extracted_page.schema.json      simplified JSON Schema, Draft 2020-12
│   ├── DATA_DICTIONARY.md              fields, types, provenance and nulls
│   ├── pages.jsonl                     complete technical evidence for assessment/debugging
│   ├── originals/                      verified copies named by SHA-256 and extension
│   ├── figures/   symbols/             PNG crops from original pixels
│   ├── ocr/       layout/              native predictions and available layout render
│   ├── tables/    preprocessed/        table evidence and optional image variants
│   ├── visualizations/                 overlays for boundaries, order and review
│   ├── review_queue/index.jsonl        training target hashes and exclusion reasons
│   └── finetuning.jsonl                eligible human-approved examples only
├── checkpoints/                        per-page records for resume
├── cache/                              intermediate stages and local model cache
├── config/                             run.json, page.schema.json and approved.json
├── logs/processing.log                 stage activity and error tracebacks
├── reports/                            processing_report.json, model_benchmark.json,
│                                       environment_report.json, excluded.jsonl and notes
└── evaluation/                         evaluation_report.json and annotation templates
```

`complete`, `partial` and `failed` add up to `pages`. A partial page retains available results. A failed page can have unknown dimensions. Blank and review counts can overlap those statuses. `blank="candidate"` is uncertain. `asset_issues` counts individual problems, which can exceed the number of affected pages.

The simplified `image` and `crop` strings use forward slashes and resolve from **`outputs/`**, even when reading `outputs/pages/<page_id>.json`. Raw `pages.jsonl` crop paths start at the **workspace**. Raw evidence and training image paths can contain machine-specific information. Move the entire workspace or extract the ZIP intact. Avoid sharing raw evidence with unauthorized recipients.

Each run refreshes generated files for its selection. Older crops or checkpoints can remain on disk. Treat the JSONL as the inventory. Store corrections outside regenerated files. The automatic ZIP contains the current selected records, schemas, dictionary, summary, README, available verified originals, referenced crops and available native prediction JSON. It omits model caches, overlays, training examples and approval settings. A failed ZIP refresh can leave an older snapshot in place. Only send the ZIP announced after a successful refresh and check its README and page count.

## Data engineering handover

1. Right-click the current workspace's `DATA_ENGINEERING_HANDOVER.zip`, choose **Extract All**, and keep the directory structure. Read `README.md`, `outputs/extraction_summary.json` and `outputs/DATA_DICTIONARY.md`. A ZIP is a point-in-time snapshot. Check the recorded scope and filenames against the intended collection.
2. In the extracted folder or workspace, run the following examples in the same Python session. JSONL means one complete JSON object per line. Use UTF-8. Python's standard library is sufficient for the first two examples.

```python
import hashlib
import json
from pathlib import Path

out = Path("outputs")
def rows(name):
    with (out / name).open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)

summary = json.loads((out / "extraction_summary.json").read_text(encoding="utf-8"))
pages = list(rows("extracted_pages.jsonl"))
by_id = {p["page_id"]: p for p in pages}
assert len(by_id) == len(pages) == summary["pages"]
assert [p for p in pages if p["review_required"]] == list(rows("review_required.jsonl"))
print(summary)
```

3. Read original and normalized text separately. Resolve the source image and crops, follow catalog links, and inspect tables and symbols.

```python
for p in pages:
    print(p["filename"], p["status"], p["blank"], p["review_required"])
    if p["image"]:
        scan = out / p["image"]
        assert hashlib.sha256(scan.read_bytes()).hexdigest() == p["sha256"]
    lines = {line["id"]: line for line in p["lines"]}
    for b in p["text_blocks"]:
        evidence = [lines[key] for key in b["line_ids"]]
        print(b["order"], b["type"], b["text"], b["normalized"], b["review"])
    entries = {e["id"]: e for e in p["catalog_entries"]}
    for f in p["figures"]:
        crop = out / f["crop"] if f["crop"] else None
        print(crop, f["reference"], f["caption"], f["description"], f["description_source"])
        print(entries.get(f["description_entry"]))
    for table in p["tables"] + p["price_lists"]:
        for cell in table["cells"]:
            print(cell["row"], cell["column"], cell["text"], cell["bbox"])
    for s in p["symbols"]:
        print(out / s["crop"] if s["crop"] else None, s["unicode"], s["word"])
    if p["review_required"]:
        print(p["unresolved"], p["warnings"], p["errors"])
```

4. For optional Pandas analysis and formal schema checks, run `python -m pip install pandas jsonschema` in a separate analysis environment. These are analysis tools, outside the pipeline installation.

```python
import pandas as pd
from jsonschema import Draft202012Validator

frame = pd.DataFrame.from_records(pages)
print(frame[["page_id", "filename", "status", "review_required"]])
schema = json.loads((out / "extracted_page.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
for p in pages:
    validator.validate(p)
    assert json.loads((out / "pages" / (p["page_id"] + ".json")).read_text(encoding="utf-8")) == p
for raw in rows("pages.jsonl"):
    assert by_id[raw["page_id"]]["filename"] == raw["filename"]
    assert by_id[raw["page_id"]]["sha256"] == raw["metadata"].get("sha256")
```

Schema validation checks record structure. A valid record can still have incorrect OCR. Keep numeric OCR strings as strings, including leading zeros, price punctuation and fractions.

### Joining evidence and reviewing uncertainty

Before blocks and tables are built, the `critical` stage checks suspect quantities and spacing against small regions of the scan. It reuses the configured recognizer. The per-page limit is the smaller of 72 calls and six times `region_limit`. At zero, image recognition retries are off. Valid checkpoints include this stage. A fresh run with changed extraction code invalidates older checkpoints. Export-only retains the saved readings.

See `metadata.critical_fields` in `pages.jsonl` for original and accepted lines, cropped readings, digit evidence, normalized dimensions and exact rational values. A null measurement value needs review. The simplified output preserves numeric strings and alternatives. Catalog excerpts describe what the catalog says. They can accompany an outstanding visual review flag. See the [critical field comparison](reports/CRITICAL_FIELD_ACCURACY_REPORT.md).

- Qualify a filename-derived `page_id` by dataset and verify `sha256` before joining versions. Region IDs repeat across pages. Use `(dataset, page_id, id)`. Resolve relationship `source` and `target` within the same page. Follow `line_ids` to accepted lines and raw `evidence_ids` to `raw_lines`. Use raw layout for `layout_ids`. Keep `excluded_ocr` separate.
- Blocks retain `type`, `text`, `normalized`, `normalization_notes`, `bbox`, evidence and review flags. Types include running headers, headings, paragraphs, footnotes, catchwords, captions, signatures and index entries. `order` starts at one. Null orders come last. Preserve the literal OCR even when normalized text looks better.
- Boxes are `[left, top, right, bottom]` in stored original pixels before EXIF display rotation or deskew. The top left is the origin. Right and bottom are exclusive. Table rows and columns start at zero. Use `rowspan` and `colspan` for merged cells. In price lists, follow `entry_ids[row]` to `catalog_entries` for item number, product, price, currency source, measurements, units and figure reference.
- Figure `reference` is the printed label. `description_entry` points to the supporting entry for `linked_catalog_text`. Keep `generated` descriptions separate from printed captions and OCR. Check unresolved figures, symbol words and Unicode against the crops. A null means unavailable, unknown or inapplicable. An empty list means nothing was recorded. Neither proves absence.
- Start with `review_required.jsonl`. Check nested `review` flags, `unresolved`, warnings and errors. Store proposed corrections in a separate versioned file keyed by dataset, page ID, image hash and region ID, with the original value, corrected value, reviewer and date. Generated records can be replaced on rerun.

### Human approval and training

Use the original working workspace. The training queue and review subset serve different purposes. Inspect `outputs/review_queue/index.jsonl` and `reports/excluded.jsonl`. A reviewer must compare the **entire actual training target** with the scan. For a fully verified target only, add its `page_id` as a key and its exact `target_hash` as the string value in the existing JSON object `config/approved.json`. Preserve other decisions. Leave unresolved targets unapproved. Separate corrections do not update targets automatically.

Rerun the normal Windows command or Colab section 6 with the same settings to refresh `outputs/finetuning.jsonl`. Export-only leaves that file unchanged. Changed image or target hashes invalidate matching approvals. Incomplete, duplicate, unresolved and missing-text nonblank pages can remain excluded. An empty file is expected before approval. The training response omits figure descriptions. No part of this workflow automatically approves or trains a model.

### Optional evaluation

Full mode proposes up to ten distinct nondevelopment pages for independent annotation. Check coverage manually. When creating a new annotation set, copy `evaluation/ground_truth_template.jsonl` to `evaluation/ground_truth.jsonl`, preserve the identifiers and image hash, and follow `evaluation/annotation.schema.json`. Set `reviewed` true only after verification. Here null means unannotated and an empty array means verified absence. Use Colab section 19 or the CLI `evaluate` command to inspect the reviewed count and denominators. The supplied scans have no independent ground truth.

## Configuration reference

**Most users only supply an input folder.** Choose an output folder if desired. Keep advanced defaults for the baseline. The notebook has one settings cell. On Windows the launcher reads `config/default.json` and overrides the two paths, `mode=full`, `device=cpu`, `resume=true`, `force=false` and `enable_vlm=false`. Export-only via batch uses the saved `config/run.json`. For experiments use a separate workspace and the CLI. Do not hand-edit checkpoints.

<!-- config-start -->
All keys have defaults. A readable dataset and writable workspace are required for extraction. In the table, **Auto** means the default can supply the required path, **Opt** means optional. Use JSON booleans `true`/`false` and `null` in files, Python `True`/`False` and `None` in the notebook. Intervals include both endpoints.

| Key | Purpose | Type | Default | Allowed | Need | Example | Caution |
|---|---|---|---|---|---|---|---|
| `input_dir` | Scan folder | string/null | `null` | directory or Drive lookup | Auto | `/content/drive/MyDrive/book_image/` | Required first Windows argument. Direct children only. |
| `output_dir` | Workspace | string | `/content/drive/MyDrive/Historical_Document_AI` | writable directory | Auto | `D:\Results\Books` | Batch default is `INPUT\Document_AI_Output`. Use one per dataset. |
| `mode` | File selection | string | `full` | `full`, `sample` | Opt | `sample` | A sample refreshes the current exports with fewer rows. |
| `sample_limit` | First N sorted files | integer | 2 | ≥1 | Opt | 5 | Ignored in full mode. |
| `device` | Paddle device | string | `auto` | `auto`, `cpu`, `gpu` | Opt | `cpu` | Batch uses CPU. Explicit GPU requires CUDA. |
| `resume` | Reuse compatible checkpoints and cache | boolean | true | true/false | Opt | true | False repeats work. |
| `force` | Bypass checkpoint and stage reuse | boolean | false | true/false | Opt | false | True overrides resume. |
| `package_handover` | Write workspace ZIP | boolean | true | true/false | Opt | false | Disabling keeps loose files and renames an earlier archive to `previous-<hash>.zip`. |
| `layout_model` | Region detector | string | `PP-DocLayout-L` | default or `PP-DocLayoutV2` | Opt | `PP-DocLayout-L` | Alternative untested. |
| `detection_model` | Text detector | string | `PP-OCRv5_mobile_det` | compatible Paddle model name | Opt | `PP-OCRv5_mobile_det` | Only default pinned and tested. |
| `recognition_model` | Read detected text | string | `en_PP-OCRv5_mobile_rec` | compatible Paddle model name | Opt | `en_PP-OCRv5_mobile_rec` | English baseline. Other names require compatible weights. |
| `table_model` | Table structure | string/null | `SLANet_plus` | default, `SLANet`, null | Opt | `SLANet_plus` | Null skips structure inference. Spatial cells can remain. |
| `layout_threshold` | Layout proposal cutoff | number | 0.35 | 0–1 | Opt | 0.35 | Higher can miss regions. |
| `detection_threshold` | Text box cutoff | number | 0.4 | 0–1 | Opt | 0.4 | Higher can miss faint print. |
| `review_threshold` | Flag lower OCR scores | number | 0.82 | 0–1 | Opt | 0.82 | A score never approves training. |
| `symbol_threshold` | Gate OCR glyph transcription | number | 0.93 | 0–1 | Opt | 0.93 | Uncertain Unicode can stay null. |
| `batch_size` | Recognition batch | integer | 1 | ≥1 | Opt | 1 | Larger batches need more memory. Pages remain serial. |
| `max_retries` | Extra attempts | integer | 2 | 0–6 | Opt | 1 | Memory and some configuration errors stop immediately. |
| `timeout` | Seconds per stage attempt | integer | 600 | ≥1 | Opt | 900 | Windows checks elapsed time after the call. Native code can delay alarms. |
| `variants` | Independent OCR inputs | string list | `["gray","normalized","denoised"]` | Nonempty selection of `rgb`, `gray`, `normalized`, `denoised`, `clahe`, `otsu`, `adaptive` | Opt | `["gray"]` | Fewer variants change evidence. |
| `deskew` | Estimate rotation | boolean | true | true/false | Opt | true | Coordinates still use original pixels. |
| `region_limit` | Additional regional OCR cap | integer | 12 | ≥0 | Opt | 12 | Zero skips extra regional reads. |
| `save_intermediate` | Save variants and table crop images | boolean | true | true/false | Opt | false | Can use significant disk space. |
| `visualize` | Render diagnostics and galleries | boolean | true | true/false | Opt | false | Disables overlays when false. |
| `visual_limit` | Inventory comparisons and gallery selection | integer | 2 | ≥1 | Opt | 3 | Does not limit extraction or per-page renders. |
| `enable_kraken` | Historical OCR alternatives | boolean | false | true/false | Opt | false | Requires Kraken and CATMuS weights. |
| `kraken_bin` | Kraken executable | string | `/content/hda_kraken/bin/kraken` | executable path | Opt | `/content/hda_kraken/bin/kraken` | Separate installation outside Colab. |
| `enable_vlm` | Local visual suggestions | boolean | false | true/false | Opt | false | Requires GPU, separate environment and license review. |
| `vlm_python` | Qwen interpreter | string | `/content/hda_vlm/bin/python` | executable path | Opt | `/content/hda_vlm/bin/python` | Used only by the optional worker. |
| `vlm_limit` | Maximum jobs per page | integer | 6 | ≥1 | Opt | 3 | Each additional crop takes time. |
| `max_tokens` | Generated token cap per job | integer | 192 | ≥1 | Opt | 192 | Low values can truncate the generated JSON. |
| `instruction` | Training prompt | string | Transcribe and structure the historical document using original pixel coordinates. | text | Opt | `Transcribe this page.` | Affects approved examples only. |
| `training_format` | Training record shape | string | `structured` | `structured`, `messages` | Opt | `messages` | Choose the consumer's format. No effect on approval. |
<!-- config-end -->

The optional `HDA_MODELS` environment variable points to a local directory such as `D:\Weights`, with one subfolder per model containing `inference.json`, `inference.yml` and `inference.pdiparams`. The batch file uses project `.local\models` when present. Otherwise the normal cache is `cache/models` inside the workspace. Missing files may trigger downloads. Keep default model names and pins for reproducibility.

### Advanced Python CLI

Use the project root. The following commands illustrate a separate optional two-page test, a saved-run validation and a relocated evidence export. Change the paths for your workspace. The last command requires an existing `development_quality/outputs/pages.jsonl`.

```powershell
.\.venv\Scripts\python.exe -m src.cli --input-dir data_sample --output-dir runs\trial --mode sample --device cpu
.\.venv\Scripts\python.exe -m src.cli --config runs\trial\config\run.json --command validate
.\.venv\Scripts\python.exe -m src.cli --command export --input-dir data_sample --output-dir development_quality
```

- `--config` selects a JSON file, default `config/default.json`. `--input-dir`, `--output-dir`, `--mode`, `--device` and `--force` override corresponding settings. Supply both local paths or a saved config. The CLI has no batch lock. Never run it alongside another writer.
- `--command` defaults to `run`. `verify` probes the environment, `inspect` inventories images, `first` checkpoints the first selected image, `debug` runs a preview, `diagnose` reads a checkpoint with `--page-id`, `validate` checks raw page models and selection, `evaluate` updates evaluation, and `export` refreshes the handover from saved evidence.
- `debug` accepts `--filename` (default first selected file) and `--stage` (default `visualizations`). Stages in order are `analysis`, `layout`, `ocr`, `figures`, `refinement`, `kraken`, `critical`, `blocks`, `tables`, `structure`, `symbols`, `relationships`, `vlm`, `visualizations`. Previews can rewrite intermediate files. Use a separate workspace.
- To change packaging for a one-off refresh, pass a copy of the saved configuration with `package_handover` adjusted to the CLI using `--config` and `--command export`. Do not change the stored approval file.

## Troubleshooting

Check the last console message first. In PowerShell run `$LASTEXITCODE` immediately after a batch command. In CMD use `echo %ERRORLEVEL%`. Codes below are for the Windows wrappers. Python and Colab can finish with per-page errors, so always read the summary.

| Exit | Setup | Run |
|---|---|---|
| 0 | Ready or help | All saved pages complete or help. Review can still be required. |
| 1 | Cannot enter project or write setup log | Startup, configuration, I/O, packaging or unexpected execution error |
| 2 | Invalid arguments or no compatible Python | Usage, invalid or empty input, invalid output or missing export prerequisites |
| 3 | Cannot create or validate isolated environment | Missing environment, version mismatch or import error |
| 4 | Dependency installation failed | Export retained with partial or failed pages |
| 5 | Package, hardware or CPU validation failed | Workspace busy, unrecognized, invalid or owned by another dataset |

| Symptom | What to do |
|---|---|
| Python missing or wrong version | Install 64-bit Python 3.12 with pip and the Windows launcher or add it to PATH. Reopen the terminal and run setup. |
| Virtual environment failure | Check permissions and space. Setup refuses incomplete, incompatible or GPU-mixed environments. Preserve the old environment separately and set up a clean project copy if needed. |
| Dependency or import error | Read `.local\setup_environment.log` and `.local\hardware.txt`. Restore internet and package access, check free space and rerun setup. Keep the pinned versions. |
| Weights fail to download, connection times out | Check network, proxy, model host access and cache permissions. Verify `HDA_MODELS` if set. Restore access and rerun the same command. |
| GPU incompatible or CUDA initialization error | Windows uses CPU. In Colab select CPU and `device='cpu'` or use a compatible GPU runtime and repeat setup. Keep optional workers off while diagnosing. |
| Out of memory | Close other applications. Keep recognition batch at 1 and VLM disabled. Try more RAM or CPU if GPU memory is exhausted. |
| Invalid or empty folder | Check the printed path and quotes. Place the actual JPG, JPEG, PNG or WEBP scans directly inside. Use a separate writable output folder. |
| Corrupt scan, partial or failed page | Find its filename and ID in the export and read `logs/processing.log`. Check the original with an image viewer. Preserve it, recover a good copy separately and rerun on the intended working dataset. |
| Drive will not mount or session disconnected | Check account, authorization and Drive quota. Reconnect and rerun notebook sections 2–6 with unchanged paths. |
| Locked or mismatched workspace | Wait for the other writer to finish. Check `config/run.json`. Use the original dataset or a fresh workspace. A lock file can remain after the process exits. |
| Checkpoint skipped or incompatible | Check source, versions, paths, hashes, settings and crop files. Let normal resume rebuild incompatible work. Use export-only to read older evidence without inference. |
| Output missing or ZIP unavailable | Check the workspace from the console, free space, `package_handover` and the exit code. Close open ZIP windows. Resume an interrupted run. If raw pages are complete, retry export-only. Do not send an older ZIP after an error. |
| Export-only fails | Supply both folders and the final flag. Check workspace ownership, `config/run.json` and nonempty valid `outputs/pages.jsonl`. For relocated evidence use the CLI. A ZIP alone can be read directly. |
| Assets missing or invalid | Check `unresolved.asset_issues`. Restore matching source bytes or crop files from a trusted backup, then refresh. Keep the original evidence. |
| Review needed or training empty | Inspect `review_required.jsonl`, `outputs/review_queue/index.jsonl` and `reports/excluded.jsonl`. Resolve errors and verify the actual target before any approval. |

For implementation details see [the dictionary](src/DATA_DICTIONARY.md), [historical handover findings](DATA_ENGINEERING_HANDOVER_REPORT.md) and [earlier test record](TESTING.md). Use the current README for launch instructions.
