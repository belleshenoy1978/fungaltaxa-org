"""Build www.fungaltaxa.org (static site) into site/.

Every Google Sites path keeps working: /home, /about-fungal-taxa/<page>, /editorial-board, /articles, /contact-us.
Pages are written as <path>.html so GitHub Pages serves them without a redirect.
Text comes from data/pages/*.html (imported from the Google Site) and the BOARD list below.
"""
import datetime, hashlib, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
BASE = "https://www.fungaltaxa.org"
NAME = "Fungal Taxa: Systematics & Evolution"
SHORT = "Fungal Taxa"
EMAIL = "connect.fungaltaxa@gmail.com"
PUB_EMAIL = "research@yenepoya.edu.in"
PUBLISHER = ('<a href="https://yenepoya.res.in/">Yenepoya Research Centre</a>, '
             '<a href="https://www.yenepoya.edu.in/">Yenepoya (Deemed to be University)</a>, '
             'University Road, Deralakatte, Mangalore - 575018, Karnataka, India')
FACEBOOK = "https://www.facebook.com/profile.php?id=61574351113089"
YOUTUBE = "https://www.youtube.com/@FungalTaxaSystematicsEvolution"
SUBMIT = "mailto:%s?subject=Manuscript%%20submission" % EMAIL
esc = html.escape

ABOUT = [
    ("journal-information", "Journal Information", "Vision, scope, policies and publisher of Fungal Taxa: Systematics and Evolution."),
    ("editorial-processes", "Editorial Processes", "How manuscripts are submitted, reviewed and published."),
    ("ethical-standards", "Ethical Standards", "Our commitment to publication ethics, following COPE."),
    ("author-guidelines", "Author Guidelines", "Article types, formatting, structure and what to check before you submit."),
]

# Editorial board, from www.fungaltaxa.org/editorial-board (December 2026).
GS = "https://scholar.google.com/citations?user=%s&hl=en"
BOARD = [
    ("Editor-in-Chief", [
        ("Prof. Samantha Karunarathna", "Center for Yunnan Plateau Biological Resources Protection and Utilization, Qujing Normal University, P.R. China", "China", "", GS % "ddeAuA8AAAAJ", EMAIL)]),
    ("Managing Editor (Academic)", [
        ("Dr. Entaj Tarafder", "Center for Yunnan Plateau Biological Resources Protection and Utilization, Qujing Normal University, P.R. China", "China", "", GS % "qnu5cQcAAAAJ", "")]),
    ("Managing Editor (Operations)", [
        ("Dr. Belle Damodara Shenoy", "CSIR-National Institute of Oceanography, Regional Centre, Visakhapatnam, India", "India", "", GS % "B3osF1IAAAAJ", "")]),
    ("Associate Editors", [
        ("Dr. Saowaluck Tibpromma", "Center for Yunnan Plateau Biological Resources Protection and Utilization, College of Biological Resources and Food Engineering, Qujing Normal University, Qujing, Yunnan 655011 P.R. China", "China", "Taxonomy and phylogeny of microfungi", "", ""),
        ("Dr. Lam Duong", "Dept. of Microbiology & Biotechnology, Faculty of Biology, Hanoi National University of Education, 136 Xuanthuy, Caugiay, Hanoi, Vietnam", "Vietnam", "Taxonomy and phylogeny of ascomycete fungi", "", ""),
        ("Dr. Leela Maya Rizal", "CSIRO, Agriculture and Food, Biotic Interactions, Sustainable Disease Management, Crop Adaptation Laboratory 1, 2-40 Clunies Ross Street, GPO Box 1700, Canberra ACT 2601, Australia", "Australia", "Taxonomy and phylogeny of entomopathogenic fungi", "", ""),
        ("Dr. Kasun M. Thambugala", "Genetics and Molecular Biology Unit, Faculty of Applied Sciences, University of Sri Jayewardenepura, Nugegoda, Sri Lanka", "Sri Lanka", "Taxonomy and phylogeny of ascomycete fungi", "", ""),
        ("Dr. Mark Calabon", "Division of Biological Sciences, University of the Philippines Visayas, Philippines", "Philippines", "Taxonomy and phylogeny of marine fungi", "", ""),
        ("Dr. Nilam Fadmaulidha Wulandari", "Research Center for Biosystematics and Evolution, Research and Innovation National Agency, Indonesia (BRIN), Jl. Raya Bogor, KM. 46, Cibinong Science Center, Cibinong 16911-West Java, Indonesia", "Indonesia", "Taxonomy and phylogeny of micro fungi", "", ""),
        ("Dr. Jesús Pérez Moreno", "Edafología, Campus Montecillo, Colegio de Postgraduados, Carretera México-Texcoco km. 36.5, Montecillo, Texcoco 56230, Estado de México, México", "Mexico", "Taxonomy and phylogeny of mushrooms", "", ""),
        ("Dr. Changlin Zhao", "College of Forestry, Southwest Forestry University, No. 300, Baiong Road, Panlong District, Kunming, Yunnan, 650224, P. R. China", "China", "Taxonomy and phylogeny of mushrooms", "", ""),
        ("Dr. Benjarong Karbowy-Thongbai", "Julius Kühn-Institut (JKI), Bundesforschungsinstitut für Kulturpflanzen, Institut für Pflanzenschutz in Gartenbau und urbanem Grün, Messeweg 11/12, 38104 Braunschweig, Germany", "Germany", "Taxonomy and phylogeny of mushrooms", "", ""),
        ("Dr. Monika Dayarathne", "Department of Plant Science, University of Manitoba, Winnipeg, Manitoba, Canada", "Canada", "Taxonomy and phylogeny of microfungi", "", ""),
        ("Dr. Neelamanie Yapa", "Department of Biological Sciences, Rajarata University of Sri Lanka, Mihintale, Sri Lanka", "Sri Lanka", "Mycorrhizal fungi", "", ""),
    ]),
]


