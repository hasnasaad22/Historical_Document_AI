"""Heuristic reading order and structure. Native line transcriptions stay intact."""

import re
import unicodedata
from statistics import median

import cv2
import numpy as np

from .engines import body
from .imaging import area, center, clip, crop, gray, inside, intersect, iou, union
from .objects import FIG, ref
from .schema import Block, Cell, Entry, Table


def height(l):
    return l.bbox[3] - l.bbox[1]


def row_groups(lines):
    rows = []
    for l in sorted(lines, key=lambda a: center(a.bbox)[1]):
        if rows and abs(
            center(l.bbox)[1] - median(center(t.bbox)[1] for t in rows[-1])
        ) < 0.52 * min(height(l), median(map(height, rows[-1]))):
            rows[-1].append(l)
        else:
            rows.append([l])
    return [sorted(g, key=lambda a: a.bbox[0]) for g in rows]


def join(g):
    return " ".join(l.text or "" for l in g).strip()


def ordered(lines, w):
    # A persistent interior gutter with substantial ink on both sides.
    for x in [w * f for f in (0.5, 0.45, 0.55, 0.4, 0.6)]:
        left = [l for l in lines if l.bbox[2] < x]
        right = [l for l in lines if l.bbox[0] > x]
        cross = [l for l in lines if l not in left + right]
        if (
            min(len(left), len(right)) >= 5
            and len(cross) < 0.1 * len(lines)
            and all(l.bbox[1] < min(a.bbox[1] for a in left + right) for l in cross)
        ):
            return [
                *row_groups(cross),
                *row_groups(left),
                *row_groups(right),
            ], "two-column gutter"
    return row_groups(lines), "top to bottom, left to right within rows"


def blocks(p):
    if not p.lines:
        return []
    h = median(map(height, p.lines))
    edge = [
        l
        for l in p.lines
        if (l.bbox[0] < 0.01 * p.width and l.bbox[2] < 0.13 * p.width)
        or (l.bbox[2] > 0.99 * p.width and l.bbox[0] > 0.87 * p.width)
    ]
    rows, method = ordered([l for l in p.lines if l not in edge], p.width)
    rows += row_groups(edge)
    if edge:
        p.warnings.append("Clipped margin text retained separately, order unknown")
    p.metadata["order_method"] = method
    result = []
    prev = None
    for row in rows:
        for l in row:
            x, y, r, s = l.bbox
            t = (l.text or "").strip()
            regions = [a for a in p.layout if inside(a.bbox, center(l.bbox))]
            label = (
                min(regions, key=lambda a: area(a.bbox)).label.lower()
                if regions
                else ""
            )
            kind = "paragraph"
            if not t or l in edge or height(l) > h * 2.6:
                kind = "other_text"
            elif (
                y < 0.12 * p.height or s > 0.91 * p.height or label == "page_number"
            ) and re.fullmatch(r"\d{1,5}|[ivxlcdmIVXLCDM]{2,7}", t):
                kind = "page_number"
            elif label in ("figure_title", "figure_caption", "caption") or re.match(
                FIG, t
            ):
                kind = "caption"
            elif (
                label == "footnote"
                or y > 0.72 * p.height
                and (height(l) < h * 0.78 or re.match(r"[*†‡¹²³]|\[\d+\]", t))
            ):
                kind = "footnote"
            elif re.search(r"(?i)[a-z].*(?:\.{3,}|,\s*\d+,\s*)\s*\d+$", t):
                kind = "index_entry"
            elif (
                s > 0.84 * p.height
                and x > 0.55 * p.width
                and len(t.split()) <= 2
                and t.isalpha()
            ):
                kind = "catchword"
            elif label in ("header", "running_header") or (
                y < 0.15 * p.height and len(t) < 45 and t.isupper()
            ):
                kind = "running_header"
            elif label in (
                "title",
                "doc_title",
                "paragraph_title",
                "section_title",
            ) or (height(l) > 1.28 * h and len(t) < 70 and t[0].isalpha()):
                kind = "heading"
            elif ref(t) or len(t) < 3:
                kind = "other_text"
            if kind == "page_number":
                if p.printed_page_number is None:
                    p.printed_page_number = t
                elif p.printed_page_number != t:
                    p.warnings.append("Conflicting page numbers")
            merge = False
            if prev and result[-1].type == kind and kind in ("paragraph", "footnote"):
                px, py, pr, ps = prev.bbox
                merge = bool(
                    -0.45 * h < y - ps < 0.75 * h
                    and abs(x - px) < 1.7 * h
                    and x - px < 0.65 * h
                    and pr - px > p.width * 0.26
                )
            if merge:
                block = result[-1]
                block.text += "\n" + l.text
                block.line_ids.append(l.id)
                block.bbox = union([block.bbox, l.bbox])
                block.review |= l.review
            else:
                n = len(result) + 1
                block = Block(
                    id=f"b{n}",
                    type=kind,
                    bbox=l.bbox,
                    text=l.text,
                    normalized=None,
                    line_ids=[l.id],
                    order=None if l in edge else n,
                    review=l.review or kind != "paragraph",
                )
                result.append(block)
            block.normalized = (
                unicodedata.normalize("NFC", block.text).replace("ſ", "s")
                if block.text
                else None
            )
            prev = l
    numbers = {b.text for b in result if b.type == "page_number"}
    if len(numbers) > 1:
        p.printed_page_number = None
    return result


