import yfinance as yf, json, os
os.makedirs("morning/data", exist_ok=True)
d=yf.Ticker("^NSEI").history(period="60d",interval="5m")
json.dump([[str(i)]+[round(float(x),2) for x in r] for i,r in zip(d.index,d[["Open","High","Low","Close"]].values)],open("morning/data/n5.json","w"))
