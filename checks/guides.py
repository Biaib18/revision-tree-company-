"""Run against a website release. Never sends an estimate or any quote amounts."""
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
        check_page('/tree-removal-cost/', 'Tree removal')
        a = page.locator('[data-bid=a]')
        b = page.locator('[data-bid=b]')
        expect(a.first).to_be_visible()
        a.first.fill('$1,275.45')
        a.nth(1).fill('50.10')
        b.first.fill('1300.50')
        expect(page.locator('#total-a')).to_have_text('$1,325.55')
        expect(page.locator('#difference')).to_have_text('Quote B is $25.05 lower.')
        b.nth(2).fill('25.05')
        expect(page.locator('#difference')).to_have_text('Both quotes total $1,325.55.')
        b.nth(3).fill('-1')
        expect(b.nth(3)).to_have_attribute('aria-invalid','true')
        expect(page.locator('#total-b')).to_have_text('—')
        b.nth(3).fill('25')
        expect(page.locator('#difference')).to_have_text('Quote A is $25.00 lower.')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('.hero .gold').click()
        page.fill('#request [name=area]','Rio Rancho')
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert page.evaluate('navigator.clipboard.readText()') == 'Hi Robert, could I get a free estimate for tree removal in Rio Rancho?'
        page.locator('#clear-bids').click()
        expect(a.first).to_be_focused()
        assert all(not el.input_value() for el in page.locator('[data-bid]').all())
        check_page('/albuquerque-green-waste/', 'Yard cleanup')
        page.locator('.hero .gold').click()
        expect(page.locator('#request [name=area]')).to_have_value('Albuquerque')
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert page.evaluate('navigator.clipboard.readText()') == 'Hi Robert, could I get a free estimate for yard cleanup in Albuquerque?'
        check_page('/tree-trimming-cost/', 'Trimming and pruning')
        expect(page.locator('#compare')).to_contain_text('Deadwood removal')
        a.first.fill('455.50')
        a.nth(2).fill('50')
        b.first.fill('550')
        expect(page.locator('#difference')).to_have_text('Quote A is $44.50 lower.')
        page.locator('.hero .gold').click()
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert page.evaluate('navigator.clipboard.readText()') == 'Hi Robert, could I get a free estimate for trimming and pruning in Albuquerque?'
        check_page('/property-managers/', 'Other tree work')
        page.locator('.hero .gold').click()
        expect(page.locator('[name=area]')).to_have_value('')
        page.fill('[name=area]', 'Rio Rancho')
        page.fill('[name=notes]', 'West parking row, two trees.')
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert page.evaluate('navigator.clipboard.readText()').endswith('in Rio Rancho? West parking row, two trees.')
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
        print('Passed quote comparisons, property requests, city links and unsent drafts', width,flush=True)
        ctx.close()
    browser.close()
