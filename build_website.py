"""Project saved evidence into the static review desk without rescoring it."""
import hashlib,json
from pathlib import Path
root=Path('website');samples=json.loads(Path('results/first/samples.json').read_text());evaluated=json.loads(Path('results/first/evaluated.json').read_text());files={}
for sample in samples:
    name='windows/'+sample['id']+'.json';body=(json.dumps(sample,separators=(',',':'))+'\n').encode();(root/name).write_bytes(body);files[sample['id']]={'file':name,'sha256':hashlib.sha256(body).hexdigest()}
index={'schema':1,'freeze_commit':'5e10627','summary':json.loads(Path('results/first/summary.json').read_text()),'results':evaluated,'payloads':files}
(root/'data.json').write_text(json.dumps(index,separators=(',',':'))+'\n')
