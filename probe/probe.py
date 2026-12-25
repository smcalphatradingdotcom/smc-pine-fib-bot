import requests, json, re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def go(n,f):
    try: print("##",n,"=>",str(f()).replace("\n"," ")[:1500],flush=True)
    except Exception as e: print("##",n,"=> FAIL",type(e).__name__,str(e)[:150],flush=True)
def nd(u,key):
    t=requests.get(u,headers=UA,timeout=25); m=re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>',t.text,re.S)
    s=m.group(1) if m else t.text; i=s.lower().find(key.lower()); return t.status_code,bool(m),i,s[max(0,i-300):i+900] if i>=0 else s[:300]
go("groww fii",lambda:nd("https://groww.in/fii-dii-data",'"fii"'))
go("groww gift",lambda:nd("https://groww.in/indices/global-indices/sgx-nifty",'livePrice'))
go("groww gift2",lambda:nd("https://groww.in/indices/global-indices/sgx-nifty",'"value"'))
go("bse fii",lambda:(lambda r:(r.status_code,r.text[:600]))(requests.get("https://api.bseindia.com/BseIndiaAPI/api/CatwiseTurnover/w?flag=0",headers=dict(UA,Referer="https://www.bseindia.com/"),timeout=20)))
go("mc fii",lambda:nd("https://www.moneycontrol.com/markets/fii-dii-data/cash/",'"fiiNet"'))
go("investing gift",lambda:(lambda r:(r.status_code,re.findall(r'instrument-price-last[^>]*>([^<]+)',r.text)[:2]))(requests.get("https://www.investing.com/indices/s-p-cnx-nifty-futures",headers=UA,timeout=20)))
