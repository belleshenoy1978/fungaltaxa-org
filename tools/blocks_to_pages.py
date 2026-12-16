"""One-time: source/blocks/*.html -> data/pages/*.html (prose with h2 headings). Hand-edited afterwards."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in os.listdir(os.path.join(ROOT, "source", "blocks")):
    blocks = open(os.path.join(ROOT, "source", "blocks", f), encoding="utf-8").read().split("\n<!-- block -->\n")
    body = blocks[1:-2]  # drop title block, social icons, footer
    h = "\n".join(body)
    h = re.sub(r"<li><p>(.*?)</p></li>", r"<li>\1</li>", h)
    h = re.sub(r"<p><b>([^<]{2,80}?)\s*(?:<br>\s*</b>|</b>\s*<br>)", r"\n<h2>\1</h2>\n<p>", h)
    h = re.sub(r"<p><b>([^<]{2,80}?)\s*</b></p>", r"\n<h2>\1</h2>\n", h)
    h = re.sub(r"<p>\s*</p>|<br>\s*(?=</p>)", "", h)
    h = re.sub(r"</p>\s*<p>", "</p>\n<p>", h)
    h = re.sub(r"</(p|ul|ol|h2)>(?=<)", r"</\1>\n", h)
    h = re.sub(r"\n{2,}", "\n", h).replace("&nbsp;", " ").strip() + "\n"
    open(os.path.join(ROOT, "data", "pages", f), "w", encoding="utf-8", newline="\n").write(h)
    print(f, len(h))
