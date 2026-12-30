"""Verify navigation and contact affordances. No message leaves Chromium."""
import sys, shutil
from playwright.sync_api import sync_playwright, expect

base = (sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:4173").rstrip("/")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    for width in (320, 390, 1440):
        page = browser.new_page(viewport={"width":width,"height":830}, has_touch=width < 960)
        page.set_default_timeout(12000)
        errors = []
        page.on("pageerror", lambda e:errors.append(str(e)))
        page.on("request", lambda r:errors.append(r.url) if r.method != 'GET' else None)
        assert page.goto(base+'/').status == 200
        page.evaluate("document.fonts.ready")
        assert page.evaluate("""['DM Sans','Newsreader'].every(name => [...document.fonts].some(f=>f.family.includes(name)&&f.status==='loaded'))""")
        assert page.locator('header a[href="tel:+15053010830"]').is_visible()
        assert page.locator('.hero .quick-text').get_attribute('href') == 'sms:+15053010830'
        assert page.locator('header').evaluate("h=>h.offsetHeight<=90 && document.documentElement.scrollWidth<=innerWidth && h.querySelector('.brand').getBoundingClientRect().right<h.querySelector('.btn').getBoundingClientRect().left")
        menu = page.locator('#menu')
        nav = page.locator('nav')
        if width < 960:
            expect(nav).to_be_hidden()
            menu.tap()
        expect(nav).to_be_visible()
        page.locator('nav summary').click()
        expect(page.locator('nav a[href="/tree-trimming/"]')).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator('nav summary')).to_be_focused()
        if width < 960:
            page.keyboard.press("Escape")
            expect(menu).to_be_focused()
            menu.tap()
        page.locator('nav summary').click()
        page.locator('nav a[href="/tree-trimming/"]').click()
        expect(page).to_have_url(base+'/tree-trimming/')
        page.locator('.hero .gold').click()
        expect(page.locator('#request select')).to_have_value('Trimming and pruning')
        if width < 960:
            expect(page.locator('.mobile')).to_be_hidden()
            menu.tap()
        page.locator('nav a[href="/#reviews"]').click()
        expect(page).to_have_url(base+'/#reviews')
        expect(page.locator('#reviews > h2')).to_be_in_viewport()
        page.locator('.write summary').click()
        expect(page.locator('#review-form')).to_be_visible()
        assert not errors,errors
        print("Passed fonts, menu, service estimate and review access",base,width,flush=True)
        page.close()
    browser.close()
