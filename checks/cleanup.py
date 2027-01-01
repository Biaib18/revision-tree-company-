"""Exercise customer contact links and the cleanup request locally or on a deployed site."""
from playwright.sync_api import sync_playwright, expect
import shutil, sys

base = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:4173'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    for width in (320, 390, 768, 1152, 1440):
        ctx = browser.new_context(viewport={'width':width,'height':844},
                                  permissions=['clipboard-read','clipboard-write'])
        page = ctx.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(base+'/')
        def check_contacts():
            text = page.locator('.hero .quick-text')
            assert text.get_attribute('href') == 'sms:+15053010830'
            expect(text).to_be_in_viewport()
            assert page.locator('.hero [href^="tel:"]').get_attribute('href') == 'tel:+15053010830'
        check_contacts()
        page.locator('#cleanup .estimate').click()
        expect(page.locator('[name=job]')).to_have_value('Yard cleanup')
        assert 'pile' in page.locator('#request [name=notes]').get_attribute('placeholder')
        page.locator('#cleanup h3 a').click()
        assert page.url == base+'/yard-cleanup/'
        check_contacts()
        page.locator('.cleanup-pair').scroll_into_view_if_needed()
        expect(page.locator('.cleanup-pair img')).to_have_count(2)
        for img in page.locator('.cleanup-pair img').all():
            img.evaluate('i=>i.decode()')
        page.locator('.hero .gold').click()
        expect(page.locator('[name=job]')).to_have_value('Yard cleanup')
        page.fill('[name=area]', 'Four Hills')
        page.fill('#request [name=notes]', 'Two piles by the gate.')
        page.locator('#copy').click()
        expect(page.locator('#feedback')).to_contain_text('Copied')
        assert 'yard cleanup in Four Hills? Two piles by the gate.' in page.evaluate('navigator.clipboard.readText()')
        page.select_option('[name=job]',label='Stump grinding')
        assert 'stumps' in page.locator('#request [name=notes]').get_attribute('placeholder')
        expect(page.locator("#grinding-note")).to_be_visible()
        expect(page.locator('#request [name=notes]')).to_have_value('Two piles by the gate.')
        page.goto(base+'/emergency-tree-service/')
        assert page.locator('.hero .quick-text').count() == 0
        assert page.locator('.hero .gold').get_attribute('href') == 'tel:+15053010830'
        assert not errors, errors
        print('Passed estimate, photos and phone links',width,flush=True)
        ctx.close()
    browser.close()
