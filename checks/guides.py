"""Run against a website release. Checks unsent drafts and local service navigation."""
from playwright.sync_api import sync_playwright, expect
import shutil
import sys

base = sys.argv[1].rstrip('/')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    for width in (320, 390, 1440):
        ctx = browser.new_context(viewport={'width':width,'height':844},
                                  permissions=['clipboard-read','clipboard-write'])
        page = ctx.new_page()
        page.set_default_timeout(10000)
        errors, posts = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: posts.append(r.url) if r.method=='POST' else None)
        def check_page(path, service):
            assert page.goto(base+path).status == 200
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            expect(page.locator('#request select')).to_have_value(service)
            assert page.locator('.hero a[href^="tel"]').get_attribute('href') == 'tel:+15053010830'
            assert page.locator('.hero .quick-text').get_attribute('href') == 'sms:+15053010830'
        assert page.goto(base+'/').status == 200
        logo = page.get_by_role('img', name='Revision Tree Company', exact=True)
        logo.evaluate('img => img.decode()')
        assert logo.get_attribute('src').startswith('/revision.svg?v=')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not page.locator('a[href*="property-managers"],a[href*="-cost/"],[data-bid]').count()
        check_page('/albuquerque-green-waste/', 'Yard cleanup')
        page.locator('.hero .gold').click()
        expect(page.locator('#request [name=area]')).to_have_value('Albuquerque')
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert page.evaluate('navigator.clipboard.readText()') == 'Hi Robert, could I get a free estimate for yard cleanup in Albuquerque?'
        check_page('/when-to-trim-trees/', 'Trimming and pruning')
        page.locator('.hero .gold').click()
        expect(page.locator('[name=area]')).to_have_value('Albuquerque')
        for path, area, service in [('/albuquerque/', 'Albuquerque', 'Tree removal'),
                                    ('/rio-rancho/', 'Rio Rancho', 'Yard cleanup')]:
            page.goto(base+path)
            expect(page.locator('[name=area]')).to_have_value(area)
            page.fill('[name=area]', 'Edited area')
            page.locator('.site-photo .estimate').click()
            assert page.url == base+path+'#request'
            expect(page.locator('[name=job]')).to_have_value(service)
            expect(page.locator('[name=area]')).to_have_value('Edited area')
        assert not errors and not posts, (errors,posts)
        print('Passed guides, city links and unsent drafts', width,flush=True)
        ctx.close()
    browser.close()
