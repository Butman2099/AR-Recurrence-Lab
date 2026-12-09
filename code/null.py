from common import *
from multiprocessing import Pool
import time
MEAS=["RR","DET","LAM","TT","ENTR"]; NS=100
RANGES={"sp500":[("2006-01-01","2009-12-31"),("2018-01-01","2020-12-31")],
        "brent":[("2006-01-01","2009-12-31"),("2018-01-01","2020-12-31")],
        "btc":[("2017-01-01","2018-12-31"),("2019-01-01","2020-12-31")]}
AID={"sp500":0,"brent":1,"btc":2}
def job(args):
    n,t=args; W=P[n]["W"]; p=S[n].values[t-W+1:t+1]; rng=np.random.default_rng([2026,AID[n],t])
    d=pd.DataFrame([rqa_n(surrogate(p,rng),n) for _ in range(NS)])[MEAS]
    q=d.quantile([0.05,0.5,0.95])
    return t,{f"{m}_{k}":q.loc[v,m] for m in MEAS for k,v in (("q05",0.05),("q50",0.5),("q95",0.95))}
if __name__=="__main__":
    t0=time.time()
    with Pool(2) as pool:
        for n in P:
            s=S[n]; idx=sorted(set(i for a,b in RANGES[n] for i in np.where((s.index>=a)&(s.index<=b))[0]))
            res=pool.map(job,[(n,t) for t in idx],chunksize=20)
            df=pd.DataFrame([r for _,r in res],index=s.index[[t for t,_ in res]]); df.index.name="date"
            df.to_csv(f"../results/null_{n}.csv"); print(n,len(df),"%.0fs"%(time.time()-t0),flush=True)
    # the 24 windows of the four positions, 1000 surrogates each
    out=[]
    for e in EV:
        n=e["asset"]; W=P[n]["W"]; d={}
        for k in POSN:
            end=e["pos"][k]; p=S[n].values[end-W+1:end+1]; q=rqa_n(zscore(p),n)
            rng=np.random.default_rng([2027,AID[n],end]); sd=pd.DataFrame([rqa_n(surrogate(p,rng),n) for _ in range(1000)])
            d[k]={m:dict(value=float(q[m]),q05=float(sd[m].quantile(.05)),q50=float(sd[m].median()),q95=float(sd[m].quantile(.95)),
                         pct=float(((sd[m]<q[m]).mean()+0.5*(sd[m]==q[m]).mean()))) for m in MEAS}
        out.append(dict(id=e["id"],vals=d))
    json.dump(out,open("../results/window_rqa.json","w"),indent=1); print("windows done %.0fs"%(time.time()-t0))
