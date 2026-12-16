import importlib.metadata as md
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

from .imaging import (
    area,
    center,
    checksum,
    clip,
    crop,
    inside,
    intersect,
    iou,
    prepare,
    project,
    write,
)
from .objects import drawings
from .schema import Layout, Line, atomic, save

os.environ.setdefault("DISABLE_MODEL_SOURCE_CHECK", "True")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("FLAGS_allocator_strategy", "auto_growth")
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "120")
REVISIONS = {
    "PP-DocLayout-L": "ca760c3336d922ee63cdbff85003181222e3911c",
    "PP-OCRv5_mobile_det": "0d63e78e2b680928f6b1747d76a08db6e645efb7",
    "en_PP-OCRv5_mobile_rec": "267c36e24c331595590fe7bd72bde2436fd286f2",
    "SLANet_plus": "bae6e5f8c3c4e7da0c0b7639fdf3228fe76184e2",
}


def version(name):
    try:
        return md.version(name)
    except md.PackageNotFoundError:
        return None


def device(c):
    import paddle

    ok = paddle.device.is_compiled_with_cuda() and paddle.device.cuda.device_count() > 0
    if c.device == "gpu" and not ok:
        raise RuntimeError("GPU requested but unavailable for Paddle")
    return "gpu:0" if ok and c.device != "cpu" else "cpu"


def verify(c):
    import paddle
    import paddleocr
    import paddlex
    from paddleocr import LayoutDetection, PaddleOCR, TableStructureRecognition

    assert all(
        (LayoutDetection, PaddleOCR, TableStructureRecognition, paddleocr, paddlex)
    )
    d = device(c)
    paddle.set_device(d)
    if float(paddle.ones([2]).sum()) != 2:
        raise RuntimeError("Tensor test failed")
    try:
        smi = subprocess.check_output(["nvidia-smi"], text=True, timeout=12)
    except (OSError, subprocess.SubprocessError) as e:
        smi = str(e)
    info = dict(
        python=sys.version,
        device=d,
        cuda=paddle.version.cuda(),
        nvidia_smi=smi,
        packages={p.name: p.version for p in md.distributions()},
    )
    if c.device == "auto" and d == "cpu":
        print("No compatible Paddle GPU detected. Using CPU.")
    print(d, paddle.__version__, paddleocr.__version__, paddlex.__version__)
    return info


