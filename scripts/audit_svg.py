#!/usr/bin/env python3
"""Auditoria estrutural dos SVGs de referência da R13.

Lê heritage/r13/vetores e classifica cada arquivo: traço central, contorno
preenchido, misto, elementos não-path, comandos de path e transformações.
Saída: build/audit/files.csv e build/audit/summary.json
"""
import csv, json, re, sys, collections
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "heritage/r13/vetores"
OUT = ROOT / "build/audit"
OUT.mkdir(parents=True, exist_ok=True)
NS = "{http://www.w3.org/2000/svg}"


def local(tag):
    return tag.replace(NS, "")


def walk(el, depth=0):
    yield el, depth
    for c in el:
        yield from walk(c, depth + 1)


def audit(path):
    tree = ET.parse(path)
    root = tree.getroot()
    tags = collections.Counter()
    cmds = set()
    n_stroke = n_fill = 0
    transforms = set()
    caps, joins = set(), set()
    widths = set()
    max_depth = 0
    subpaths = 0
    for el, d in walk(root):
        t = local(el.tag)
        tags[t] += 1
        max_depth = max(max_depth, d)
        tr = el.get("transform")
        if tr:
            for m in re.finditer(r"([a-zA-Z]+)\(", tr):
                transforms.add(m.group(1))
        if t == "path":
            dd = el.get("d", "")
            cmds.update(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", dd))
            subpaths += len(re.findall(r"[Mm]", dd))
            if el.get("stroke") and el.get("stroke") != "none":
                n_stroke += 1
                caps.add(el.get("stroke-linecap", "butt"))
                joins.add(el.get("stroke-linejoin", "miter"))
                widths.add(el.get("stroke-width"))
            if el.get("fill") and el.get("fill") != "none":
                n_fill += 1
        elif t in ("circle", "ellipse", "rect", "line", "polyline", "polygon"):
            if el.get("stroke") and el.get("stroke") != "none":
                n_stroke += 1
            if el.get("fill") and el.get("fill") != "none":
                n_fill += 1
    kind = (
        "mixto" if n_stroke and n_fill else
        "traco" if n_stroke else
        "contorno" if n_fill else "vazio"
    )
    return dict(
        kind=kind, n_stroke=n_stroke, n_fill=n_fill, subpaths=subpaths,
        tags="|".join(f"{k}:{v}" for k, v in sorted(tags.items()) if k not in ("svg", "g")),
        cmds="".join(sorted(cmds)), transforms="|".join(sorted(transforms)),
        caps="|".join(sorted(caps)), joins="|".join(sorted(joins)),
        n_widths=len(widths), depth=max_depth,
    )


def main():
    rows = []
    for style in ("redonda", "italico", "alternativos"):
        for wdir in sorted((VEC / style).iterdir()):
            for f in sorted(wdir.glob("*.svg")):
                r = audit(f)
                r.update(style=style, peso=wdir.name, arquivo=f.name)
                rows.append(r)
    keys = ["style", "peso", "arquivo", "kind", "n_stroke", "n_fill", "subpaths",
            "tags", "cmds", "transforms", "caps", "joins", "n_widths", "depth"]
    with open(OUT / "files.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    summ = collections.defaultdict(collections.Counter)
    for r in rows:
        summ[f"{r['style']}/{r['peso']}"][r["kind"]] += 1
    agg = collections.Counter()
    for r in rows:
        agg[(r["style"], r["kind"])] += 1
    out = {
        "total": len(rows),
        "por_estilo_tipo": {f"{a}:{b}": n for (a, b), n in sorted(agg.items())},
        "por_peso": {k: dict(v) for k, v in sorted(summ.items())},
        "tags_distintas": sorted({t for r in rows for t in r["tags"].split("|") if t}),
        "cmds_distintos": sorted({r["cmds"] for r in rows}),
        "transforms": sorted({t for r in rows for t in r["transforms"].split("|") if t}),
        "caps": sorted({r["caps"] for r in rows}),
        "joins": sorted({r["joins"] for r in rows}),
    }
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main()
