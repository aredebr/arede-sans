"""Bancada de provas: monta uma página HTML com fontes por arquivo e a fotografa no Chrome (headless).

Mesmos textos, tamanhos, pesos e condições de renderização para qualquer conjunto de fontes; as fontes de
referência (Source Serif 4, Source Sans 3, Manrope) ficam fora do Git, em build/refs.
"""
import html
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class Face:
    """Uma família de arquivo único (romano) e, opcionalmente, o itálico do mesmo conjunto."""

    def __init__(self, key, label, roman, italic=None, opsz=None, wght_range=(100, 900)):
        self.key, self.label, self.roman, self.italic = key, label, roman, italic
        self.opsz = opsz
        self.wr = wght_range

    def css(self):
        out = []
        for style, path in (("normal", self.roman), ("italic", self.italic)):
            if path:
                out.append("@font-face{font-family:'%s';font-style:%s;font-weight:%d %d;src:url(data:font/woff2;base64,%s) format('woff2')}" % (
                    self.key, style, self.wr[0], self.wr[1], woff2_b64(path)))
        return "\n".join(out)

    def style(self, size=None, weight=400, italic=False, extra=""):
        s = "font-family:%s,serif;font-weight:%s;" % (self.key, weight)
        if italic:
            s += "font-style:italic;"
        if size:
            s += "font-size:%spx;" % size
        if self.opsz is not None:
            s += "font-variation-settings:&quot;opsz&quot; %s;" % self.opsz
        return s + extra


_CACHE = {}


def woff2_b64(path):
    """WOFF2 (base64) do arquivo, com cache em memória e em disco (build/provas/cache)."""
    import base64
    import hashlib
    from fontTools.ttLib import TTFont
    path = Path(path).resolve()
    key = (str(path), path.stat().st_mtime_ns)
    if key in _CACHE:
        return _CACHE[key]
    cdir = ROOT / "build" / "provas" / "cache"
    cdir.mkdir(parents=True, exist_ok=True)
    out = cdir / (hashlib.sha1(repr(key).encode()).hexdigest()[:16] + ".woff2")
    if not out.exists():
        f = TTFont(str(path))
        f.flavor = "woff2"
        f.save(str(out))
    b = base64.b64encode(out.read_bytes()).decode()
    _CACHE[key] = b
    return b


def page(faces, body, width=1200, bg="#fff", fg="#1a0b2e", extra_css=""):
    css = "\n".join(f.css() for f in faces)
    return ("<!doctype html><html lang='pt-BR'><meta charset='utf-8'><style>%s\n"
            "html,body{margin:0;background:%s;color:%s}body{width:%spx;padding:0}"
            "*{box-sizing:border-box;-webkit-font-smoothing:auto;text-rendering:auto}"
            ".lab{font:11px/1.2 -apple-system,Helvetica,Arial,sans-serif;color:#777;letter-spacing:.02em}"
            "%s</style><body>%s</body></html>") % (css, bg, fg, width, extra_css, body)


def shot(html_text, png, width=1200, height=900, dpr=1, name="prova"):
    """Grava o HTML e fotografa. A altura é a da janela (use fullpage via height grande e recorte depois)."""
    d = ROOT / "build" / "provas"
    d.mkdir(parents=True, exist_ok=True)
    hp = d / (name + ".html")
    hp.write_text(html_text, encoding="utf-8")
    png = Path(png)
    png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
           "--allow-file-access-from-files", "--disable-web-security", "--user-data-dir=%s" % (ROOT / "build" / "chrome-profile"),
           "--force-device-scale-factor=%s" % dpr, "--window-size=%d,%d" % (width, height), "--virtual-time-budget=6000",
           "--screenshot=%s" % png, hp.resolve().as_uri()]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=120)
    return png


def esc(t):
    return html.escape(t, quote=False)
