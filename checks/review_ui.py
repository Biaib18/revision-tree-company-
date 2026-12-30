"""Local test, intercept all offsite traffic. Never submit to a live endpoint."""
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from tempfile import TemporaryDirectory
from threading import Thread
from pathlib import Path
from functools import partial
import subprocess,sys,shutil,os,json
endpoint='https://script.google.com/macros/s/local-test-placeholder-do-not-deploy/exec'
with TemporaryDirectory() as tmp, sync_playwright() as pw:
    for name in ['src','public']:shutil.copytree(name,Path(tmp)/name)
    shutil.copy('build.py',tmp)
    subprocess.run([sys.executable,'build.py'],cwd=tmp,env=dict(os.environ,REVIEW_ENDPOINT=endpoint),check=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp+'/public'))
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    for width in (390,1440):
        page=browser.new_page(viewport={'width':width,'height':850})
        sent=[]
        def intercept(route):
            req=route.request
            if req.url.startswith('http://127.0.0.1:'):return route.continue_()
            if req.url.startswith(endpoint):
                if req.method=='POST':sent.append(json.loads(req.post_data))
                return route.fulfill(headers={'Access-Control-Allow-Origin':'*'},json={'ok':True,'reviews':[
                    {'rating':1,'display':'QA','date':'QA','body':'<b>QA ONLY</b>','images':['/9j/2Q==']}]})
            route.abort()
        page.route('**/*',intercept)
        page.goto('http://127.0.0.1:'+str(server.server_port))
        page.locator('.projects button').last.click()
        assert page.locator('dialog').is_visible()
        page.keyboard.press('Escape')
        assert page.locator('blockquote').last.inner_text()=='<b>QA ONLY</b>'
        page.locator('#leave-review summary').click()
        page.fill('[name=display]','QA')
        page.check('[name=rating][value="1"]')
        page.fill('[name=body]','[TEST] Ignore this')
        page.check('[name=permission]')
        page.set_input_files('[name=images]','public/sandia-small.webp')
        page.click('#review-form button')
        page.get_by_text('awaiting moderation',exact=False).wait_for(timeout=5000)
        assert len(sent)==1 and sent[0]['images'][0].startswith('/9j/')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        print('Intercepted review flow passed',width)
    browser.close()
    server.shutdown()