ITEM = re.compile(
    r"^\s*(?:No\.?\s*)?(\d{1,6}[a-zA-Z]?)(?:[.)](?!\d)|\s+[-—]|$)\s*", re.IGNORECASE
)
PRICE = re.compile(
    r"(?<!\d)([$£€])?\s*(\d+(?:,\d{3})*(?:[.,]\s?\d{2})|\d+\s*[sd]\.|\d+/\d+)\s*$",
    re.IGNORECASE,
)


def catalog(p):
    entries = []
    pending = []

    def push(group):
        if not group:
            return
        g = sum(group, [])
        t = "\n".join(map(join, group))
        n = ITEM.match(t)
        price = PRICE.search(t)
        if not price and not n:
            return
        if not n and not price[1] and len(g) < 2:
            return
        num = n[1] if n else None
        desc = t[n.end() if n else 0 : price.start() if price else None].strip()
        if not re.search("[a-zA-Z]", desc):
            return
        f = re.search(FIG, t)
        unit = re.search(r"(?i)\b(?:lbs?|oz|ft|in|yds?|kg|cm|mm)\b\.?", desc)
        name = re.split(r",|\n|\.{2,}", desc)[0].strip()
        entries.append(
            Entry(
                id=f"e{len(entries) + 1}",
                bbox=union([l.bbox for l in g]),
                text=t,
                item_number=num,
                product_name=name if name and len(name) < 80 else None,
                description=desc or None,
                price=price[2] if price else None,
                currency=price[1] if price else None,
                units=unit[0] if unit else None,
                figure_reference=f[1] if f else None,
                line_ids=[l.id for l in g],
            )
        )

    line_limit = max(
        0.05 * p.height, 1.6 * median(map(height, p.lines)) if p.lines else 0
    )
    lines = [l for l in p.lines if l.text and height(l) <= line_limit]
    for row in row_groups(lines):
        text = join(row)
        if ITEM.match(text) and row[0].bbox[0] < p.width * 0.35:
            if pending and any(PRICE.search(join(a)) for a in pending):
                push(pending)
            pending = [row]
        elif (
            pending
            and row[0].bbox[1] - pending[-1][0].bbox[3] < height(row[0]) * 1.6
            and len(pending) < 14
        ):
            pending.append(row)
        else:
            pending = []
        if PRICE.search(text):
            push(pending or [row])
            pending = []
    return entries


