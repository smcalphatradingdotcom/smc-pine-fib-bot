import requests, json, csv, io
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def go(n,f):
    try: print("##",n,"=>",str(f())[:700],flush=True)
    except Exception as e: print("##",n,"=> FAIL",type(e).__name__,str(e)[:150],flush=True)
def yh(s,h="query1"):
    r=requests.get(f"https://{h}.finance.yahoo.com/v8/finance/chart/{s}?range=5d&interval=1d",headers=UA,timeout=15);m=r.json()["chart"]["result"][0]["meta"]
    return r.status_code,{k:m.get(k) for k in("regularMarketPrice","chartPreviousClose","regularMarketTime")}
for s in ("%5EGSPC","%5EIXIC","%5EDJI","%5EN225","%5EHSI","%5EINDIAVIX","BZ=F","INR=X"): go("yahoo "+s,lambda:yh(s))
go("yahoo q2",lambda:yh("%5EGSPC","query2"))
def cs(s): r=requests.get(f"https://stooq.com/q/l/?s={s}&f=sd2t2ohlcp&h&e=csv",headers=UA,timeout=15); return r.status_code,r.text[:200]
for s in ("^spx","^ndq","^nkx","^hsi"): go("stooq "+s,lambda:cs(s))
def nse(p):
    s=requests.Session();s.headers.update(UA);a=s.get("https://www.nseindia.com/reports/fii-dii",timeout=20).status_code
    r=s.get("https://www.nseindia.com/api/"+p,headers={"Referer":"https://www.nseindia.com/reports/fii-dii","Accept":"application/json"},timeout=20);return a,r.status_code,r.text[:600]
go("nse fii",lambda:nse("fiidiiTradeReact"))
go("nse holidays",lambda:nse("holiday-master?type=trading"))
go("nse marketStatus (gift)",lambda:nse("marketStatus"))
def master():
    t=requests.get("https://images.dhan.co/api-data/api-scrip-master.csv",timeout=90).text
    R=list(csv.DictReader(io.StringIO(t)));print(len(R))
    return [(r["SEM_SMST_SECURITY_ID"],r["SEM_EXM_EXCH_ID"],r["SEM_SEGMENT"],r["SEM_TRADING_SYMBOL"]) for r in R if r["SEM_SEGMENT"]=="I" and any(k in (r["SEM_TRADING_SYMBOL"]+r.get("SM_SYMBOL_NAME","")).upper() for k in("GIFT","VIX","SGX"))]+[(r["SEM_SMST_SECURITY_ID"],r["SEM_TRADING_SYMBOL"],r["SEM_EXPIRY_DATE"]) for r in R if r["SEM_INSTRUMENT_NAME"]=="FUTIDX" and r["SEM_TRADING_SYMBOL"].startswith("NIFTY-")]
go("dhan master",master)
