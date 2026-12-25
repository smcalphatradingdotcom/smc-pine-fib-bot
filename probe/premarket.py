"""8:45 AM full market analysis for the SMC Alpha Market Live channel.

Every item has 2-3 independent sources, tried in order. Yesterday's data is collected from 18:30 the evening
before, once an hour until complete; GIFT, US and Asia prices are taken fresh from 8:15 to 8:43.
Every value carries its own date: an old value is dropped, never shown as if it were new.
An item that no source gives is left out and named in the message. The message itself still goes out.

  Nifty / VIX     NSE daily index file  -> Yahoo
  options, fut    NSE F&O bhavcopy      -> NSE option chain (options only) -> Groww
  FII / DII cash  NSE API               -> Groww -> Moneycontrol
  FII futures     NSE participant OI file -> Moneycontrol (rupees instead of contracts)
  GIFT Nifty      NSE API               -> Groww
  US, Asia, oil   Yahoo (2 hosts)       -> Groww (US and Asia)
  holidays        NSE API               -> list below

NSE answers 403 to some cloud servers (Render is one of them, 25 Dec 2026). That is NSE's choice: the next source is used.
Dhan is NOT used: its new token is made only at 9:00.
"""
from __future__ import annotations

import csv, html, io, json, logging, os, re, time, zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

log = logging.getLogger("premarket")
IST = timezone(timedelta(hours=5, minutes=30))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}
ARCHIVE = "https://nsearchives.nseindia.com/"
# NSE circular NSE/CMTR/78111, 22 Dec 2026 (weekdays only) - used only when the NSE API gives no list for the year
HOLIDAYS = {date(2026, 12, 25)} | {date(2027, m, d) for m, d in
            ((1, 26), (3, 10), (3, 22), (3, 26), (4, 14), (4, 15), (4, 19), (5, 17), (6, 16), (10, 29))}
WORLD = {"dow": ("Dow", "%5EDJI", "DOW"), "spx": ("S&P 500", "%5EGSPC", "S&P"), "ndq": ("Nasdaq", "%5EIXIC", None),
         "nky": ("Nikkei", "%5EN225", "NIKKEI"), "hsi": ("Hang Seng", "%5EHSI", "HANG SENG"), "kospi": ("Kospi", "%5EKS11", "KOSPI"),
         "oil": ("Brent crude", "BZ=F", None)}
TITLE = "Full Market Analysis"


# ------------------------------------------------------------------ sources
def nse(path: str) -> dict:
    s = requests.Session(); s.headers.update(UA)
    s.get("https://www.nseindia.com/", timeout=20)
    r = s.get("https://www.nseindia.com/api/" + path, headers={"Referer": "https://www.nseindia.com/"}, timeout=20)
    r.raise_for_status(); return r.json()


def archive(path: str) -> requests.Response:
    r = requests.get(ARCHIVE + path, headers=UA, timeout=40); r.raise_for_status(); return r


