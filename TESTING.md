# Verification record

The two files in data_sample are development examples. No labeled reference pages were available. All observations below describe tests or visual inspection.

## Local environment and runs

- Windows, Python 3.12.10, CPU. See [the environment report](development/reports/environment_report.json) for installed versions. The isolated environment passed pip check, framework imports and Paddle tensor initialization.
- The notebook passed nbformat validation. The local driver executed every code cell sequentially, unpacked the embedded source and processed both real files in an independent output directory. The first-page test was reused by the batch. Ten image galleries were rendered in memory. This driver uses the local Python environment and filesystem. Colab-only cells for package installation and Drive authorization were not exercised.
- Real Paddle inference ran on both JPEGs. [The export](development/outputs/pages.jsonl) and [timings](development/reports/model_benchmark.json) include model identities, weight digests, native confidence, OCR alternatives, transforms and stage status. The final measured CLI run with cached weights completed in 178.94 s. Both pages remain unverified. The empty [training file](development/outputs/finetuning.jsonl) corresponds to two [exclusions](development/reports/excluded.jsonl).
- The catalog scan yielded a [single native image proposal](development/outputs/layout/p_8d999c68e9c64b743e56_layout.json) and a [refined view](development/outputs/visualizations/p_8d999c68e9c64b743e56_objects.png) with five equipment crops, five reference matches and six catalog entries. The reference and item suffix rules are provisional. The [prose overlay](development/outputs/visualizations/p_a0d3daf82b6429d8e65e_order.png) shows separate marginal fragments. Check the actual page against OCR before use.
- SLANet_plus loaded on CPU and returned 20 cells for the synthetic 5 × 4 grid in tests/table_smoke.py. This does not establish performance on historical tables.
- The offline unittest suite passed 25 tests. Tests use small synthetic inputs and isolated error injection. The ten synthetic annotations test only the evaluation code and are never used for the assessment. Coverage includes formats, nonrecursive selection, corrupt files, duplicate files, hashing, blanks, geometry, source spelling, unsupported legacy responses, missing scores, watermark overlap, tables, symbol matching, connected figures, model initialization errors, OOM, retry limits, timeout, invalid JSON, resume, hash-bound approvals and evaluation denominators.

## Issues found and addressed

The standalone CLI and the notebook produced identical structured response targets for both scans. Timestamps, process memory, paths and execution metadata were excluded from that comparison.

The first OpenCV check exposed different Hough segment array shapes across installations. The estimator now reshapes segments explicitly. OCR around watermarks initially lost a small number inside a large box. Overlap deduplication now considers scale and text. A decorative frame generated a grid proposal until an internal ruling check was added. The first relationship rule linked an accessory by prefix alone. Implicit links now require a consistent suffix across a repeated number series. A test exposed an oversized-line cutoff that dropped catalog identifiers. The cutoff now accounts for typical OCR line height. Paddle's official renderer needed its font download. The custom view works independently.

## Limits

Linux x86-64 Python 3.12 wheel metadata resolved for both baseline environments, including the official cu126 Paddle wheel. Optional Kraken and Torch/Transformers dependencies resolved separately. Linux installation, Colab, Drive mounting, CUDA execution, resource limits on T4, Kraken inference, Qwen inference, PP-DocLayoutV2, 300-page processing and human evaluation have not been tested. The notebook uses an isolated worker so it does not modify an active Colab kernel's numerical libraries. Storage replacement and timeouts are best effort on network mounts and in native kernels.