def ver(path):
    return hashlib.md5(open(os.path.join(ROOT, path), "rb").read()).hexdigest()[:8]


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(re.sub(r"<[^>]+>", "", t)).lower()).strip("-")


def ico(d):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">%s</svg>' % d)


HYPHAE = '''<div class="hero-bg" aria-hidden="true"><svg viewBox="0 0 1200 500" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round">
  <path d="M-20 420C120 380 180 300 300 310s200 90 320 40 160-170 300-160 210 90 300 60"/><path d="M300 310c-20-60 10-120 70-150M620 350c30 50 100 70 170 60M920 190c10-60 60-100 120-110"/>
  <path d="M-20 300c90 10 150-30 200-90s130-80 210-50M780 410c60-30 120-20 170 20s120 50 270 10"/><path d="M370 160c40-20 60-60 50-110M180 210c-10-50 10-100 50-130M1040 80c40 10 90 0 130-30"/>
  <path d="M500 380c-20 40-10 90 30 120M620 350c-60-10-110 20-150 70M140 400c40 20 60 60 50 100"/></g>
  <g fill="currentColor"><circle cx="300" cy="310" r="3"/><circle cx="620" cy="350" r="3"/><circle cx="920" cy="190" r="3"/><circle cx="370" cy="160" r="2.5"/><circle cx="180" cy="210" r="2.5"/><circle cx="780" cy="410" r="2.5"/><circle cx="1040" cy="80" r="2.5"/></g></svg></div>'''


def head(title, desc, path, body_class="", extra=""):
    url = BASE + (path if path != "/" else "/")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(NAME)}">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(NAME)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#4d2914">
<link rel="icon" href="/assets/favicon-64.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Inter:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={ver('assets/style.css')}">
{extra}</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
'''


def nav(cur):
    def a(href, label, key):
        on = ' class="on" aria-current="page"' if key == cur else ""
        return f'<li><a href="{href}"{on}>{label}</a></li>'
    sub = "".join(f'<li><a href="/about-fungal-taxa/{s}">{t}</a></li>' for s, t, _ in ABOUT)
    return f'''<header class="site-head"><div class="wrap">
  <a class="brand" href="/" aria-label="{SHORT} home"><img class="mark" src="/assets/logo-192.png" alt="" width="54" height="54"><span class="brand-text"><span class="brand-name">Fungal Taxa</span><span class="brand-sub">Systematics &amp; Evolution</span></span></a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span><span class="sr">Menu</span></button>
  <nav id="nav" aria-label="Main"><ul>{a("/", "Home", "home")}<li class="has-sub"><button type="button" aria-expanded="false">About<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5"/></svg></button><ul class="sub">{sub}</ul></li>{a("/articles", "Articles", "articles")}{a("/editorial-board", "Editorial Board", "board")}{a("/contact-us", "Contact", "contact")}</ul>
    <a class="top-submit nav-submit" href="{SUBMIT}">Submit</a>
  </nav>
