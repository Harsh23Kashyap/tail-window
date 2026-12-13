export function quantile(values,p){const a=[...values].sort((x,y)=>x-y),i=(a.length-1)*p,k=Math.floor(i),f=i-k;return a[k]*(1-f)+a[Math.min(k+1,a.length-1)]*f;}
export function diagnose(x){
 const ps=[.8,.85,.9,.95,.99],qs=ps.map(p=>quantile(x,p)),ys=ps.map(p=>Math.log1p(-p));
 const mx=qs.reduce((a,b)=>a+b)/5,my=ys.reduce((a,b)=>a+b)/5,ss=qs.reduce((a,q)=>a+(q-mx)**2,0);
 const slope=ss>1e-20?qs.reduce((a,q,i)=>a+(q-mx)*(ys[i]-my),0)/ss:0,intercept=my-slope*mx;
 const r2=1-ys.reduce((a,y,i)=>a+(y-intercept-slope*qs[i])**2,0)/ys.reduce((a,y)=>a+(y-my)**2,0),gap=qs[4]-qs[3];
 const support=x.filter(v=>v>qs[3]).length,guards={window_support:x.length>=400,upper_tail_support:support>=20,distinct_quantiles:new Set(qs).size===5,positive_slope:slope<0,linear_tail:r2>=.98};
 const ratio=qs[4]/qs[3],target=Math.max(200/(1+4*Math.max(ratio-1,0)),1);
 return {quantiles:qs,gamma_eq9:gap>1e-12?Math.log(5)/gap:null,gamma_appendix:gap>1e-12?Math.log(99/95)/gap:null,multi_gamma:-slope,multi_intercept:intercept,multi_r2:r2,tail_support:support,guards,accepted:Object.values(guards).every(Boolean),ratio,ratio_target:target,ratio_ema_from10:10+.3*(target-10)};
}
export function predict(m,t,d,x){if(m==='guarded')m=d.accepted?'multi':'eq9';if(m==='multi'&&d.multi_gamma>0)return Math.min(1,Math.exp(Math.max(-745,Math.min(700,d.multi_intercept-d.multi_gamma*t))));if(['eq9','appendix'].includes(m)){const g=m==='eq9'?d.gamma_eq9:d.gamma_appendix;if(g!==null)return Math.min(1,.05*Math.exp(Math.max(-745,Math.min(700,-g*(t-d.quantiles[3])))));}return x.filter(v=>v>t).length/x.length;}
export function parseInput(text){const tokens=text.trim().split(/[\s,;]+/);if(!text.trim())throw Error('Paste latency values first.');if(tokens.length<20||tokens.length>20000)throw Error('Use 20 to 20,000 positive latency values.');if(tokens.some(t=>!/^\+?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(t)))throw Error('Use numbers separated by spaces, commas or new lines.');const x=tokens.map(Number);if(x.some(v=>!Number.isFinite(v)||v<=0||v>1e12))throw Error('Each value must be positive, finite and no larger than 1e12.');return x;}
