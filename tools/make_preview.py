"""Copy site/ to preview/ with relative links (for a private preview link hosted outside GitHub Pages)."""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "site"), os.path.join(ROOT, "preview")
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT)
SKIP = {"404.html", "about-fungal-taxa/index.html"}
for dp, _, fs in os.walk(OUT):
    for f in fs:
        p = os.path.join(dp, f); rel = os.path.relpath(p, OUT).replace("\\", "/")
        if rel in SKIP: os.remove(p); continue
        if not f.endswith(".html"): continue
        up = "../" * rel.count("/")
        h = open(p, encoding="utf-8").read()
        def fix(m):
            attr, path, rest = m.group(1), m.group(2), m.group(3)
            path = path.split("?")[0]
            if path == "/": path = "/index.html"
            elif not os.path.splitext(path)[1]: path += ".html"
            return f'{attr}="{up}{path.lstrip("/")}{rest}"'
        h = re.sub(r'(href|src)="(/[^"#]*?)((?:#[^"]*)?)"', fix, h)
        h = h.replace("<title>", '<title>', 1)
        if rel == "index.html":
            h = h.replace("</title>", '</title>\n<meta name="claude:search" content="Preview of the new website for the journal Fungal Taxa: Systematics and Evolution. A journal home page with mission, reasons to publish, editorial board, author guidelines and contact pages. Brown and green colours from the journal logo, in the style of an academic journal site.">', 1)
        open(p, "w", encoding="utf-8", newline="\n").write(h)
print("ok")
