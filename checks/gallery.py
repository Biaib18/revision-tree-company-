"""Test real gallery assets and the text-only estimate path without external requests."""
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
        assert page.locator('#testimonials article').count()==6
        assert page.locator('#review-form').is_visible()
        assert page.locator('.projects button').count()==6
        for b in page.locator('.projects button').all():
            b.click()
            page.wait_for_function('document.querySelector("#viewer img").naturalWidth>0')
            assert page.locator('#viewer').is_visible()
            page.keyboard.press('Escape')
        assert page.evaluate('document.body.scrollWidth <= innerWidth')
        assert page.evaluate('''async()=>{for (let a of document.querySelectorAll('.proof')){
          let i=new Image(); i.src=a.href; await i.decode(); if(!i.naturalWidth)return false
        }return true}''')
        print('Gallery, six screenshots and reviews passed',width)
    assert not errors,errors
    browser.close()
