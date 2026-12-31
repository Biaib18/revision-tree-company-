"""Rebuild the static website from source. Requires Python 3.9+ only."""
import hashlib
import html
import json
import os
import re
from pathlib import Path
from src.content import services, areas, guides
from src.projects import examples

root = Path(__file__).resolve().parent
out = root / "public"
base = "https://revisiontreecompany.com/"
google_proof = os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip()
if google_proof and not re.fullmatch(r"[A-Za-z0-9_-]{10,256}", google_proof):
    raise ValueError("Use the content value from Google's HTML verification tag")
contact = os.environ.get("ESTIMATE_ENDPOINT", "")
if contact and not re.fullmatch(r"https://script\.google\.com/macros/s/[A-Za-z0-9_-]{20,}/exec", contact):
    raise ValueError("Expected a public Apps Script web app /exec URL")
esc = html.escape
phone = 'tel:+15053010830'
company = "Revision Tree Company"
legal_name = "SHMURDAA LLC"
identity = f"{legal_name} d/b/a {company}"
review_endpoint = os.getenv("REVIEW_ENDPOINT", "").strip()
notices = {
    "estimate-terms": ("Estimate terms", "terms.html",
        f"Free estimates, job approval, site access, emergency rates and cancellation information for customers of {identity}."),
    "privacy": ("Privacy policy", "privacy.html",
        f"How {identity} handles job inquiries, contact details, reviews and photos, and how to request a correction or removal.")
}
locations = ["Albuquerque", "Four Hills", "Rio Rancho", "Bernalillo", "Tijeras", "Edgewood", "Santa Fe"]
pages = {**services, **areas, **guides}
guide_services = {
    "when-to-trim-trees": "tree-trimming",
    "albuquerque-green-waste": "yard-cleanup",
}
assert set(guides) == set(guide_services)
catalog = json.loads((root / "src/permissions.json").read_text(encoding="utf-8"))
business = {"@type":"LocalBusiness", "@id":base+"#business", "name":company,
            "legalName":legal_name, "alternateName":identity, "telephone":"+15053010830", "email":"fbm.robert@gmail.com", "url":base,
            "logo":base+"pine.svg", "image":base+"sandia.webp",
            "areaServed":[place+", NM" for place in locations]}
cleared_photos = {Path(photo['file']).stem:photo for job in catalog['projects']
                  if job['cleared'] for photo in job['photos']}

def social_photo(slug):
    if slug in examples:
        key, _, _, w, h, *_ = examples[slug]
    elif slug in ("yard-cleanup", "junk-removal"):
        key, w, h = "shed-before", 668, 890
    else:
        return "sandia.webp", 2172, 724, "Illustration of the Sandia Mountains at sunset, framed by pine trees"
    photo = cleared_photos[key]
    return photo["file"], w, h, photo["alt"]

def read(file):
    return (root / "src" / file).read_text(encoding="utf-8").strip().replace("{{identity}}", esc(identity))

# Keep the header, browser icon and downloadable artwork on the same vector mark.
def build_brand():
    mark = read("mark.svg")
    lettering = read("wordmark.svg")
    reverse = mark.replace("#ffcf81", "#461321").replace("#571a29", "#ffcf81")
    for name, width, artwork in (("pine.svg", 64, mark),
                                 ("footer-logo.svg", 258, reverse + lettering.replace("#571a29", "#fffaf1")),
                                 ("revision.svg", 258, mark + "\n" + lettering)):
        (out / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 64">\n'
            f'<title>{company}</title>\n{artwork}\n</svg>\n', encoding="utf-8")

def asset(filename):
    # Version the small files shared by all pages so returning visitors can cache them safely.
    version = hashlib.sha256((out / filename).read_bytes()).hexdigest()[:12]
    return f"/{filename}?v={version}"

def page_url(slug):
    return base + (slug + "/" if slug else "")

def service(slug):
    return {"@type":"Service", "@id":page_url(slug)+"#service",
            "name":pages[slug][0], "serviceType":pages[slug][0], "url":page_url(slug),
            "description":pages[slug][2], "areaServed":business["areaServed"],
            "provider":{"@id":business["@id"]}}

