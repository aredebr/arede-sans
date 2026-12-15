#!/usr/bin/env python3
"""Mede como o R13 compõe os glifos acentuados: base + marcas combinantes deslocadas.

Para cada glifo cuja decomposição canônica (NFD) é base + marcas, confere se os elementos
do glifo são (a) os elementos do glifo-base e (b) cópias das marcas avulsas U+03xx apenas
deslocadas. Escreve build/composites_<estilo>.json com as compensações por mestre.
"""
import json, pickle, sys, unicodedata
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arede_sans.glyphdata import MASTERS
from arede_sans.inventory import cp_to_name

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "build/gen"
DOTLESS = {"i": 0x131, "j": 0x237}
TOP_MARKS = set(range(0x300, 0x310)) | {0x30A, 0x30B, 0x30C, 0x30F, 0x311, 0x31B}


def pts(contours):
    out = []
    for c in contours:
        for p in c:
            out += [np.asarray(q, float) for q in p[1:]]
    return np.array(out) if out else np.zeros((0, 2))


def load(style, cp):
    f = GEN / style / f"U+{cp:04X}.pkl"
    return pickle.loads(f.read_bytes()) if f.exists() else None


def same_shape(ca, cb):
    """Mesma lista de primitivas? (tipo e nº de pontos)"""
    sa = [(len(c), "".join(p[0] for p in c)) for c in ca]
    sb = [(len(c), "".join(p[0] for p in c)) for c in cb]
    return sa == sb


def offset(ref, tgt):
    """Deslocamento t tal que tgt = ref + t; devolve (t, erro máx) ou None se estruturas diferentes."""
    if not same_shape(ref, tgt):
        return None
    a, b = pts(ref), pts(tgt)
    t = (b - a).mean(axis=0)
    return t, float(np.abs(b - a - t).max())


def analyse(style):
    names = cp_to_name()
    res = {}
    for cp in sorted(names):
        if cp < 0x80 or cp in (0xA0,):
            continue
        d = unicodedata.normalize("NFD", chr(cp))
        if len(d) < 2 or not all(0x300 <= ord(c) < 0x370 for c in d[1:]):
            continue
        E = load(style, cp)
        if E is None:
            continue
        marks = [ord(c) for c in d[1:]]
        base_cp = ord(d[0])
        row = dict(cp=cp, nfd=[base_cp] + marks, n_elems=len(E), status="ok", base=None, marks=[])
        # base
        cands = [base_cp] + ([DOTLESS[d[0]]] if d[0] in DOTLESS and marks[0] in TOP_MARKS else [])
        found = None
        for bc in cands:
            B = load(style, bc)
            if B is None:
                continue
            nb = len(B)
            if len(E) < nb + len(marks):
                continue
            ok, offs = True, []
            for i in range(nb):
                if E[i] is None or B[i] is None:
                    # base veio de raster (letra redonda): confiar no glifo-base
                    if E[i] is None and B[i] is not None:
                        offs.append(None)
                        continue
                    ok = False
                    break
                per = []
                for mi in range(len(MASTERS)):
                    o = offset(B[i][mi], E[i][mi])
                    if o is None or o[1] > 1e-3 or float(np.abs(o[0]).max()) > 1e-3:
                        ok = False
                        break
                    per.append(o)
                if not ok:
                    break
                offs.append(max(e for _, e in per))
            if ok:
                found = (bc, nb, offs)
                break
        if not found:
            row["status"] = "base_nao_confere"
            res[cp] = row
            continue
        bc, nb, offs = found
        row["base"] = bc
        row["base_err"] = [o for o in offs if o is not None]
        row["base_from_skeleton"] = any(o is None for o in offs)
        # marcas (cada marca pode ter vários elementos, ex.: trema = 2 pontos)
        idx = nb
        for mc in marks:
            M = load(style, mc)
            nm = len(M) if M else 0
            ok = M is not None and idx + nm <= len(E) and all(E[idx + j] is not None and M[j] is not None for j in range(nm))
            per = []
            if ok:
                for j in range(nm):
                    per.append([offset(M[j][mi], E[idx + j][mi]) for mi in range(len(MASTERS))])
                ok = all(o is not None for pj in per for o in pj)
            if not ok:
                row["status"] = "marca_nao_confere"
                row["marks"].append(dict(cp=mc, ok=False, n=nm))
                idx += max(nm, 1)
                continue
            # o deslocamento deve ser o mesmo em todos os elementos da marca
            offs = [[pj[mi][0] for pj in per] for mi in range(len(MASTERS))]
            spread = max(float(np.abs(np.array(o) - o[0]).max()) for o in offs)
            row["marks"].append(dict(cp=mc, ok=True, n=nm, off=[[float(o[0][0]), float(o[0][1])] for o in offs],
                                     err=max(max(e for _, e in pj) for pj in per), spread=spread))
            idx += nm
        nm_total = sum(m.get("n", 1) for m in row["marks"])
        if len(E) != nb + nm_total:
            row["status"] = "elementos_extras"
            row["extra"] = len(E) - nb - nm_total
        res[cp] = row
    return res


def main():
    for style in ("redonda", "italico"):
        r = analyse(style)
        (ROOT / f"build/composites_{style}.json").write_text(json.dumps(r))
        from collections import Counter
        print(style, len(r), Counter(x["status"] for x in r.values()))
        worst = max((m["err"] for x in r.values() for m in x["marks"] if m.get("ok")), default=0)
        wb = max((max(x["base_err"], default=0) for x in r.values() if x["base"] is not None), default=0)
        print("  erro máx marca", worst, "erro máx base", wb)
        for cp, x in r.items():
            if x["status"] != "ok":
                print("  ", f"U+{cp:04X}", chr(cp), x["status"], x.get("why", ""), x["n_elems"], [f"{m['cp']:04X}" for m in x["marks"]])


if __name__ == "__main__":
    main()
