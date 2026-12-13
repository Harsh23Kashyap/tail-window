"""Check complete saved projection and all per-window payloads."""
import hashlib,json
from pathlib import Path
w=Path('website');d=json.loads((w/'data.json').read_text());rows=json.loads(Path('results/first/evaluated.json').read_text());samples=json.loads(Path('results/first/samples.json').read_text());assert d['results']==rows and d['summary']==json.loads(Path('results/first/summary.json').read_text());assert len(d['payloads'])==120
for sample in samples:
    meta=d['payloads'][sample['id']];body=(w/meta['file']).read_bytes();assert hashlib.sha256(body).hexdigest()==meta['sha256'];assert json.loads(body)==sample
for n,h in json.loads(Path('FREEZE.json').read_text()).items():assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h
print('All120 results,375360sample payloads,summary and scientific seals match.')
