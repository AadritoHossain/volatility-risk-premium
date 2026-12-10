import unittest
import numpy as np
import pandas as pd
from src.research_options import price, implied_vol, calibrate_chain
from src.historical_study import build_panel, expanding_forecast


class ResearchTests(unittest.TestCase):
    def test_textbook_price(self):
        self.assertAlmostEqual(price(100,100,1,.05,.2),10.450583572,places=7)

    def test_dividend_put_call_parity_and_iv(self):
        S,K,T,r,q,sigma=100,105,.5,.04,.015,.27
        c=price(S,K,T,r,sigma,q)
        p=price(S,K,T,r,sigma,q,"put")
        self.assertAlmostEqual(c-p,S*np.exp(-q*T)-K*np.exp(-r*T),places=9)
        self.assertAlmostEqual(implied_vol(p,S,K,T,r,q,"put"),sigma,places=9)

    def test_snapshot(self):
        self.assertAlmostEqual(implied_vol(9.83,691.9600219726562,692,28/365,.05),
                               .11088146130302426,places=9)

    def test_bad_quotes(self):
        with self.assertRaises(ValueError):
            implied_vol(0,100,90,.1,.05)
        c=price(100,100,.1,.05,.2)
        chain=pd.DataFrame({"strike":[100,100,100],"bid":[c-.01,0,3],
                            "ask":[c+.01,1,2]})
        result=calibrate_chain(chain,100,.1,.05)
        self.assertEqual(result.status.eq("accepted").sum(),1)

    def test_forward_window_and_no_leakage(self):
        dates=pd.bdate_range("2003-01-01","2018-12-21")
        rng=np.random.default_rng(42)
        p=pd.Series(100*np.exp(np.cumsum(rng.normal(0,.01,len(dates)))),index=dates)
        v=pd.Series(.2,index=dates)
        panel=build_panel(p,v)
        d=panel.index[10]
        j=p.index.get_loc(d)
        self.assertAlmostEqual(panel.loc[d,"forward_return"],p.iloc[j+21]/p.iloc[j]-1)
        self.assertAlmostEqual(panel.loc[d,"trailing_variance"],
             12*np.sum(np.log(p).diff().iloc[j-20:j+1]**2))
        p2=p.copy()
        p2.loc[p2.index>d]*=2
        panel2=build_panel(p2,v)
        self.assertAlmostEqual(panel.loc[d,"signal"],panel2.loc[d,"signal"])
        forecast=expanding_forecast(panel)
        self.assertTrue((forecast.last_label<=forecast.index).all())
        self.assertTrue((forecast.train_n>=60).all())


if __name__=="__main__":
    unittest.main()