def table_candidates(rgb, p, entries):
    boxes = []

    def add(b, method):
        if not any(
            iou(b, r) > 0.35 or intersect(b, r) > 0.8 * min(area(b), area(r))
            for r, _ in boxes
        ):
            boxes.append((b, method))

    for l in p.layout:
        if l.label.lower() == "table":
            add(l.bbox, "layout")
    w, h = p.width, p.height
    g = gray(rgb)
    bw = cv2.adaptiveThreshold(
        g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 14
    )
    hor = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((1, max(18, w // 18)), np.uint8))
    ver = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((max(18, h // 30), 1), np.uint8))
    for cnt in cv2.findContours(hor | ver, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[
        0
    ]:
        x, y, a, b = cv2.boundingRect(cnt)
        if (
            a > 0.2 * w
            and b > 0.05 * h
            and cv2.connectedComponents((hor & ver)[y : y + b, x : x + a])[0] > 7
        ):
            inner = hor[y + int(0.06 * b) : y + int(0.94 * b), x : x + a]
            if (np.count_nonzero(inner, axis=1) > 0.52 * a).any():
                add((x, y, x + a, y + b), "ruled grid")
    excluded = {i for e in entries for i in e.line_ids}
    rows = row_groups(
        [l for l in p.lines if l.id not in excluded and height(l) < 0.045 * h]
    )
    run = []
    for row in rows + [[]]:
        if run and (
            len(row) < 2
            or row[0].bbox[1] - run[-1][0].bbox[3] > height(run[-1][0]) * 2
            or sum(
                any(abs(l.bbox[0] - t.bbox[0]) < 0.035 * w for t in run[-1])
                for l in row
            )
            < 2
        ):
            if len(run) >= 3 and any(
                re.search(r"\d", join(g)) or len(g) >= 3 for g in run
            ):
                add(
                    clip(union([l.bbox for g in run for l in g]), w, h, 4),
                    "aligned columns",
                )
            run = []
        if len(row) >= 2:
            run.append(row)
    return boxes


def spatial_cells(lines, h):
    cols = []
    cells = []
    for i, row in enumerate(row_groups(lines)):
        for l in row:
            x = l.bbox[0]
            if all(abs(x - u) > h for u in cols):
                cols.append(x)
    cols.sort()
    for i, row in enumerate(row_groups(lines)):
        for l in row:
            j = min(range(len(cols)), key=lambda k: abs(cols[k] - l.bbox[0]))
            cells.append(
                Cell(row=i, column=j, text=l.text, bbox=l.bbox, line_ids=[l.id])
            )
    return cells


def structure(data, b, lines):
    tokens = data["structure"]
    tags = re.findall(r"<tr\b[^>]*>|<t[dh]\b[^>]*>", "".join(tokens), re.IGNORECASE)
    polygons = data["bbox"]
    occupied = set()
    row = -1
    cells = []
    for tag in tags:
        if tag.lower().startswith("<tr"):
            row += 1
            col = 0
            continue
        if row < 0 or len(cells) >= len(polygons):
            raise ValueError("Cell count or row mismatch")
        while (row, col) in occupied:
            col += 1

        def span(key, tag=tag):
            match = re.search(key + r"""\s*=\s*["']?(\d+)""", tag)
            return int(match[1]) if match else 1

        rs, cs = span("rowspan"), span("colspan")
        if not 0 < max(rs, cs) <= 500:
            raise ValueError("Invalid span")
        occupied.update(
            (r, c) for r in range(row, row + rs) for c in range(col, col + cs)
        )
        points = np.array(polygons[len(cells)]).reshape(-1, 2) + b[:2]
        box = clip([*points.min(axis=0), *points.max(axis=0)], b[2], b[3])
        cells.append(Cell(row=row, column=col, rowspan=rs, colspan=cs, bbox=box))
        col += cs
    if not cells or len(cells) != len(polygons):
        raise ValueError("Missing cell geometry")
    for l in lines:
        cell = max(cells, key=lambda a: intersect(a.bbox, l.bbox))
        if intersect(cell.bbox, l.bbox) > 0.32 * area(l.bbox):
            cell.line_ids.append(l.id)
            cell.text = "\n".join(filter(None, [cell.text, l.text])) or None
    return cells


def tables(rgb, p, c, eng):
    entries = catalog(p)
    out = []
    for i, (b, method) in enumerate(table_candidates(rgb, p, entries)):
        if c.save_intermediate:
            from .imaging import write

            write(c.root / f"outputs/tables/{p.page_id}_t{i + 1}.png", crop(rgb, b))
        lines = sorted(
            [l for l in p.lines if inside(b, center(l.bbox))], key=lambda l: l.bbox[1]
        )
        table = Table(
            id=f"t{i + 1}",
            bbox=b,
            method=method + " + spatial",
            cells=spatial_cells(lines, p.width * 0.027),
        )
        out.append(table)
    p.catalog_entries = entries
    return out


def recognize_table(rgb, t, p, eng):
    data = body(eng.predict("table", crop(rgb, t.bbox), p, t.id), "structure")
    t.structure = data["structure"]
    t.score = data.get("structure_score")
    lines = sorted(
        [l for l in p.lines if inside(t.bbox, center(l.bbox))], key=lambda l: l.bbox[1]
    )
    t.cells = structure(data, t.bbox, lines)
    t.method = t.method.replace("spatial", eng.c.table_model)