class Engines:
    def __init__(self, c):
        self.c = c
        self.loaded = {}
        self.verified = {}
        self.cost = {}
        self.disabled = {}

    def directory(self, name):
        from huggingface_hub import snapshot_download

        path = (
            Path(os.environ.get("HDA_MODELS", str(self.c.root / "cache/models"))) / name
        )
        if "HDA_MODELS" not in os.environ:
            path = path / REVISIONS.get(name, "main")
        if not all(
            (path / ("inference." + x)).is_file() for x in ("json", "pdiparams", "yml")
        ):
            cached = Path(
                snapshot_download(
                    "PaddlePaddle/" + name,
                    revision=REVISIONS.get(name),
                    allow_patterns="inference.*",
                )
            )
            for suffix in ("json", "pdiparams", "yml"):
                file = "inference." + suffix
                atomic(path / file, (cached / file).read_bytes())
        return str(path)

    def confirm(self, key, pred, expected):
        actual = pred.config["Global"]["model_name"]
        if actual != expected:
            raise RuntimeError(f"Expected {expected}, got {actual}")
        self.verified[key] = dict(
            name=actual, sha256=checksum(Path(pred.model_dir) / "inference.pdiparams")
        )

    def get(self, key):
        if key in self.disabled:
            raise ValueError(self.disabled[key])
        if key in self.loaded:
            return self.loaded[key]
        from paddleocr import LayoutDetection, PaddleOCR, TableStructureRecognition

        c = self.c
        start = time.perf_counter()
        common = dict(device=device(c), enable_mkldnn=False, cpu_threads=4)
        if key == "ocr":
            model = PaddleOCR(
                text_detection_model_name=c.detection_model,
                text_detection_model_dir=self.directory(c.detection_model),
                text_recognition_model_name=c.recognition_model,
                text_recognition_model_dir=self.directory(c.recognition_model),
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
                text_recognition_batch_size=c.batch_size,
                text_det_limit_side_len=1920,
                text_det_limit_type="max",
                text_det_box_thresh=c.detection_threshold,
                text_rec_score_thresh=0.0,
                **common,
            )
            self.confirm(
                "detection", model.paddlex_pipeline.text_det_model, c.detection_model
            )
            self.confirm(
                "recognition",
                model.paddlex_pipeline.text_rec_model,
                c.recognition_model,
            )
        else:
            cls, name, params = (
                (
                    LayoutDetection,
                    c.layout_model,
                    dict(threshold=c.layout_threshold, layout_nms=False),
                )
                if key == "layout"
                else (TableStructureRecognition, c.table_model, {})
            )
            model = cls(
                model_name=name, model_dir=self.directory(name), **params, **common
            )
            self.confirm(key, model.paddlex_predictor, name)
        self.loaded[key] = model
        self.cost[key] = time.perf_counter() - start
        return model

    def recognize_region(self, gray):
        """Use the already verified recognizer without a second detection pass."""
        recognizer = self.get("ocr").paddlex_pipeline.text_rec_model
        (result,) = recognizer(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR))
        return result["rec_text"], float(result["rec_score"])

    def predict(self, key, arr, p, tag):
        model = self.get(key)
        bgr = cv2.cvtColor(
            arr, cv2.COLOR_RGB2BGR if arr.ndim == 3 else cv2.COLOR_GRAY2BGR
        )
        now = time.perf_counter()
        (result,) = model.predict(bgr)
        p.metadata.setdefault("inference_seconds", {})[tag] = time.perf_counter() - now
        raw = result.json
        if callable(raw):
            raw = raw()
        directory = {"layout": "layout", "ocr": "ocr", "table": "tables"}[key]
        path = self.c.root / "outputs" / directory / f"{p.page_id}_{tag}.json"
        save(path, raw)
        if key == "layout" and self.c.visualize:
            try:
                result.save_to_img(str(path.with_suffix(".png")))
            except Exception as exc:
                logging.exception("Official visualization")
                p.warnings.append("Official rendering unavailable: " + str(exc))
        return raw


def body(raw, field):
    if not isinstance(raw, dict):
        raise ValueError("Expected native prediction object")
    data = raw.get("res", raw)
    if not isinstance(data, dict) or field not in data:
        raise ValueError(f"Missing {field}. Refusing legacy or malformed result")
    return data


def parse_layout(raw, p):
    out = []
    for i, r in enumerate(body(raw, "boxes")["boxes"]):
        try:
            b = clip(r["coordinate"], p.width, p.height)
            out.append(
                Layout(
                    id=f"r{i + 1}",
                    bbox=b,
                    label=r["label"],
                    coordinate=r["coordinate"],
                    cls_id=r.get("cls_id"),
                    score=r.get("score"),
                    native_order=r.get("order"),
                    review=r.get("score") is None or r["score"] < 0.6,
                )
            )
        except (KeyError, ValueError, TypeError) as e:
            p.warnings.append(f"Invalid layout box {i}: {e}")
    p.metadata["overlaps"] = [
        (a.id, b.id, iou(a.bbox, b.bbox))
        for i, a in enumerate(out)
        for b in out[:i]
        if intersect(a.bbox, b.bbox)
    ]
    return out