</div></header>
<main id="main">
'''


FB = '<svg viewBox="0 0 24 24"><path d="M14 8h3V4h-3c-2.8 0-4 1.7-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.3.2-.5.5-.5z"/></svg>'
YT = '<svg viewBox="0 0 24 24"><path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8zM10 15V9l5.2 3z"/></svg>'


def foot():
    return f'''
</main>
<footer class="site-foot">
  <div class="wrap foot-grid">
    <div>
      <a class="brand brand-foot" href="/"><img class="mark" src="/assets/logo-192.png" alt="" width="54" height="54"><span class="brand-text"><span class="brand-name">Fungal Taxa</span><span class="brand-sub">Systematics &amp; Evolution</span></span></a>
      <p class="foot-pub">Published by {PUBLISHER}. Publisher email: <a href="mailto:{PUB_EMAIL}">{PUB_EMAIL}</a></p>
    </div>
    <div><h2>Journal</h2><ul>
      <li><a href="/about-fungal-taxa/journal-information">Journal information</a></li>
      <li><a href="/editorial-board">Editorial board</a></li>
      <li><a href="/about-fungal-taxa/editorial-processes">Editorial processes</a></li>
      <li><a href="/about-fungal-taxa/ethical-standards">Ethical standards</a></li></ul></div>
    <div><h2>For authors</h2><ul>
      <li><a href="/about-fungal-taxa/author-guidelines">Author guidelines</a></li>
      <li><a href="{SUBMIT}">Submit a manuscript</a></li>
      <li><a href="/articles">Articles</a></li></ul></div>
    <div><h2>Connect</h2><ul>
      <li><a href="/contact-us">Contact the editorial office</a></li>
      <li><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul>
      <div class="social">
        <a href="{FACEBOOK}" aria-label="Facebook">{FB}</a>
        <a href="{YOUTUBE}" aria-label="YouTube">{YT}</a>
      </div>
    </div>
  </div>
  <div class="wrap foot-base">
    <span>Copyright © {datetime.date.today().year} {esc(NAME)}. Articles are published under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</span>
    <span>Diamond open access · No fees to publish or to read</span>
    <a class="to-top" href="#main">Back to top <span aria-hidden="true">↑</span></a>
  </div>
</footer>
<script src="/assets/site.js?v={ver('assets/site.js')}" defer></script>
</body>
</html>
'''


def page_head(crumbs, title, lede, subnav=""):
    c = '<a href="/">Home</a>' + "".join(
        (f'<span>/</span><a href="{h}">{t}</a>' if h else f"<span>/</span><span>{t}</span>") for t, h in crumbs)
    return f'''
<div class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb">{c}</nav>
  <h1>{title}</h1><p class="lede">{lede}</p>
  {subnav}
