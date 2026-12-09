from common import *
MEAS=["RR","DET","LAM","TT","ENTR"]
def smooth(b): return b.rolling(11,center=True,min_periods=1).mean()
RANGES={"sp500":[("2006-01-01","2009-12-31"),("2019-01-01","2020-12-31")],"brent":[("2006-01-01","2009-12-31"),("2019-01-01","2020-12-31")],"btc":[("2017-01-01","2018-12-31"),("2019-01-01","2020-12-31")]}
for n in P:
    b=smooth(BAND[n]); r=ROLL[n].loc[b.index]
    for a,z in RANGES[n]:
        bb=b[a:z]; rr=r[a:z]
        print(f"== {n} {a[:4]}-{z[:4]}")
        for m in MEAS:
            up=rr[m]>bb[m+"_q95"]; dn=rr[m]<bb[m+"_q05"]
            s=f"  {m}: above {up.mean()*100:4.1f}%  below {dn.mean()*100:4.1f}% |"
            for lab,mask in (("UP",up),("DN",dn)):
                g=(mask!=mask.shift()).cumsum(); 
                for _,seg in rr[mask].groupby(g[mask]):
                    if len(seg)>=10:
                        ext=seg[m].max() if lab=="UP" else seg[m].min()
                        s+=f" {lab} {seg.index[0].date()}..{seg.index[-1].date()} ({len(seg)}d, ext {ext:.2f});"
            print(s)
