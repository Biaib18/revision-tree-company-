"""Inspect an estimate's mailto handoff in Chromium. No email client is launched."""
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit,parse_qs
import json,sys,shutil
url=sys.argv[1]
ref=sys.argv[2]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    for width in (390,1440):
        page=browser.new_page(viewport={'width':width,'height':840})
        page.set_default_timeout(6000)
        nav=[]
        cd=page.context.new_cdp_session(page)
        cd.send('Page.enable')
        cd.on('Page.frameRequestedNavigation',lambda e:nav.append(e['url']) if e['url'].startswith('mailto:') else None)
        assert page.goto(url).status==200
        page.locator('#email').click()
        assert not nav
        page.locator('select[name=job]').select_option(label='Tree removal')
        page.fill('[name=area]','Albuquerque')
        page.fill('[name=notes]','[TEST] '+ref+' Website email delivery check only. No work or callback requested.')
        page.locator('#email').click()
        page.wait_for_timeout(450)
        assert len(nav)==1,nav
        target=urlsplit(nav[0])
        fields=parse_qs(target.query)
        assert target.path=='fbm.robert@gmail.com' and set(fields)=={'subject','body'}
        assert ref in fields['body'][0] and 'tree removal in Albuquerque' in fields['body'][0]
        print(json.dumps(dict(width=width,to=target.path,subject=fields['subject'][0],body=fields['body'][0])))
        page.close()
    browser.close()
