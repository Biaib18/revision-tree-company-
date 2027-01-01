"""Check all archive paths and controls with no external requests."""
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:4173/') else r.abort())
    for width in (320,390,1024,1440):
        page.set_viewport_size({'width':width,'height':840})
        page.goto('http://127.0.0.1:4173/')
        page.set_default_timeout(6500)
        assert page.evaluate("performance.getEntriesByType('resource').every(e=>e.name.endsWith('/projects/crew.webp') || (!e.name.includes('/projects/') && !e.name.includes('/previews/')))")
        page.locator('#leave-review summary').click()
        assert page.locator('#review-form').is_visible()
        first=page.locator('.shot').first
        first.scroll_into_view_if_needed()
        first.locator("img").evaluate("img=>img.decode()")
        assert first.locator('img').get_attribute('src').startswith('/previews/')
        assert page.locator('.work:visible').count()==3
        page.locator('#projects .expand button').click()
        assert page.locator('.shot:visible').count()==31
        assert page.locator('.pair').count()==8
        assert page.locator('.original').count()==9
        page.locator('.shot').first.click()
        page.locator('#viewer img').evaluate('img=>img.decode()')
        assert page.locator('#viewer img').get_attribute('src')==first.evaluate('a=>a.href')
        page.keyboard.press('ArrowRight')
        assert 'After' in page.inner_text('#photo-title')
        assert page.locator('#viewer img').get_attribute('src')==page.locator('.shot').nth(1).evaluate('a=>a.href')
        page.click('#back-photo')
        assert 'Before' in page.inner_text('#photo-title')
        page.keyboard.press('Escape')
        for key,n in [('field',6),('comparison',17),('junk-removal',5)]:
            page.click(f'[data-filter="{key}"]')
            assert page.locator('.work:visible').count()==n
        page.locator('#reviews .expand button').click()
        assert page.locator('#testimonials article:visible').count()==23
        assert page.locator('#testimonials blockquote:visible').count()==19
        assert page.locator('.rating-only:visible').count()==4
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.evaluate('''async()=>{let paths=new Set([...document.querySelectorAll('.proof,.shot')].map(a=>a.href));
        if(paths.size!==37)return false;await Promise.all([...paths].map(async u=>{let i=new Image();i.src=u;await i.decode()}));return true}''')
        for year,n in [(2024,12),(2025,7),(2026,4)]:
            page.click(f'[data-filter="{year}"]')
            assert page.locator('#testimonials article:visible').count()==n
        if width in (390,1440):
            page.click('[data-filter="comparison"]')
            page.evaluate("document.querySelector('#projects').scrollIntoView()")
            page.wait_for_timeout(450)
            page.screenshot(path=f'/tmp/album{width}.png')
        print('Archive passed',width,flush=True)
    plain=browser.new_page(java_script_enabled=False)
    plain.goto('http://127.0.0.1:4173/')
    assert plain.locator('.shot:visible').count()==31 and plain.locator('.proof:visible').count()==23
    assert plain.locator('.shot img:visible').count()==31
    assert not errors,errors
    browser.close()
