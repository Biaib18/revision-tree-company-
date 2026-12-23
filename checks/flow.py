"""Local-only integration tests. Use mock delivery and never send an SMS."""
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial
from urllib.parse import parse_qs, unquote
from threading import Thread
import os, shutil, subprocess, sys

endpoint='https://script.google.com/macros/s/local-test-placeholder-do-not-deploy/exec'
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy',Path('render.yaml').read_text().split('value: "')[-1].split('"')[0])
        super().end_headers()
    def log_message(self,*args):
        pass
with TemporaryDirectory() as temp, sync_playwright() as p:
    path=Path(temp)
    for f in ['src','public']:
        shutil.copytree(f,path/f)
    shutil.copy('build.py',path)
    subprocess.run([sys.executable,'build.py'],check=True,cwd=path,env=dict(os.environ,ESTIMATE_ENDPOINT=endpoint))
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(path/'public')))
    Thread(target=server.serve_forever,daemon=True).start()
    local='http://127.0.0.1:'+str(server.server_port)+'/'
    browser=p.chromium.launch(executable_path=shutil.which('chromium'))
    page=browser.new_page(viewport={'width':390,'height':844})
    sent=[]
    def intercept(route):
        if route.request.url.startswith(local):return route.continue_()
        if route.request.url==endpoint and route.request.method=='POST':
            sent.append(parse_qs(route.request.post_data))
            return route.fulfill(status=200,body='LOCAL TEST ONLY')
        route.abort()
    page.route('**/*',intercept)
    page.goto(local+'tree-removal/')
    page.locator('[name=area]').fill('Four Hills')
    page.locator('[name=notes]').fill('[TEST] No callback needed.')
    page.locator('[type=submit]').click()
    assert not sent
    page.locator('[name=callback]').fill('505-555-0100')
    page.locator('[type=submit]').click()
    page.wait_for_url(endpoint)
    assert sent==[{'area':['Four Hills'],'job':['Tree removal'],'notes':['[TEST] No callback needed.'],'callback':['505-555-0100']}]
    print('Local callback UI, required fields, web POST and CSP passed. Destination mocked.')
    browser.close()
    server.shutdown()
