"""Lossless numerical exports and offline scientific reports."""
from __future__ import annotations

import base64
import csv
import html
import io
import os
from pathlib import Path
import tempfile
import threading

import numpy as np
from matplotlib import rc_context
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

from .contracts import Result, canonical, parse_json, ContractError
from .project import atomic_write
from .visualization import charts

MAX_EXPORT = 128 * 1024 * 1024
PLOT_LOCK = threading.RLock()


def leaves(value, path=()):
    if isinstance(value, dict) and value:
        for k, v in sorted(value.items()):
            yield from leaves(v, (*path, k))
    elif isinstance(value, list) and value:
        for i, v in enumerate(value):
            yield from leaves(v, (*path, i))
    else:
        yield list(path), value


def values_csv(result):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["path_json", "value_json", "unit_json"])
    for path, value in leaves(result.values):
        unit = result.units.get(path[0]) if path else None
        writer.writerow([canonical(path).decode(), canonical(value).decode(),
                         canonical(unit).decode()])
    data = stream.getvalue().encode()
    if len(data) > MAX_EXPORT:
        raise ContractError("CSV export exceeds limit")
    return data


def read_values_csv(raw):
    """Reconstruct typed JSON leaves without evaluating expressions."""
    if len(raw) > MAX_EXPORT:
        raise ContractError("CSV exceeds limit")
    reader = csv.reader(io.StringIO(raw.decode()), strict=True)
    if next(reader, None) != ["path_json", "value_json", "unit_json"]:
        raise ContractError("invalid result CSV header")
    root = {}
    seen = set()
    units = {}
    for i, row in enumerate(reader):
        if i >= 500000 or len(row) != 3:
            raise ContractError("invalid CSV row or size")
        path, value, unit = map(parse_json, row)
        if not isinstance(path, list) or len(path) > 64 or any(
            type(k) not in (str, int) or (type(k) is int and k < 0) for k in path
        ):
            raise ContractError("invalid typed CSV path")
        key = tuple(path)
        if key in seen:
            raise ContractError("duplicate CSV path")
        seen.add(key)
        node = root
        for k in path:
            if "leaf" in node:
                raise ContractError("CSV path collision")
            node = node.setdefault("children", {}).setdefault(k, {})
        if node:
            raise ContractError("CSV path collision")
        node["leaf"] = value
        if path:
            field = path[0]
            if field in units and units[field] != unit:
                raise ContractError("inconsistent units")
            units[field] = unit

    def decode(node):
        if "leaf" in node:
            return node["leaf"]
        children = node.get("children", {})
        if all(type(k) is str for k in children):
            return {k: decode(v) for k, v in children.items()}
        if all(type(k) is int for k in children) and sorted(children) == list(range(len(children))):
            return [decode(children[i]) for i in range(len(children))]
        raise ContractError("mixed or noncontiguous CSV paths")
    if not seen:
        raise ContractError("empty result CSV")
    return decode(root), units


def chart_csv(spec):
    stream = io.StringIO(newline="")
    w = csv.writer(stream, lineterminator="\n")
    if spec["kind"] == "heatmap":
        w.writerow(["row", "column", "value"])
        for i, row in enumerate(spec["matrix"]):
            for j, v in enumerate(row):
                w.writerow([canonical(spec["row_labels"][i]).decode(),
                            canonical(spec["column_labels"][j]).decode(), v])
    else:
        w.writerow(["series", "x", "y", "lower", "upper"])
        for s in spec["series"]:
            lower=s.get("lower") or [None]*len(s["x"])
            upper=s.get("upper") or [None]*len(s["x"])
            for i, (x, y) in enumerate(zip(s["x"], s["y"])):
                w.writerow([canonical(s["name"]).decode(), x, y,
                            lower[i], upper[i]])
    return stream.getvalue().encode()


