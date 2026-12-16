@echo off
REM Historical Document AI - process a Windows dataset or refresh saved exports.
REM .\run_pipeline.bat "D:\Datasets\Historical_Books"
REM .\run_pipeline.bat "D:\Datasets\Historical_Books" "D:\Results\Historical_Books"
REM .\run_pipeline.bat "data_sample" "development_quality" --export-only
REM .\run_pipeline.bat --help
REM Arguments and user settings:
REM 1 DATASET_PATH required: existing directory, no default. Read all direct
REM   JPG/JPEG/PNG/WEBP files. Subfolders including generated outputs are skipped.
REM 2 OUTPUT_PATH optional: writable directory, default DATASET_PATH\Document_AI_Output.
REM   Choose a new/empty folder or this dataset's workspace. Required for export-only.
REM 3 --export-only optional: off by default. Refresh simplified views and optional
REM   ZIP from outputs\pages.jsonl. No inference, approval changes or training refresh.
REM --help alone is optional. Print usage without starting Python or loading models.
REM HDA_MODELS optional: absolute model folder, e.g. set "HDA_MODELS=D:\Weights".
REM   Defaults to project .local\models if present, otherwise workspace cache\models.
REM   Affects weight lookup/downloads only. Use the pinned model subdirectories.
REM Advanced settings live in config\default.json. Normal runs enforce full mode,
REM CPU, resume on, force and VLM off. For GPU use the notebook. Valid completed
REM checkpoints skip inference. Incomplete pages retry from compatible stage caches.
REM Outputs include JSONL, evidence, reports and logs\processing.log in the workspace.
REM Codes: 0 complete/help, 1 startup or runtime failure, 2 usage/path, 3 environment,
REM 4 partial/failed pages, 5 locked, unrelated or unrecognized workspace.
setlocal EnableExtensions DisableDelayedExpansion
if /i "%~1"=="--help" if "%~2"=="" goto help
if "%~1"=="" goto usage
if not "%~4"=="" goto usage
if not "%~3"=="" if /i not "%~3"=="--export-only" goto usage
if not "%~3"=="" if "%~2"=="" goto usage
REM Internal variables only. Reject misplaced options before expanding relative paths.
set "ARG1=%~1"
set "ARG2=%~2"
if "%ARG1:~0,1%"=="-" goto usage
if "%ARG2:~0,1%"=="-" goto usage
set "HDA_EXPORT_ONLY=%~3"
REM Resolve HDA_INPUT and HDA_OUTPUT against the caller. Use the script's folder
REM as project root, then select only its isolated 64-bit Python 3.12 interpreter.
set "HDA_INPUT=%~f1"
set "HDA_OUTPUT=%~f2"
pushd "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" goto missing
".venv\Scripts\python.exe" -I -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,12) and sys.prefix!=sys.base_prefix and sys.maxsize>2**32 else 3)"
if errorlevel 1 goto missing
REM Ignore external Python paths and user packages. Use UTF-8 for filenames.
REM USERPROFILE and Paddle cache paths are process-local. Skip only the source probe.
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONNOUSERSITE=1"
set "PYTHONUTF8=1"
set "USERPROFILE=%CD%\.local"
set "PADDLE_PDX_CACHE_HOME=%CD%\.local\paddlex"
set "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True"
if not defined HDA_MODELS if exist ".local\models\" set "HDA_MODELS=%CD%\.local\models"

REM The Python section locks the workspace and calls src.cli.main. RC preserves its status.
".venv\Scripts\python.exe" -u -c "from pathlib import Path; f=Path('run_pipeline.bat'); exec(compile(f.read_text(encoding='ascii').split('\n# BEGIN PYTHON\n',1)[1],str(f),'exec'))"
set "RC=%errorlevel%"
if "%RC%"=="2" call :help
if "%RC%"=="1" echo ERROR. Check the traceback above. For interpreter or dependency errors run setup_environment.bat.
echo Exit status: %RC%
popd
exit /b %RC%

:missing
echo ERROR. Project Python is missing or invalid. Run setup_environment.bat first.
popd
exit /b 3

:usage
echo ERROR. Supply a dataset path and check the order of the arguments.
call :help
exit /b 2

:help
echo Historical Document AI - Windows CPU
echo Usage: run_pipeline.bat "DATASET_PATH" ["OUTPUT_PATH"]
echo        run_pipeline.bat "DATASET_PATH" "OUTPUT_PATH" --export-only
echo        run_pipeline.bat --help
echo Example: .\run_pipeline.bat "D:\Datasets\Historical_Books"
echo Processes all JPG, JPEG, PNG and WEBP files directly in the folder.
echo Default workspace: DATASET_PATH\Document_AI_Output
echo Repeat the same command to resume. Use --export-only with both paths
echo to rebuild handover files from saved pages without inference.
echo Open outputs\extraction_summary.json and outputs\extracted_pages.jsonl.
exit /b 0

