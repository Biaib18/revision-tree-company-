"""Optional local browser QA. Start a static server on port 4173 before running."""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os
import xml.etree.ElementTree as ET
import shutil
urls = [item.text.removeprefix('https://revisiontreecompany.com') for item in ET.parse('public/sitemap.xml').findall('./{*}url/{*}loc')]
base = 'http://127.0.0.1:4173'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which('chromium'))
    context = browser.new_context(permissions=['clipboard-read','clipboard-write'])
    page = context.new_page()
    if os.getenv('AXE_PATH'):
        # Load axe from the test server's origin so the real CSP can stay enabled.
        page.route(base+'/qa-axe.js',lambda r:r.fulfill(path=os.environ['AXE_PATH'],content_type='text/javascript'))
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    for w in [320,390,768,940,1440]:
        page.set_viewport_size({'width':w,'height':860})
        for path in urls:
            assert page.goto(base+path).status==200
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (path,w)
            if w<=960:
                assert page.locator('#menu').is_visible()
                assert not page.locator('nav').is_visible()
            else:
                assert page.locator('nav').is_visible()
            assert page.locator('header a[href="tel:+15053010830"]').is_visible()
            assert page.evaluate("""[...document.images].every(i=>!i.hasAttribute('src') || i.loading==='lazy' || (i.complete && i.naturalWidth))""")
            if path not in ('/privacy/','/estimate-terms/'):
                assert page.locator('#request form').is_visible()
                assert page.locator('select').is_visible()
            if os.getenv('AXE_PATH') and w in (390,1440) and path in ('/','/tree-removal/','/junk-removal/','/privacy/','/estimate-terms/'):
                page.add_script_tag(url=base+'/qa-axe.js')
                issues=page.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])""")
                if issues:errors.append([path,w,issues])
        page.goto(base+'/')
        page.locator('#pruning .estimate').click()
        assert page.locator('select').input_value()=='Trimming and pruning'
        page.locator('#copy').click()
        assert page.locator('[name=area]:invalid').count()==1
        page.locator('[name=area]').fill('Four Hills')
        page.locator('[name=notes]').fill('[TEST] No callback needed.')
        page.locator('#copy').click()
        expect(page.locator("#feedback")).to_contain_text("Copied")
        draft=page.evaluate('navigator.clipboard.readText()')
        assert 'Four Hills' in draft and 'trimming and pruning' in draft and '[TEST]' in draft
        page.locator('summary').last.click()
        assert page.locator('details').last.get_attribute('open') is not None
        if w<=960:
            page.locator('#menu').click()
        page.locator('nav a[href="/service-area/"]').click()
        assert page.url==base+'/service-area/'
        print('Pass:',w,'px')
    nojs=browser.new_page(java_script_enabled=False)
    nojs.goto(base+'/')
    assert nojs.locator('#request noscript a[href="sms:+15053010830"]').is_visible() or nojs.locator('form button[type="submit"]').is_visible()
    print('Issues:',errors) if errors else None
    assert not errors,errors
    browser.close()
    print('Browser checks passed')
