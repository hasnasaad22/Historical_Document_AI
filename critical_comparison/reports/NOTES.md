# Historical Document AI · Engineering notes

## Scope and execution

This project extracts historical English scans into one UTF-8 JSONL record per image. It retains failed and blank pages, full line evidence, typed blocks, tables, catalog entries, figures, symbol candidates and proposed relationships. No training or remote inference takes place.

Upload Historical_Document_AI_Colab.ipynb alone to Google Colab. Put the scans directly in My Drive/book_image or My Drive/book_images. Select a T4 if available, run all cells and authorize Drive. The notebook installs separate Python 3.12 workers without modifying the Colab kernel. It checks GPU availability and driver compatibility and tests framework initialization. The initial sample limit is two. Change mode to full and run again for the complete folder. Outputs, source, checkpoints and reports persist in My Drive/Historical_Document_AI. For local CPU execution, install paddlepaddle 3.2.2 alongside requirements.txt in a clean Python 3.12 environment and run the CLI documented in README.md.

## Architecture and model choices

The baseline uses PaddleOCR 3.3.2 and PaddleX 3.3.13. PP-DocLayout-L provides a low-complexity layout baseline. The loader verifies model identity from predictor configuration and records weight hashes. Original RGB drives layout detection and illustration crops. Native predictions and annotated views are stored separately from derived structures. Overlapping detections remain visible. Half-open pixel boxes use the original stored raster and top-left origin.

PP-OCRv5 mobile detection and English recognition process grayscale, illumination-normalized and mildly denoised images independently. Consensus among line segments controls deskew. An expanded canvas and inverse affine projection preserve edge content. OCR rank combines recognized length with confidence. Alternate readings and low scores are retained for review. Geometric rules propose reading order, headers, paragraphs, captions and other block types. Literal OCR and normalized text remain separate.

Connected ink groups and OCR coverage help separate equipment drawings from nearby print. Regional OCR looks for small printed labels. Spatially aligned rows, item prefixes and currency expressions support multiline price lists. SLANet_plus supplies table cell geometry and spans on suitable regions. Rule-based links retain their evidence. Scientific signs without reliable Unicode remain crop candidates. Optional Kraken with CATMuS-Print Tiny can suggest historical readings. Optional Qwen2.5-VL-3B-Instruct runs in a separate local GPU process for selected ambiguities. Generated observations always require review.

## Reliability and data quality

Each input has a stable filename-based identity and a content hash. Duplicate files retain individual records. A persistent checkpoint and clean intermediate snapshot support recovery after disconnection. Input, source and configuration changes invalidate cached results. A single writer builds JSONL with temporary files and replacement. Drive synchronization may delay durability. Retry limits, backoff, elapsed-time checks and detailed stage exceptions contain failures. Native calls may outlast a Python timeout. Optional component errors leave baseline evidence available for review.

Only uniformly white rasters bypass OCR. Other blank candidates still receive full processing. The trusted training export requires explicit human approval of the exact image and target hash. Failed, partial, duplicate or unresolved pages are excluded and reasons recorded. The default response excludes generated descriptions and model scores.

## Development results and cost

Two supplied JPEG scans were processed locally on CPU with the real baseline weights. The measured folder run took 178.94 seconds with cached weights, including model initialization and output writes inside the pipeline. Page times were 56.67 and 122.22 seconds. Sampled peak process-tree RSS was about 903 MiB. These measurements exclude installation and inventory preparation. They do not establish Colab throughput or GPU capacity.

Both records passed schema validation and completed processing. Both require review and neither was admitted for training. On the catalog scan the native layout model returned one large image region. Visual comparison showed five extracted equipment groups with their printed references and six catalog entries. The connected hoses stayed with their equipment. On the prose scan the final pipeline proposed no drawings. The transcription contains long-s substitutions, missed letters and clipped facing-page fragments. Watermark text and measurements on the catalog scan also need checking. A separate synthetic 5 × 4 ruled grid returned 20 SLANet_plus cells. This check covers interface and parsing behavior only.

## Evaluation and next steps

The ten-page assessment remains pending. The two development scans are excluded by hash. Full mode proposes distinct pages across content types and difficulty. A reviewer must confirm coverage of both books and annotate the images independently. The evaluator matches boxes one-to-one at IoU ≥ 0.50, then compares text edits, block types, order, figures, reference numbers, table spans, numeric strings, symbol associations and relationship endpoints. It reports denominators and separates processing checks from manually verified quality. No benchmark accuracy is available.

The local tests cover geometry, file handling, serialization, corrupted inputs, malformed predictions, retry and resume behavior, failures and export filtering. Colab, CUDA, optional workers and the complete collection remain unverified. Priorities for the next pass are reviewing the held-out selection, comparing Kraken on historical type, correcting watermark false positives and checking any merged cells or symbols against original crops.


## Current export

{"complete":2,"current_run_seconds":0.11000000000058208,"failed":0,"pages":2,"partial":0,"resumed":2,"review":2,"trusted":0}

Manual evaluation — pending ten reviewed pages. See evaluation/evaluation_report.json for denominators and measurements.
