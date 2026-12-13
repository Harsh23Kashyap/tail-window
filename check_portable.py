"""Independent recomputation; does not import the collector."""
import hashlib,json,math,random,sys
from fractions import Fraction
from pathlib import Path

def close(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),(a.keys(),b.keys())
        for k in a:close(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):close(x,y)
    elif isinstance(a,(int,float)) and not isinstance(a,bool):assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-12),(a,b)
    else:assert a==b,(a,b)

def q(x,p):
    s=sorted(x);loc=(len(x)-1)*Fraction(str(p));k=loc.numerator//loc.denominator;f=float(loc-k)
    return s[k]+f*(s[min(k+1,len(s)-1)]-s[k])

def derive(x):
    ps=[.8,.85,.9,.95,.99];xx=[q(x,p) for p in ps];yy=[math.log(1-p) for p in ps]
    pairs=[(xx[i]-xx[j],yy[i]-yy[j]) for i in range(5) for j in range(i)]
    denom=math.fsum(dx*dx for dx,dy in pairs)
    b=math.fsum(dx*dy for dx,dy in pairs)/denom if denom>5e-20 else 0
    a=math.fsum(yy)/5-b*math.fsum(xx)/5
    r2=1-math.fsum((y-a-b*t)**2 for t,y in zip(xx,yy))/math.fsum((y-math.fsum(yy)/5)**2 for y in yy)
    gap=xx[4]-xx[3];g=math.log(5)/gap if gap>1e-12 else None
    literal=(math.log(99)-math.log(95))/gap if gap>1e-12 else None
    support=len([v for v in x if v>xx[3]])
    guards={'window_support':len(x)>=400,'upper_tail_support':support>=20,'distinct_quantiles':len(set(xx))==5,'positive_slope':b<0,'linear_tail':r2>=.98}
    ratio=xx[4]/xx[3];target=max(200/(1+4*max(ratio-1,0)),1)
    return {'quantiles':xx,'gamma_eq9':g,'gamma_appendix':literal,'multi_gamma':-b,'multi_intercept':a,'multi_r2':r2,'tail_support':support,'guards':guards,'accepted':all(guards.values()),'ratio':ratio,'ratio_target':target,'ratio_ema_from10':.7*10+.3*target}

def survival(m,t,d,x):
    if m=='guarded':m='multi' if d['accepted'] else 'eq9'
    if m=='multi' and d['multi_gamma']>0:
        return min(1.,math.exp(min(700,max(-745,d['multi_intercept']-d['multi_gamma']*t))))
    if m in ('eq9','appendix'):
        g=d['gamma_eq9' if m=='eq9' else 'gamma_appendix']
        if g is not None:return min(1.,math.exp(min(700,max(-745,-g*(t-d['quantiles'][3]))))*.05)
    return math.fsum(1 for v in x if v>t)/len(x)

def regenerate(row,kind):
    rng=random.Random(row[kind+'_seed']);values=[]
    for _ in range(row['n'] if kind=='train' else row['test_n']):
        f=row['family'];rate=1
        if f=='mixture':rate=1 if rng.random()<.9 else .1
        u=rng.random();z=-math.log1p(-u)/rate
        if f=='uniform':z=1+8*u
        elif f=='shifted_exponential':z+=3
        elif f=='quantized_exponential':z=math.ceil(2*z)/2
        values.append(z)
    return values

def main(folder):
    for name,sha in json.loads(Path('FREEZE.json').read_text()).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
    p=Path(folder);samples=json.loads((p/'samples.json').read_text());evaluated=json.loads((p/'evaluated.json').read_text());cohort=json.loads(Path('cohort.json').read_text());models=['eq9','appendix','multi','guarded','empirical'];out=[];count=0
    assert len(samples)==len(evaluated)==len(cohort)==120
    for row,saved,result in zip(cohort,samples,evaluated):
        close(row,{k:saved[k] for k in row});x=saved['train'];test=saved['test']
        
        for values,kind in [(x,'train'),(test,'test')]:
            generated=regenerate(row,kind);assert len(values)==len(generated)
            for saved_value,generated_value in zip(values,generated):
                assert math.isclose(saved_value,generated_value,rel_tol=2e-15,abs_tol=2e-15),(row['id'],kind,saved_value,generated_value)
        d=derive(x);close(d,result['diagnostics']);ts=[q(x,p) for p in [.95,.97,.99,.995]]
        actual=[len([v for v in test if v>t])/len(test) for t in ts]
        pred={m:[survival(m,t,d,x) for t in ts] for m in models}
        losses={m:math.fsum((a-b)**2 for a,b in zip(pred[m],actual))/4 for m in models}
        expected={'id':row['id'],'family':row['family'],'n':row['n'],'diagnostics':d,'thresholds':ts,'heldout_survival':actual,'predictions':pred,'losses':losses};close(expected,result);out.append(expected)
        scaled=derive([v*1000 for v in x]);close(scaled['ratio'],d['ratio']);close(scaled['ratio_target'],d['ratio_target']);close(scaled['accepted'],d['accepted'])
        for key in ['gamma_eq9','gamma_appendix','multi_gamma']:
            if d[key] is not None:close(scaled[key]*1000,d[key])
        for m in models:
            for t in ts:close(survival(m,t*1000,scaled,[v*1000 for v in x]),survival(m,t,d,x));count+=1
    summary={'windows':120,'accepted':sum(r['diagnostics']['accepted'] for r in out),'mean_losses':{m:math.fsum(r['losses'][m] for r in out)/120 for m in models},'groups':[]}
    for family in dict.fromkeys(r['family'] for r in out):
        for n in [256,2000]:
            rs=[r for r in out if r['family']==family and r['n']==n]
            summary['groups'].append({'family':family,'n':n,'windows':12,'accepted':sum(r['diagnostics']['accepted'] for r in rs),'mean_losses':{m:math.fsum(r['losses'][m] for r in rs)/12 for m in models}})
    for m in ['eq9','multi','empirical']:
        ds=[r['losses'][m]-r['losses']['guarded'] for r in out]
        summary[m+'_minus_guarded']={'mean':math.fsum(ds)/120,'improve':sum(v>1e-15 for v in ds),'worse':sum(v< -1e-15 for v in ds),'tie':sum(abs(v)<=1e-15 for v in ds)}
    close(summary,json.loads((p/'summary.json').read_text()))
    priority_checks=0
    for arrival in [0,.01,.1]:
        for work in [(256,4096),(1024,8192)]:
            for gamma in [1,10]:
                def phi(a,w,g,alpha):return a-math.log(1/(-math.expm1(-g*alpha*w)))/g
                first=[phi(0,work[0],gamma,64e-6),phi(arrival,work[1],gamma,64e-6)]
                converted=[phi(0,work[0],gamma/1000,.064),phi(arrival*1000,work[1],gamma/1000,.064)]
                close([v/1000 for v in converted],first);assert (first[0]<=first[1])==(converted[0]<=converted[1]);priority_checks+=1
    print(json.dumps({'independent_windows':120,'saved_samples_regenerated':sum(len(s['train'])+len(s['test']) for s in samples),'predictions_scaled_checked':count,'priority_unit_checks':priority_checks,'all_metrics_and_guards_checked':True}))
if __name__=='__main__':main(sys.argv[1])
