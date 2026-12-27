"""Test a temporary callback build without any live email traffic."""
import os
import shutil
import subprocess
import tempfile
import sys
import pathlib
with tempfile.TemporaryDirectory() as folder:
    folder = pathlib.Path(folder)
    for d in ['public','src','checks']:
        shutil.copytree(d,folder/d)
    shutil.copy('build.py',folder)
    env=os.environ.copy()
    endpoint='https://script.google.com/macros/s/local-test-placeholder-do-not-deploy/exec'
    env['ESTIMATE_ENDPOINT']=endpoint
    env['GOOGLE_SITE_VERIFICATION']='test-in-temporary-build-only'
    subprocess.run([sys.executable,'build.py'],cwd=folder,env=env,check=True)
    subprocess.run([sys.executable,'checks/site.py'],cwd=folder,check=True)
    for p in (folder/'public').rglob('index.html'):
        assert ('name="google-site-verification" content="test-in-temporary-build-only"' in p.read_text()) == (p.parent==folder/'public')
        if p.parent.name=='privacy':
            assert 'Google Apps Script' in p.read_text()
        elif p.parent.name=='estimate-terms':
            assert 'name="callback"' not in p.read_text()
        else:
            assert 'action="'+endpoint+'"' in p.read_text() and 'name="callback"' in p.read_text()
    print('Callback build test passed, no network requests')
