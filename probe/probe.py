import requests, json, io, zipfile
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def go(n,f):
    try: print("##",n,"=>",str(f()).replace("\n"," | ").replace("\r","")[:1500],flush=True)
    except Exception as e: print("##",n,"=> FAIL",type(e).__name__,str(e)[:150],flush=True)
s=requests.Session();s.headers.update(UA)
def api(p,ref="https://www.nseindia.com/"):
    s.get(ref,timeout=20); return s.get("https://www.nseindia.com/api/"+p,headers={"Referer":ref},timeout=20)
def ms():
    j=api("marketStatus").json(); return {k:v for k,v in j.items() if k!="marketState"}
go("status extra",ms)
go("holidays FO",lambda:[x["tradingDate"] for x in api("holiday-master?type=trading").json()["FO"]])
go("chain v3 info",lambda:api("option-chain-contract-info?symbol=NIFTY","https://www.nseindia.com/option-chain").text[:300])
go("chain v3",lambda:(lambda r:(r.status_code,r.text[:900]))(api("option-chain-v3?type=Indices&symbol=NIFTY&expiry=29-Dec-2026","https://www.nseindia.com/option-chain")))
A="https://nsearchives.nseindia.com/"
def g(u): r=s.get(u,timeout=30); return r.status_code,len(r.content),r.text[:1300]
go("indices close",lambda:g(A+"content/indices/ind_close_all_24122026.csv"))
go("participant oi",lambda:g(A+"content/nsccl/fao_participant_oi_24122026.csv"))
go("participant oi prev",lambda:g(A+"content/nsccl/fao_participant_oi_23122026.csv"))
def bh():
    r=s.get(A+"content/fo/BhavCopy_NSE_FO_0_0_0_20261224_F_0000.csv.zip",timeout=40); z=zipfile.ZipFile(io.BytesIO(r.content)); t=z.read(z.namelist()[0]).decode().splitlines()
    n=[x for x in t if ",NIFTY," in x]; return t[0],n[0],[x for x in n if ",IDF," in x][:2],len(n)
go("fo bhavcopy",bh)
def y(sy,rg="1mo"):
    r=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sy}?range={rg}&interval=1d",headers=UA,timeout=15).json()["chart"]["result"][0]
    q=r["indicators"]["quote"][0]; return r["meta"].get("regularMarketTime"),r["meta"].get("exchangeTimezoneName"),r["timestamp"][-4:],q["high"][-4:],q["low"][-4:],q["close"][-4:]
for k in ("%5ENSEI","%5EGSPC","%5EN225","%5EHSI","%5EKS11","BZ=F","ES=F","%5EINDIAVIX"): go("y "+k,lambda:y(k))
go("fii moneycontrol",lambda:g("https://api.moneycontrol.com/mcapi/v1/fii-dii/overview"))
go("fii groww",lambda:(lambda t:(t[0],t[1]))(g("https://groww.in/fii-dii-data")))
go("fii nsearch",lambda:g(A+"content/fo/fii_stats_24-Dec-2026.xls")[:2])
go("gift moneycontrol",lambda:g("https://priceapi.moneycontrol.com/pricefeed/notapplicable/inidicesindia/in%3Bgsx"))
