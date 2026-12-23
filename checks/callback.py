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
    subprocess.run([sys.executable,'build.py'],cwd=folder,env=env,check=True)
    subprocess.run([sys.executable,'checks/site.py'],cwd=folder,check=True)
    for p in (folder/'public').rglob('index.html'):
        if p.parent.name=='privacy':
            assert 'Google Apps Script' in p.read_text()
        else:
            assert 'action="'+endpoint+'"' in p.read_text() and 'name="callback"' in p.read_text()
    print('Callback build test passed, no network requests')