def metadata(slug, title, description):
    url = page_url(slug)
    page = {"@type":"WebPage", "@id":url+"#page", "url":url, "name":title,
            "description":description, "about":{"@id":business["@id"]},
            "isPartOf":{"@id":base+"#website"}, "inLanguage":"en-US"}
    photo, width, height, alt = social_photo(slug)
    page["primaryImageOfPage"] = {"@type":"ImageObject", "contentUrl":base+photo,
                                  "width":width, "height":height, "caption":alt}
    graph = [business, page, {"@type":"WebSite","@id":base+"#website","name":company,
                              "url":base,"publisher":{"@id":business["@id"]}}]
    if not slug:
        page["mainEntity"] = {"@id":business["@id"]}
        # Link the services on the home page to their own canonical pages.
        graph[0] = {**business, "hasOfferCatalog":{
            "@type":"OfferCatalog", "name":"Tree care and hauling services",
            "itemListElement":[{"@type":"Offer", "itemOffered":{"@id":page_url(key)+"#service"}}
                               for key in services]}}
    elif slug in services:
        page["mainEntity"] = {"@id":url+"#service"}
    elif slug in ("albuquerque","rio-rancho"):
        page["spatialCoverage"] = {"@type":"City", "name":areas[slug][0]+", NM"}
    elif slug == "east-mountains":
        page["spatialCoverage"] = [{"@type":"Place", "name":town+", NM"} for town in ("Tijeras","Edgewood")]
    elif slug in guides:
        page["about"] = {"@id":page_url(guide_services[slug])+"#service"}
        page["spatialCoverage"] = {"@type":"City", "name":"Albuquerque, NM"}
        if slug == "when-to-trim-trees":
            page["citation"] = "https://pubs.nmsu.edu/_h/H156/index.html"
        elif slug == "albuquerque-green-waste":
            page["citation"] = ["https://www.cabq.gov/solidwaste/green-waste",
                                "https://www.cabq.gov/solidwaste/trash-collection/trash-drop-off"]
    if slug:
        graph.append({"@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"item":base,"name":company},
            {"@type":"ListItem","position":2,"item":url,"name":title.split(" | ")[0]}]})
    if slug not in notices:
        graph.extend(service(key) for key in ([slug] if slug in services else services))
    if not slug:
        graph.append({"@type":"ImageGallery", "@id":base+"#projects", "name":"Revision Tree Company project gallery",
                      "image":[{"@type":"ImageObject","contentUrl":base+photo["file"],"caption":photo["alt"]}
                               for job in catalog["projects"] if job["cleared"] for photo in job["photos"]]})
    schema = json.dumps({"@context":"https://schema.org", "@graph":graph}, ensure_ascii=False)
    t, d = esc(title), esc(description)
    proof = f'<meta name="google-site-verification" content="{google_proof}">' if google_proof and not slug else ""
    return f'''<title>{t}</title>{proof}
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{company}">
<meta name="robots" content="max-image-preview:large">
<meta property="og:image" content="{base}{photo}">
<meta property="og:image:width" content="{width}">
<meta property="og:image:height" content="{height}">
<meta property="og:image:alt" content="{esc(alt)}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{schema}</script>'''

def request_form(job):
    markup = read("estimate.html")
    fields = submit = ""
    if contact:
        fields = '''<label>Callback number for web requests<input type="tel" name="callback" required autocomplete="tel" maxlength="24" pattern="[+0-9\\(\\) .\\-]{7,24}"></label>
<label hidden>Leave blank<input type="text" name="website" tabindex="-1" autocomplete="off"></label>'''
        submit = '<button class="btn gold" type="submit">Request a callback</button>'
    else:
        markup = markup.replace('<form ', '<form hidden ').replace('</form>', '''</form>
<noscript><p><a href="sms:+15053010830">Text Robert</a> or call <a href="tel:+15053010830">505-301-0830</a> or email <a href="mailto:fbm.robert@gmail.com">fbm.robert@gmail.com</a> with your location and the work you need.</p></noscript>''')
    markup = markup.replace("<!--CALLBACK-->", fields).replace("<!--SUBMIT-->",submit)
    markup = markup.replace("<!--ACTION-->",contact or "#request")
    return markup.replace("<option>"+job+"</option>", "<option selected>"+job+"</option>")

