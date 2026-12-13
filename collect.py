"""Collect the frozen authored cohort. Refuse to overwrite preserved evidence."""
import hashlib,json,math,random,sys
from pathlib import Path

def quantile(values,p):
    s=sorted(values);i=(len(s)-1)*p;lo=math.floor(i);a=i-lo
    return s[lo]*(1-a)+s[min(lo+1,len(s)-1)]*a

def observations(family,n,seed):
    rng=random.Random(seed);out=[]
    for _ in range(n):
        rate=.1 if family=='mixture' and rng.random()>=.9 else 1.
        u=rng.random()
        x=1+8*u if family=='uniform' else -math.log1p(-u)/rate
        if family=='shifted_exponential':x+=3
        if family=='quantized_exponential':x=math.ceil(x*2)/2
        out.append(x)
    return out

def diagnose(x):
    probs=[.80,.85,.90,.95,.99];qs=[quantile(x,p) for p in probs]
    ys=[math.log1p(-p) for p in probs];mx=sum(qs)/5;my=sum(ys)/5
    ss=sum((q-mx)**2 for q in qs)
    slope=sum((q-mx)*(y-my) for q,y in zip(qs,ys))/ss if ss>1e-20 else 0.
    intercept=my-slope*mx
    residual=sum((y-(intercept+slope*q))**2 for q,y in zip(qs,ys))
    total=sum((y-my)**2 for y in ys);r2=1-residual/total
    gap=qs[-1]-qs[-2];gamma=math.log(5)/gap if gap>1e-12 else None
    literal=math.log(99/95)/gap if gap>1e-12 else None
    support=sum(v>qs[-2] for v in x)
    guards={'window_support':len(x)>=400,'upper_tail_support':support>=20,'distinct_quantiles':len(set(qs))==5,'positive_slope':slope<0,'linear_tail':r2>=.98}
    ratio=qs[-1]/qs[-2];target=max(200/(1+4*max(ratio-1,0)),1)
    return {'quantiles':qs,'gamma_eq9':gamma,'gamma_appendix':literal,'multi_gamma':-slope,'multi_intercept':intercept,'multi_r2':r2,'tail_support':support,'guards':guards,'accepted':all(guards.values()),'ratio':ratio,'ratio_target':target,'ratio_ema_from10':10+.3*(target-10)}

def predict(model,t,d,x):
    if model=='guarded':model='multi' if d['accepted'] else 'eq9'
    if model in ['eq9','appendix']:
        g=d['gamma_eq9' if model=='eq9' else 'gamma_appendix']
        if g is not None:return min(1.,.05*math.exp(max(-745,min(700,-g*(t-d['quantiles'][3])))))
    if model=='multi' and d['multi_gamma']>0:
        return min(1.,math.exp(max(-745,min(700,d['multi_intercept']-d['multi_gamma']*t))))
    return sum(v>t for v in x)/len(x)

def collect(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    assert not any(out.iterdir()),'Refuse overwrite'
    freeze=json.loads(Path('FREEZE.json').read_text())
    for name,sha in freeze.items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
    data=[];results=[];models=['eq9','appendix','multi','guarded','empirical']
    for row in json.loads(Path('cohort.json').read_text()):
        train=observations(row['family'],row['n'],row['train_seed']);test=observations(row['family'],row['test_n'],row['test_seed']);d=diagnose(train)
        thresholds=[quantile(train,p) for p in [.95,.97,.99,.995]]
        actual=[sum(v>t for v in test)/len(test) for t in thresholds]
        predictions={m:[predict(m,t,d,train) for t in thresholds] for m in models}
        losses={m:sum((a-b)**2 for a,b in zip(predictions[m],actual))/4 for m in models}
        data.append({**row,'train':train,'test':test})
        results.append({'id':row['id'],'family':row['family'],'n':row['n'],'diagnostics':d,'thresholds':thresholds,'heldout_survival':actual,'predictions':predictions,'losses':losses})
    summary={'windows':len(results),'accepted':sum(r['diagnostics']['accepted'] for r in results),'mean_losses':{m:sum(r['losses'][m] for r in results)/len(results) for m in models},'groups':[]}
    for family in dict.fromkeys(r['family'] for r in results):
        for n in [256,2000]:
            rs=[r for r in results if r['family']==family and r['n']==n]
            summary['groups'].append({'family':family,'n':n,'windows':len(rs),'accepted':sum(r['diagnostics']['accepted'] for r in rs),'mean_losses':{m:sum(r['losses'][m] for r in rs)/len(rs) for m in models}})
    for control in ['eq9','multi','empirical']:
        delta=[r['losses'][control]-r['losses']['guarded'] for r in results]
        summary[control+'_minus_guarded']={'mean':sum(delta)/len(delta),'improve':sum(v>1e-15 for v in delta),'worse':sum(v< -1e-15 for v in delta),'tie':sum(abs(v)<=1e-15 for v in delta)}
    for name,obj in [('samples',data),('evaluated',results),('summary',summary)]:
        (out/(name+'.json')).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print('Saved',len(results),'windows; run independent checker before interpretation.')
if __name__=='__main__':collect(sys.argv[1])
