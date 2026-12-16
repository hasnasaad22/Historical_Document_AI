# Historical Document AI delivery report

16 December 2026 · Windows CPU and offline fixtures

## Delivery status

Windows, the Python configuration and the uploadable notebook now select the full folder by default. Normal runs create the simplified records, retain the complete evidence and build a workspace-specific handover ZIP. **The project-root handover is a refreshed example of two development scans.** Both require review. The approximately 300-image collection was not processed during this work. No training approvals were added.

## First run

1. Install 64-bit Python 3.12 with pip. Extract `Historical_Document_AI.zip` into a writable directory. Open the folder with the two batch files, type `powershell` in the Explorer address bar and press Enter.
2. Put the JPG, JPEG, PNG and WEBP scans directly in one folder. Replace the example input path below.
3. Run setup and wait for the CPU readiness message, then run the dataset.

```powershell
.\setup_environment.bat
.\run_pipeline.bat "D:\Datasets\Historical_Books"
```

4. Check the printed image count. Wait for the exit status. Repeat the same command after an interruption. Keep the output workspace and use one writer at a time.
5. Open `D:\Datasets\Historical_Books\Document_AI_Output\outputs\extraction_summary.json`. Check failures, review counts and asset issues. Give the Data Engineer the new `Document_AI_Output\DATA_ENGINEERING_HANDOVER.zip`. Its primary ingestion file is `outputs/extracted_pages.jsonl`. Use `outputs/pages.jsonl` for technical assessment and `outputs/review_required.jsonl` for review.

For Colab, upload only `Historical_Document_AI_Colab.ipynb`. Choose CPU or GPU. Place scans in `/content/drive/MyDrive/book_image/` and check section 2. Run sections 2–6, including Drive authorization. The default workspace is `/content/drive/MyDrive/Historical_Document_AI/`. Repeat with unchanged settings to resume. Use `mode='sample'` and `sample_limit=2` only for a trial.

## Files and changes

| File | Delivery change |
|---|---|
| `README.md` | Windows and Colab Quick Start, tested environment and planning guidance, paths and results by audience, all 33 configuration fields, approval workflow, Python and Pandas examples, schema checks, exit codes and troubleshooting. |
| `setup_environment.bat` | Usage, REM documentation, internal variable explanations, read-only help, argument checks and progress for environment, installation and validation. Existing Python and CPU package pins remain intact. |
| `run_pipeline.bat` | Help and invalid argument handling, path diagnostics, workspace and cache guidance, full count, mode, device, resume and exit messages. Uses the existing CLI and Windows lock. |
| `config/default.json`, `src/schema.py` | Default mode is full. Added `package_handover` with default true. Raw and simplified record contracts remain unchanged. |
| `src/pipeline.py` | Excludes packaging preference from checkpoint invalidation. Checks selected filenames again before final export. Keeps extraction stages, model selection and approval filters unchanged. |
| `src/cli.py` | Shows input and effective selection, current statistics, elapsed CLI time and final paths. Checks workspace input ownership before processing. Read-only validation and diagnosis no longer rewrite the saved configuration. |
| `src/handover.py`, `src/DATA_DICTIONARY.md` | Read-back checks, portable diagnostics, crop decoding, dimensions and pixel checks, ZIP assembly, saved-data comparison and embedded instructions. The dictionary explains diagnostic masking. Full diagnostics remain in the evidence. |
| `build_notebook.py`, `Historical_Document_AI_Colab.ipynb` | Single full-mode settings cell, reference drawn from the README, setup and restart guidance, one required processing step before optional inspection. Export-only can run directly after mounting. |
| `tests/test_handover.py` | Added full/sample/full selection, ZIP membership, corrupt inputs, resume, packaging opt-out, invalid pixels and diagnostic path tests. |
| `DATA_ENGINEERING_HANDOVER.zip` | Updated the two-page example from copied evidence. Includes the existing development handover report, review queue and exclusions alongside the current README and portable data. |
| `Historical_Document_AI.zip` | Refreshed project distribution with exactly two batch files, current source, notebook, configuration, instructions, tests, reports and development examples. |
| `reports/USER_EXPERIENCE_AND_DOCUMENTATION_REPORT.md` | This delivery record. |

The original archives are backed up under `.local/pre-delivery/` in the working project. The project archive excludes that directory, installed environments, caches and model weights. The active development results, checkpoints and prior reports were preserved. The example workspace paths in the distribution copy of `development_quality/config/run.json` are relative to its project root so the batch export example works after extraction. The saved technical evidence retains its original metadata.

## Commands and behavior