def next_data(url: str) -> dict:
    r = requests.get(url, headers=UA, timeout=25); r.raise_for_status()
    return json.loads(re.search(r'__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S).group(1))


def find(o, key):
    """First value stored under `key` anywhere in nested json."""
    if isinstance(o, dict):
        if key in o: return o[key]
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            v = find(x, key)
            if v is not None: return v
    return None


def stamp(x, zone=IST) -> datetime:
    """Groww calls the field tsInMillis but sends seconds; accept both."""
    return datetime.fromtimestamp(x / 1000 if x > 1e11 else x, zone)


def num(x) -> float: return float(str(x).replace(",", ""))


def yahoo(symbol: str) -> list[dict]:
    """Daily bars, dated in the exchange's own time zone. The last one may still be running."""
    err = None
    for host in ("query1", "query2"):
        try:
            r = requests.get(f"https://{host}.finance.yahoo.com/v8/finance/chart/{symbol}?range=1mo&interval=1d", headers=UA, timeout=20)
            r.raise_for_status(); d = r.json()["chart"]["result"][0]; q = d["indicators"]["quote"][0]; off = d["meta"].get("gmtoffset", 0)
            return [dict(d=datetime.fromtimestamp(t + off, timezone.utc).date(), h=h, l=l, c=c)
                    for t, h, l, c in zip(d["timestamp"], q["high"], q["low"], q["close"]) if None not in (h, l, c)]
        except Exception as e: err = e
    raise err


def index_nse(d: date) -> dict:
    rows = {r["Index Name"].strip().upper(): r for r in csv.DictReader(io.StringIO(archive(f"content/indices/ind_close_all_{d:%d%m%Y}.csv").text))}
    n, v = rows["NIFTY 50"], rows.get("INDIA VIX")
    if n["Index Date"] != f"{d:%d-%m-%Y}": raise ValueError("other day in file")
    c = num(n["Closing Index Value"])
    return dict(h=num(n["High Index Value"]), l=num(n["Low Index Value"]), c=c, chg=num(n["Points Change"]),
                vix=num(v["Closing Index Value"]) if v else None, vix_chg=num(v["Change(%)"]) if v else None)


def index_yahoo(d: date) -> dict:
    b = yahoo("%5ENSEI"); i = next(i for i, x in enumerate(b) if x["d"] == d)
    out = dict(h=b[i]["h"], l=b[i]["l"], c=b[i]["c"], chg=b[i]["c"] - b[i - 1]["c"], vix=None, vix_chg=None)
    try:
        v = yahoo("%5EINDIAVIX"); j = next(j for j, x in enumerate(v) if x["d"] == d)
        out.update(vix=v[j]["c"], vix_chg=100 * (v[j]["c"] / v[j - 1]["c"] - 1))
    except Exception: pass
    return out


def summarise(ce: dict, pe: dict, spot: float, expiry: date) -> dict:
    ce = {k: v for k, v in ce.items() if abs(k - spot) <= 1000}; pe = {k: v for k, v in pe.items() if abs(k - spot) <= 1000}
    up = {k: v for k, v in ce.items() if k >= spot}; dn = {k: v for k, v in pe.items() if k <= spot}
    return dict(expiry=expiry, call=max(up, key=up.get), put=max(dn, key=dn.get), pcr=sum(pe.values()) / sum(ce.values()))


def fo_bhavcopy(d: date, today: date) -> dict:
    z = zipfile.ZipFile(io.BytesIO(archive(f"content/fo/BhavCopy_NSE_FO_0_0_0_{d:%Y%m%d}_F_0000.csv.zip").content))
    fut, opt, spot = {}, {}, None
    with z.open(z.namelist()[0]) as f:
        for r in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
            if r["TckrSymb"] != "NIFTY" or r["TradDt"] != d.isoformat(): continue
            e = date.fromisoformat(r["XpryDt"]); spot = num(r["UndrlygPric"])
            if r["FinInstrmTp"] == "IDF": fut[e] = num(r["ClsPric"])
            elif r["FinInstrmTp"] == "IDO" and e >= today:
                opt.setdefault(e, dict(CE={}, PE={}))[r["OptnTp"]][num(r["StrkPric"])] = num(r["OpnIntrst"])
    e = min(opt)
    return dict(summarise(opt[e]["CE"], opt[e]["PE"], spot, e), fut=fut)


def fo_chain(d: date, today: date) -> dict:
    es = [datetime.strptime(x, "%d-%b-%Y").date() for x in nse("option-chain-contract-info?symbol=NIFTY")["expiryDates"]]
    e = min(x for x in es if x >= today)
    rec = nse(f"option-chain-v3?type=Indices&symbol=NIFTY&expiry={e:%d-%b-%Y}")["records"]
    if datetime.strptime(rec["timestamp"][:11], "%d-%b-%Y").date() != d: raise ValueError("chain is from another day")
    ce, pe = {}, {}
    for r in rec["data"]:
        for k, side in (("CE", ce), ("PE", pe)):
            x = r.get(k) or {}
            if x.get("strikePrice"): side[float(x["strikePrice"])] = float(x["openInterest"])
    try: fut = fo_groww(d, today)["fut"]
    except Exception: fut = {}
    return dict(summarise(ce, pe, float(rec["underlyingValue"]), e), fut=fut)


def fo_groww(d: date, today: date) -> dict:
    f = next_data("https://groww.in/futures/nifty")["props"]["pageProps"]["contractData"]
    spot = f["underlyingAsset"]["livePrice"]
    if stamp(spot["tsInMillis"]).date() != d: raise ValueError("prices are from another day")
    fut = {datetime.strptime(x["expiry"].replace("'", "").strip(), "%d %b %y").date(): num(x["livePrice"]["ltp"]) for x in f["futures"]}
    ch = next_data("https://groww.in/options/nifty")["props"]["pageProps"]["data"]["optionChain"]
    e = date.fromisoformat(ch["aggregatedDetails"]["currentExpiry"])
    if e < today: raise ValueError("expired chain")
    ce, pe = ({x["strikePrice"] / 100: float((x.get(k) or {}).get("liveData", {}).get("oi") or 0) for x in ch["optionContracts"]} for k in ("ce", "pe"))
    if not sum(ce.values()) or not sum(pe.values()): raise ValueError("no OI in chain")
    return dict(summarise(ce, pe, num(spot["value"]), e), fut=fut)


def cash_nse(d: date) -> dict:
    out = {("fii" if "FII" in r["category"] else "dii"): num(r["netValue"]) for r in nse("fiidiiTradeReact")
           if datetime.strptime(r["date"], "%d-%b-%Y").date() == d}
    return dict(fii=out["fii"], dii=out["dii"])


def cash_groww(d: date) -> dict:
    r = next(x for x in find(next_data("https://groww.in/fii-dii-data"), "initialData") if x["date"] == d.isoformat())
    return dict(fii=num(r["fii"]["netBuySell"]), dii=num(r["dii"]["netBuySell"]))


def cash_moneycontrol(d: date) -> dict:
    r = next(x for x in find(next_data("https://www.moneycontrol.com/markets/fii-dii-data/cash/"), "fiiDiiData") if x["date"] == d.isoformat())
    return dict(fii=num(r["fiiNet"]), dii=num(r["diiNet"]))


def fii_futures(d: date, before: date) -> dict:
    def one(x):
        lines = archive(f"content/nsccl/fao_participant_oi_{x:%d%m%Y}.csv").text.splitlines()
        if f"{x:%b %d, %Y}" not in lines[0]: raise ValueError("other day in file")
        r = {k.strip(): v for k, v in next(q for q in csv.DictReader(lines[1:]) if q["Client Type"].strip() == "FII").items() if k}
        return int(r["Future Index Long"]), int(r["Future Index Short"])
    (l, s), (l0, s0) = one(d), one(before)
    return dict(long_pct=100 * l / (l + s), net_change=(l - s) - (l0 - s0))


def fii_futures_moneycontrol(d: date) -> dict:
    r = next(x for x in find(next_data("https://www.moneycontrol.com/markets/fii-dii-data/fno/"), "fiiDiiData") if x["date"] == d.isoformat())
    return dict(cr=num(r["fiiIdxFut"]))


def gift_nse() -> dict:
    g = nse("marketStatus")["giftnifty"]
    return dict(p=num(g["LASTPRICE"]), t=datetime.strptime(g["TIMESTMP"], "%d-%b-%Y %H:%M").replace(tzinfo=IST),
                expiry=datetime.strptime(g["EXPIRYDATE"], "%d-%b-%Y").date())


def groww_global() -> dict: return next_data("https://groww.in/indices/global-indices/sgx-nifty")


def gift_groww() -> dict:
    p = find(groww_global(), "priceData")
    return dict(p=num(p["value"]), t=stamp(p["tsInMillis"]), expiry=None)


def world() -> dict:
    out = {}; backup = None
    for k, (_, sy, name) in WORLD.items():
        try:
            b = yahoo(sy); out[k] = dict(pct=100 * (b[-1]["c"] / b[-2]["c"] - 1), d=b[-1]["d"]); continue
        except Exception as e: log.warning("yahoo %s: %s", k, type(e).__name__)
        if not name: continue
        try:
            backup = backup or find(groww_global(), "globalInstruments")
            x = next(i for i in backup if name in i["instrumentDetailDto"]["name"].upper())["livePriceDto"]
            zone = timedelta(hours=-5) if k in ("dow", "spx") else timedelta(hours=8)
            out[k] = dict(pct=x["dayChangePerc"], d=stamp(x["tsInMillis"], timezone(zone)).date())
        except Exception as e: log.warning("groww %s: %s", k, type(e).__name__)
    return out


# ------------------------------------------------------------------ calendar
def holidays(year: int) -> set[date]:
    try:
        h = {datetime.strptime(x["tradingDate"], "%d-%b-%Y").date() for x in nse("holiday-master?type=trading")["FO"]}
        if any(x.year == year for x in h): return h | {x for x in HOLIDAYS if not any(y.year == x.year for y in h)}
    except Exception as e: log.warning("holiday list: %s", type(e).__name__)
    return HOLIDAYS


def trading(d: date, hol: set) -> bool: return d.weekday() < 5 and d not in hol


def back(d: date, hol: set) -> date:
    d -= timedelta(days=1)
    while not trading(d, hol): d -= timedelta(days=1)
    return d


# ------------------------------------------------------------------ collect
class Book:
    """Keeps what has arrived; each call asks only for what is missing, plus the values that move."""

    def __init__(self, today: date, hol: set):
        self.today, self.d = today, back(today, hol); self.before = back(self.d, hol)
        self.v: dict = {}; self.src: dict = {}

    def get(self, key, *options):
        for name, f in options:
            try: self.v[key] = f(); self.src[key] = name; return
            except Exception as e: log.warning("%s from %s: %s %s", key, name, type(e).__name__, str(e)[:80])

    def collect(self):
        d, b, t = self.d, self.before, self.today
        if "index" not in self.v or self.v["index"]["vix"] is None:
            self.get("index", ("NSE", lambda: index_nse(d)), ("Yahoo", lambda: index_yahoo(d)))
        if "fo" not in self.v or not self.v["fo"]["fut"]:
            self.get("fo", ("NSE file", lambda: fo_bhavcopy(d, t)), ("NSE chain", lambda: fo_chain(d, t)), ("Groww", lambda: fo_groww(d, t)))
        if "cash" not in self.v:
            self.get("cash", ("NSE", lambda: cash_nse(d)), ("Groww", lambda: cash_groww(d)), ("Moneycontrol", lambda: cash_moneycontrol(d)))
        if "fiifut" not in self.v: self.get("fiifut", ("NSE", lambda: fii_futures(d, b)), ("Moneycontrol", lambda: fii_futures_moneycontrol(d)))
        if "week" not in self.v: self.get("week", ("Yahoo", lambda: [x for x in yahoo("%5ENSEI") if x["d"] <= d][-5:]))
        self.get("gift", ("NSE", lambda: self.fresh(gift_nse())), ("Groww", lambda: self.fresh(gift_groww())))
        w = world()
        if w: self.v["world"] = {**self.v.get("world", {}), **w}

    @staticmethod
    def fresh(g):
        if datetime.now(IST) - g["t"] > timedelta(minutes=90): raise ValueError(f"old price, {g['t']:%d-%b %H:%M}")
        return g

    def missing(self) -> list[str]:
        w = self.v.get("world", {})
        names = dict(index="Nifty levels", fo="Option OI", cash="FII/DII", fiifut="FII futures", gift="GIFT Nifty")
        out = [n for k, n in names.items() if k not in self.v]
        if not any(k in w and w[k]["d"] >= self.d for k in ("dow", "spx", "ndq")): out.append("US market (సెలవు కావచ్చు)")
        if not any(k in w and w[k]["d"] == self.today for k in ("nky", "hsi", "kospi")): out.append("Asia market (సెలవు కావచ్చు)")
        return out


# ------------------------------------------------------------------ message
def dot(x, flat=0.0): return "🟢" if x > flat else "🔴" if x < -flat else "🟡"


def gift_gap(v: dict) -> float | None:
    """GIFT price against yesterday's NSE future of the SAME expiry (a future against the index would show a false gap)."""
    g, fut = v.get("gift"), (v.get("fo") or {}).get("fut") or {}
    if not g or not fut: return None
    e = g["expiry"] or min(fut); return g["p"] - fut[e] if e in fut else None


def build(b: Book) -> str:
    v = b.v; out = [f"🌅 <b>{TITLE} · {b.today:%d %b %Y}</b>"]; signs = []
    i, fo, w = v.get("index"), v.get("fo"), v.get("world", {})
    sign = lambda name, x, flat: signs.append((name, 1 if x > flat else -1 if x < -flat else 0))

    if i:
        out.append(f"<b>ముందు రోజు ({b.d:%d %b})</b>\nNifty {i['c']:,.0f} ({i['chg']:+,.0f}) {dot(i['chg'])}\nHigh {i['h']:,.0f} · Low {i['l']:,.0f}" +
                   (f"\nIndia VIX {i['vix']:.1f} ({i['vix_chg']:+.1f}%)" if i["vix"] else ""))
        sign("ముందు రోజు close", (i["c"] - i["l"]) / max(i["h"] - i["l"], .05) - .5, .2)

    gap = gift_gap(v); opening = ""
    if v.get("gift"):
        g = v["gift"]; line = f"<b>GIFT Nifty</b> ({g['t']:%I:%M %p})\n{g['p']:,.0f}"
        if gap is not None:
            opening = "Gap up" if gap > 40 else "Gap down" if gap < -40 else "Flat"
            line += f" · ముందు రోజు Nifty future కంటే {gap:+,.0f} {dot(gap, 40)}"; sign("GIFT Nifty", gap, 40)
        out.append(line)

    def group(title, keys, ok):
        rows = [f"{WORLD[k][0]} {w[k]['pct']:+.1f}% {dot(w[k]['pct'], .1)}" for k in keys if k in w and ok(w[k])]
        if rows: out.append(f"<b>{title}</b>\n" + " · ".join(html.escape(r, quote=False) for r in rows))
        return [w[k]["pct"] for k in keys if k in w and ok(w[k])]
    ud = max((w[k]["d"] for k in ("dow", "spx", "ndq") if k in w), default=b.d)
    us = group(f"US market ({ud:%d %b})", ("dow", "spx", "ndq"), lambda x: x["d"] >= b.d)           # traded after our last close
    if us: sign("US market", sum(us) / len(us), .2)
    asia = group("Asia market (ఇప్పుడు)", ("nky", "hsi", "kospi"), lambda x: x["d"] == b.today)
    if asia: sign("Asia market", sum(asia) / len(asia), .2)
    if "oil" in w and w["oil"]["d"] >= b.d: out.append(f"Brent crude {w['oil']['pct']:+.1f}%")

    if v.get("cash"):
        c = v["cash"]; word = lambda x: "కొన్నారు" if x > 0 else "అమ్మారు"
        t = f"<b>FII / DII ({b.d:%d %b})</b>\nFII: ₹{abs(c['fii']):,.0f} Cr {word(c['fii'])} {dot(c['fii'])}\nDII: ₹{abs(c['dii']):,.0f} Cr {word(c['dii'])} {dot(c['dii'])}"
        sign("FII cash", c["fii"], 500)
        out.append(t)
    if v.get("fiifut"):
        f = v["fiifut"]
        if "cr" in f: t = f"₹{abs(f['cr']):,.0f} Cr {'కొన్నారు' if f['cr'] > 0 else 'అమ్మారు'} {dot(f['cr'])}"; sign("FII futures", f["cr"], 500)
        else: t = f"{f['long_pct']:.0f}% long, {100 - f['long_pct']:.0f}% short"; sign("FII futures", f["net_change"], 2000)
        out.append(f"<b>FII index futures ({b.d:%d %b})</b>\n{t}")

    if fo:
        out.append(f"<b>Options OI (expiry {fo['expiry']:%d %b})</b>\nCall OI ఎక్కువ: {fo['call']:,.0f} (resistance)\nPut OI ఎక్కువ: {fo['put']:,.0f} (support)\nPCR {fo['pcr']:.2f}")
        sign("PCR", 1 if fo["pcr"] > 1.2 else -1 if fo["pcr"] < .8 else 0, 0)

    if i:
        p = (i["h"] + i["l"] + i["c"]) / 3; lv = {i["h"]: "ముందు రోజు High", i["l"]: "ముందు రోజు Low", p: "Pivot"}
        wk = v.get("week") or []
        if len(wk) == 5: lv.setdefault(max(x["h"] for x in wk), "5 రోజుల High"); lv.setdefault(min(x["l"] for x in wk), "5 రోజుల Low")
        if fo: lv.setdefault(fo["call"], "Call OI"); lv.setdefault(fo["put"], "Put OI")
        ref = i["c"] + (gap or 0); keep = {}
        for k in sorted(lv, key=lambda x: abs(x - ref)):
            if all(abs(k - q) >= 12 for q in keep): keep[k] = lv[k]
        up = sorted(k for k in keep if k > ref + 5)[:3]; dn = sorted((k for k in keep if k < ref - 5), reverse=True)[:3]
        out.append("<b>ముఖ్యమైన levels</b>\n" + "\n".join([f"⬆️ {k:,.0f} · {keep[k]}" for k in reversed(up)] + [f"⬇️ {k:,.0f} · {keep[k]}" for k in dn]) +
                   "\nఈ levels దగ్గర reversal కోసం చూడండి.")

    if len(signs) >= 4:
        good = [n for n, s in signs if s > 0]; bad = [n for n, s in signs if s < 0]; net = len(good) - len(bad)
        bias = "🟢 కొంచెం Bullish" if net >= 2 else "🔴 కొంచెం Bearish" if net <= -2 else "🟡 Sideways / clear direction లేదు"
        t = f"🎯 <b>మన view: {bias}</b>"
        if opening: t += f"\nOpening: {opening} అవ్వొచ్చు"
        if good: t += "\n🟢 " + ", ".join(good)
        if bad: t += "\n🔴 " + ", ".join(bad)
        out.append(t + "\n\n9:30 కి opening update వస్తుంది. అప్పుడే direction ఇంకా clear గా తెలుస్తుంది.")
    lost = b.missing()
    if lost: out.append("ℹ️ ఈరోజు ఈ data రాలేదు: " + ", ".join(lost))
    return "\n\n".join(out) + "\n\n<i>ఇది మా view మాత్రమే. మేము SEBI registered కాదు. Buy/sell సలహా కాదు.</i>"


# ------------------------------------------------------------------ send once, and make sure
def chat() -> str: return os.environ.get("MARKET_LIVE_CHAT_ID", "@SMCAlphaMarketLive")


def on_channel(day: date) -> bool | None:
    """Is today's analysis already on the channel's public page? None = page not readable."""
    try:
        r = requests.get(f"https://t.me/s/{chat().lstrip('@')}", headers=UA, timeout=20); r.raise_for_status()
        if "tgme_channel_info" not in r.text and "tgme_widget_message" not in r.text: return None
        return f"{TITLE} · {day:%d %b %Y}" in html.unescape(r.text)
    except Exception: return None


def flag(day: date) -> Path: return Path(os.environ.get("BOT_STATE_DIR", "state")) / f"premarket-{day}.sent"


def deliver(text: str, day: date) -> bool:
    tok = os.environ.get("MARKET_LIVE_BOT_TOKEN", "").strip()
    if os.environ.get("MARKET_LIVE_SEND", "").upper() != "YES" or not tok:
        log.info("[NOT SENT] %s", text); return True
    for k in range(6):
        if flag(day).exists() or on_channel(day): log.info("8:45 analysis is on the channel"); return True
        try:
            r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=20, json=dict(
                chat_id=chat(), text=text, parse_mode="HTML", disable_web_page_preview=True)).json()
            if r.get("ok"):
                try: flag(day).parent.mkdir(parents=True, exist_ok=True); flag(day).touch()
                except OSError: pass
                log.info("8:45 analysis posted, message %s", r["result"]["message_id"]); return True
            log.warning("telegram said: %s", r.get("description"))
        except Exception as e: log.warning("telegram: %s", type(e).__name__)       # never log the URL: it holds the token
        time.sleep(10 * (k + 1))                                                   # an unclear answer is checked on the page before a retry
    return False


def next_day(now: datetime, hol: set) -> date:
    """The trading day whose 8:45 analysis comes next."""
    d = now.date() + timedelta(days=(now.hour, now.minute) >= (9, 12))
    while not trading(d, hol): d += timedelta(days=1)
    return d


def run(day: date, hol: set, b: Book | None = None) -> bool:
    """From 8:15: collect every 5 minutes; fresh prices at 8:43; post at 8:45. Started late (until 9:12): post at once."""
    at = lambda h, m: datetime.now(IST).replace(hour=h, minute=m, second=0, microsecond=0)
    if flag(day).exists() or on_channel(day): log.info("8:45 analysis already posted today"); return True
    b = b or Book(day, hol)
    while True:
        b.collect(); log.info("collected from %s, missing %s", b.src, b.missing() or "nothing")
        now = datetime.now(IST)
        if now >= at(8, 42): break
        time.sleep(max(1, min((at(8, 43) - now).total_seconds(), 300 if b.missing() else 900)))
    while len(b.v) < 3 and datetime.now(IST) < at(9, 10): time.sleep(60); b.collect()     # internet trouble: wait, do not post an empty page
    if len(b.v) < 3: log.error("8:45 analysis NOT posted: no data"); return False
    time.sleep(max(0, (at(8, 45) - datetime.now(IST)).total_seconds()))
    return deliver(build(b), day)


def prepare(b: Book) -> None:
    """Evening / start-up collection. Writes the message to the log, posts nothing."""
    try:
        b.collect()
        log.info("SOURCES %s | missing: %s", b.src, ", ".join(b.missing()) or "nothing")
        log.info("PREVIEW %s", build(b).replace("\n", " / "))
    except Exception as e: log.warning("prepare: %s %s", type(e).__name__, str(e)[:200])


def loop() -> None:
    b, hol, asked, done = None, HOLIDAYS, 0.0, None
    while True:
        try:
            now = datetime.now(IST)
            if not asked or now.timestamp() - asked >= 3600:
                asked = now.timestamp(); hol = holidays(now.year); day = next_day(now, hol)
                if b is None or b.today != day: b = Book(day, hol)
                # yesterday's numbers are final only after 18:30 of that day
                if now >= datetime(b.d.year, b.d.month, b.d.day, 18, 30, tzinfo=IST) and any(k not in b.v for k in ("index", "fo", "cash", "fiifut", "week")): prepare(b)
            if done != now.date() and trading(now.date(), hol) and (8, 15) <= (now.hour, now.minute) < (9, 12):
                if run(now.date(), hol, b if b and b.today == now.date() else None): done = now.date()
        except Exception as e: log.exception("8:45 analysis: %s", type(e).__name__)
        time.sleep(30)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(name)s %(levelname)s %(message)s")
    H = holidays(datetime.now(IST).year); prepare(Book(next_day(datetime.now(IST), H), H))
