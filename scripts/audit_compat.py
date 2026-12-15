#!/usr/bin/env python3
"""Compatibilidade estrutural entre pesos dos SVGs R13 (por estilo e glifo).

Para cada glifo compara, entre os nove pesos, a sequência de elementos e a
estrutura de comandos de cada path. Distingue:
  identico   mesmo d (esqueleto idêntico; só muda largura/transformações)
  mesma_est  mesma sequência de comandos, coordenadas diferentes
  diferente  estrutura distinta (topologia incompatível)
Saída: build/audit/compat.csv + resumo.
"""
import csv, re, collections
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
VEC = ROOT / "heritage/r13/vetores"
OUT = ROOT / "build/audit"
NS = "{http://www.w3.org/2000/svg}"
PESOS = [str(w) for w in range(100, 1000, 100)]


def elems(path):
    root = ET.parse(path).getroot()
    out = []

    def rec(el, tr):
        t = el.get("transform", "")
        tr2 = tr + [t] if t else tr
        tag = el.tag.replace(NS, "")
        if tag == "path":
            d = el.get("d", "")
            cmds = "".join(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", d))
            stroked = el.get("stroke") not in (None, "none")
            out.append(("path", "S" if stroked else "F", cmds,
                        re.sub(r"\s+", " ", d.strip()), el.get("stroke-width"), tuple(tr2)))
        elif tag == "circle":
            stroked = el.get("stroke") not in (None, "none")
            out.append(("circle", "S" if stroked else "F", "", "%s,%s,%s" % (
                el.get("cx"), el.get("cy"), el.get("r")), el.get("stroke-width"), tuple(tr2)))
        for c in el:
            rec(c, tr2)

    rec(root, [])
    return out


def main():
    rows = []
    for style in ("redonda", "italico"):
        names = sorted(p.name for p in (VEC / style / "600").glob("*.svg"))
        for n in names:
            per = {w: elems(VEC / style / w / n) for w in PESOS}
            seq = {w: tuple((e[0], e[1], e[2]) for e in per[w]) for w in PESOS}
            same_seq = len(set(seq.values())) == 1
            if not same_seq:
                status = "diferente"
            else:
                ds = [tuple(e[3] for e in per[w]) for w in PESOS]
                trs = [tuple(e[5] for e in per[w]) for w in PESOS]
                status = "identico" if len(set(ds)) == 1 else "mesma_est"
            kinds = "".join(e[1] for e in per["600"])
            rows.append(dict(style=style, arquivo=n, status=status,
                             n_elem=len(per["600"]), kinds=kinds,
                             n_seq=len(set(seq.values()))))
    with open(OUT / "compat.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    c = collections.Counter((r["style"], r["status"], "S" in r["kinds"], "F" in r["kinds"]) for r in rows)
    for k, v in sorted(c.items()):
        print(v, k)
    bad = [r for r in rows if r["status"] == "diferente"]
    print("diferentes:", len(bad), [r["arquivo"] for r in bad[:40]])


if __name__ == "__main__":
    main()
