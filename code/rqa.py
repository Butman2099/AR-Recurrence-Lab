from common import *
import time
t0=time.time()
for n,p in P.items():
    s=S[n].values; W=p["W"]; rows=[]
    for t in range(W, len(s)+1):
        q=rqa_n(zscore(s[t-W:t]), n); q["date"]=S[n].index[t-1]; rows.append(q)
    df=pd.DataFrame(rows).set_index("date"); df.to_csv(f"../results/rqa_{n}.csv")
    print(n,len(df), "median RR %.3f DET %.2f LAM %.2f TT %.2f ENTR %.2f"%tuple(df[c].median() for c in ["RR","DET","LAM","TT","ENTR"]), "%.0fs"%(time.time()-t0))
# DET(t,eps) for BTC 2017-2018
n="btc"; W=P[n]["W"]; s=S[n]; idx=np.where((s.index>="2017-01-01")&(s.index<="2018-12-31"))[0]
epsg=np.round(np.arange(0.05,1.001,0.05),2); G=np.zeros((len(epsg),len(idx)))
for j,t in enumerate(idx):
    x=zscore(s.values[t-W+1:t+1]); Y=embed(x,MV,P[n]["tauv"]); D=np.sqrt(((Y[:,None,:]-Y[None,:,:])**2).sum(-1))
    for i,e in enumerate(epsg): G[i,j]=rqa((D<=e).astype(np.uint8),theiler=THEILER)["DET"]
np.savez("../results/btc_det_eps.npz", G=G, eps=epsg, dates=s.index[idx].values.astype("datetime64[D]").astype(str))
print("done %.0fs"%(time.time()-t0))