def parse_lines(raw, m, p, tag, c):
    d = body(raw, "rec_texts")
    out = []
    scores = d.get("rec_scores", [None] * len(d["rec_texts"]))
    for index, (t, s, poly) in enumerate(
        zip(d["rec_texts"], scores, d["rec_polys"], strict=True)
    ):
        try:
            points, b = project(poly, m, p.width, p.height)
            out.append(
                Line(
                    id=f"{tag}:{index}",
                    bbox=b,
                    polygon=points,
                    text=t or None,
                    score=s,
                    source=tag,
                    review=not t or s is None or s < c.review_threshold,
                )
            )
        except (ValueError, TypeError) as e:
            p.warnings.append(f"Invalid {tag} line: {e}")
    if len(d.get("dt_polys", [])) > len(out):
        p.warnings.append(f"{tag}: detected text without transcription")
    return out


def merge(lines, extra):
    """Provisional union only for stable drawing masks and regional crop proposals."""
    for l in extra:
        near = max(lines, key=lambda a: iou(a.bbox, l.bbox), default=None)
        if near and (
            iou(near.bbox, l.bbox) > 0.38
            or (
                intersect(near.bbox, l.bbox) > 0.72 * min(area(near.bbox), area(l.bbox))
                and (
                    near.text == l.text
                    or max(area(near.bbox), area(l.bbox))
                    < 2.7 * min(area(near.bbox), area(l.bbox))
                )
            )
        ):
            if near.text != l.text:
                near.alternatives.append(
                    dict(text=l.text, score=l.score, source=l.source, bbox=l.bbox)
                )
                near.review = True
        elif l.text:
            l.review = True
            lines.append(l)


def ocr(rgb, p, c, eng):
    sets = {}
    stats = {}
    transforms = {}

    def recognize(a, tag, m):
        transforms[tag] = m.tolist()
        raw = eng.predict("ocr", a, p, tag)
        parsed = parse_lines(raw, m, p, tag, c)
        p.raw_lines.extend(l.model_copy(deep=True) for l in parsed)
        return parsed

    for name in c.variants:
        a, m = prepare(rgb, name, p.metadata["angle"])
        if c.save_intermediate:
            write(c.root / f"outputs/preprocessed/{p.page_id}_{name}.png", a)
        lines = recognize(a, name, cv2.invertAffineTransform(m))
        sets[name] = lines
        # Ranking heuristic only. A long low-score string contributes little.
        stats[name] = dict(
            lines=len(lines),
            rank=sum(min(len(l.text or ""), 100) * (l.score or 0) ** 2 for l in lines),
            mean_score=float(np.mean([l.score for l in lines if l.score is not None]))
            if any(l.score is not None for l in lines)
            else None,
        )
    best = max(stats, key=lambda x: stats[x]["rank"])
    lines = sets.pop(best)
    for extra in sets.values():
        merge(lines, extra)
    candidates = []
    for b, _ in drawings(rgb, lines, p.layout):
        x, y, r, s = b
        if s < p.height - 2:
            candidates.append(
                clip((x, s - 6, r, s + p.height * 0.035), p.width, p.height)
            )
    for r in p.layout:
        b = r.bbox
        contained = [l for l in lines if inside(b, center(l.bbox))]
        if (
            not contained
            or any(l.review for l in contained)
            or r.label in ("figure", "image", "table", "figure_title")
        ) and area(b) < 0.63 * p.width * p.height:
            if not any(iou(b, a) > 0.8 for a in candidates):
                candidates.append(clip(b, p.width, p.height, 4))
    for j, b in enumerate(candidates[: c.region_limit]):
        a = crop(rgb, b)
        scale = min(3, 1800 / max(a.shape[:2]))
        if scale > 1:
            a = cv2.resize(a, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        inv = np.array(
            [
                [(b[2] - b[0]) / a.shape[1], 0, b[0]],
                [0, (b[3] - b[1]) / a.shape[0], b[1]],
            ]
        )
        extra = recognize(a, f"crop{j + 1}", inv)
        merge(lines, extra)
    for i, l in enumerate(lines):
        l.id = f"l{i + 1}"
    p.metadata.update(variants=stats, selected=best, ocr_to_original=transforms)
    if not lines:
        p.warnings.append("No OCR lines. Check page for missed text.")
    return lines