def links(items):
    return " ".join(f'<a href="/{k}/">{v[0]}</a>' for k,v in items.items())

def estimate_job(slug):
    if slug in guides:
        return services[guide_services[slug]][0]
    return services[slug][0] if slug in services else ""

def icon(key):
    return f'<svg aria-hidden="true"><use href="#{key}"/></svg>'

def hero(slug):
    home = not slug
    emergency = slug == "emergency-tree-service"
    job = estimate_job(slug) if not emergency else ""
    title = "Tree service in <br><em>Albuquerque</em>" if home else esc(pages[slug][1])
    intro = ("Tree removal, trimming, stump grinding, yard cleanup and junk removal in Albuquerque, Rio Rancho and the East Mountains."
             if home else esc(pages[slug][3]))
    label = "24/7 storm response" if emergency else company
    eyebrow = f'<div class="label">{label}</div>'
    if home:
        ratings = [r["rating"] for r in catalog["reviews"] if r["cleared"]]
        if ratings:
            average = sum(ratings) / len(ratings)
            stars = f'<span class="stars">{icon("star")*5}</span>' if min(ratings) == 5 else ""
            eyebrow = f'<a class="rating-link" href="#reviews">{stars}<b>{average:.1f}</b><span>{len(ratings)} customer reviews</span></a>'
    actions = f'''<a class="btn gold" href="#request" data-estimate="{job}">Get a free estimate {icon("arrow")}</a>
<a class="btn outline quick-text" href="sms:+15053010830">{icon("msg")} Text a photo</a>'''
    help_line = f'''<p class="help">{icon("time")} <a href="/emergency-tree-service/">24/7 tree emergencies</a><span>·</span><a href="{phone}">Call Robert</a></p>'''
    if emergency:
        actions = f'<a class="btn gold" href="{phone}">{icon("phone")} Call 505-301-0830</a>'
        help_line = '<p class="help">Immediate danger? Call 911 and stay clear of fallen wires.</p>'
    return f'''<section class="hero {'home' if home else 'sub'}"><div class="wrap">{eyebrow}
<h1>{title}</h1><p class="intro">{intro}</p><div class="actions">{actions}</div>
{help_line}</div></section>'''

def cleanout_photos():
    cards = []
    for project in catalog["projects"]:
        if not project["cleared"] or project.get("service") != "junk-removal" or project["kind"] != "original":
            continue
        photo, = project["photos"]
        path = photo["file"]
        preview = Path(path).stem
        cards.append(f'''<figure class="work"><a href="/{path}">
<img width="{photo['preview_width']}" height="{photo['preview_height']}" loading="lazy" decoding="async" src="/previews/{preview}.webp" alt="{esc(photo['alt'])}"></a>
<figcaption>{esc(project['title'])}</figcaption></figure>''')
    return '\n'.join(cards)

