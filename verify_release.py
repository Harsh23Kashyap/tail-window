"""Validate seals, independent collections, browser math and exact runtime manifest."""
import hashlib,json,subprocess,sys
from pathlib import Path
for folder in ['results/first','results/fresh']:
    subprocess.run([sys.executable,'check.py',folder],check=True)
for name in ['samples.json','evaluated.json','summary.json']:
    assert (Path('results/first')/name).read_bytes()==(Path('results/fresh')/name).read_bytes()
subprocess.run([sys.executable,'check_website.py'],check=True)
subprocess.run(['node','check_browser_math.mjs'],check=True)
subprocess.run(['node','--check','website/app.mjs'],check=True)
actual={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('website').rglob('*')) if p.is_file()}
assert actual==json.loads(Path('WEBSITE_RELEASE.json').read_text())
assert {k.removeprefix('website/'):v for k,v in actual.items()}==json.loads(Path('publication-manifest.json').read_text())['files']
print('Complete release verified:',len(actual),'runtime files')