</div></div>
'''


def prose_with_toc(body):
    toc = []

    def add_id(m):
        t = m.group(1); i = slug(t); toc.append((i, t))
        return f'<h2 id="{i}">{t}</h2>'
    body = re.sub(r"<h2>(.*?)</h2>", add_id, body)
    # "<p><b>Label</b>: text" -> labelled paragraph (soft box style from MycoAsia)
    body = re.sub(r"<p><b>([^<]{2,60})</b>\s*:\s*", r'<p class="lbl"><b>\1</b> ', body)
    if len(toc) < 3:
        return f'<div class="wrap prose-grid"><div class="prose">\n{body}</div></div>\n'
    items = "".join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", t)}</a></li>' for i, t in toc)
    return (f'<div class="wrap prose-grid has-toc"><div class="prose">\n{body}</div>'
            f'<aside class="prose-toc"><div class="side-card"><h3>On this page</h3><ul class="toc">{items}</ul></div></aside></div>\n')


def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8", newline="\n").write(text)


def read_page(name):
    return open(os.path.join(ROOT, "data", "pages", name + ".html"), encoding="utf-8").read()


# ---------------- pages ----------------

def build_home():
    why = [
        ("Diamond open access", "No APCs, no subscriptions. Every article is free to publish and free to read.",
         '<path d="M6 4h12l3 5-9 11L3 9z M3 9h18 M9 4l3 16 3-16"/>'),
        ("Author rights", "Authors retain full copyright and can freely share and reuse their work.",
         '<circle cx="12" cy="12" r="9"/><path d="M15 9.5a3.5 3.5 0 1 0 0 5"/>'),
        ("Rigorous, expert peer review", "Our Editorial Board includes specialists across fungal systematics, ensuring high-quality and fair evaluations.",
         '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>'),
        ("Continuous publication", "Articles appear online as soon as they are ready: fast, visible, and citable.",
         '<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>'),
        ("Taxonomic reach", "Each new taxon is registered with MycoBank, ensuring international recognition and accessibility.",
         '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5M8 11h6M11 8v6"/>'),
        ("Integrative systematics", "Morphology, molecular phylogenetics, genomics and ecology, from terrestrial, freshwater and marine ecosystems.",
         '<path d="M7 3c0 6 10 6 10 12s-10 3-10 6M17 3c0 6-10 6-10 12s10 3 10 6M8 7h8M8 17h8"/>'),
    ]
    cards = "".join(
        f'<div class="why"><span class="why-num" aria-hidden="true">{i:02d}</span><span class="why-ico">{ico(d)}</span><h3>{t}</h3><p>{p}</p></div>'
        for i, (t, p, d) in enumerate(why, 1))
    scope = ["Taxonomy &amp; nomenclature", "Phylogenetic &amp; evolutionary studies", "Monographs &amp; revisions",
             "Species descriptions", "Integrative approaches", "Terrestrial, freshwater &amp; marine fungi",
             "Fungus-like organisms", "History &amp; concepts of systematics"]
    ld = {"@context": "https://schema.org", "@type": "Periodical", "name": "Fungal Taxa: Systematics and Evolution",
          "url": BASE + "/", "inLanguage": "en", "isAccessibleForFree": True, "email": EMAIL,
          "license": "https://creativecommons.org/licenses/by/4.0/",
          "publisher": {"@type": "Organization", "name": "Yenepoya Research Centre, Yenepoya (Deemed to be University)", "url": "https://yenepoya.res.in/"},
          "sameAs": [FACEBOOK, YOUTUBE]}
    extra = '<script type="application/ld+json">%s</script>\n' % json.dumps(ld, ensure_ascii=False)
    title = "Fungal Taxa: Systematics & Evolution – a diamond open-access journal"
    desc = ("Fungal Taxa: Systematics and Evolution is an international, peer-reviewed, diamond open-access journal of fungal "
            "taxonomy, systematics and evolutionary biology. Free to publish and free to read.")
    h = head(title, desc, "/", "home", extra) + nav("home") + f'''
<section class="hero">
  {HYPHAE}
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1>Fungal Taxa: Systematics &amp; Evolution</h1>
      <p class="hero-issn">Diamond open access · Established 2025</p>
      <p class="lede">A diamond open-access journal dedicated to the diversity, taxonomy, and evolutionary biology of fungi and fungus-like organisms: a trusted international platform for work that bridges classical and molecular systematics, highlighting fungi across terrestrial, freshwater, and marine ecosystems.</p>
      <div class="cta-row"><a class="btn btn-primary" href="{SUBMIT}">Submit a manuscript</a><a class="btn btn-ghost" href="/about-fungal-taxa/author-guidelines">Author guidelines</a></div>
    </div>
    <div class="hero-logo"><img src="/assets/logo-full.webp" alt="Fungal Taxa: Systematics &amp; Evolution logo" width="755" height="415"></div>
  </div>
</section>

<section class="stats"><div class="wrap stats-grid">
  <div><strong>₹0 / $0</strong><span>to publish or to read</span></div>
  <div><strong>CC BY 4.0</strong><span>authors keep copyright</span></div>
  <div><strong>{sum(len(p) for _, p in BOARD)}</strong><span>editors in {len({x[2] for _, p in BOARD for x in p})} countries</span></div>
  <div><strong>MycoBank</strong><span>every new taxon registered</span></div>
</div></section>