# BEGIN PYTHON
import importlib.metadata as packages
import msvcrt
import os
import sys
from pathlib import Path

def stop(code, message):
    print("ERROR.", message, file=sys.stderr)
    raise SystemExit(code)

try:
    source = Path(os.environ["HDA_INPUT"]).resolve()
    out = Path(os.environ.get("HDA_OUTPUT") or source / "Document_AI_Output").resolve()
except (OSError, ValueError) as exc:
    stop(2, f"Invalid dataset or output path: {exc}")
export_only = bool(os.environ.get("HDA_EXPORT_ONLY"))
if not source.is_dir():
    stop(2, f"Dataset directory not found: {source}")
if source.is_relative_to(out):
    stop(2, "Use a separate output folder. It cannot contain or equal the dataset.")

try:
    if sys.version_info[:2] != (3, 12) or Path(sys.prefix).resolve() != Path(".venv").resolve():
        raise RuntimeError("Expected the project's Python 3.12 environment")
    pins = Path("requirements.txt").read_text(encoding="utf8").splitlines()
    for pin in pins + ["paddlepaddle==3.2.2"]:
        if pin.strip() and not pin.lstrip().startswith("#"):
            name, expected = pin.strip().split("==")
            if packages.version(name.split("[")[0]) != expected:
                raise RuntimeError(f"Required version: {pin}")
    from src.cli import main
    from src.schema import Config, load, save
    from src.engines import version
    if version("paddlepaddle-gpu") is not None:
        raise RuntimeError("Conflicting GPU package")
except Exception as exc:
    stop(3, f"{exc}. Run setup_environment.bat.")

settings = load("config/default.json")
settings.update(input_dir=str(source), output_dir=str(out), device="cpu", mode="full",
                resume=True, force=False, enable_vlm=False)
config = Config.model_validate(settings)
if not export_only:
    try:
        count = len(config.discover())
    except OSError as exc:
        stop(2, f"{exc}. Expected JPG, JPEG, PNG or WEBP files directly in the dataset.")

# The regular CLI writes config/run.json at startup. Check ownership before that write.
run_file = out / "config/run.json"
if export_only and not (run_file.is_file() and (out / "outputs/pages.jsonl").is_file()):
    stop(2, "Export-only requires an existing workspace with config/run.json and outputs/pages.jsonl.")
lock_file = out / ".windows.lock"
if out.exists() and not out.is_dir():
    stop(2, f"Output path is not a directory: {out}")
try:
    out.mkdir(parents=True, exist_ok=True)
    if not run_file.exists() and any(p != lock_file for p in out.iterdir()):
        stop(5, "Unrecognized nonempty output. Choose an empty folder or this dataset's existing workspace.")
    handle = lock_file.open("a+b")
except OSError as exc:
    stop(2, f"Cannot create or write output directory {out}: {exc}")

with handle as lock:
    lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        stop(5, f"Workspace busy or unavailable: {out}")
    if run_file.exists():
        try:
            previous = Config.model_validate(load(run_file))
        except (OSError, ValueError) as exc:
            stop(5, f"Cannot verify workspace ownership: {exc}")
        if not previous.input_dir or Path(previous.input_dir).resolve() != source:
            stop(5, f"Output belongs to a different dataset. Choose a separate folder: {out}")
        # Preserve the path spelling used to hash existing CLI checkpoints.
        if previous.root.resolve() == out:
            config.input_dir, config.output_dir = previous.input_dir, previous.output_dir

    if export_only:
        print(f"Historical Document AI | export-only | no device or resume needed\nInput: {source}\nOutput: {out}")
        sys.argv = ["src.cli", "--config", str(run_file), "--command", "export",
                    "--input-dir", str(source), "--output-dir", str(out)]
        main()
        summary = load(out / "outputs/extraction_summary.json")
        sys.exit(4 if summary["failed"] or summary["partial"] else 0)

    print(f"Historical Document AI | CPU | full dataset | resume enabled\nInput: {source}\nOutput: {out}\nDiscovered images: {count}")
    try:
        import paddle, paddleocr, paddlex
        from paddleocr import LayoutDetection, PaddleOCR, TableStructureRecognition
        if paddle.device.is_compiled_with_cuda():
            raise RuntimeError("Expected the verified CPU build")
    except Exception as exc:
        stop(3, f"{exc}. Run setup_environment.bat.")

    save(run_file, config.model_dump())
    sys.argv = ["src.cli", "--config", str(run_file), "--mode", "full", "--device", "cpu"]
    main()
    summary = load(out / "reports/processing_report.json")
    if summary["pages"] != count:
        stop(1, "Input file count changed during processing. Rerun to refresh the export.")
    if summary["failed"] or summary["partial"]:
        stop(4, f"Export preserved. Failed: {summary['failed']}, partial: {summary['partial']}. See logs/processing.log.")
