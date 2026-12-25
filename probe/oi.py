import premarket as p, json, requests, re
def go(n,f):
    try: print(n,"=>",str(f())[:1300],flush=True)
    except Exception as e: print(n,"=> FAIL",type(e).__name__,str(e)[:120],flush=True)
def shape(o,d=0):
    if isinstance(o,dict): return {k:shape(v,d+1) for k,v in list(o.items())[:14]} if d<5 else "{..}"
    if isinstance(o,list): return [len(o),shape(o[0],d+1)] if o else []
    return o if not isinstance(o,str) else o[:40]
def ctx(u,key,n=900):
    s=json.dumps(p.next_data(u)); i=s.find(key); return i, s[max(0,i-200):i+n]
go("groww chain oi",lambda:ctx("https://groww.in/options/nifty",'openInterest'))
go("groww chain props",lambda:list(p.next_data("https://groww.in/options/nifty")["props"]["pageProps"].keys()))
go("groww chain data",lambda:json.dumps(shape(p.next_data("https://groww.in/options/nifty")["props"]["pageProps"].get("data"))))
go("groww fut",lambda:ctx("https://groww.in/futures/nifty",'ltp'))
go("groww fut props",lambda:json.dumps(shape(p.next_data("https://groww.in/futures/nifty")["props"]["pageProps"])))
go("mc fii fno keys",lambda:json.dumps(shape(p.next_data("https://www.moneycontrol.com/markets/fii-dii-data/fno/")["props"]["pageProps"]))) 
go("mc fii index fut",lambda:ctx("https://www.moneycontrol.com/markets/fii-dii-data/fno/",'ndex Fut',700))
go("mc cash tabs",lambda:re.findall(r'href="(https://www.moneycontrol.com/markets/fii-dii[^"]*)"',requests.get("https://www.moneycontrol.com/markets/fii-dii-data/cash/",headers=p.UA,timeout=20).text)[:12])