<section class="section"><div class="wrap scope-grid">
  <div>
    <p class="eyebrow">Our mission</p>
    <h2 class="h-big">Rigorous, well-documented research that illuminates fungal lineages.</h2>
    <p><i>Fungal Taxa: Systematics and Evolution</i> is an international, online, peer-reviewed journal committed to advancing fungal taxonomy and evolutionary studies. Our scope includes species descriptions, taxonomic revisions, phylogenetics, nomenclature, monographs, and integrative approaches that combine morphology, genomics, and ecology. We publish original research articles, monographs, and revisions. Review articles are considered by invitation.</p>
    <a class="arrow-link" href="/about-fungal-taxa/journal-information">Journal information <span aria-hidden="true">→</span></a>
  </div>
  <ul class="scope-list">{"".join(f"<li>{s}</li>" for s in scope)}</ul>
</div></section>

<section class="section section-tint"><div class="wrap">
  <div class="section-head why-head"><div><p class="eyebrow">For authors</p><h2>Why publish with us?</h2></div><p class="why-intro">A journal run by fungal systematists, for fungal systematists: no fees, no paywalls, and careful editing from submission to publication.</p></div>
  <div class="why-grid">{cards}</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="section-head"><h2>Articles</h2><a class="arrow-link" href="/articles">Articles page <span aria-hidden="true">→</span></a></div>
  <div class="soon-card"><p class="eyebrow">Year 2027</p><h3>First articles coming soon</h3><p>We invite high-quality contributions in fungal taxonomy, systematics, and evolutionary biology. Join us in shaping a journal dedicated to the careful documentation and deeper understanding of fungal diversity worldwide.</p><a class="btn btn-primary" href="{SUBMIT}">Submit your manuscript</a></div>
</div></section>

<section class="section section-tint section-lead"><div class="wrap lead-grid">
  <div>
    <p class="eyebrow">Editorial leadership</p>
    <h2>Led by working mycologists</h2>
    <p>The journal is led by Editor-in-Chief <a href="{GS % "ddeAuA8AAAAJ"}">Prof. Samantha C. Karunarathna</a> (Qujing Normal University, China) with an international board of associate editors. For inquiries: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <a class="btn btn-primary" href="/editorial-board">Meet the editorial board</a>
  </div>
  <div class="index-box">
    <p class="eyebrow">Publisher</p>
    <p class="pub-box">Published by {PUBLISHER}.</p>
    <p class="pub-box">Publisher email: <a href="mailto:{PUB_EMAIL}">{PUB_EMAIL}</a></p>
  </div>
</div></section>
''' + foot()
    write("index.html", h)
    write("home.html", h.replace(f'<link rel="canonical" href="{BASE}/">', f'<link rel="canonical" href="{BASE}/">'))


def build_about():
    for s, t, lede in ABOUT:
        sub = '<nav class="subnav" aria-label="About the journal">' + "".join(
            f'<a href="/about-fungal-taxa/{s2}"{" aria-current=\"page\"" if s2 == s else ""}>{t2}</a>' for s2, t2, _ in ABOUT) + "</nav>"
        h = (head(f"{t} | {NAME}", lede, f"/about-fungal-taxa/{s}") + nav("about")
             + page_head([("About", "/about-fungal-taxa/journal-information"), (t, None)], t, lede, sub)
             + prose_with_toc(read_page("about-fungal-taxa--" + s)) + foot())
        write(f"about-fungal-taxa/{s}.html", h)
    # /about-fungal-taxa had no page on Google Sites: send visitors to the first one
    write("about-fungal-taxa/index.html", redirect("/about-fungal-taxa/journal-information"))


def redirect(to):
    return (f'<!doctype html><meta charset="utf-8"><title>Redirecting…</title><link rel="canonical" href="{BASE}{to}">'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={to}">'
            f'<p><a href="{to}">Continue</a></p>\n')


def initials(n):
    parts = [p for p in re.sub(r"^(Prof|Dr)\.\s*", "", n).split() if p[0].isupper() and not p.endswith(".")]
    return (parts[0][0] + parts[-1][0]) if len(parts) > 1 else parts[0][:2]


def build_board():
    out, k = [], 0
    for role, people in BOARD:
        lis = []
        for name, aff, country, area, url, mail in people:
            k += 1
            nm = f'<a href="{esc(url)}" rel="noopener">{esc(name)}</a>' if url else esc(name)
            meta = f'<span class="p-country">{esc(country)}</span>'
            if url:
                meta += f'<a class="p-src" href="{esc(url)}" rel="noopener" aria-label="Google Scholar: {esc(name)}">Google Scholar<span aria-hidden="true"> ↗</span></a>'
            extra = f'<p class="p-area">Expertise: {esc(area)}</p>' if area else ""
            if mail:
                extra += f'<p class="p-area">Email: <a href="mailto:{mail}">{mail}</a></p>'
            hay = " ".join([name, aff, country, area, role]).lower()
            lis.append(f'<li class="person" data-hay="{esc(hay)}"><span class="avatar av{(k % 5) + 1}" aria-hidden="true">{initials(name)}</span>'
                       f'<div><p class="p-name">{nm}</p><p class="p-aff">{esc(aff)}</p>{extra}<p class="p-meta">{meta}</p></div></li>')
        lead = role != "Associate Editors"
        out.append(f'<div class="board-group{" lead-group" if lead else ""}"><h2>{role}</h2><ul class="people{" lead" if lead else ""}">{"".join(lis)}</ul></div>')
    n = sum(len(p) for _, p in BOARD); nc = len({x[2] for _, p in BOARD for x in p})
    tools = f'''<ul class="board-stats"><li><b>{n}</b> editors</li><li><b>{nc}</b> countries</li></ul>
  <div class="board-tools"><label class="search-big"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="9" cy="9" r="6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M13.5 13.5L18 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><input id="board-q" type="search" placeholder="Find an editor by name, institution, country or expertise" aria-label="Find an editor" autocomplete="off"></label></div>
  <p class="board-count" aria-live="polite"></p>'''
    lede = "An international team of fungal systematists who handle manuscripts and guide the journal."
    h = (head(f"Editorial Board | {NAME}", lede, "/editorial-board") + nav("board")
         + page_head([("Editorial Board", None)], "Editorial Board", lede, tools)
         + '<div class="wrap board">' + "".join(out) + '<p class="board-empty" hidden>No editor matches that search.</p></div>\n' + foot())
    write("editorial-board.html", h)


def build_articles():
    lede = "Every article will be free to read, under CC BY 4.0."
    body = f'''<div class="wrap prose-grid"><div class="prose">