def figure_bytes(spec, format="png", limits=None):
    if format not in ("png", "svg"):
        raise ContractError("unsupported figure format")
    palette = ["#16a085", "#4361c4", "#d68123", "#a14ba5", "#536474"]
    with PLOT_LOCK, rc_context({"svg.hashsalt": "aethereconomics",
                                "font.family": "DejaVu Sans", "axes.spines.top": False,
                                "axes.spines.right": False}):
        fig = Figure(figsize=(8, 4.7), dpi=120, layout="constrained")
        FigureCanvasAgg(fig)
        ax = fig.subplots()
        kind = spec["kind"]
        if kind == "heatmap":
            im = ax.imshow(np.asarray(spec["matrix"], dtype=float), cmap="viridis", aspect="auto")
            ax.set_xticks(range(len(spec["column_labels"])), spec["column_labels"], rotation=30)
            ax.set_yticks(range(len(spec["row_labels"])), spec["row_labels"])
            fig.colorbar(im, ax=ax)
        else:
            ss = spec["series"]
            for i, s in enumerate(ss):
                x = np.asarray(s["x"], dtype=float)
                y = np.asarray(s["y"], dtype=float)
                color = palette[i % len(palette)]
                if kind == "bar":
                    width = .8 / max(1, len(ss))
                    ax.bar(x + width*(i-(len(ss)-1)/2), y, width, color=color, label=s["name"])
                elif kind == "scatter" or s.get("marker"):
                    ax.scatter(x, y, color=color, s=22, label=s["name"])
                else:
                    ax.plot(x, y, color=color, linewidth=1.8, label=s["name"])
                if "lower" in s:
                    ax.fill_between(x, np.asarray(s["lower"], dtype=float),
                                    np.asarray(s["upper"], dtype=float), color=color, alpha=.16)
            if spec.get("tick_labels") and len(spec["tick_labels"]) <= 25:
                labels = spec["tick_labels"]
                ax.set_xticks(range(len(labels)), labels, rotation=30)
            if ss:
                ax.legend(fontsize=8, loc="best")
            ax.grid(alpha=.18)
        ax.set(title=spec["title"], xlabel=spec["x_label"], ylabel=spec["y_label"])
        if limits:
            ax.set_xlim(*limits[0])
            ax.set_ylim(*limits[1])
        out = io.BytesIO()
        metadata = {"Date": None, "Creator": "AetherEconomics"} if format == "svg" else {"Software": "AetherEconomics"}
        fig.savefig(out, format=format, metadata=metadata)
        fig.clear()
        return out.getvalue()


def report_html(result, specs, pngs):
    esc = lambda s: html.escape(str(s))
    rows = []
    for i, (path, value) in enumerate(leaves(result.values)):
        if i >= 5000:
            rows.append("<tr><td colspan='2'>Table limited to 5,000 leaves; full data in JSON and CSV.</td></tr>")
            break
        rows.append("<tr><td>"+esc(canonical(path).decode())+"</td><td>"+esc(canonical(value).decode())+"</td></tr>")
    images = "".join("<figure><img alt='"+esc(s["title"])+"' src='data:image/png;base64,"+
                     base64.b64encode(p).decode()+"'><figcaption>"+esc(s["title"])+"</figcaption></figure>"
                     for s, p in zip(specs, pngs))
    provenance = result.model_dump(mode="json", exclude={"values"})
    return ("<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
            "<title>AetherEconomics report</title><style>body{font:16px system-ui;max-width:1000px;margin:2rem auto;"
            "padding:1rem;color:#173044}h1{color:#087f75}img{max-width:100%}table{border-collapse:collapse;width:100%}"
            "td,th{padding:.45rem;border-bottom:1px solid #ddd;text-align:left}pre{white-space:pre-wrap;"
            "overflow-wrap:anywhere;background:#eef3f6;padding:1rem}</style><h1>AetherEconomics</h1><h2>"+
            esc(result.input.title)+"</h2><p>Model: "+esc(result.model_id)+" · Status: "+esc(result.status.value)+
            " · Evidence: "+esc(result.evidence_type)+"</p><p>Input SHA-256: "+esc(result.input_sha256)+
            "</p>"+images+"<h2>Numerical results</h2><table><tr><th>Path</th><th>Value</th></tr>"+
            "".join(rows)+"</table><h2>Provenance, units and warnings</h2><pre>"+
            esc(canonical(provenance).decode())+"</pre></html>").encode()


def export_result(result, directory):
    result = Result.model_validate_json(canonical(result))
    target = Path(directory).resolve()
    if target.exists():
        raise ContractError("export destination already exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".export-") as staging:
        root = Path(staging)/"report"
        root.mkdir()
        atomic_write(root/"result.json", canonical(result))
        atomic_write(root/"values.csv", values_csv(result))
        specs = charts(result)
        pngs = []
        total = 0
        for i, spec in enumerate(specs, 1):
            stem = f"chart-{i:02}"
            png = figure_bytes(spec)
            pngs.append(png)
            for ext, data in [("json", canonical(spec)), ("csv", chart_csv(spec)),
                              ("svg", figure_bytes(spec, "svg")), ("png", png)]:
                total += len(data)
                if total > MAX_EXPORT:
                    raise ContractError("figure export exceeds limit")
                atomic_write(root/f"{stem}.{ext}", data)
        atomic_write(root/"report.html", report_html(result, specs, pngs))
        if sum(p.stat().st_size for p in root.iterdir()) > MAX_EXPORT:
            raise ContractError("report exceeds limit")
        if target.exists():
            raise ContractError("export destination already exists")
        os.rename(root, target)
    return {"directory": str(target), "charts": len(specs), "files": sorted(p.name for p in target.iterdir())}