| Command or argument | Use |
|---|---|
| `.\setup_environment.bat --help` and `.\run_pipeline.bat --help` | Print usage without setup or inference. |
| `.\run_pipeline.bat "INPUT"` | All direct supported files, CPU, resume enabled. Creates `INPUT\Document_AI_Output`. |
| `.\run_pipeline.bat "INPUT" "OUTPUT"` | Same processing with a dedicated workspace. Repeat both paths to resume. |
| `.\run_pipeline.bat "data_sample" "development_quality" --export-only` | Rebuild saved simplified exports and optional ZIP without model inference. Requires the existing matching workspace. |
| `.\.venv\Scripts\python.exe -m src.cli --help` | CLI commands `run`, `export`, `verify`, `inspect`, `first`, `debug`, `diagnose`, `evaluate` and `validate` via `--command`. Options include `--config`, `--input-dir`, `--output-dir`, `--mode`, `--device`, `--stage`, `--filename`, `--page-id` and `--force`. |
| `launch(config, 'export')` | After notebook sections 2–5, refresh saved evidence projections and package without normal processing. |

Setup codes 0–5 cover ready/help, project or log access, usage or missing Python, environment failure, installation failure and validation failure. Runner codes 0–5 cover complete/help, execution failure, invalid usage or paths, bad environment, retained partial/failed records and workspace conflict. A zero exit code can still require human review.

The supplied archive defined the existing package layout. No standalone ZIP builder was present in the inspected source. The exporter now uses Python's standard ZIP library to reproduce the layout from current records and referenced files. An automatic workspace ZIP omits training, approval settings and unrelated old assets. It includes available native prediction JSON identified by the recorded inference tags. The example archive also retains its historical review materials. Set `package_handover` false in the active settings to skip packaging. The earlier ZIP is then retained under a previous-snapshot name. Export-only labels the scope by comparing filenames and source hashes against the full folder when available.

## Verification

| Check | Observed result |
|---|---|
| Existing environment | Setup reused the isolated Windows Python 3.12 environment, passed pip checks, imports and a CPU tensor calculation, and returned 0. The previous Windows report covers clean installation. No fresh installation or weight download was needed here. |
| Usage and invalid paths | Both help commands returned 0 without changing the setup log. Unknown flags, missing dataset, misplaced export flag, extra arguments, empty or missing input, equal/ancestor output, file output, invalid parent and missing export prerequisites returned 2. Competing lock and mismatched dataset returned 5. |
| Windows production default | Four uniform white files using all four extensions, spaces and a Unicode directory name produced four distinct complete blank records. Repeat returned 0 and resumed all four. Input hashes stayed identical. Generated subfolders were excluded. |
| Custom workspace | Four complete blanks plus one damaged JPEG produced five records, one failed and one requiring review. Normal run and export-only returned 4. An injected OCR timeout separately produced a partial record. |
| Export-only on saved evidence | Windows batch, CLI and notebook bridge used copies of the real two-page workspace. Simplified JSONL, review JSONL, schema and summary matched the saved exports byte for byte. Raw pages, approval map, training file and checkpoints were unchanged. |
| Data checks | Both record schemas passed Draft 2020-12 checks on test exports. Checked uniqueness, status, individual JSON equality and review subsets. Executed the README examples on the extracted archive, including Pandas, hashing, relationships and schema validation. Verified both original digests, five PNG crops against source pixels, five linked descriptions, ordered blocks, one price list, catalog fields, links and zero asset issues. All 95 baseline manifest hashes matched. |
| Notebook | Validated 42 cells with nbformat. Compiled and executed all 20 code cells locally on white fixtures. Verified 31 embedded files against the working tree, all configuration keys and 11 gallery displays. Full repeat resumed four, sample resumed two, and returning to full resumed four. |
| Regression | All 38 tests passed using `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`. Temporary fixture access was blocked in the Windows sandbox on the first attempt. The successful run used project-local temporary storage outside that restriction. |
| Packaging | Checked ZIP integrity, current record membership and absence of training data and approvals. Tested a changed selection, opt-out and rapid repeated replacement on Windows. The example has two complete pages, two review records and zero approved examples. |

## Bugs fixed and limitations

- Python and notebook defaults had selected two images. Full mode now ignores the development limit. Windows already selected the full direct directory.
- Misplaced options could become output paths. Invalid directory creation could give a generic traceback. The launchers now show usage and path guidance.
- A rapid Windows ZIP refresh encountered a temporary access denial. Bounded replacement retries succeeded in the repeated fixture test. A persistent lock or full disk still requires intervention. Check the final message and rerun export-only after resolving it.
- Simplified diagnostics could expose machine paths and a valid-looking crop path could refer to wrong pixels. The exporter masks paths in diagnostics and flags unavailable or invalid assets. Raw evidence remains separate.
- The earlier first-page notebook step could repeat work with force enabled and delay the main export. Optional galleries now follow a single normal run.
- Source changes can invalidate older checkpoints. Use export-only for a saved snapshot. The batch lock coordinates Windows launchers only. Direct CLI and notebook users must avoid simultaneous writers.
- No full collection, hosted Colab runtime, Drive mount, GPU, optional worker or real model inference was run in this delivery check. Actual CPU scans came from existing evidence. Windows timing covers the CLI run including packaging, excluding batch startup. Large-collection memory, storage, duration and OCR accuracy remain unmeasured. A valid record can still contain incorrect readings. Review against the original and approve only the exact verified target hash.
