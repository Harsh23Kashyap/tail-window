"""Build identities only; do not generate observations before the freeze."""
import json
from pathlib import Path
families=['exponential','shifted_exponential','uniform','mixture','quantized_exponential']
rows=[]
for fi,family in enumerate(families):
    for seed in range(12):
        for si,n in enumerate([256,2000]):
            base=841000+10000*fi+100*seed+si
            rows.append({'id':f'W{len(rows)+1:03d}','family':family,'seed_index':seed,'n':n,'train_seed':base,'test_seed':base+5000000,'test_n':2000})
Path('cohort.json').write_text(json.dumps(rows,indent=2)+'\n')