def community():
    endpoint = review_endpoint
    if endpoint and not re.fullmatch(r"https://script\.google\.com/macros/s/[A-Za-z0-9_-]{20,}/exec",endpoint):
        raise ValueError("Expected a published reviews /exec URL")
    data = catalog
    photos, reviews=[], []
    for item in data['projects']:
        kind=item['kind']
        if not item.get('cleared') or kind not in ('pair','original','field'):
            raise ValueError('Review photo clearance')
        if len(item['photos']) != (2 if kind=='pair' else 1):
            raise ValueError('Incomplete comparison')
        title=esc(item['title'])
        images=[]
        for pos, photo in enumerate(item['photos']):
            path=photo['file']
            if not re.fullmatch(r"projects/[\w-]+\.(jpg|webp|png)",path) or not (out/path).is_file():
                raise ValueError("Check approved file path")
            alt=esc(photo['alt'])
            label=('Before','After')[pos] if kind=='pair' else ''
            badge=f'<span>{label}</span>' if label else ''
            preview = "previews/" + Path(path).stem + ".webp"
            if not (out/preview).is_file():
                raise ValueError("Generate approved previews with sh operations/previews.sh")
            side = label.lower() + " " if label else ""
            images.append(f'<a class="shot" href="/{path}" aria-label="Enlarge {side}photo of {title}"'
                          f' data-preview="/{preview}" data-alt="{alt}">'
                          f'<noscript><img loading="lazy" decoding="async" src="/{preview}" alt="{alt}"></noscript>'
                          f'{badge}<i>{icon("enlarge")}</i></a>')
        group='field' if kind=='field' else 'comparison'
        if item.get('service') == 'junk-removal':
            group += ' junk-removal'
        label={'pair':'Before &amp; after','original':'Before &amp; after','field':'In the field'}[kind]
        photos.append(f'<article class="work {kind}" data-kind="{group}"><div class="frames">{"".join(images)}</div><div class="work-copy"><small>{label}</small><h3>{title}</h3></div></article>')
    # Feature a range of relevant jobs, keeping each review intact.
    for item in sorted(data['reviews'], key=lambda r: not r.get('featured')):
        n=item['rating']
        if item.get('cleared') is not True or type(n)!=int or not 1<=n<=5:
            raise ValueError('Check review permission and rating')
        proof=item['screenshot']
        if not re.fullmatch(r'projects/reviews-[1-6][.]webp', proof) or not (out/proof).is_file():
            raise ValueError('Missing reviewed screenshot')
        name,date=esc(item['display']),esc(item['date'])
        quote = '<blockquote>“'+esc(item['body'])+'”</blockquote>' if item['body'] else '<p class="rating-only">Rating only</p>'
        reviews.append(f"""<article data-year="{date[-4:]}"><div class="review-meta"><b>{name}</b><small>{date}</small></div>
<strong aria-label="{n} out of 5 stars">{'★'*n}</strong>{quote}
<a class="proof" href="/{proof}" target="_blank" rel="noopener" aria-label="View original review screenshot for {name}, {date}">View original {icon("arrow")}</a></article>""")
    stars=''.join(f'<label><input type="radio" name="rating" value="{n}" required><span>{n} ★</span></label>' for n in range(1,6))
    return (read('reviews.html').replace('ENDPOINT',endpoint).replace('STARS',stars)
            .replace('GALLERY',''.join(photos)).replace('IMPORTED',''.join(reviews))
            .replace('id="projects" hidden','id="projects"' if photos else 'id="projects" hidden'))

cards = read("cards.html")
home_text = f'''<section id="services" class="wrap block">
<h2 class="ruled">Our services</h2>
<div class="grid">{cards}</div></section>
<!--WORK-->
<section class="area" id="area"><div class="wrap split block">
<div><div class="label">Service area</div><h2>Rooted in Albuquerque</h2>
<p>From Four Hills to Rio Rancho, we travel across central New Mexico for tree care and hauling. Call Robert to check availability for your neighborhood.</p>
<a class="more" href="/service-area/">Check your service area {icon("arrow")}</a></div>
<div class="places">
<a href="/albuquerque/">{icon("pin")} Albuquerque &amp; Four Hills {icon("arrow")}</a>
<a href="/rio-rancho/">{icon("pin")} Rio Rancho {icon("arrow")}</a>
<a href="/east-mountains/">{icon("pin")} Tijeras &amp; Edgewood {icon("arrow")}</a>
<a href="/service-area/">{icon("pin")} Bernalillo &amp; Santa Fe {icon("arrow")}</a></div>
</div></section>
<section id="faq" class="block wrap split"><div><div class="label">Before we visit</div><h2>Common questions</h2>
<a class="more" href="#request" data-estimate="">Request a free estimate {icon("arrow")}</a></div><div>{read("faq.html")}</div></section>'''

def details(slug):
    return '<div class="wrap block advice">' + "".join(
        f'<section class="split"><h2>{esc(head)}</h2><p>{esc(body)}</p></section>'
        for head,body in pages[slug][4]) + '</div>'

