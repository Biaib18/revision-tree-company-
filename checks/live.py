"""Verify the live cutover. Optionally send the production sitemap URLs to IndexNow."""
import json
import re
import sys
import urllib.request as web
from urllib.error import HTTPError
import xml.etree.ElementTree as ET
from pathlib import Path

domain='revisiontreecompany.com'
base='https://'+domain+'/'
errors=[]
def require(condition,message):
    if not condition: errors.append(message)

def get(url):
    with web.urlopen(url,timeout=20) as r:
        return r.url,r.headers,r.read().decode('utf-8')

def check_url(url):
    try:
        target,headers,body=get(url)
        require(target==url,url+' unexpectedly redirects to '+target)
        require('rel="canonical" href="'+url+'"' in body,url+' canonical missing or mismatched')
        require('noindex' not in (headers.get('X-Robots-Tag','')+body).lower(),url+' excluded')
        require('tel:+15053010830' in body,url+' missing phone')
        require('id="request"' in body or url in (base+'privacy/',base+'estimate-terms/'),url+' missing request section')
        require('SHMURDAA LLC d/b/a Revision Tree Company' in body and 'href="/estimate-terms/"' in body and 'href="/privacy/"' in body,url+' missing business or notice link')
        if url==base:
            if '--email-draft' in sys.argv:
                require('id="email"' in body and 'mailto:fbm.robert@gmail.com' in body,'Email draft missing')
                print('Testing email drafts only. Automatic callback delivery unverified.')
            else:
                require('name="callback"' in body,'Callback form not enabled')
            for h in ('Content-Security-Policy','Strict-Transport-Security','X-Content-Type-Options','X-Frame-Options','Referrer-Policy','Permissions-Policy'):
                require(h in headers,'Missing '+h)
    except Exception as e: errors.append(url+' '+str(e))

for p in ('http://','http://www.','https://www.'):
    try:require(get(p+domain+'/')[0]==base,p+domain+' did not redirect to '+base)
    except Exception as e:errors.append(p+domain+' '+str(e))
try:
    get(base+'nonexistent-revision-qa/')
    errors.append('Missing path did not return a 404')
except HTTPError as e: require(e.code==404,'Expected 404 got '+str(e.code))
for filename in ('robots.txt','sitemap.xml'):
    require(get(base+filename)[2].strip()==(Path('public')/filename).read_text().strip(),'Deployed '+filename+' differs from release')
urls=[e.text for e in ET.parse('public/sitemap.xml').findall('./{*}url/{*}loc')]
for url in urls:
    if not url.startswith(base):raise ValueError(url)
    check_url(url)
if errors:sys.exit('\n'.join(errors))
print('Production URL and header checks passed. Check actual delivery and search tools separately.')
if '--submit-indexnow' in sys.argv:
    keyfile,=[p for p in Path('public').glob('*.txt') if re.fullmatch('[a-f0-9]{32}',p.stem)]
    if get(base+keyfile.name)[2].strip()!=keyfile.stem:sys.exit('Key missing from website')
    data=json.dumps({'host':domain,'key':keyfile.stem,'keyLocation':base+keyfile.name,'urlList':urls}).encode()
    req=web.Request('https://api.indexnow.org/indexnow',data,{'Content-Type':'application/json; charset=utf-8'})
    with web.urlopen(req,timeout=20) as r:print('IndexNow response',r.status,'Receipt does not guarantee indexing.')
