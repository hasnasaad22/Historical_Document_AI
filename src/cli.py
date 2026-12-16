"""Command line and notebook bridge."""

import argparse
import json
import logging
import time
from pathlib import Path

from . import imaging as im
from .engines import verify
from .evaluation import evaluate
from .handover import PACKAGE, export_existing
from .pipeline import STAGES, diagnose, page_id, run_pipeline
from .schema import Config, Page, atomic, load, records, save

logger = logging.getLogger(__name__)


def inspect_inputs(c):
    seen = {}
    rows = []
    for i, f in enumerate(c.discover()):
        d = {"filename": f.name, "page_id": page_id(f), "path": str(f)}
        try:
            sha = im.checksum(f)
            d.update(sha256=sha, duplicate_of=seen.get(sha), bytes=f.stat().st_size)
            seen.setdefault(sha, f.name)
            rgb = im.read(f)
            d.update(width=rgb.shape[1], height=rgb.shape[0], **im.analyze(rgb))
            if c.visualize and i < c.visual_limit:
                angle = im.skew(rgb) if c.deskew else 0.0
                d.update(deskew_angle=angle)
                for name in [
                    "rgb",
                    "gray",
                    "normalized",
                    "denoised",
                    "clahe",
                    "otsu",
                    "adaptive",
                ]:
                    a = rgb if name == "rgb" else im.prepare(rgb, name, angle)[0]
                    im.write(c.root / f"cache/{page_id(f)}_compare_{name}.png", a)
        except Exception as e:
            logger.exception("Inspecting %s", f)
            d["error"] = str(e)
        rows.append(d)
    save(c.root / "reports/inventory.json", rows)
    print(len(rows), "input files", sum("error" in r for r in rows), "errors")


def report(c):
    report = evaluate(c)
    base = Path(__file__).resolve().parent.parent
    notes = base / "NOTES.md"
    if notes.is_file():
        from .schema import encode

        details = encode(load(c.root / "reports/processing_report.json"))
        atomic(
            c.root / "reports/NOTES.md",
            notes.read_text(encoding="utf8")
            + "\n\n## Current export\n\n"
            + details
            + "\n\nManual evaluation — "
            + report["status"]
            + ". See evaluation/evaluation_report.json for denominators and measurements.\n",
        )
    print("Manual evaluation:", report["status"])


def show_results(c, start, export_only=False):
    root = c.root.resolve()
    out = root / "outputs"
    stats = load(out / "extraction_summary.json")
    totals = dict.fromkeys(("figures", "symbols", "tables", "price_lists"), 0)
    with (out / "extracted_pages.jsonl").open(encoding="utf8") as stream:
        for line in stream:
            row = json.loads(line)
            for key in totals:
                totals[key] += len(row[key])
    print("\nHistorical Document AI | Results")
    print("Input:", c.input_dir or "Drive auto-discovery", "\nWorkspace:", root)
    if export_only:
        print(
            "Saved pages:", stats["pages"], "| No inference. Training file unchanged."
        )
    else:
        report = load(root / "reports/processing_report.json")
        print(
            f"Selected images: {stats['pages']} | Resumed: {report['resumed']} | Training-approved: {report['trusted']}"
        )
    print(
        f"Complete: {stats['complete']} | Partial: {stats['partial']} | Failed: {stats['failed']} | Blank: {stats['blank']}"
    )
    print(
        f"Review required: {stats['review_required']} | Asset issues: {stats['asset_issues']}"
    )
    print(
        f"Figures: {totals['figures']} | Symbols: {totals['symbols']} | Tables: {totals['tables']} | Price lists: {totals['price_lists']}"
    )
    print(
        f"Elapsed: {time.monotonic() - start:.2f} s | JSONL validation passed (models and records)."
    )
    print("Completion and validation do not verify extraction accuracy.")
    print("Start here:", out / "extraction_summary.json")
    print("Data Engineer:", out / "extracted_pages.jsonl")
    print("Full evidence:", out / "pages.jsonl")
    print("Human review:", out / "review_required.jsonl")
    if c.package_handover:
        print("Handover ZIP:", root / PACKAGE)
    else:
        print("Handover ZIP disabled.")
    if stats["failed"] or stats["partial"] or stats["asset_issues"]:
        print(
            "Check page errors and unresolved.asset_issues. Processing log:",
            root / "logs/processing.log",
        )


def main():
    start = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="config/default.json")
    parser.add_argument("--mode", choices=["sample", "full"])
    parser.add_argument("--input-dir")
    parser.add_argument("--output-dir")
    parser.add_argument("--device", choices=["cpu", "auto", "gpu"])
    parser.add_argument(
        "--command",
        choices=[
            "run",
            "export",
            "verify",
            "inspect",
            "debug",
            "evaluate",
            "diagnose",
            "validate",
            "first",
        ],
        default="run",
    )
    parser.add_argument("--stage", choices=STAGES, default="visualizations")
    parser.add_argument("--filename")
    parser.add_argument("--page-id")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    raw = load(args.config)
    for key in ["mode", "device", "input_dir", "output_dir", "force"]:
        if getattr(args, key):
            raw[key] = getattr(args, key)
    c = Config.model_validate(raw)
    if args.command == "export":
        # Do not initialize or overwrite the saved run configuration.
        export_existing(c)
        show_results(c, start, export_only=True)
        return
    if args.command in ("run", "inspect", "first", "debug"):
        files = c.discover()
        if not c.input_dir:
            c.input_dir = str(files[0].parent)
        if (c.root / "config/run.json").exists():
            previous = load(c.root / "config/run.json").get("input_dir")
            if previous and Path(previous).resolve() != files[0].parent.resolve():
                parser.error(
                    "Output belongs to a different dataset. Use a separate workspace."
                )
        print(
            f"Historical Document AI | {c.mode} | device: {c.device} | resume: {c.resume and not c.force}"
        )
        print(
            f"Input: {files[0].parent.resolve()} | Selected: {len(files)} | Output: {c.root.resolve()}",
            flush=True,
        )
    if args.command in ("run", "verify", "inspect"):
        c.initialize()
    if args.command == "verify":
        save(c.root / "reports/environment_report.json", verify(c))
    elif args.command == "inspect":
        inspect_inputs(c)
    elif args.command == "diagnose":
        print(diagnose(c, args.page_id))
    elif args.command == "debug":
        run_pipeline(
            c, through=args.stage, filename=args.filename or c.discover()[0].name
        )
    elif args.command == "first":
        run_pipeline(
            c.model_copy(update={"mode": "sample", "sample_limit": 1}), first_only=True
        )
    elif args.command == "evaluate":
        report(c)
    elif args.command == "validate":
        pages = [
            Page.model_validate(x) for x in records(c.root / "outputs/pages.jsonl")
        ]
        if [p.filename for p in pages] != [f.name for f in c.discover()] or len(
            {p.page_id for p in pages}
        ) != len(pages):
            raise ValueError("Export does not match selected inputs")
        print(len(pages), "validated pages")
    else:
        try:
            save(c.root / "reports/environment_report.json", verify(c))
        except Exception:
            logger.exception(
                "Environment probe failed. Continuing with explicit stage errors."
            )
        run_pipeline(c)
        report(c)
        show_results(c, start)


if __name__ == "__main__":
    main()