def project_example(slug):
    key, w, h, _, _, title, copy, link, label = examples[slug]
    photo = cleared_photos[key]
    action = ""
    if slug in ("albuquerque", "rio-rancho"):
        job = services[link.strip("/")][0]
        action = f' data-estimate="{esc(job)}"'
        link = "#request"
    return f"""<section class="wrap site-photo">
<a href="/{photo['file']}"><img width="{w}" height="{h}" decoding="async" loading="lazy" src="/previews/{key}.webp" alt="{esc(photo['alt'])}"></a>
<div><div class="label">From our projects</div><h2>{esc(title)}</h2>
<p>{esc(copy)}</p><a class="estimate" href="{link}"{action}>{esc(label)}</a></div></section>"""

def write_page(slug):
    job = estimate_job(slug)
    if not slug:
        title = "Tree Service in Albuquerque, NM | "+company
        description = "Tree removal, trimming, stump grinding, brush hauling and junk removal in Albuquerque and Rio Rancho, NM. Call or text 505-301-0830 for a free estimate."
        content = hero(slug) + home_text.replace('<!--WORK-->',community())
    elif slug in notices:
        heading, source, description = notices[slug]
        title = heading + " | " + company
        body = read(source)
        if slug == "privacy":
            callback = ("<h2>Online callback requests</h2><p>Choosing Request a callback submits your service, area, callback number and notes through Google Apps Script to our business inbox. We use short-lived spam counters.</p>" if contact else "")
            review_method = ("<p>When you submit a review here, Google Apps Script processes your review, permission and optional photos. We use Google Sheets and Drive to store submissions for moderation and notify our business inbox.</p>" if review_endpoint else
                             "<p>The review form prepares a text message. We receive your number when you send it and do not publish your number with the review.</p>")
            body = body.replace("<!--WEB-->",callback).replace("<!--REVIEW-METHOD-->", review_method)
        content = ('<article class="wrap policy block"><div class="label">Customer information</div>' + body +
                   '<p class="fine">Updated <time datetime="2026-12-30">December 30, 2026</time></p>' +
                   '<div class="actions"><a class="btn" href="/#request">Request a free estimate</a></div></article>')
    elif slug == "404":
        title = "Page not found | " + company
        content = '<article class="wrap policy block">' + read("404.html") + '</article>'
    else:
        title = pages[slug][1] + (", NM" if slug in services or slug == "east-mountains" else "") + " | " + company
        description = pages[slug][2]
        content = hero(slug)
        content += details(slug)
        if slug in areas or slug in guides or slug == "tree-trimming":
            content += read(slug + ".html")
        if slug in ("yard-cleanup", "junk-removal"):
            content += read("cleanup.html" if slug == "yard-cleanup" else "junk-removal.html").replace(
                "{{shed_photos}}", read("shed-photos.html"))
        if slug == "junk-removal":
            content = content.replace("{{cleanouts}}", cleanout_photos())
        if slug == "tree-removal":
            content += """<section class="wrap local-services"><h2>Planning a removal in a tight yard</h2>
<p>A block wall or tile roof can leave very little room to lower a branch. From a safe spot, take one photo of the tree and another of the path to the street. Tell Robert how wide the gate opens and where a truck can park.</p>
<p>Let us know if you’d like to keep firewood or have everything hauled away. We cut the stump low. If you need the space cleared below ground, ask Robert to include <a href="/stump-grinding/">stump grinding</a> in your estimate.</p></section>"""
        if slug in examples:
            content += project_example(slug)
    if slug == "emergency-tree-service":
        job = "Other tree work"
    form = request_form(job) if slug in pages or not slug else ""
    if slug == "emergency-tree-service":
        form = form.replace("Tell Robert about the job", "For non-urgent work only")
    if slug in ("albuquerque","rio-rancho"):
        form = form.replace('name="area"', f'name="area" value="{areas[slug][0]}"')
    if slug in guides:
        form = form.replace('name="area"', 'name="area" value="Albuquerque"')
    if slug == "east-mountains":
        form = form.replace('placeholder="e.g. Four Hills"', 'placeholder="e.g. Tijeras or Edgewood"')
    script = f'<script src="{asset("nav.js")}" defer></script>'
    if form:
        script += f'<script src="{asset("site.js")}" defer></script>'
    if not slug:
        script += f'<script src="{asset("reviews.js")}" defer></script>'
    mobile = f'''<div class="mobile" hidden><a class="btn outline" href="{phone}">{icon("phone")}Call Robert</a><a class="btn gold" href="#request">Free estimate {icon("arrow")}</a></div>''' if form else ""
    if slug == "emergency-tree-service":
        mobile = f'<div class="mobile" hidden><a class="btn gold" href="{phone}">Call 505-301-0830 for urgent work</a></div>'
    preloads = '''<link rel="preload" href="/sandia.webp" as="image" media="(min-width:851px)" fetchpriority="high">
<link rel="preload" href="/sandia-small.webp" as="image" media="(max-width:850px)" fetchpriority="high">''' if form else ""
    head = ('<title>' + esc(title) + '</title><meta name="robots" content="noindex">'
            if slug == "404" else metadata(slug,title,description))
    html_doc = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; base-uri 'none'; object-src 'none'; form-action 'self' https://script.google.com https://script.googleusercontent.com; connect-src 'self' https://script.google.com https://script.googleusercontent.com; img-src 'self' data:">
