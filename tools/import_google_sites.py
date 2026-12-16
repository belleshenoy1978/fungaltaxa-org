"""One-time import: Google Sites HTML (source/raw/*.html) -> clean blocks (source/blocks/*.html).
Keeps p/h1-h4/ul/ol/li/br/a/b/i; bold/italic taken from span styles; Google redirect links unwrapped."""
import html, os, re, sys, urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = {"p", "h1", "h2", "h3", "h4", "ul", "ol", "li", "br", "a"}


def real_href(h):
    if h.startswith("https://www.google.com/url?"):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(h).query)
        return q.get("q", [h])[0]
    return h


class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.depth = 0; s.blocks = []; s.cur = None; s.stack = []

    def handle_starttag(s, t, a):
        a = dict(a)
        if s.cur is None:
            if t == "div" and "tyJCtd" in (a.get("class") or ""):
                s.cur = []; s.depth = 1
            return
        if t == "div": s.depth += 1
        close = ""
        if t in KEEP:
            if t == "a":
                s.cur.append('<a href="%s">' % html.escape(real_href(a.get("href", "")), True))
            elif t != "br":
                s.cur.append("<%s>" % t)
            else:
                s.cur.append("<br>")
        elif t == "span":
            st = a.get("style") or ""
            o = ""
            if "font-weight: 700" in st: o += "<b>"; close = "</b>" + close
            if "font-style: italic" in st: o += "<i>"; close = "</i>" + close
            s.cur.append(o)
        if t not in ("br", "img", "meta", "input"):
            s.stack.append((t, close))

    def handle_endtag(s, t):
        if s.cur is None: return
        if t == "div":
            s.depth -= 1
            if s.depth == 0:
                s.blocks.append("".join(s.cur)); s.cur = None; s.stack = []
                return
        while s.stack:
            tag, close = s.stack.pop()
            if tag == "span": s.cur.append(close)
            elif tag in KEEP and tag != "br": s.cur.append("</%s>" % tag)
            if tag == t: break

    def handle_data(s, d):
        if s.cur is not None: s.cur.append(html.escape(d, False))


def tidy(x):
    x = re.sub(r"</b><b>|</i><i>", "", x)
    x = re.sub(r"<(b|i)>(\s*)</\1>", r"\2", x)
    x = re.sub(r"<p>\s*</p>", "", x)
    return x.strip()


os.makedirs(os.path.join(ROOT, "source", "blocks"), exist_ok=True)
for f in sorted(os.listdir(os.path.join(ROOT, "source", "raw"))):
    p = P(); p.feed(open(os.path.join(ROOT, "source", "raw", f), encoding="utf-8").read())
    out = "\n<!-- block -->\n".join(tidy(b) for b in p.blocks if tidy(b))
    open(os.path.join(ROOT, "source", "blocks", f), "w", encoding="utf-8").write(out)
    print(f, len(p.blocks))
