"""Command line and notebook bridge."""

import argparse
import logging
from pathlib import Path

from . import imaging as im
from .engines import verify
from .evaluation import evaluate
from .pipeline import STAGES, diagnose, page_id, run_pipeline
from .schema import Config, Page, atomic, load, records, save


def inspect_inputs(c):
    seen = {}
    rows = []
    for i, f in enumerate(c.discover()):
        d = dict(filename=f.name, page_id=page_id(f), path=str(f))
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
            logging.exception("Inspecting %s", f)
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
    print(report)


def main():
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
            logging.exception(
                "Environment probe failed. Continuing with explicit stage errors."
            )
        run_pipeline(c)
        report(c)


if __name__ == "__main__":
    main()