<meta name="theme-color" content="#541d2a">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="preload" href="/fonts/sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/serif.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{asset("site.css")}">
{preloads}
{head}
<link rel="icon" href="{asset("pine.svg")}" type="image/svg+xml">{script}
</head><body>
<a class="skip" href="#main">Skip to content</a>
{read("icons.html")}
<header><a class="brand" href="/"><img width="258" height="64" src="{asset("revision.svg")}" alt="{company}"></a>
<button id="menu" type="button" aria-label="Menu" aria-controls="navigation" aria-expanded="false" hidden><span></span><span></span><span></span></button>
<nav aria-label="Main" id="navigation">
<details><summary>Services {icon("down")}</summary><div><a href="/#services">All services</a>{links(services)}</div></details>
<a href="/#projects">Our work</a><a href="/#reviews">Reviews</a><a href="/service-area/">Service areas</a><a href="/#faq">FAQs</a>
</nav>
<a class="btn" href="{phone}">{icon("phone")}505-301-0830</a></header>
<main id="main">{content}{form}</main>
<footer><div class="wrap foot-grid">
<div class="company-contact"><a href="/" class="foot-brand" aria-label="{company} home"><img src="{asset("footer-logo.svg")}" loading="lazy" width="258" height="64" alt=""></a>
<p>Albuquerque, New Mexico</p><a href="{phone}">505-301-0830</a><a href="mailto:fbm.robert@gmail.com">fbm.robert@gmail.com</a></div>
<div><h3>Services</h3>{links(services)}</div>
<div><h3>Areas</h3>{links(areas)}</div>
<div><h3>Get in touch</h3><a href="/#request">Free estimate</a><a href="sms:+15053010830">Text Robert</a><a href="/#projects">Our work</a><a href="/#reviews">Customer reviews</a><a href="/#faq">Common questions</a></div></div>
<div class="company-line wrap"><strong>{identity}</strong>
<div class="notice-links"><a href="/estimate-terms/">Estimate terms</a><a href="/estimate-terms/#cancellation">Cancellation</a><a href="/privacy/">Privacy policy</a><a href="/privacy/#records">Privacy requests</a></div></div></footer>
{mobile}
</body></html>
'''
    dest = out/"404.html" if slug == "404" else out/slug/"index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(html_doc, encoding="utf-8")

build_brand()
write_page("404")
slugs = ["", *pages, *notices]
for slug in slugs:
    write_page(slug)
(out/"robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: "+base+"sitemap.xml\n")
# Include each approved original on every page that links to it. Keep review
# screenshots, artwork and the low-resolution previews out of the image sitemap.
def sitemap_entry(slug):
    markup = (out / slug / "index.html").read_text(encoding="utf-8")
    images = "".join(
        f'<image:image><image:loc>{esc(base+photo["file"])}</image:loc></image:image>'
        for photo in cleared_photos.values() if f'href="/{photo["file"]}"' in markup)
    return f"  <url><loc>{page_url(slug)}</loc>{images}</url>"

urls = "\n".join(map(sitemap_entry, slugs))
(out/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+urls+'\n</urlset>\n')
print(f"Built {len(slugs)} pages. Callback form enabled: {bool(contact)}")
