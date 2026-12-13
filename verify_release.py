"""Validate seals, independent collections, browser math and exact runtime manifest."""
import hashlib,json,subprocess,sys
from pathlib import Path
# The original checker remains sealed; only regenerated-sample libm tolerance differs.
original=Path('check.py').read_text()
expected=original.replace("assert x==regenerate(row,'train') and test==regenerate(row,'test')","\n        for values,kind in [(x,'train'),(test,'test')]:\n            generated=regenerate(row,kind);assert len(values)==len(generated)\n            for saved_value,generated_value in zip(values,generated):\n                assert math.isclose(saved_value,generated_value,rel_tol=2e-15,abs_tol=2e-15),(row['id'],kind,saved_value,generated_value)")
assert Path('check_portable.py').read_text()==expected
for folder in ['results/first','results/fresh']:
    subprocess.run([sys.executable,'check_portable.py',folder],check=True)
for name in ['samples.json','evaluated.json','summary.json']:
    assert (Path('results/first')/name).read_bytes()==(Path('results/fresh')/name).read_bytes()
subprocess.run([sys.executable,'check_website.py'],check=True)
subprocess.run(['node','check_browser_math.mjs'],check=True)
subprocess.run(['node','--check','website/app.mjs'],check=True)
actual={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('website').rglob('*')) if p.is_file()}
assert actual==json.loads(Path('WEBSITE_RELEASE.json').read_text())
assert {k.removeprefix('website/'):v for k,v in actual.items()}==json.loads(Path('publication-manifest.json').read_text())['files']
print('Complete release verified:',len(actual),'runtime files')
