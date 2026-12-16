import hashlib
import io
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .schema import atomic, valid_box


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    with Image.open(path) as img:
        img.verify()
    with Image.open(path) as img:
        if "A" in img.getbands() or "transparency" in img.info:
            top = img.convert("RGBA")
            img = Image.alpha_composite(Image.new("RGBA", top.size, "white"), top)
        return np.asarray(img.convert("RGB")).copy()


def write(path, arr):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    atomic(path, buf.getvalue())


def gray(rgb):
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY) if rgb.ndim == 3 else rgb


def crop(a, b):
    return a[b[1] : b[3], b[0] : b[2]]


def area(b):
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def center(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def inside(b, p):
    return b[0] <= p[0] < b[2] and b[1] <= p[1] < b[3]


def intersect(a, b):
    return area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))


def iou(a, b):
    n = intersect(a, b)
    return n / (area(a) + area(b) - n) if n else 0


def union(boxes):
    return tuple(fn(b[i] for b in boxes) for i, fn in enumerate((min, min, max, max)))


def clip(box, w, h, pad=0):
    a, b, c, d = box
    return valid_box(
        (
            max(0, math.floor(a - pad)),
            max(0, math.floor(b - pad)),
            min(w, math.ceil(c + pad)),
            min(h, math.ceil(d + pad)),
        )
    )


def analyze(rgb):
    g = gray(rgb)
    lo, hi = cv2.minMaxLoc(g)[:2]
    return dict(
        brightness=float(g.mean()),
        contrast=float(g.std()),
        blur_laplacian_variance=float(cv2.Laplacian(g, cv2.CV_32F).var()),
        blank_candidate=bool(lo > 180 and hi - lo < 9 and g.std() < 1.2),
        uniform_white=bool(lo == hi and lo >= 245 and rgb.min() == rgb.max()),
        intensity_range=[lo, hi],
    )


def variant(rgb, name):
    if name == "rgb":
        return rgb
    g = gray(rgb)
    if name == "gray":
        return g
    if name == "normalized":
        # Estimate the paper field at reduced size, then divide in full resolution.
        small = cv2.resize(
            g,
            (max(1, g.shape[1] // 8), max(1, g.shape[0] // 8)),
            interpolation=cv2.INTER_AREA,
        )
        bg = cv2.GaussianBlur(
            cv2.morphologyEx(small, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)),
            (0, 0),
            3,
        )
        return cv2.divide(g, np.maximum(cv2.resize(bg, g.shape[::-1]), 1), scale=245)
    if name == "denoised":
        return cv2.bilateralFilter(g, 5, 18, 18)
    if name == "clahe":
        return cv2.createCLAHE(1.6, (8, 8)).apply(g)
    if name == "otsu":
        return cv2.threshold(g, 0, 255, cv2.THRESH_OTSU + cv2.THRESH_BINARY)[1]
    if name == "adaptive":
        return cv2.adaptiveThreshold(
            g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 41, 13
        )
    raise ValueError(name)


def skew(rgb):
    g = gray(rgb)
    scale = min(1, 1600 / max(g.shape))
    if scale < 1:
        g = cv2.resize(g, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    h, w = g.shape
    ink = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    connected = cv2.morphologyEx(
        ink, cv2.MORPH_CLOSE, np.ones((1, max(3, w // 80)), np.uint8)
    )
    segments = cv2.HoughLinesP(
        cv2.Canny(connected, 50, 150),
        1,
        np.pi / 720,
        max(20, w // 22),
        minLineLength=max(25, w // 9),
        maxLineGap=max(4, w // 60),
    )
    votes = []
    for x, y, r, s in [] if segments is None else segments.reshape(-1, 4):
        slope = math.degrees(math.atan2(int(s - y), int(r - x)))
        if abs(slope) <= 9 and 0.05 * h < y < 0.95 * h:
            votes.append((slope, y))
    if len(votes) < 5:
        return 0.0
    angle = float(np.median([x for x, _ in votes]))
    support = [y for x, y in votes if abs(x - angle) < 0.65]
    return (
        angle
        if abs(angle) > 0.32
        and len(support) >= 0.7 * len(votes)
        and np.ptp(support) > 0.18 * h
        else 0.0
    )


def rotation(w, h, angle):
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    new = np.ceil(np.abs(m[:, :2]) @ [w, h]).astype(int)
    m[:, 2] += (new - [w, h]) / 2
    return m, tuple(map(int, new))


def prepare(rgb, name, angle):
    v = variant(rgb, name)
    m, size = rotation(rgb.shape[1], rgb.shape[0], angle)
    if angle:
        v = cv2.warpAffine(
            v, m, size, flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255)
        )
    return v, m


def project(points, m, w, h):
    a = np.asarray(points, dtype=float).reshape(-1, 2)
    if len(a) < 3 or not np.isfinite(a).all():
        raise ValueError("Malformed polygon")
    p = np.clip(a @ m[:, :2].T + m[:, 2], 0, [w, h])
    return p.tolist(), clip([*p.min(axis=0), *p.max(axis=0)], w, h)


def overlay(rgb, items, path):
    img = Image.fromarray(rgb)
    pen = ImageDraw.Draw(img)
    size = max(13, img.width // 85)
    for i, (b, label, review) in enumerate(items):
        color = "#d43b19" if review else "#007a78"
        pen.rectangle(
            (b[0], b[1], b[2] - 1, b[3] - 1), outline=color, width=max(2, size // 8)
        )
        xy = (b[0], max(0, b[1] - size - 2))
        label = label.encode("ascii", "replace").decode()
        pen.rectangle(pen.textbbox(xy, label, font_size=size), fill=color)
        pen.text(xy, label, fill="white", font_size=size)
    write(path, np.asarray(img))


def render(rgb, p, c):
    root = c.root / "outputs/visualizations"
    for name, objects in [
        ("layout", p.layout),
        ("ocr", p.lines),
        ("order", p.text_blocks),
        ("objects", p.figures + p.tables + p.symbols + p.catalog_entries),
        (
            "review",
            [
                r
                for r in p.lines + p.figures + p.symbols + p.tables + p.layout
                if r.review
            ],
        ),
    ]:
        items = []
        for r in objects:
            label = r.id
            if name == "layout":
                label += f" {r.label} " + ("?" if r.score is None else f"{r.score:.5f}")
            if name == "order":
                label = f"{r.order or '?'} {r.type}"
            if hasattr(r, "reference"):
                label += " ref " + (r.reference or "?")
            items.append((r.bbox, label, r.review))
        overlay(rgb, items, root / f"{p.page_id}_{name}.png")