<h2 id="y2027">Year 2027</h2>
<div class="soon-card"><h3>Coming soon!</h3><p>The first articles of <i>Fungal Taxa: Systematics and Evolution</i> will appear here as soon as they are published. Articles are published online on a rolling basis.</p><p>Submit your manuscript to <a href="mailto:{EMAIL}">{EMAIL}</a>. Please read the <a href="/about-fungal-taxa/author-guidelines">Author Guidelines</a> first.</p></div>
</div></div>
'''
    h = head(f"Articles | {NAME}", "Articles published in Fungal Taxa: Systematics and Evolution.", "/articles") + nav("articles") \
        + page_head([("Articles", None)], "Articles", lede) + body + foot()
    write("articles.html", h)


def build_contact():
    lede = "We welcome inquiries from authors, reviewers, and readers."
    h = (head(f"Contact Us | {NAME}", "Contact the editorial office of Fungal Taxa: Systematics and Evolution.", "/contact-us") + nav("contact")
         + page_head([("Contact Us", None)], "Contact Us", lede) + prose_with_toc(read_page("contact-us")) + foot())
    write("contact-us.html", h)


def build_404():
    h = head(f"Page not found | {NAME}", "Page not found.", "/404") + nav("") + page_head(
        [("Page not found", None)], "Page not found", "The page you asked for is not here.") + \
        '<div class="wrap prose-grid"><div class="prose"><p>Try the <a href="/">home page</a>, the <a href="/articles">articles</a> or <a href="/contact-us">contact us</a>.</p></div></div>\n' + foot()
    write("404.html", h.replace('content="index, follow, max-image-preview:large"', 'content="noindex"'))


def build_meta():
    paths = ["/", "/articles", "/editorial-board", "/contact-us"] + [f"/about-fungal-taxa/{s}" for s, _, _ in ABOUT]
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{BASE}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in paths) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    cd = os.path.join(ROOT, "CUSTOM_DOMAIN")
    if os.path.exists(cd):
        write("CNAME", open(cd).read().strip() + "\n")


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    shutil.copy(os.path.join(ROOT, "assets", "favicon.ico"), os.path.join(OUT, "favicon.ico"))
    build_home(); build_about(); build_board(); build_articles(); build_contact(); build_404(); build_meta()
    write(".nojekyll", "")
    print("built", sum(len(f) for _, _, f in os.walk(OUT)), "files into site/")


if __name__ == "__main__":
    main()
