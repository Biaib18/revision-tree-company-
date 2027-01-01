"""Run with python3 checks/site.py from the repository root. Requires no packages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import json
import re

root = Path('public')
origin = 'https://revisiontreecompany.com'
urls = [item.text for item in ET.parse(root/'sitemap.xml').findall('./{*}url/{*}loc')]
assert len(set(urls)) == len(urls) == 15
assert (root/'robots.txt').read_text() == 'User-agent: *\nAllow: /\n\nSitemap: '+origin+'/sitemap.xml\n'
assert set(root.rglob('index.html')) == {root/url.removeprefix(origin+'/')/'index.html' for url in urls}
page_images = {
    item.find('{*}loc').text.removeprefix(origin):
    [node.text for node in item.findall('./{*}image/{http://www.google.com/schemas/sitemap-image/1.1}loc')]
    for item in ET.parse(root/'sitemap.xml').findall('./{*}url')
}
images = page_images['/']
projects = json.loads(Path('src/permissions.json').read_text())['projects']
assert set(images) == {origin+'/'+photo['file'] for project in projects
                       if project['cleared'] for photo in project['photos']}
assert len(images) == len(set(images)) == 31
assert all((root/url.removeprefix(origin+'/')).is_file() for url in images)
class Parsed(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.raw = path.read_text()
        self.tags = []
        self.feed(self.raw)
    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))
    def find(self, element, **attrs):
        return [d for tag,d in self.tags if tag==element and attrs.items()<=d.items()]

pages = {url.removeprefix(origin):Parsed(root/url.removeprefix(origin+'/')/'index.html') for url in urls}
titles,descs,headings=set(),set(),set()
for path,page in pages.items():
    assert not re.search(r'property.managers|\bHOAs?\b|tree-(?:trimming|removal)-cost|data-bid|compare\.(css|js)',page.raw,re.I)
    logo = page.find('img', alt='Revision Tree Company')
    assert len(logo)==1 and logo[0]['src'].startswith('/revision.svg?v=')
    assert page.find('link',rel='icon')[0]['href'].startswith('/pine.svg?v=')
    assert len(page.find('h1')) == 1
    heading = re.search('<h1>(.+?)</h1>',page.raw).group(1).replace('<br>', '').replace('<em>', '').replace('</em>', '').strip()
    assert heading and heading not in headings
    headings.add(heading)
    linked_images = {origin+a['href'] for a in page.find('a') if origin+a.get('href','') in images}
    assert sorted(page_images[path]) == sorted(linked_images),path
    policy=page.find('meta',**{'http-equiv':'Content-Security-Policy'})[0]['content']
    assert "base-uri 'none'" in policy and "default-src 'self'" in policy
    assert not re.search(r'noindex|nofollow|chatgpt|openai',page.raw,re.I)
    title = re.search('<title>(.+?)</title>',page.raw).group(1)
    desc = page.find('meta',name='description')[0]['content']
    assert title and desc and title not in titles and desc not in descs
    titles.add(title)
    descs.add(desc)
    assert page.find('link',rel='canonical') == [{'rel':'canonical','href':origin+path}]
    assert page.find('meta',property='og:url')[0]['content']==origin+path
    assert page.find('a',href='tel:+15053010830')
    ids=[d['id'] for tag,d in page.tags if 'id' in d]
    assert len(set(ids))==len(ids)
    graph=json.loads(re.search(r'<script type="application/ld\+json">(.+?)</script>',page.raw).group(1))['@graph']
    assert graph[0]['telephone']=='+15053010830' and graph[0]['@type']=='LocalBusiness'
    assert graph[0]['name']=='Revision Tree Company' and 'address' not in graph[0]
    assert set(['Albuquerque, NM','Rio Rancho, NM']) <= set(graph[0]['areaServed'])
    photo = graph[1]['primaryImageOfPage']
    assert photo['contentUrl'] == page.find('meta',property='og:image')[0]['content']
    assert photo['caption'] == page.find('meta',property='og:image:alt')[0]['content']
    assert (root/photo['contentUrl'].removeprefix(origin+'/')).is_file()
    if path in ('/', '/estimate-terms/', '/privacy/'):
        assert photo['contentUrl']==origin+'/revision-share.jpg'
        assert (photo['width'],photo['height'])==(1200,630)
    else:
        assert photo['contentUrl'] in linked_images, path
    services = {s['@id']:s for s in graph if s['@type']=='Service'}
    for service in services.values():
        assert service['broker' if service['name']=='Stump grinding' else 'provider']['@id'] == graph[0]['@id']
        assert service['url'].removeprefix(origin) in pages
    if path in ('/', '/albuquerque/', '/rio-rancho/'):
        main = page.raw.split('<main id="main">')[1].split('</main>')[0]
        assert len(services) == 6
        assert services[origin+'/junk-removal/#service']['name']=='Junk removal'
        for item in services.values():
            assert 'href="'+item['url'].removeprefix(origin)+'"' in main
    if path=='/':
        assert heading == "Tree service in Albuquerque"
        assert page.find('img',src='/projects/crew.webp',fetchpriority='high')
        assert graph[0]['image']==origin+'/projects/crew.webp'
        assert 'subcontractor' in page.raw.split('id="grinding"')[1].split('</article>')[0]
        assert graph[1]['mainEntity']['@id'] == graph[0]['@id']
        offers = graph[0]['hasOfferCatalog']['itemListElement']
        assert {item['itemOffered']['@id'] for item in offers} == set(services)
        for city in ('albuquerque','rio-rancho','east-mountains','when-to-trim-trees','albuquerque-green-waste'):
            assert 'href="/'+city+'/"' in main
    elif services:
        assert linked_images
        if len(services)==1:
            assert graph[1]['mainEntity']['@id'] == origin+path+'#service'
            assert graph[1]['mainEntity']['@id'] in services
    assert any(t['@type']=='Service' for t in graph) == (path not in ('/privacy/','/estimate-terms/'))
    identity = 'SHMURDAA LLC d/b/a Revision Tree Company'
    assert graph[0]['legalName']=='SHMURDAA LLC' and graph[0]['alternateName']==identity
    assert f'<strong>{identity}</strong>' in page.raw.split('<footer>')[0]
    assert f'<strong>{identity}</strong>' in page.raw.split('<footer>')[1]
    assert page.find('a',href='/estimate-terms/') and page.find('a',href='/privacy/')
    assert '{{identity}}' not in page.raw
    if path not in ('/estimate-terms/', '/privacy/'):
        estimate=page.raw.split('id="request">')[1].split('</section>')[0]
        assert re.search(r'<option(?: selected)?>Junk removal</option>', estimate)
        assert identity in estimate and 'href="/estimate-terms/"' in estimate
        assert 'href="/privacy/#estimates"' in estimate and 'does not book a visit' in estimate
    if path in ('/rio-rancho/', '/albuquerque/'):
        assert page.find('input',name='area')[0]['value']==path.strip('/').replace('-',' ').title()
    if path=='/':
        previews = page.find('a', **{'class':'shot'})
        assert len(previews)==len(images)
        for link in previews:
            preview = root/link['data-preview'].lstrip('/')
            original = root/link['href'].lstrip('/')
            assert origin+link['href'] in images
            assert link['data-alt'] and 0 < preview.stat().st_size < original.stat().st_size
    if path == '/stump-grinding/':
        assert 'subcontractor' in desc and 'subcontractor' in page.raw.split('class="intro">')[1].split('</p>')[0]
    if path == '/junk-removal/':
        assert '<option selected>Junk removal</option>' in page.raw
        junk_images = {origin+'/'+photo['file'] for project in projects if project.get('service') == 'junk-removal'
                       for photo in project['photos']}
        assert len(junk_images) == 6 and linked_images == junk_images
    if path == '/albuquerque-green-waste/':
        assert graph[1]['about']['@id'] == origin+'/yard-cleanup/#service'
        assert '<option selected>Yard cleanup</option>' in page.raw
        assert pages['/yard-cleanup/'].find('a', href=path)
        assert all(page.find('a',href=link) for link in graph[1]['citation'])
    if path == '/when-to-trim-trees/':
        assert graph[1]['about']['@id'] == origin+'/tree-trimming/#service'
        assert page.find('a', href=graph[1]['citation'])
        assert '<option selected>Trimming and pruning</option>' in page.raw
        assert pages['/tree-trimming/'].find('a', href=path)
    if path == '/east-mountains/':
        assert {area['name'] for area in graph[1]['spatialCoverage']} == {'Tijeras, NM','Edgewood, NM'}
        assert 'value' not in page.find('input',name='area')[0]
        assert '/east-mountains/' in pages['/service-area/'].raw.split('<footer>')[0]
    for tag,d in page.tags:
        if tag=='img':assert 'alt' in d
        for attr in ('src','href'):
            if attr not in d:continue
            u=urlsplit(d[attr])
            if u.scheme=="mailto":
                assert d[attr]=="mailto:fbm.robert@gmail.com"
                continue
            if u.scheme in ['tel','sms']:
                assert u.path=='+15053010830'
                continue
            if d.get("rel")=="canonical":continue
            if path=='/albuquerque-green-waste/' and tag=='a' and d[attr] in (
                'https://www.cabq.gov/solidwaste/green-waste',
                'https://www.cabq.gov/solidwaste/trash-collection/trash-drop-off'):
                continue
            if path=='/when-to-trim-trees/' and tag=='a' and d[attr]=='https://pubs.nmsu.edu/_h/H156/index.html':
                continue
            assert not u.netloc and not u.scheme
            dst = u.path or path
            if dst not in pages:
                assert (root/dst.lstrip('/')).is_file(),dst
            if u.fragment:assert any(data.get('id')==u.fragment for _,data in pages[dst].tags),(path,d)
for asset in re.findall(r'url\(/(.*?)\)',(root/'site.css').read_text()):
    assert (root/asset).is_file()
print('Verified sitemap, metadata, local assets, structured data, phone numbers, links and anchors for',len(pages),'pages')
