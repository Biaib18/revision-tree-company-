"""Check junk removal links and drafts without sending customer messages."""
import shutil
import sys
from playwright.sync_api import expect, sync_playwright

base = (sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:4173').rstrip('/')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    for width in (320, 390, 768, 1440):
        page = browser.new_page(viewport={'width':width,'height':860},
                                permissions=['clipboard-read','clipboard-write'])
        errors = []
        page.set_default_timeout(12000)
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.on('request',lambda req:errors.append(req.method) if req.method != 'GET' else None)
        assert page.goto(base+'/').status==200
        page.evaluate('document.fonts.ready')
        assert page.locator('#junk-removal h3 a').get_attribute('href') == '/junk-removal/'
        assert page.locator('#emergency .estimate').get_attribute('href') == 'tel:+15053010830'
        assert page.locator('#junk-removal .estimate').evaluate('a=>a.getBoundingClientRect().height < 47')
        page.locator('#junk-removal .estimate').click()
        expect(page.locator('[name=job]')).to_have_value('Junk removal')
        assert 'items' in page.locator('#request [name=notes]').get_attribute('placeholder')
        if width <= 960:
            page.locator('#menu').click()
        page.locator('nav summary').click()
        page.locator('nav a[href="/junk-removal/"]').click()
        expect(page).to_have_url(base+'/junk-removal/')
        expect(page.locator('[name=job]')).to_have_value('Junk removal')
        expect(page.locator('h1')).to_have_text('Junk removal in Albuquerque')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        expect(page.locator('.cleanouts img')).to_have_count(4)
        for photo in page.locator('.cleanouts img').all():
            photo.scroll_into_view_if_needed()
            photo.evaluate('img=>img.decode()')
            assert photo.evaluate('img=>Math.abs(img.width / img.height - img.naturalWidth / img.naturalHeight)<0.02')
        expect(page.locator('.cleanup-pair img')).to_have_count(2)
        page.locator('.cleanup-pair').scroll_into_view_if_needed()
        for photo in page.locator('.cleanup-pair img').all():
            photo.evaluate("img=>img.decode()")
        page.select_option('[name=job]',label='Yard cleanup')
        page.locator('.cleanup-example .estimate').click()
        expect(page.locator('[name=job]')).to_have_value('Junk removal')
        page.fill('[name=area]', 'Albuquerque')
        page.fill('#request [name=notes]', 'Old panels behind a gate.')
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert page.evaluate('navigator.clipboard.readText()') == 'Hi Robert, could I get a free estimate for junk removal in Albuquerque? Old panels behind a gate.'
        assert not errors,errors
        print('Passed junk removal navigation, photos, service selection and draft',base,width,flush=True)
        page.close()
    browser.close()
