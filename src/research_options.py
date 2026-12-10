"""European Black–Scholes–Merton benchmark with continuous dividend yield."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq


def price(S, K, T, r, sigma, q=0.0, kind="call"):
    if not np.isfinite([S,K,T,r,sigma,q]).all() or min(S,K,T,sigma)<=0:
        raise ValueError("Finite inputs and positive S, K, T, sigma required")
    if kind not in ("call","put"):
        raise ValueError("kind must be call or put")
    d1 = (np.log(S/K)+(r-q+sigma*sigma/2)*T)/(sigma*np.sqrt(T))
    d2 = d1-sigma*np.sqrt(T)
    a,b = S*np.exp(-q*T),K*np.exp(-r*T)
    if kind=="call":
        return float(a*norm.cdf(d1)-b*norm.cdf(d2))
    return float(b*norm.cdf(-d2)-a*norm.cdf(-d1))


def implied_vol(mid,S,K,T,r,q=0.0,kind="call"):
    if not np.isfinite([mid,S,K,T,r,q]).all() or min(S,K,T)<=0:
        raise ValueError("Invalid quote or inputs")
    if kind not in ("call","put"):
        raise ValueError("kind must be call or put")
    a,b = S*np.exp(-q*T),K*np.exp(-r*T)
    lower,upper = (max(a-b,0),a) if kind=="call" else (max(b-a,0),b)
    if not lower < mid < upper:
        raise ValueError("Mid outside strict European price bounds")
    f = lambda sigma: price(S,K,T,r,sigma,q,kind)-mid
    if f(1e-6)*f(5.0)>0:
        raise ValueError("IV outside configured numerical bracket")
    return float(brentq(f,1e-6,5.0))


def calibrate_chain(chain,S,T,r,q=0.0,kind="call",max_relative_spread=.25):
    """Retain one result per input row and a rejection reason for invalid quotes."""
    rows=[]
    for row in chain.itertuples(index=False):
        K,bid,ask = float(row.strike),float(row.bid),float(row.ask)
        mid=(bid+ask)/2
        iv=np.nan
        reason="accepted"
        if not np.isfinite([K,bid,ask]).all() or K<=0 or bid<=0 or ask<bid:
            reason="invalid bid/ask/strike"
        elif (ask-bid)/mid>max_relative_spread:
            reason="wide spread"
        else:
            try:
                iv=implied_vol(mid,S,K,T,r,q,kind)
            except ValueError as error:
                reason=str(error)
        rows.append(dict(strike=K,bid=bid,ask=ask,mid=mid,iv=iv,
                         log_moneyness=np.log(K/S) if K>0 and S>0 else np.nan,
                         status=reason))
    import pandas as pd
    return pd.DataFrame(rows)
