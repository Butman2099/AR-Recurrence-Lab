import sys, json; sys.path.insert(0,'.')
from rqa_core import *; from style import *
# v3 (revision after review): ONE embedding for the 3D portraits, the RPs and the RQA
# window-standardised closing prices, m=3, tau = median first AMI minimum per asset, Euclidean norm, eps=0.3
P = {"sp500":dict(W=250,tauv=9),"brent":dict(W=250,tauv=10),"btc":dict(W=100,tauv=5)}
MV, EPS, THEILER = 3, 0.3, 1
EV = json.load(open("../results/events.json"))
S = {n: load(n) for n in P}            # raw prices
ROLL, BAND = {}, {}
import os
for n in P:
    f=f"../results/rqa_{n}.csv"
    if os.path.exists(f): ROLL[n]=pd.read_csv(f, index_col=0, parse_dates=True)
    f=f"../results/null_{n}.csv"
    if os.path.exists(f): BAND[n]=pd.read_csv(f, index_col=0, parse_dates=True)
POSN = ["calm","early","late","crash"]
POSLAB = {"calm":"Calm","early":"Early pre-crash","late":"Late pre-crash","crash":"Crash"}
def window(e, k):
    n=e["asset"]; W=P[n]["W"]; end=e["pos"][k]
    return zscore(S[n].values[end-W+1:end+1]), S[n].index[end-W+1], S[n].index[end]
def rp(x, n, eps=EPS): return recmat(x, MV, P[n]["tauv"], eps)[0]
def rqa_n(x, n, eps=EPS): return rqa(rp(x, n, eps), theiler=THEILER)
def surrogate(prices, rng):
    """random-walk null: shuffle the daily log-returns of the window, keep first and last price"""
    r=np.diff(np.log(prices)); q=np.concatenate([[0.0],np.cumsum(rng.permutation(r))])
    return zscore(np.exp(q))
def band(n, a=None, b=None):
    """null band (5/50/95 % of 100 surrogates per window), smoothed with an 11-observation centred moving
    average to reduce Monte Carlo noise"""
    return BAND[n].rolling(11, center=True, min_periods=1).mean()[a:b]
