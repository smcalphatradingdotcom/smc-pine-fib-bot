import logging, premarket as p, requests
logging.basicConfig(level=logging.INFO, format="%(message)s")
real=requests.Session.request
for name,block in (("NSE DOWN","nse"),("YAHOO DOWN","yahoo")):
    def r(self,method,url,*a,_b=block,**k):
        if _b in url.split("/")[2]: raise requests.ConnectionError("blocked for test")
        return real(self,method,url,*a,**k)
    requests.Session.request=r; print("=====",name,flush=True); H=p.HOLIDAYS; p.prepare(p.Book(p.date(2026,12,28),H))
print("channel page:", p.on_channel(p.date(2026,12,28)), "| welcome readable:", "8:45 AM" in requests.get("https://t.me/s/SMCAlphaMarketLive",headers=p.UA).text)
