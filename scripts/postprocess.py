#!/usr/bin/env python3
"""Ajustes pós-compilação das fontes variáveis em fonts/variable (idempotente).

- tabela `meta`: dlng (design languages) e slng (supported languages) = Latn, como o Google Fonts verifica.
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont, newTable

ROOT = Path(__file__).resolve().parent.parent


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "fonts" / "variable"
    for fn in sorted(d.glob("*.ttf")):
        f = TTFont(fn)
        meta = newTable("meta")
        meta.data = {"dlng": "Latn", "slng": "Latn"}
        f["meta"] = meta
        f.save(fn)
        print("meta:", fn.name)


if __name__ == "__main__":
    sys.exit(main())
