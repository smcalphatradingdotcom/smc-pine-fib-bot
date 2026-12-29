import yfinance as yf, json
import os; os.makedirs("morning/data",exist_ok=True)
T={"nifty":"^NSEI","banknifty":"^NSEBANK","vix":"^INDIAVIX","sp500":"^GSPC","nasdaq":"^IXIC","dow":"^DJI","nikkei":"^N225","hangseng":"^HSI","kospi":"^KS11","crude":"BZ=F","usdinr":"INR=X"}
o={}
for k,s in T.items():
    try:
        d=yf.Ticker(s).history(period="3mo",interval="1d").dropna(subset=["Close"])
        o[k]=[[str(i.date())]+[round(float(x),2) for x in r] for i,r in zip(d.index,d[["Open","High","Low","Close"]].values)][-45:]
    except Exception as e:o[k]=str(e)
d=yf.Ticker("^NSEI").history(period="10d",interval="15m")
o["n15"]=[[str(i)]+[round(float(x),2) for x in r] for i,r in zip(d.index,d[["Open","High","Low","Close"]].values)]
# longer Nifty history for the multi-timeframe level logic (tools/nifty_logic.py)
for k,per,iv in (("nd","1y","1d"),("nw","2y","1wk"),("nm","5y","1mo")):
    try:
        d=yf.Ticker("^NSEI").history(period=per,interval=iv).dropna(subset=["Close"])
        o[k]=[[str(i.date())]+[round(float(x),2) for x in r] for i,r in zip(d.index,d[["Open","High","Low","Close"]].values)]
    except Exception as e:o[k]=str(e)
json.dump(o,open("morning/data/market.json","w"))
