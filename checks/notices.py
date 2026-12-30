"""Verify the public notices, publication consent, and unsent drafts. No messages sent."""
from playwright.sync_api import sync_playwright, expect
from urllib.parse import unquote
import shutil, sys

base = (sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:4173').rstrip('/')
identity = 'SHMURDAA LLC d/b/a Revision Tree Company'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    for width in (320, 390, 768, 1440):
        page = browser.new_page(viewport={'width':width,'height':844})
        page.set_default_timeout(8000)
        errors, drafts, posts = [], [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: posts.append(r.url) if r.method=='POST' else None)
        cd=page.context.new_cdp_session(page)
        cd.send('Page.enable')
        cd.on('Page.frameRequestedNavigation', lambda e: drafts.append(e['url']) if e['url'].startswith('sms:') else None)
        page.goto(base+'/')
        expect(page.locator('.company-line strong')).to_have_text(identity)
        expect(page.locator('#request .request-notice strong')).to_have_text(identity)
        page.locator('#request a[href="/estimate-terms/"]').click()
        expect(page.locator('.policy .lead')).to_contain_text(identity)
        expect(page.locator('.policy')).to_contain_text('30 days')
        page.locator('footer a[href="/estimate-terms/#cancellation"]').click()
        expect(page.locator('#cancellation')).to_be_in_viewport()
        page.locator('footer a[href="/privacy/#records"]').click()
        expect(page.locator('#records')).to_be_in_viewport()
        expect(page.locator('.policy')).to_contain_text('does not give us permission to publish')
        assert 'Google Apps Script' not in page.locator('.policy').inner_text()
        page.locator('.policy .btn').click()
        expect(page.locator('#request')).to_be_in_viewport()
        page.locator('#request-privacy a').click()
        expect(page.locator('#estimates')).to_be_in_viewport()
        page.goto(base+'/#reviews')
        assert not page.locator('#community').get_attribute('data-endpoint'), 'Test requires SMS-only review mode'
        page.route('**/*',lambda route: route.continue_() if route.request.method=='GET' else route.abort())
        page.locator('#leave-review summary').click()
        page.fill('[name=display]','Test')
        page.check('[name=rating][value="3"]')
        page.fill('[name=body]','Local permission check only.')
        permission=page.locator('[name=permission]')
        expect(permission).not_to_be_checked()
        page.locator('#review-form button').click()
        assert not drafts
        permission.check()
        consent=page.locator('#review-consent').inner_text()
        assert 'photos I include with this review' in consent
        page.locator('#review-form button').click()
        # Inspect the attempted handoff. Headless browsers can replace the document on sms: navigation.
        page.wait_for_timeout(350)
        assert len(drafts)==1 and unquote(drafts[0]).endswith(consent)
        assert not errors and not posts, (errors,posts)
        page.close()
        print('Business, terms, privacy and consent passed',width,flush=True)
    plain=browser.new_page(java_script_enabled=False)
    plain.goto(base+'/')
    expect(plain.locator('#request .request-notice a')).to_be_visible()
    expect(plain.locator('#request noscript a[href^="sms:"]')).to_be_visible()
    plain.locator('.company-line a[href="/privacy/"]').click()
    expect(plain.locator('.policy .lead')).to_contain_text(identity)
    browser.close()
