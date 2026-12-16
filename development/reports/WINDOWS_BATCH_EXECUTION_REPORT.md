# Windows batch execution report

Tested locally on Windows on 16 December 2026.

## Quick start

In Command Prompt, change to the project directory and run the following commands.

```bat
cd /d "D:\Abdullah\Historical_Document_AI"
setup_environment.bat
run_pipeline.bat "D:\My_Dataset"
```

Run the same pipeline command to resume. For a custom workspace, use both paths on every invocation.

```bat
run_pipeline.bat "D:\My_Dataset" "E:\Historical Results"
```

In PowerShell use `.\setup_environment.bat` and `.\run_pipeline.bat "D:\My_Dataset"`. Quote paths containing spaces. Relative paths are resolved against the calling directory.

## Changes and integration

Added `setup_environment.bat`, `run_pipeline.bat` and this report. Updated the Windows Quick Start in README.md. The existing Python source, requirements, model choices, Colab notebook, archive and previous development reports were left unchanged. Test runs used separate workspaces under `.local\batch tests`.

The runner uses the project's virtual environment. A short Python section inside the batch file calls the existing `src.cli.main()` with the workspace configuration, full mode and CPU device. It uses `Config.discover()` for direct-child JPG, JPEG, PNG and WEBP selection. Settings come from `config/default.json`, with the launcher enforcing full mode, resume on, force off and VLM off. The current recognition batch size is 1. The sample limit is ignored in full mode.

The standard CLI calls `run_pipeline`, validates records, restores eligible checkpoints, retries incomplete pages and reconstructs JSONL. Model loading, OCR variants, layout, objects, tables, symbols, relationships and human approval checks all remain in the original code. The standard output is `DATASET_PATH\Document_AI_Output`. Within it, inspect `outputs\pages.jsonl`, `outputs\finetuning.jsonl`, `outputs\review_queue`, `reports` and `logs\processing.log`.

## Setup and hardware

Setup checks for an isolated 64-bit Python 3.12 environment, reuses a valid project `.venv` or creates it with a compatible local interpreter. It installs the pinned requirements and CPU PaddlePaddle without upgrading unrelated packages. It rejects GPU Paddle package metadata before installation. The runner does not install packages. Setup writes diagnostic and pip output to `.local\setup_environment.log` and a hardware summary to `.local\hardware.txt`.

| Component | Verified result |
|---|---|
| Python | 3.12.10, 64-bit |
| PaddlePaddle / PaddleOCR / PaddleX | 3.2.2 CPU / 3.3.2 / 3.3.13 |
| NumPy / OpenCV contrib | 1.26.4 / 4.10.0.84 |
| Pydantic / Pillow | 2.11.9 / 11.3.0 |
| psutil / RapidFuzz | 7.0.0 / 3.14.3 |
| Requests / huggingface-hub | 2.34.2 / 2.7.0 |
| CPU and RAM | Intel Core i7-8850H, 12 logical processors, 15.7 GiB usable RAM |
| NVIDIA hardware | Quadro P1000, 4,096 MiB VRAM, driver 582.42 |
| GPU inference | Unavailable with the installed CPU build. GPU inference was not attempted. |

No global packages, CUDA installations or NVIDIA drivers were changed. Both the clean install and existing environment passed pip check, required imports and a Paddle CPU tensor calculation. Paddle reported an optional missing ccache tool. CPU inference succeeded.

## Local test results

| Test | Observed result |
|---|---|
| Clean setup in a project copy with spaces | Created a new virtual environment and installed dependencies from available package sources and pip cache. Exit 0. |
| Repeat setup | Exit 0. Virtual environment configuration and Paddle file timestamps were unchanged. Existing project setup also passed. |
| Missing Python | With Python commands removed from the test PATH and no virtual environment, setup returned 2 and printed installation guidance. |
| Conflicting GPU package | Synthetic GPU distribution metadata in a disposable environment triggered setup code 3 before installation. No GPU package was installed. |
| Missing or invalid environment | Run returned 3 and directed the user to setup. Tested a missing interpreter and an environment without the required packages. |
| Missing argument, nonexistent directory, empty folder, output equal to input | Each returned 2. |
| Default output, full mode, Unicode | Two original JPEG copies and one synthetic white PNG named `extra-é.png` in `Scans archived مشروع ١` all completed. Exit 0. The third image confirmed full discovery. |
| Custom output and relative paths | Launched outside the project root with `Dataset Two` and `Custom Output Étude`. A corrupt first JPEG produced a failed record. Both later images completed. Exit 4. |
| Repeated failed-page run | Two complete records resumed. The corrupt file was retried and remained failed. The test approval file stayed byte-identical. Exit 4. |
| Partial-page handling | An intentionally blocked visualization path produced a partial record and exit 4. After the obstruction was moved, the next run retried visualization and completed with exit 0. |
| Isolation | A competing writer, an unrelated nonempty folder and a different dataset containing an identical filename were refused with code 5. The existing export hash was unchanged. |
| Resume and JSONL | All three successful records resumed. The report showed no model initializations. Original input and page JSONL hashes matched. Checkpoint and cache timestamps were unchanged. Three validated IDs matched exactly three selected filenames. No generated images were ingested. |

The measured full test used existing local model weights. The processing report recorded 220.625 s for the first three-file batch and approximately 0.078 s for its cached repeat, excluding interpreter startup, import checks and reporting outside the pipeline timer. Hash comparison covered 31 files across inputs, checkpoints, intermediate cache, raw OCR, approvals and page export. The catalog scan yielded five figure candidates and six catalog entries. The trusted training export remained empty because no targets were approved. These are execution checks, not accuracy measurements.

## Bugs addressed and limitations

- The CLI can finish normally after page-level failures. The launcher checks the processing report and returns code 4 while keeping the records.
- IDs depend on filenames. The launcher checks workspace ownership in `config/run.json` before allowing the CLI to write and holds a Windows file lock across the run. It preserves the path spelling of matching existing CLI workspaces to avoid unnecessary cache misses.
- The installed PaddleX version uses `PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK` for its startup connectivity probe. The launchers disable the probe. Missing weights may still require network access. The launcher reuses the project's local model directory when present.
- Repeated exports refresh generated JSONL and run reports for the current input set. Keep a separate workspace for each dataset. Do not replace a dataset with a different collection at the same path. The Windows lock coordinates batch runs only. Avoid simultaneous direct CLI writers.
- The tests covered local Windows storage, two real scans and synthetic cases. Network shares, the full collection, fresh model downloads through the launcher, optional workers and GPU inference were not tested.

## Exit codes

| Code | Setup | Pipeline |
|---|---|---|
| 0 | Ready | All pages complete |
| 1 | Project or log access failure | Startup, configuration, I/O or unexpected CLI failure |
| 2 | Compatible Python missing | Incorrect usage or input/output path |
| 3 | Incompatible, incomplete or conflicting environment | Missing or invalid environment |
| 4 | Dependency installation failed | Export contains failed or partial pages |
| 5 | Dependency or initialization check failed | Busy, unrecognized or mismatched workspace |
